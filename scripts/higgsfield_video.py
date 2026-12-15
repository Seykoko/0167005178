#!/usr/bin/env python3
"""Generate a video through the official Higgsfield REST API and verify the MP4."""
from __future__ import annotations
import argparse
import json
import os
import pathlib
import subprocess
import sys
import time
import urllib.error
import urllib.request

API_BASE = "https://api.higgsfield.ai"
MODEL_PATH = "wan/v2.7/text-to-video"
TERMINAL = {"completed", "failed", "nsfw", "canceled"}

def request_json(url: str, api_key: str, method: str = "GET", payload: dict | None = None) -> dict:
    body = None if payload is None else json.dumps(payload).encode("utf-8")
    headers = {"Authorization": f"Key {api_key}", "Accept": "application/json"}
    if body is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=90) as response:
            raw = response.read()
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:3000]
        raise RuntimeError(f"Higgsfield API HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Could not reach Higgsfield API: {exc}") from exc
    try:
        data = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise RuntimeError("Higgsfield API returned a non-JSON response") from exc
    if not isinstance(data, dict):
        raise RuntimeError("Higgsfield API returned an unexpected JSON object")
    return data

def get_video_url(data: dict) -> str | None:
    video = data.get("video")
    if isinstance(video, dict) and isinstance(video.get("url"), str):
        return video["url"]
    if isinstance(video, str) and video.startswith("https://"):
        return video
    for key in ("result", "output", "data"):
        nested = data.get(key)
        if isinstance(nested, dict):
            found = get_video_url(nested)
            if found:
                return found
    return None

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--title", required=True)
    parser.add_argument("--prompt", required=True)
    parser.add_argument("--seconds", type=int, default=10)
    parser.add_argument("--resolution", choices=("720p", "1080p"), default="720p")
    parser.add_argument("--output", default="output/higgsfield_video.mp4")
    args = parser.parse_args()

    api_key = os.environ.get("HF_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("Missing HF_API_KEY. Add the complete Higgsfield API credential as a GitHub Actions repository secret named HF_API_KEY.")
    if not 2 <= args.seconds <= 15:
        raise ValueError("Wan 2.7 supports 2-15 seconds per clip.")
    if not args.prompt.strip():
        raise ValueError("Prompt cannot be empty.")

    prompt = (
        f"Video title: {args.title.strip()}. {args.prompt.strip()} "
        "High visual consistency, coherent motion, no flicker, no sudden character redesign."
    )
    payload = {
        "prompt": prompt,
        "duration": args.seconds,
        "resolution": args.resolution,
        "aspect_ratio": "9:16",
        "prompt_extend": False,
        "negative_prompt": "blurry, low quality, flicker, inconsistent character design, deformed geometry, extra limbs, duplicate characters, subtitles, logos, watermark, cropped subject"
    }

    print(f"Submitting Higgsfield model: {MODEL_PATH}")
    print(f"Duration: {args.seconds}s | Resolution: {args.resolution} | Aspect: 9:16")
    submitted = request_json(f"{API_BASE}/{MODEL_PATH}", api_key, "POST", payload)
    request_id = submitted.get("request_id")
    if not isinstance(request_id, str) or not request_id:
        raise RuntimeError(f"API response did not contain request_id: {json.dumps(submitted)[:2000]}")
    print(f"REQUEST_ID={request_id}")

    deadline = time.monotonic() + 25 * 60
    delay = 5
    final_data = {}
    while time.monotonic() < deadline:
        status_data = request_json(f"{API_BASE}/requests/{request_id}/status", api_key)
        status = str(status_data.get("status", "unknown")).lower()
        print(f"GENERATION_STATUS={status}")
        if status in TERMINAL:
            final_data = status_data
            break
        time.sleep(delay)
        delay = min(20, delay + 3)
    else:
        raise TimeoutError(f"Timed out waiting for Higgsfield request {request_id}")

    final_status = str(final_data.get("status", "")).lower()
    if final_status != "completed":
        raise RuntimeError(f"Higgsfield generation ended with status={final_status}: {json.dumps(final_data)[:3000]}")
    video_url = get_video_url(final_data)
    if not video_url:
        raise RuntimeError("Generation completed but response did not include video.url: " + json.dumps(final_data)[:3000])

    output = pathlib.Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(video_url, headers={"User-Agent": "Higgsfield-GitHub-Worker/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=180) as response, output.open("wb") as out:
            while chunk := response.read(1024 * 1024):
                out.write(chunk)
    except Exception:
        output.unlink(missing_ok=True)
        raise
    if not output.is_file() or output.stat().st_size < 1024:
        raise RuntimeError("Downloaded MP4 is missing or unexpectedly small.")

    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=codec_name,width,height,pix_fmt",
         "-show_entries", "format=duration,size", "-of", "json", str(output)],
        check=True, capture_output=True, text=True,
    )
    metadata = json.loads(probe.stdout)
    if not metadata.get("streams"):
        raise RuntimeError("ffprobe found no video stream in downloaded file.")
    print("MP4_VERIFIED=true")
    print(json.dumps(metadata, indent=2))
    print(f"OUTPUT_MP4={output}")
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
