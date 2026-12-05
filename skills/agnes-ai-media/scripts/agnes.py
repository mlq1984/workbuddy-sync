#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
agnes.py — Agnes AI 全部 6 个免费模型的统一入口（纯 Python 标准库，无需 pip）

命令：
  set-key   写入 API Key 到 ~/.workbuddy/agnes-ai/config.json
  check     探活：确认账号可用的免费模型数量
  chat      文本模型（agnes-3.0-flash / agnes-2.5-flash）
  image     图片模型（agnes-image-2.5-flash 默认 / 2.1 / 2.0），支持 --ref 图生图
  video     视频模型（agnes-video-2.5-flash，异步，自动退避重试 + 轮询下载）
  status    查询视频任务状态，可补下载

Key 优先级：--api-key > 环境变量 AGNES_API_KEY > ~/.workbuddy/agnes-ai/config.json
所有命令输出一行 JSON，含 "file"（本地产物）或 "content"（文本回复）。
"""

import argparse
import base64
import json
import mimetypes
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

# ------------------------------------------------------------------ 常量
API_BASE = "https://apihub.agnes-ai.com/v1"
API_ROOT = "https://apihub.agnes-ai.com"
CONFIG_PATH = Path.home() / ".workbuddy" / "agnes-ai" / "config.json"

TEXT_MODELS = ["agnes-3.0-flash", "agnes-2.5-flash"]
IMAGE_MODELS = ["agnes-image-2.5-flash", "agnes-image-2.1-flash", "agnes-image-2.0-flash"]
VIDEO_MODELS = ["agnes-video-2.5-flash"]
FREE_MODELS = TEXT_MODELS + IMAGE_MODELS + VIDEO_MODELS

DEFAULT_IMAGE_MODEL = "agnes-image-2.5-flash"
DEFAULT_TEXT_MODEL = "agnes-3.0-flash"
DEFAULT_VIDEO_MODEL = "agnes-video-2.5-flash"

# 尺寸档位 × 画幅比例 -> (宽, 高)
IMAGE_SIZES = {
    "1K": {"1:1": (1024, 1024), "3:4": (864, 1152), "4:3": (1152, 864), "16:9": (1312, 736),
           "9:16": (736, 1312), "2:3": (832, 1248), "3:2": (1248, 832), "21:9": (1568, 672)},
    "2K": {"1:1": (2048, 2048), "3:4": (1728, 2304), "4:3": (2304, 1728), "16:9": (2624, 1472),
           "9:16": (1472, 2624), "2:3": (1664, 2496), "3:2": (2496, 1664), "21:9": (3136, 1344)},
    "3K": {"1:1": (3072, 3072), "3:4": (2592, 3456), "4:3": (3456, 2592), "16:9": (3936, 2208),
           "9:16": (2208, 3936), "2:3": (2496, 3744), "3:2": (3744, 2496), "21:9": (4704, 2016)},
    "4K": {"1:1": (4096, 4096), "3:4": (3456, 4608), "4:3": (4608, 3456), "16:9": (5248, 2944),
           "9:16": (2944, 5248), "2:3": (3328, 4992), "3:2": (4992, 3328), "21:9": (6272, 2688)},
}

VIDEO_SIZES = ["720P"]
VIDEO_RATIOS = ["16:9", "9:16", "1:1", "4:3", "3:4", "21:9"]
VIDEO_SECONDS_MIN, VIDEO_SECONDS_MAX = 4, 12

TIMEOUT = 180


# ------------------------------------------------------------------ 工具
def emit(payload) -> None:
    """统一输出一行 JSON。"""
    print(json.dumps(payload, ensure_ascii=False))


def die(error, **extra) -> None:
    payload = {"ok": False, "error": str(error)}
    payload.update(extra)
    emit(payload)
    sys.exit(1)


def masked(key: str) -> str:
    if not key or len(key) < 10:
        return "***"
    return f"{key[:5]}...{key[-4:]}(len={len(key)})"


def load_key(cli_key: str = None) -> str:
    """--api-key > AGNES_API_KEY > config.json"""
    if cli_key:
        return cli_key.strip()
    env = os.environ.get("AGNES_API_KEY", "").strip()
    if env:
        return env
    if CONFIG_PATH.exists():
        try:
            data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            k = (data.get("api_key") or "").strip()
            if k:
                return k
        except Exception:
            pass
    die("未找到 API Key。用 set-key 写入，或设置环境变量 AGNES_API_KEY，或传 --api-key")


def http(url: str, payload=None, method: str = None, api_key: str = None,
         timeout: int = TIMEOUT, retries: int = 3, retry_delay: int = 5,
         retry_statuses=(429, 500, 502, 503, 504)) -> dict:
    """带退避重试的 HTTP JSON 请求。传 payload 即自动用 POST。"""
    body = None if payload is None else json.dumps(payload).encode("utf-8")
    if method is None:
        method = "POST" if body is not None else "GET"
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    last = ""
    for attempt in range(max(1, retries)):
        try:
            req = urllib.request.Request(url, data=body, headers=headers, method=method)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read().decode("utf-8", "ignore")
            return json.loads(raw) if raw.strip() else {}
        except urllib.error.HTTPError as e:
            detail = ""
            try:
                detail = e.read().decode("utf-8", "ignore")[:300]
            except Exception:
                pass
            last = f"HTTP {e.code}: {detail}"
            if e.code == 401 or e.code == 403:
                die(last, hint="Key 无效或无权限，重新 set-key")
            if e.code not in retry_statuses and e.code < 500:
                die(last)
        except Exception as e:
            last = f"{type(e).__name__}: {e}"
        if attempt < retries - 1:
            wait = retry_delay * (attempt + 1)
            print(f"  [warn] 第 {attempt + 1}/{retries} 次失败：{last}，{wait}s 后重试...",
                  file=sys.stderr)
            time.sleep(wait)
    die(last or "请求失败")


def download(url: str, out: Path, timeout: int = 300) -> int:
    out.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "agnes-cli/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = resp.read()
    out.write_bytes(data)
    return len(data)


def to_data_uri(path_or_url: str) -> str:
    """本地文件 -> Data URI；已是 http(s)/data URI 原样返回。"""
    s = str(path_or_url).strip()
    if s.startswith("http://") or s.startswith("https://") or s.startswith("data:"):
        return s
    p = Path(s).expanduser()
    if not p.exists():
        die(f"参考文件不存在：{s}")
    mime = mimetypes.guess_type(str(p))[0] or "image/png"
    b64 = base64.b64encode(p.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def ext_from_url(url: str, default: str) -> str:
    tail = Path(urllib.parse.urlparse(url).path).suffix.lower()
    return tail if tail in (".png", ".jpg", ".jpeg", ".webp", ".mp4", ".mov", ".gif") else default


# ------------------------------------------------------------------ 命令
def cmd_set_key(args) -> None:
    key = (args.key or "").strip()
    if not key:
        die("用法：set-key sk-xxxx")
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(json.dumps({"api_key": key}, ensure_ascii=False, indent=2),
                           encoding="utf-8")
    try:
        os.chmod(CONFIG_PATH, 0o600)
    except Exception:
        pass
    emit({"ok": True, "action": "set-key", "config": str(CONFIG_PATH), "key": masked(key)})


def cmd_check(args) -> None:
    api_key = load_key(args.api_key)
    data = http(f"{API_BASE}/models", api_key=api_key, retries=args.retries)
    ids = [m.get("id") for m in data.get("data", []) if isinstance(m, dict)]
    present = [m for m in FREE_MODELS if m in ids]
    emit({
        "ok": len(present) > 0,
        "action": "check",
        "free_count": len(present),
        "available": present,
        "missing": [m for m in FREE_MODELS if m not in ids],
        "account_models": ids,
    })


def cmd_chat(args) -> None:
    api_key = load_key(args.api_key)
    model = args.model
    payload = {
        "model": model,
        "messages": [],
        "temperature": args.temperature,
        "max_tokens": args.max_tokens,
    }
    if args.system:
        payload["messages"].append({"role": "system", "content": args.system})
    payload["messages"].append({"role": "user", "content": args.prompt})
    if args.json_mode:
        payload["response_format"] = {"type": "json_object"}
    # agnes-2.5-flash 默认开思考，正文会被思考预算吃掉 -> 默认关闭
    if model == "agnes-2.5-flash" and not args.thinking:
        payload["chat_template_kwargs"] = {"enable_thinking": False}

    data = http(f"{API_BASE}/chat/completions", payload=payload, api_key=api_key,
                timeout=args.timeout, retries=args.retries)
    try:
        msg = data["choices"][0]["message"]
        content = msg.get("content") or ""
        reasoning = msg.get("reasoning_content") or ""
    except Exception:
        die(f"响应结构异常：{json.dumps(data, ensure_ascii=False)[:400]}")
    if not content and reasoning:
        die("正文为空（思考吃掉了输出预算）。调大 --max-tokens 或改用 agnes-3.0-flash",
            reasoning_preview=reasoning[:200])
    if args.json_mode:
        try:
            content = json.loads(content)
        except Exception:
            pass
    emit({"ok": True, "action": "chat", "model": model, "content": content})


def cmd_image(args) -> None:
    api_key = load_key(args.api_key)
    size, ratio = args.size.upper(), args.ratio
    if size not in IMAGE_SIZES:
        die(f"不支持的 size：{size}，可选 {list(IMAGE_SIZES)}")
    if ratio not in IMAGE_SIZES[size]:
        die(f"{size} 不支持 ratio {ratio}，可选 {list(IMAGE_SIZES[size])}")
    w, h = IMAGE_SIZES[size][ratio]

    payload = {"model": args.model, "prompt": args.prompt, "size": size, "ratio": ratio,
               "extra_body": {"response_format": "url"}}
    if args.ref:
        payload["extra_body"]["image"] = [to_data_uri(r) for r in args.ref]

    data = http(f"{API_BASE}/images/generations", payload=payload, api_key=api_key,
                timeout=args.timeout, retries=args.retries)
    items = data.get("data") or []
    if not items:
        die(f"未返回图片：{json.dumps(data, ensure_ascii=False)[:400]}")
    item = items[0]

    out = Path(args.out).expanduser() if args.out else Path(
        f"agnes_image_{int(time.time())}.png")
    if item.get("b64_json"):
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(base64.b64decode(item["b64_json"]))
        url = None
    else:
        url = item.get("url")
        if not url:
            die(f"响应缺少 url/b64_json：{json.dumps(item, ensure_ascii=False)[:300]}")
        out = out.with_suffix(ext_from_url(url, out.suffix or ".png"))
        download(url, out)

    emit({"ok": True, "action": "image", "model": args.model, "file": str(out.resolve()),
          "pixels": f"{w}x{h}", "size": size, "ratio": ratio,
          "bytes": out.stat().st_size, "source_url": url})


def poll_video(video_id: str, model: str, api_key: str) -> dict:
    """查询视频任务。优先 /agnesapi，失败回落 /v1/videos/{id}。"""
    attempts = [
        (f"{API_ROOT}/agnesapi?" + urllib.parse.urlencode(
            {"video_id": video_id, "model_name": model})),
        (f"{API_BASE}/videos/{video_id}"),
    ]
    last = ""
    for url in attempts:
        try:
            data = http(url, api_key=api_key, timeout=30, retries=1)
            body = data.get("data") if isinstance(data.get("data"), dict) else data
            status = body.get("status") or data.get("status")
            url_out = ((body.get("metadata") or {}).get("url")
                       or body.get("video_url") or data.get("video_url")
                       or (data.get("metadata") or {}).get("url"))
            return {"status": status, "video_url": url_out, "raw": data}
        except SystemExit:
            raise
        except Exception as e:
            last = f"{type(e).__name__}: {e}"
    return {"status": "unknown", "video_url": None, "error": last}


def cmd_video(args) -> None:
    api_key = load_key(args.api_key)
    seconds = int(args.seconds)
    if not (VIDEO_SECONDS_MIN <= seconds <= VIDEO_SECONDS_MAX):
        die(f"--seconds 必须在 {VIDEO_SECONDS_MIN}-{VIDEO_SECONDS_MAX}")
    if args.ratio not in VIDEO_RATIOS:
        die(f"不支持的 ratio {args.ratio}，可选 {VIDEO_RATIOS}")

    mode = args.mode
    payload = {"model": args.model, "prompt": args.prompt, "mode": mode,
               "seconds": str(seconds), "size": args.size, "aspect_ratio": args.ratio}
    if args.seed is not None:
        payload["seed"] = args.seed
    if mode == "keyframe":
        for name, val in (("first_frame", args.first_frame), ("last_frame", args.last_frame)):
            if val:
                if not val.startswith(("http://", "https://")):
                    die(f"--{name.replace('_','-')} 必须是公网 HTTP(S) URL，本地文件不支持")
                payload[name] = val
    elif mode == "reference":
        if args.image:
            for u in args.image:
                if not u.startswith(("http://", "https://")):
                    die("--image 必须是公网 HTTP(S) URL，本地文件不支持")
            payload["images"] = args.image
        if args.audio:
            for u in args.audio:
                if not u.startswith(("http://", "https://")):
                    die("--audio 必须是公网 HTTP(S) URL，本地文件不支持")
            payload["audios"] = args.audio

    print(f"  [info] 提交视频任务（队列满时自动退避，最多 {args.retries} 次，间隔 {args.retry_delay}s）",
          file=sys.stderr)
    data = http(f"{API_BASE}/videos", payload=payload, api_key=api_key,
                timeout=args.timeout, retries=args.retries, retry_delay=args.retry_delay)
    video_id = data.get("video_id") or data.get("id") or (data.get("data") or {}).get("id")
    task_id = data.get("task_id") or (data.get("data") or {}).get("task_id")
    if not video_id and not task_id:
        die(f"未返回 video_id/task_id：{json.dumps(data, ensure_ascii=False)[:400]}")
    print(f"  [info] 任务已创建 video_id={video_id} task_id={task_id}", file=sys.stderr)

    if args.no_wait:
        emit({"ok": True, "action": "video", "video_id": video_id, "task_id": task_id,
              "status": "queued", "hint": "用 status --video-id 查询并 --download 补下载"})
        return

    started = time.time()
    max_wait = args.max_wait
    result = None
    while time.time() - started < max_wait:
        result = poll_video(video_id or task_id, args.model, api_key)
        status = result.get("status")
        if status == "completed":
            break
        if status == "failed":
            die(result.get("error") or "视频生成失败", video_id=video_id, raw=result.get("raw"))
        time.sleep(args.poll_interval)
    else:
        die(f"轮询超时（{max_wait}s），任务仍在生成。稍后用 status --video-id {video_id} 补下载",
            video_id=video_id)

    url = result.get("video_url")
    if not url:
        die("任务完成但没拿到视频 URL", video_id=video_id, raw=result.get("raw"))
    out = Path(args.out).expanduser() if args.out else Path(f"agnes_video_{int(time.time())}.mp4")
    out = out.with_suffix(ext_from_url(url, out.suffix or ".mp4"))
    size = download(url, out)
    emit({"ok": True, "action": "video", "model": args.model, "file": str(out.resolve()),
          "video_id": video_id, "seconds": seconds, "ratio": args.ratio,
          "bytes": size, "elapsed_s": int(time.time() - started)})


def cmd_status(args) -> None:
    api_key = load_key(args.api_key)
    if not args.video_id:
        die("用法：status --video-id VIDEO_ID [--download out.mp4]")
    result = poll_video(args.video_id, args.model, api_key)
    out_file = None
    if result.get("video_url") and args.download:
        out = Path(args.download).expanduser()
        out = out.with_suffix(ext_from_url(result["video_url"], out.suffix or ".mp4"))
        n = download(result["video_url"], out)
        out_file = str(out.resolve())
        result["bytes"] = n
    emit({"ok": result.get("status") == "completed", "action": "status",
          "video_id": args.video_id, "status": result.get("status"),
          "video_url": result.get("video_url"), "file": out_file,
          "error": result.get("error")})


# ------------------------------------------------------------------ 入口
def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Agnes AI 免费模型统一入口（6 个 $0 模型）")
    p.add_argument("--api-key", default=None, help="覆盖 Key 来源（一般不用）")
    sub = p.add_subparsers(dest="cmd")

    s = sub.add_parser("set-key", help="写入 API Key 到 ~/.workbuddy/agnes-ai/config.json")
    s.add_argument("key")
    s.set_defaults(func=cmd_set_key)

    s = sub.add_parser("check", help="探活，确认免费模型可用数量")
    s.add_argument("--retries", type=int, default=3)
    s.set_defaults(func=cmd_check)

    s = sub.add_parser("chat", help="文本模型")
    s.add_argument("--prompt", required=True)
    s.add_argument("--model", default=DEFAULT_TEXT_MODEL, choices=TEXT_MODELS)
    s.add_argument("--system", default="")
    s.add_argument("--temperature", type=float, default=0.7)
    s.add_argument("--max-tokens", type=int, default=4096)
    s.add_argument("--json", dest="json_mode", action="store_true", help="要求 JSON 输出")
    s.add_argument("--thinking", action="store_true",
                   help="2.5-flash 开启思考（默认关闭，避免正文被思考吃掉）")
    s.add_argument("--timeout", type=int, default=TIMEOUT)
    s.add_argument("--retries", type=int, default=3)
    s.set_defaults(func=cmd_chat)

    s = sub.add_parser("image", help="图片模型（文生图 / 图生图 / 多图合成）")
    s.add_argument("--prompt", required=True)
    s.add_argument("--model", default=DEFAULT_IMAGE_MODEL, choices=IMAGE_MODELS)
    s.add_argument("--size", default="2K", help="1K/2K/3K/4K")
    s.add_argument("--ratio", default="9:16",
                   help="1:1 3:4 4:3 16:9 9:16 2:3 3:2 21:9")
    s.add_argument("--ref", action="append", default=None,
                   help="参考图，可重复；本地路径自动转 Data URI")
    s.add_argument("--out", default=None)
    s.add_argument("--timeout", type=int, default=TIMEOUT)
    s.add_argument("--retries", type=int, default=3)
    s.set_defaults(func=cmd_image)

    s = sub.add_parser("video", help="视频模型（720P，4-12 秒）")
    s.add_argument("--prompt", required=True)
    s.add_argument("--model", default=DEFAULT_VIDEO_MODEL, choices=VIDEO_MODELS)
    s.add_argument("--mode", default="text", choices=["text", "keyframe", "reference"])
    s.add_argument("--seconds", default=5)
    s.add_argument("--size", default="720P")
    s.add_argument("--ratio", default="9:16")
    s.add_argument("--first-frame", default=None, help="keyframe 模式，公网 URL")
    s.add_argument("--last-frame", default=None, help="keyframe 模式，公网 URL")
    s.add_argument("--image", action="append", default=None, help="reference 模式，公网 URL")
    s.add_argument("--audio", action="append", default=None, help="reference 模式，公网 URL")
    s.add_argument("--seed", type=int, default=None)
    s.add_argument("--out", default=None)
    s.add_argument("--retries", type=int, default=5, help="队列满(503)退避重试次数")
    s.add_argument("--retry-delay", type=int, default=60)
    s.add_argument("--poll-interval", type=int, default=4)
    s.add_argument("--max-wait", type=int, default=420)
    s.add_argument("--no-wait", action="store_true", help="只提交任务，不轮询")
    s.add_argument("--timeout", type=int, default=TIMEOUT)
    s.set_defaults(func=cmd_video)

    s = sub.add_parser("status", help="查询视频任务状态，可补下载")
    s.add_argument("--video-id", required=True)
    s.add_argument("--model", default=DEFAULT_VIDEO_MODEL, choices=VIDEO_MODELS)
    s.add_argument("--download", default=None)
    s.set_defaults(func=cmd_status)

    return p


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    if not getattr(args, "cmd", None):
        parser.print_help()
        sys.exit(2)
    args.func(args)


if __name__ == "__main__":
    main()
