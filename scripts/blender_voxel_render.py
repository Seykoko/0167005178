"""Render a short vertical voxel animation with Blender and encode with FFmpeg."""
import argparse,json,math,pathlib,subprocess,sys
import bpy
from mathutils import Vector
def mat(name,color):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
 m.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=(*color,1);return m
def cube(name,loc,scale,ma,parent=None):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=scale
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(ma)
 if parent:o.parent=parent
 return o
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat("-Z","Y").to_euler()
def main():
 av=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
 p=argparse.ArgumentParser();p.add_argument("--plan",required=True);p.add_argument("--output",required=True);a=p.parse_args(av)
 plan=json.loads(pathlib.Path(a.plan).read_text());title=plan.get("title","Voxel Adventure")
 bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
 M={k:mat(k,v) for k,v in {"grass":(.12,.45,.16),"dirt":(.28,.16,.08),"stone":(.3,.34,.4),"wood":(.38,.2,.09),"leaf":(.05,.3,.12),"skin":(.82,.56,.35),"shirt":(.08,.25,.85),"pants":(.1,.12,.3),"portal":(.04,.5,.95),"gold":(1,.58,.03)}.items()}
 for x in range(-6,7):
  for y in range(-4,5):
   cube("Grass",(x,y,-.55),(1,1,.5),M["grass"])
   if (x+y)%3==0:cube("Dirt",(x,y,-1.05),(1,1,.5),M["dirt"])
 for x in range(-4,5):cube("Path",(x,-1,.02),(.96,.96,.08),M["stone"])
 for x,y in [(-4,2),(4,2),(-5,-2),(5,-2)]:
  cube("Trunk",(x,y,1),(.45,.45,2),M["wood"])
  for dx,dy,z in [(0,0,2.5),(.7,0,2.2),(-.7,0,2.2),(0,.7,2.2),(0,-.7,2.2)]:cube("Leaves",(x+dx,y+dy,z),(1.15,1.15,1),M["leaf"])
 for z in [1.1,2,2.9]:
  cube("Portal pillar",(3,-.1,z),(.28,.35,.8),M["stone"]);cube("Portal pillar",(4.5,-.1,z),(.28,.35,.8),M["stone"])
 cube("Portal top",(3.75,-.1,3.3),(1.8,.35,.28),M["stone"]);cube("Portal glow",(3.75,.08,2.15),(1.25,.06,2.1),M["portal"])
 rig=bpy.data.objects.new("Hero_Root",None);bpy.context.collection.objects.link(rig)
 cube("Torso",(0,0,1.65),(.85,.48,1),M["shirt"],rig);cube("Head",(0,0,2.55),(.72,.62,.72),M["skin"],rig);cube("Hair",(0,0,2.94),(.76,.66,.18),M["wood"],rig)
 for x in [-.18,.18]:cube("Eye",(x,-.32,2.62),(.08,.035,.08),M["stone"],rig)
 arms=[];legs=[]
 for x in [-.58,.58]:arms.append(cube("Arm",(x,0,1.65),(.28,.38,.92),M["skin"],rig))
 for x in [-.23,.23]:legs.append(cube("Leg",(x,0,.78),(.32,.42,.85),M["pants"],rig))
 for x in [-1.8,.8,2]:
  coin=cube("Gold voxel",(x,-.7,1),(.28,.28,.28),M["gold"]);coin.rotation_euler[1]=math.radians(45)
  coin.keyframe_insert(data_path="rotation_euler",frame=1);coin.rotation_euler[2]=math.radians(360);coin.keyframe_insert(data_path="rotation_euler",frame=120)
 for f,x in [(1,-2.8),(60,-.2),(120,2.2)]:rig.location=(x,-1,0);rig.keyframe_insert(data_path="location",frame=f)
 for limbs in [arms,legs]:
  for i,o in enumerate(limbs):
   for f,ang in [(1,.3),(30,-.3),(60,.3),(90,-.3),(120,.3)]:
    o.rotation_euler[1]=ang if i==0 else -ang;o.keyframe_insert(data_path="rotation_euler",frame=f)
 bpy.ops.object.camera_add(location=(7,-13,7));cam=bpy.context.object;aim(cam,(0,-.4,1.5));cam.data.type="ORTHO";cam.data.ortho_scale=10.2;bpy.context.scene.camera=cam
 bpy.ops.object.light_add(type="AREA",location=(-4,-6,10));key=bpy.context.object;key.data.energy=1700;key.data.size=8;aim(key,(0,0,0))
 bpy.ops.object.light_add(type="AREA",location=(4,4,7));fill=bpy.context.object;fill.data.energy=900;fill.data.size=7;aim(fill,(0,0,1))
 scene=bpy.context.scene;scene.world=bpy.data.worlds.new("Voxel Sky");scene.world.color=(.12,.18,.28)
 try:scene.render.engine="BLENDER_EEVEE_NEXT"
 except Exception:scene.render.engine="BLENDER_EEVEE"
 scene.render.resolution_x=720;scene.render.resolution_y=1280;scene.render.resolution_percentage=100;scene.render.fps=24;scene.frame_start=1;scene.frame_end=120
 scene.render.image_settings.file_format="PNG";scene.view_settings.view_transform="Standard"
 tmp=pathlib.Path("render_frames");tmp.mkdir(exist_ok=True)
 for f in range(1,121):
  scene.frame_set(f);scene.render.filepath=str(tmp/f"frame_{f:04d}.png");bpy.ops.render.render(write_still=True)
  if f%20==0:print(f"RENDERED_FRAME={f}/120",flush=True)
 out=pathlib.Path(a.output);out.parent.mkdir(parents=True,exist_ok=True)
 subprocess.run(["ffmpeg","-y","-framerate","24","-i",str(tmp/"frame_%04d.png"),"-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p","-movflags","+faststart","-an",str(out)],check=True)
 probe=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration:stream=codec_type,width,height","-of","json",str(out)],check=True,capture_output=True,text=True)
 info=json.loads(probe.stdout);v=next((s for s in info["streams"] if s.get("codec_type")=="video"),None);d=float(info["format"]["duration"])
 if not v or v.get("width")!=720 or v.get("height")!=1280 or d<4.8:raise RuntimeError(f"MP4_QC_FAILED {d} {v}")
 print(f"MP4_QC_PASS path={out} duration={d:.2f}s size=720x1280",flush=True)
if __name__=="__main__":main()
