import argparse
import os
import sys
import shutil
import subprocess
import bpy
from mathutils import Vector

def arguments():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="output/voxel_short.mp4")
    parser.add_argument("--title", default="Voxel Sprint")
    parser.add_argument("--seconds", type=int, default=25)
    return parser.parse_args(argv)

def material(name, color, roughness=0.8):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.roughness = roughness
    return mat

def cube(name, location, scale, mat, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
        obj.matrix_parent_inverse = parent.matrix_world.inverted()
    return obj

def animate_location(obj, frames):
    for frame, location in frames:
        obj.location = location
        obj.keyframe_insert(data_path="location", frame=frame)

def make_runner(name, x, shirt, pants, skin, start_frame, end_frame, end_y):
    root = bpy.data.objects.new(name + "_root", None)
    bpy.context.collection.objects.link(root)
    root.location = (x, 7.0, 0.0)

    torso = cube(name+"_torso", (0, 0, 1.55), (0.85, 0.48, 1.0), shirt, root)
    cube(name+"_head", (0, 0, 2.42), (0.72, 0.62, 0.72), skin, root)
    cube(name+"_left_eye", (-0.17, -0.315, 2.5), (0.09, 0.035, 0.09), mat_eye, root)
    cube(name+"_right_eye", (0.17, -0.315, 2.5), (0.09, 0.035, 0.09), mat_eye, root)

    limbs = []
    for side in (-1, 1):
        arm = cube(name+"_arm_"+str(side), (side*0.57, 0, 1.62), (0.25, 0.34, 0.92), skin, root)
        leg = cube(name+"_leg_"+str(side), (side*0.23, 0, 0.55), (0.31, 0.38, 0.92), pants, root)
        limbs.extend([(arm, side), (leg, -side)])

    root.keyframe_insert(data_path="location", frame=start_frame)
    root.location.y = end_y
    root.keyframe_insert(data_path="location", frame=end_frame)

    for obj, direction in limbs:
        obj.rotation_mode = "XYZ"
        for frame, angle in ((start_frame, -0.45*direction), (start_frame+6, 0.45*direction),
                             (start_frame+12, -0.45*direction), (end_frame, 0.25*direction)):
            obj.rotation_euler.x = angle
            obj.keyframe_insert(data_path="rotation_euler", frame=frame)
    return root

def point_at(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()

def main():
    global mat_eye
    args = arguments()
    seconds = max(8, min(args.seconds, 30))
    fps = 24
    end_frame = seconds * fps

    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.materials, bpy.data.cameras, bpy.data.lights):
        pass

    grass = material("Grass", (0.12, 0.42, 0.16))
    track = material("Track", (0.20, 0.22, 0.25))
    lane = material("Lane Markings", (0.92, 0.88, 0.68))
    blue = material("Runner Blue", (0.05, 0.28, 0.9))
    red = material("Runner Red", (0.85, 0.08, 0.06))
    dark = material("Dark Pants", (0.08, 0.10, 0.16))
    skin_a = material("Warm Skin", (0.72, 0.43, 0.25))
    skin_b = material("Light Skin", (0.91, 0.68, 0.48))
    mat_eye = material("Eyes", (0.015, 0.015, 0.02))

    cube("Ground", (0, 0, -0.55), (200, 200, 0.5), grass)
    cube("Race Track", (0, 0, -0.27), (9, 34, 0.12), track)
    for x in (-1.5, 0, 1.5):
        for y in range(-15, 16, 3):
            cube("Dashed lane", (x, y, -0.19), (0.045, 1.2, 0.02), lane)
    for x in range(-4, 5):
        cube("Finish stripe", (x*0.85, -9.5, -0.17), (0.85, 0.45, 0.03),
             lane if x % 2 == 0 else track)

    # Simple voxel spectators along both sides.
    for side in (-1, 1):
        for idx, y in enumerate(range(-5, 13, 3)):
            seat = material("Stand_"+str(side)+"_"+str(idx),
                            (0.15+0.08*(idx%3), 0.22, 0.48))
            cube("Spectator stand", (side*5.8, y, 0.25), (1.4, 1.5, 1.4), seat)
            cube("Spectator head", (side*5.8, y-0.05, 1.25), (0.65, 0.65, 0.65), skin_b)

    make_runner("Blue_Runner", -1.8, blue, dark, skin_a, 1, end_frame, -7.5)
    make_runner("Red_Runner", 1.8, red, dark, skin_b, 1, end_frame, -9.0)

    bpy.ops.object.camera_add(location=(0, -20, 8))
    camera = bpy.context.object
    camera.name = "Portrait Camera"
    point_at(camera, (0, -1, 1.5))
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 18
    bpy.context.scene.camera = camera

    bpy.ops.object.light_add(type="AREA", location=(0, -4, 14))
    key = bpy.context.object
    key.data.energy = 1800
    key.data.shape = "DISK"
    key.data.size = 10
    point_at(key, (0, 0, 0))

    bpy.ops.object.light_add(type="AREA", location=(-8, 5, 8))
    fill = bpy.context.object
    fill.data.energy = 900
    fill.data.size = 8
    point_at(fill, (0, 0, 1))

    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = end_frame
    # Blender 4.2+ (including Blender 5) renamed Eevee to BLENDER_EEVEE_NEXT.
    engine_items = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    engine_ids = {item.identifier for item in engine_items}
    if "BLENDER_EEVEE_NEXT" in engine_ids:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    elif "BLENDER_EEVEE" in engine_ids:
        scene.render.engine = "BLENDER_EEVEE"
    else:
        raise RuntimeError(
            "No supported Eevee render engine found. "
            f"Available engines: {sorted(engine_ids)}"
        )

    eevee_settings = getattr(scene, "eevee", None)
    if eevee_settings is not None and hasattr(eevee_settings, "taa_render_samples"):
        eevee_settings.taa_render_samples = 16
    scene.render.resolution_x = 720
    scene.render.resolution_y = 1280
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.world.color = (0.12, 0.12, 0.12)
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "Medium High Contrast"
    output_path = os.path.abspath(args.output)
    output_dir = os.path.dirname(output_path)
    os.makedirs(output_dir, exist_ok=True)
    frames_dir = output_path + ".frames"
    if os.path.isdir(frames_dir):
        shutil.rmtree(frames_dir)
    os.makedirs(frames_dir, exist_ok=True)

    # Render a PNG image sequence; Blender 5 no longer exposes the old
    # FFMPEG image-format enum. Encode the sequence to H.264 with FFmpeg.
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.filepath = os.path.join(frames_dir, "frame_")

    # Linear movement for predictable race timing.
    for obj in bpy.data.objects:
        action = obj.animation_data.action if obj.animation_data else None
        # Blender 4.4+ introduced layered actions; fcurves may not be exposed.
        for fc in getattr(action, "fcurves", ()) if action else ():
            for keyframe in fc.keyframe_points:
                keyframe.interpolation = "LINEAR"

    scene.frame_set(1)
    print("RENDER_CONFIG", args.title, seconds, fps, scene.render.resolution_x, scene.render.resolution_y)
    bpy.ops.render.render(animation=True)

    ffmpeg_cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-framerate", str(fps), "-start_number", "1",
        "-i", os.path.join(frames_dir, "frame_%04d.png"),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        output_path,
    ]
    if shutil.which("ffmpeg") is None:
        raise RuntimeError("FFmpeg executable was not found on PATH")
    expected_frames = end_frame
    rendered_frames = [
        name for name in os.listdir(frames_dir)
        if name.lower().endswith(".png") and name.startswith("frame_")
    ]
    if len(rendered_frames) != expected_frames:
        raise RuntimeError(
            f"PNG sequence incomplete: expected {expected_frames} frames, "
            f"found {len(rendered_frames)}"
        )

    ffmpeg_cmd.extend(["-frames:v", str(expected_frames)])
    print("FFMPEG_ENCODE_START", expected_frames, "PNG frames")
    subprocess.run(ffmpeg_cmd, check=True)
    if not os.path.isfile(output_path) or os.path.getsize(output_path) == 0:
        raise RuntimeError("FFmpeg did not create a valid MP4 output")

    probe = subprocess.run(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=codec_name,width,height,pix_fmt",
            "-show_entries", "format=duration,size",
            "-of", "default=noprint_wrappers=1", output_path,
        ],
        check=True, capture_output=True, text=True,
    )
    print("MP4_VERIFICATION\\n" + probe.stdout)
    shutil.rmtree(frames_dir)
    print("OUTPUT_MP4", output_path)

if __name__ == "__main__":
    main()
