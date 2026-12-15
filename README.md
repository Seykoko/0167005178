# Voxel Shorts Studio

A GitHub Actions starter pipeline for creating original, Minecraft-inspired voxel 3D shorts with Blender and FFmpeg.

## What is included

- Procedural Blender scene generator (no external assets or paid API required).
- Original two-character running-race short, with block-built characters, a track, lighting, camera, and keyframed motion.
- Portrait MP4 output (720x1280, 24 FPS, 20 seconds by default).
- Manual GitHub Actions render workflow; finished MP4 is uploaded as a workflow artifact.
- Separate worker test workflow remains available for parallel task-sharding experiments.

## Run a render

1. Open **Actions** in this repository.
2. Select **Render Voxel Short**.
3. Choose **Run workflow**.
4. Optionally set the title and duration.
5. Download the `voxel-short-mp4` artifact after the run succeeds.

The first scene is a procedural prototype. It does not reproduce Superasker's videos, characters, models, audio, or storyboards. It uses an original voxel-style race concept as a starting point.

## Local render

Install Blender (3.6+ recommended) and FFmpeg, then run:

```bash
blender -b --python scripts/generate_scene.py -- --output output/voxel_short.mp4 --title "Voxel Sprint" --seconds 20
```

## Current limitations

- No autonomous LLM/AI agents are running in this repository yet. GitHub Actions jobs are workflow runners, not AI agents.
- No external AI API is used. A genuinely local Ollama/Qwen agent runtime needs a machine with sufficient RAM/compute; standard GitHub-hosted runners are not a reliable free host for that model.
- This prototype creates a simple original scene from code. It is not yet production-quality character animation, and no sound, voice, lip-sync, complex environments, or automated YouTube upload is included.
- GitHub-hosted runner concurrency is controlled by GitHub account limits; `max-parallel` is only a requested ceiling.
