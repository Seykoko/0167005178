# Cloud AI + Blender video pipeline

This branch upgrades the plan-only foundation into an 11-role production planner and a CPU-rendered vertical MP4 path. It does not use Google Colab or local LLM/Ollama.

## Workflow
1. GitHub Actions coordinates eleven specialist roles: Director, Story Architect, Screenwriter, World Builder, Character Designer, Storyboard Artist, Camera Director, Visual Prompt Engineer, Sound Designer, Editor and QC.
2. Each role tries hosted Groq, then Gemini. Missing keys, quota exhaustion or provider errors are recorded; that role receives an explicitly labelled fallback template and the run continues.
3. Blender creates and animates a voxel world on the standard CPU runner.
4. FFmpeg encodes a vertical 720x1280 H.264 MP4.
5. ffprobe and Python verify file existence, dimensions and duration.
6. The MP4, QC report and agent plan are uploaded as a unique run artifact; previous artifacts are not overwritten.

## Optional API secrets
Add GROQ_API_KEY and/or GEMINI_API_KEY in Repository Settings → Secrets and variables → Actions. No key is needed for the procedural Blender render. Without working keys, all roles use labelled templates, not AI-generated output. Never place API keys in code or workflow inputs.

## Run
Actions → Cloud AI Agents and Voxel MP4 Builder → Run workflow. Enter title and idea. Download artifact voxel-video-RUN_ID after success.

## Honest capability boundaries
- Eleven roles are sequential specialist calls managed by one orchestrator, not eleven separate machines.
- Groq/Gemini create text plans, not video frames.
- MP4 is a procedural Blender voxel animation rendered on CPU and encoded by FFmpeg. It is a real MP4, not neural text-to-video output.
- Standard public-repository GitHub runners can run CPU jobs under current policy, but do not provide a free general-purpose GPU. GPU larger runners are a paid organization-level feature.
- API free quotas are limited and account-dependent. Fallback allows video build to continue but is not AI success.
- Artifacts are retained 14 days; they are not permanent storage.
- Current output is a short 5-second proof-quality animation with no audio track, not a finished long-form episode.

## Status rules
Unit tests and py_compile validate source only. The build job must finish and its MP4 must pass ffprobe QC before status is MP4_VERIFIED.
