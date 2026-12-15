#!/usr/bin/env python3
"""Generate a real MP4 with Zhipu CogVideoX-Flash; no Blender or local model."""
from __future__ import annotations
import argparse, json, os, pathlib, subprocess, sys, time, urllib.error, urllib.request
from typing import Any
API_BASE="https://open.bigmodel.cn/api/paas/v4"
def api_request(url: str,key: str,payload: dict[str,Any]|None=None)->dict[str,Any]:
    body=None if payload is None else json.dumps(payload,ensure_ascii=False).encode("utf-8")
    headers={"Authorization":f"Bearer {key}","Accept":"application/json"}
    if body is not None: headers["Content-Type"]="application/json"
    req=urllib.request.Request(url,data=body,headers=headers,method="POST" if body is not None else "GET")
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req,timeout=90) as response: data=json.loads(response.read().decode("utf-8"))
            if not isinstance(data,dict): raise RuntimeError("Video API returned non-object JSON")
            return data
        except urllib.error.HTTPError as exc:
            detail=exc.read().decode("utf-8",errors="replace")[:1800]
            if (exc.code==429 or 500<=exc.code<600) and attempt<3:
                time.sleep(min(30,4*(2**attempt)));continue
            raise RuntimeError(f"CogVideoX API HTTP {exc.code}: {detail}") from None
        except (urllib.error.URLError,TimeoutError,json.JSONDecodeError) as exc:
            if attempt<3: time.sleep(min(30,4*(2**attempt)));continue
            raise RuntimeError(f"CogVideoX API network/JSON error: {type(exc).__name__}") from None
    raise RuntimeError("CogVideoX API retry limit reached")
def make_prompt(plan:dict[str,Any],title:str)->str:
    pieces=[]
    for item in plan.get("agents",[]):
        role=str(item.get("role",""));content=str(item.get("output","")).strip()
        if role in {"AI Director","Story Architect","Storyboard Artist","Camera Director","Visual Prompt Engineer","Character Designer","World Builder"} and content:
            pieces.append(f"{role}: {content[:1800]}")
    return (f"Create a polished cinematic voxel-style short video for '{title}'. Maintain exact character appearance and world continuity. "
            "Show clear readable action, smooth coherent motion, cinematic lighting, detailed environment, professional composition, no flicker, no morphing. "+" ".join(pieces))[:9000]
def video_url(data:dict[str,Any])->str|None:
    results=data.get("video_result")
    if isinstance(results,list) and results and isinstance(results[0],dict):
        url=results[0].get("url")
        if isinstance(url,str) and url.startswith("https://"): return url
    for key in ("video","output","result","data"):
        value=data.get(key)
        if isinstance(value,dict):
            found=video_url(value)
            if found:return found
        if isinstance(value,str) and value.startswith("https://"):return value
    return None
def download(url:str,dest:pathlib.Path)->None:
    req=urllib.request.Request(url,headers={"User-Agent":"Cloud-AI-Video-Studio/1.0"})
    with urllib.request.urlopen(req,timeout=180) as response,dest.open("wb") as out:
        while chunk:=response.read(1024*1024):out.write(chunk)
    if not dest.is_file() or dest.stat().st_size<1024:raise RuntimeError("Downloaded video missing or too small")
