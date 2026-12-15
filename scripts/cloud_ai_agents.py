#!/usr/bin/env python3
"""Eleven hosted specialist calls using Zhipu's free GLM Flash text model."""
from __future__ import annotations
import argparse, json, os, pathlib, sys, time, urllib.error, urllib.request
from typing import Any
API_BASE = "https://open.bigmodel.cn/api/paas/v4"
AGENTS = [
("01_director","AI Director","Set creative direction, audience, visual rules and measurable success criteria."),
("02_story","Story Architect","Create a clear beginning, middle and ending with a compelling emotional arc."),
("03_script","Screenwriter","Write concise scene action and ensure the story can be shown visually."),
("04_world","World Builder","Define locations, props, lighting, atmosphere and environmental logic."),
("05_character","Character Designer","Define original characters and precise visual traits that must remain consistent."),
("06_storyboard","Storyboard Artist","Plan a sequence of readable shots with framing, action and timing."),
("07_camera","Camera Director","Specify camera angle, movement, composition and portrait framing."),
("08_prompt","Visual Prompt Engineer","Write the final detailed text-to-video prompt and a negative prompt."),
("09_audio","Sound Designer","Specify sound and music intent; do not claim audio was generated unless present."),
("10_editor","Editor","Specify pacing, continuity and how the generated clip should be delivered."),
("11_qc","Quality Controller","Review the plan for continuity, feasibility, safety and concrete fixes."),
]
def request_json(url: str, api_key: str, payload: dict[str, Any]) -> dict[str, Any]:
    body=json.dumps(payload,ensure_ascii=False).encode("utf-8")
    req=urllib.request.Request(url,data=body,headers={"Authorization":f"Bearer {api_key}","Content-Type":"application/json","Accept":"application/json"},method="POST")
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req,timeout=90) as response: data=json.loads(response.read().decode("utf-8"))
            if not isinstance(data,dict): raise RuntimeError("Provider returned a non-object JSON response")
            return data
        except urllib.error.HTTPError as exc:
            detail=exc.read().decode("utf-8",errors="replace")[:1200]
            if (exc.code==429 or 500<=exc.code<600) and attempt<3:
                time.sleep(min(30,3*(2**attempt))); continue
            raise RuntimeError(f"Zhipu text API HTTP {exc.code}: {detail}") from None
        except (urllib.error.URLError,TimeoutError,json.JSONDecodeError) as exc:
            if attempt<3: time.sleep(min(30,3*(2**attempt))); continue
            raise RuntimeError(f"Zhipu text API network/JSON error: {type(exc).__name__}") from None
    raise RuntimeError("Zhipu text API retry limit reached")
def ask(prompt: str) -> str:
    key=os.environ.get("ZHIPU_API_KEY","").strip()
    if not key: raise RuntimeError("ZHIPU_API_KEY_MISSING: add the ZHIPU_API_KEY repository secret.")
    model=os.environ.get("ZHIPU_TEXT_MODEL","glm-4.7-flash")
    data=request_json(f"{API_BASE}/chat/completions",key,{"model":model,"messages":[
        {"role":"system","content":"You are one specialist in a professional AI video production studio. Return concrete, concise production decisions. Never claim that a video has been rendered."},
        {"role":"user","content":prompt}],"temperature":0.55,"max_tokens":1600})
    try: content=data["choices"][0]["message"]["content"]
    except (KeyError,IndexError,TypeError): raise RuntimeError("Zhipu text API returned no assistant content") from None
    if not isinstance(content,str) or not content.strip(): raise RuntimeError("Zhipu text API returned empty assistant content")
    return content.strip()
def run(title: str, idea: str, output_path: pathlib.Path) -> dict[str, Any]:
    if not os.environ.get("ZHIPU_API_KEY","").strip():
        raise RuntimeError("ZHIPU_API_KEY_MISSING: refusing offline fallback or fake AI-agent success.")
    outputs=[]
    for agent_id,role,task in AGENTS:
        context=json.dumps(outputs,ensure_ascii=False)[-9000:] if outputs else "No prior agent outputs."
        prompt=(f"PROJECT TITLE: {title}\nCORE IDEA: {idea}\nPREVIOUS AGENT OUTPUTS: {context}\n"
                f"YOUR ROLE: {role}\nTASK: {task}\nKeep all character and world details consistent. Return actionable production content.")
        result=ask(prompt)
        outputs.append({"agent_id":agent_id,"role":role,"provider":"zhipu","model":os.environ.get("ZHIPU_TEXT_MODEL","glm-4.7-flash"),"output":result})
        print(f"AGENT_COMPLETE {agent_id} provider=zhipu",flush=True)
    package={"schema_version":"3.0","status":"AI_PLAN_READY","title":title,"idea":idea,"agent_count":len(outputs),
             "agents":outputs,"provider":"zhipu","text_model":os.environ.get("ZHIPU_TEXT_MODEL","glm-4.7-flash"),
             "video_generated":False,"honesty":{"agents_are_11_sequential_specialist_model_calls":True,"offline_fallback_used":False,"video_generation_is_a_separate_cloud_model_call":True}}
    output_path.parent.mkdir(parents=True,exist_ok=True)
    output_path.write_text(json.dumps(package,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"PLAN_PACKAGE_WRITTEN={output_path}",flush=True)
    return package
def main() -> int:
    p=argparse.ArgumentParser();p.add_argument("--title",required=True);p.add_argument("--idea",required=True);p.add_argument("--output",default="output/production_plan.json")
    a=p.parse_args()
    if not a.title.strip() or not a.idea.strip(): p.error("title and idea must not be empty")
    run(a.title.strip(),a.idea.strip(),pathlib.Path(a.output));return 0
if __name__=="__main__":
    try: raise SystemExit(main())
    except Exception as exc: print(f"ERROR: {exc}",file=sys.stderr);raise SystemExit(1)
