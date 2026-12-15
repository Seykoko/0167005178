#!/usr/bin/env python3
"""Eleven-role hosted-AI production manager with safe offline fallback."""
from __future__ import annotations
import argparse,json,os,pathlib,sys,urllib.error,urllib.parse,urllib.request
from typing import Any
AGENTS=[
("01_director","AI Director","Set creative direction, audience, visual rules and success criteria."),
("02_story","Story Architect","Build a beginning-middle-end story and emotional arc."),
("03_script","Screenwriter","Write scene-by-scene action, dialogue and continuity."),
("04_world","World Builder","Define voxel world, locations, props and environmental logic."),
("05_character","Character Designer","Define hero and supporting characters with consistent appearance."),
("06_storyboard","Storyboard Artist","Create numbered shots with framing, movement, timing and action."),
("07_camera","Camera Director","Specify camera lens, movement, composition and vertical framing."),
("08_prompt","Visual Prompt Engineer","Create scene prompts and negative prompts."),
("09_audio","Sound Designer","Specify ambience, effects and legally-safe audio plan."),
("10_editor","Editor","Define pacing, transitions, title-safe zones and timeline."),
("11_qc","Quality Controller","Audit continuity, feasibility, safety and actionable fixes.")]
def post_json(url:str,headers:dict[str,str],payload:dict[str,Any])->dict[str,Any]:
 req=urllib.request.Request(url,data=json.dumps(payload).encode(),headers=headers,method="POST")
 try:
  with urllib.request.urlopen(req,timeout=75) as r: raw=r.read()
 except urllib.error.HTTPError as e: raise RuntimeError(f"HTTP_{e.code}") from None
 except (urllib.error.URLError,TimeoutError): raise RuntimeError("NETWORK_OR_TIMEOUT") from None
 try: data=json.loads(raw.decode("utf-8"))
 except (UnicodeDecodeError,json.JSONDecodeError): raise RuntimeError("INVALID_PROVIDER_JSON") from None
 if not isinstance(data,dict): raise RuntimeError("INVALID_PROVIDER_RESPONSE")
 return data
def groq(prompt:str)->str:
 key=os.getenv("GROQ_API_KEY","").strip()
 if not key: raise RuntimeError("GROQ_KEY_MISSING")
 data=post_json("https://api.groq.com/openai/v1/chat/completions",{"Authorization":f"Bearer {key}","Content-Type":"application/json"},
 {"model":os.getenv("GROQ_MODEL","openai/gpt-oss-120b"),"messages":[{"role":"system","content":"You are a specialist in a coordinated 3D video production studio."},{"role":"user","content":prompt}],"temperature":0.55,"max_tokens":1800})
 try: return str(data["choices"][0]["message"]["content"]).strip()
 except (KeyError,IndexError,TypeError): raise RuntimeError("GROQ_EMPTY_RESPONSE") from None
def gemini(prompt:str)->str:
 key=os.getenv("GEMINI_API_KEY","").strip()
 if not key: raise RuntimeError("GEMINI_KEY_MISSING")
 model=os.getenv("GEMINI_MODEL","gemini-2.5-flash")
 url=f"https://generativelanguage.googleapis.com/v1beta/models/{urllib.parse.quote(model,safe='')}:generateContent?key={urllib.parse.quote(key,safe='')}"
 data=post_json(url,{"Content-Type":"application/json"},{"contents":[{"parts":[{"text":prompt}]}],"generationConfig":{"temperature":0.55,"maxOutputTokens":2200}})
 try: return "\n".join(str(p.get("text","")) for p in data["candidates"][0]["content"]["parts"]).strip()
 except (KeyError,IndexError,TypeError): raise RuntimeError("GEMINI_EMPTY_RESPONSE") from None
def ask(prompt:str)->tuple[str,str]:
 errors=[]
 for name in [x.strip().lower() for x in os.getenv("AI_PROVIDER_ORDER","groq,gemini").split(",") if x.strip()]:
  try:
   if name=="groq": return groq(prompt),"groq"
   if name=="gemini": return gemini(prompt),"gemini"
   errors.append(name+":UNSUPPORTED")
  except Exception as e: errors.append(name+":"+str(e)[:80])
 raise RuntimeError(";".join(errors) or "NO_PROVIDER_CONFIGURED")
def offline_output(role:str,task:str,title:str,idea:str)->str:
 return (f"OFFLINE_FALLBACK for {role}. Project: {title}. Core idea: {idea}. Task: {task} "
 "Use a consistent blocky voxel style, maintain character/world continuity, keep action achievable in Blender, "
 "and flag assumptions for human review. This is a template, not AI-generated content.")
def run(title:str,idea:str,output_path:pathlib.Path)->dict[str,Any]:
 outputs=[];counts={};failures=[]
 for aid,role,task in AGENTS:
  context=json.dumps(outputs,ensure_ascii=False,indent=2)[-12000:] if outputs else "No previous outputs."
  prompt=f"PROJECT: {title}\nIDEA: {idea}\nPREVIOUS OUTPUTS:\n{context}\nROLE: {role}\nTASK: {task}\nReturn practical production instructions. Preserve continuity. Do not claim rendering or QC happened."
  try:
   result,provider=ask(prompt); mode="HOSTED_AI"
  except Exception as e:
   result=offline_output(role,task,title,idea);provider="offline_fallback";mode="FALLBACK"
   failures.append({"agent_id":aid,"reason":str(e)[:160]})
  counts[provider]=counts.get(provider,0)+1
  outputs.append({"agent_id":aid,"role":role,"mode":mode,"provider":provider,"output":result})
  print(f"AGENT_COMPLETE {aid} mode={mode} provider={provider}",flush=True)
 package={"schema_version":"2.0","status":"PLAN_READY_WITH_FALLBACK" if failures else "AI_PLAN_READY",
 "request_id":os.getenv("GITHUB_RUN_ID","local")+"-"+os.getenv("GITHUB_RUN_ATTEMPT","1"),
 "title":title,"idea":idea,"agent_count":len(outputs),"agents":outputs,"provider_call_counts":counts,
 "provider_failures":failures,"video_generated":False,
 "render_spec":{"style":"voxel_adventure","orientation":"portrait","width":720,"height":1280,"fps":24,"duration_seconds":5},
 "honesty":{"roles_are_sequential_specialist_calls_not_11_machines":True,"fallback_is_not_ai_generated":True,"mp4_requires_blender_and_ffmpeg_qc":True}}
 output_path.parent.mkdir(parents=True,exist_ok=True);output_path.write_text(json.dumps(package,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 print(f"PLAN_PACKAGE_WRITTEN={output_path}",flush=True);return package
def main()->int:
 p=argparse.ArgumentParser();p.add_argument("--title",required=True);p.add_argument("--idea",required=True);p.add_argument("--output",default="output/cloud_ai_plan.json")
 a=p.parse_args()
 if not a.title.strip() or not a.idea.strip(): p.error("title and idea must not be empty")
 run(a.title.strip(),a.idea.strip(),pathlib.Path(a.output));return 0
if __name__=="__main__":
 try: raise SystemExit(main())
 except Exception as e: print(f"ERROR: {e}",file=sys.stderr);raise SystemExit(1)