def run(plan_path:pathlib.Path,title:str,output:pathlib.Path,qc_path:pathlib.Path,poll_seconds:int=20,max_wait:int=1200)->dict[str,Any]:
    key=os.environ.get("ZHIPU_API_KEY","").strip()
    if not key:raise RuntimeError("ZHIPU_API_KEY_MISSING: add the ZHIPU_API_KEY repository secret.")
    plan=json.loads(plan_path.read_text(encoding="utf-8"))
    if plan.get("status")!="AI_PLAN_READY" or plan.get("agent_count")!=11:raise RuntimeError("Production plan is not verified 11-agent AI_PLAN_READY.")
    prompt=make_prompt(plan,title)
    if len(prompt.strip())<100:raise RuntimeError("Composed video prompt too short.")
    print("VIDEO_MODEL=cogvideox-flash");print("VIDEO_API_SUBMITTING=true")
    created=api_request(f"{API_BASE}/videos/generations",key,{"model":"cogvideox-flash","prompt":prompt,"size":"720x1280"})
    task_id=created.get("id") or created.get("task_id")
    if not isinstance(task_id,str) or not task_id:raise RuntimeError("CogVideoX response missing id/task_id: "+json.dumps(created)[:1800])
    print(f"VIDEO_TASK_ID={task_id}")
    deadline=time.monotonic()+max_wait;final={}
    while time.monotonic()<deadline:
        state=api_request(f"{API_BASE}/async-result/{task_id}",key)
        status=str(state.get("task_status") or state.get("status") or "UNKNOWN").upper()
        print(f"VIDEO_GENERATION_STATUS={status}",flush=True)
        if status in {"SUCCESS","COMPLETED"}:final=state;break
        if status in {"FAIL","FAILED","CANCELED","CANCELLED"}:raise RuntimeError("CogVideoX failed: "+json.dumps(state)[:2500])
        time.sleep(poll_seconds)
    else:raise TimeoutError(f"Timed out waiting for CogVideoX task {task_id}")
    url=video_url(final)
    if not url:raise RuntimeError("Provider success response has no video_result URL: "+json.dumps(final)[:2500])
    output.parent.mkdir(parents=True,exist_ok=True);raw=output.with_name(output.stem+".provider.mp4")
    try:
        download(url,raw)
        subprocess.run(["ffmpeg","-y","-i",str(raw),"-map","0:v:0","-map","0:a?","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","128k","-movflags","+faststart",str(output)],check=True,capture_output=True,text=True)
    finally:raw.unlink(missing_ok=True)
    probe=subprocess.run(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(output)],check=True,capture_output=True,text=True)
    metadata=json.loads(probe.stdout);streams=[s for s in metadata.get("streams",[]) if s.get("codec_type")=="video"]
    if not streams:raise RuntimeError("FFprobe found no video stream in final MP4.")
    stream=streams[0];duration=float(metadata.get("format",{}).get("duration",0));size=output.stat().st_size
    if size<1024 or duration<=0 or int(stream.get("width",0))<=0 or int(stream.get("height",0))<=0:raise RuntimeError("Final MP4 failed basic media validation.")
    qc={"status":"MP4_QC_PASS","provider":"Zhipu BigModel","model":"cogvideox-flash","task_id":task_id,"file":str(output),
        "size_bytes":size,"duration_seconds":round(duration,3),"width":int(stream["width"]),"height":int(stream["height"]),
        "video_codec":stream.get("codec_name"),"audio_present":any(s.get("codec_type")=="audio" for s in metadata.get("streams",[])),"ffmpeg_normalized":True}
    qc_path.parent.mkdir(parents=True,exist_ok=True);qc_path.write_text(json.dumps(qc,indent=2)+"\n",encoding="utf-8")
    print("FINAL_MP4_QC_PASS "+json.dumps(qc),flush=True);return qc
def main()->int:
    p=argparse.ArgumentParser();p.add_argument("--plan",required=True);p.add_argument("--title",required=True)
    p.add_argument("--output",default="output/video/final_video.mp4");p.add_argument("--qc",default="output/video/video_qc.json")
    p.add_argument("--poll-seconds",type=int,default=20);p.add_argument("--max-wait",type=int,default=1200);a=p.parse_args()
    run(pathlib.Path(a.plan),a.title.strip(),pathlib.Path(a.output),pathlib.Path(a.qc),a.poll_seconds,a.max_wait);return 0
if __name__=="__main__":
    try:raise SystemExit(main())
    except Exception as exc:print(f"ERROR: {exc}",file=sys.stderr);raise SystemExit(1)
