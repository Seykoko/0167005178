#!/usr/bin/env python3
"""Run a cloud-backed multi-role video pre-production team.

Creates a planning package only. It does not generate video or claim GPU access.
Credentials are read only from environment variables.
"""
from __future__ import annotations
import argparse, json, os, pathlib, sys, time, urllib.error, urllib.parse, urllib.request
from typing import Any

AGENTS = [
    ("creative_director", "Creative Director", "Define concept, audience, visual identity, and emotional arc."),
    ("scriptwriter", "Scriptwriter", "Create a concise scene-by-scene story with clear action and continuity."),
    ("storyboard_artist", "Storyboard Artist", "Create a shot list with framing, camera movement, and timing."),
    ("visual_prompt_engineer", "Visual Prompt Engineer", "Write a production-ready text-to-video prompt and negative prompt."),
    ("quality_controller", "Quality Controller", "Check continuity, feasibility, safety, consistency, and list fixes."),
]

def post_json(url: str, headers: dict[str, str], payload: dict[str, Any]) -> dict[str, Any]:
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=90) as response:
            raw = response.read()
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"HTTP {exc.code}: {exc.read().decode('utf-8', errors='replace')[:1200]}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Network error: {exc}") from exc
    data = json.loads(raw.decode("utf-8"))
    if not isinstance(data, dict):
        raise RuntimeError("Provider returned an unexpected response")
    return data

def groq(prompt: str) -> str:
    key = os.getenv("GROQ_API_KEY", "").strip()
    if not key:
        raise RuntimeError("GROQ_API_KEY is not configured")
    model = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b").strip()
    data = post_json("https://api.groq.com/openai/v1/chat/completions",
        {"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        {"model": model, "messages": [
            {"role": "system", "content": "You are a specialist in a video production team. Give concise, useful production content."},
            {"role": "user", "content": prompt}], "temperature": 0.6})
    try:
        return str(data["choices"][0]["message"]["content"]).strip()
    except (KeyError, IndexError, TypeError) as exc:
        raise RuntimeError("Groq response did not contain message content") from exc

def gemini(prompt: str) -> str:
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if not key:
        raise RuntimeError("GEMINI_API_KEY is not configured")
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{urllib.parse.quote(model, safe='')}:generateContent?key={urllib.parse.quote(key, safe='')}"
    data = post_json(url, {"Content-Type": "application/json"},
        {"contents": [{"parts": [{"text": prompt}]}],
         "generationConfig": {"temperature": 0.6, "maxOutputTokens": 3000}})
    try:
        return "\n".join(str(p.get("text", "")) for p in data["candidates"][0]["content"]["parts"]).strip()
    except (KeyError, IndexError, TypeError) as exc:
        raise RuntimeError("Gemini response did not contain text") from exc

def ask(prompt: str) -> tuple[str, str]:
    order = [p.strip().lower() for p in os.getenv("AI_PROVIDER_ORDER", "groq,gemini").split(",") if p.strip()]
    errors = []
    for provider in order:
        try:
            if provider == "groq":
                return groq(prompt), provider
            if provider == "gemini":
                return gemini(prompt), provider
            errors.append(f"{provider}: unsupported provider")
        except Exception as exc:
            errors.append(f"{provider}: {exc}")
    raise RuntimeError("All configured AI providers failed: " + " | ".join(errors))

def run(title: str, idea: str, output_path: pathlib.Path) -> None:
    outputs, usage = [], {}
    for agent_id, role, task in AGENTS:
        context = json.dumps(outputs, ensure_ascii=False, indent=2) if outputs else "None yet."
        prompt = f"""Project title: {title}
Core idea: {idea}
Previous team outputs (preserve continuity):
{context}

Your role: {role}
Your task: {task}
Return concise, practical production content. Flag assumptions and unresolved requirements.
Do not claim that video was rendered, tested, or uploaded."""
        result, provider = ask(prompt)
        usage[provider] = usage.get(provider, 0) + 1
        outputs.append({"agent_id": agent_id, "role": role, "provider": provider, "output": result})
        print(f"AGENT_DONE={agent_id} PROVIDER={provider}", flush=True)
        time.sleep(0.2)
    package = {
        "schema_version": "1.0", "status": "PLANNING_PACKAGE_ONLY",
        "video_generated": False, "title": title, "idea": idea,
        "agents": outputs, "provider_call_counts": usage,
        "limitations": [
            "This workflow creates a pre-production plan only; it does not generate an MP4.",
            "Free API quotas are limited and may change or be unavailable for an account.",
            "Standard GitHub-hosted runners are CPU machines, not free general-purpose GPU video renderers."
        ]}
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(package, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"PLAN_PACKAGE_WRITTEN={output_path}")
    print(f"AGENT_COUNT={len(outputs)}")
    print("VIDEO_GENERATION=NOT_PERFORMED")

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--title", required=True)
    parser.add_argument("--idea", required=True)
    parser.add_argument("--output", default="output/cloud_ai_plan.json")
    args = parser.parse_args()
    if not args.title.strip() or not args.idea.strip():
        parser.error("title and idea must not be empty")
    run(args.title.strip(), args.idea.strip(), pathlib.Path(args.output))
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
