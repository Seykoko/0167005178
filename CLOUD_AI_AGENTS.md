# Cloud AI Video Studio — No Blender

This branch implements a hosted cloud text-to-video pipeline. Higgsfield is used only as a visual-quality reference; the paid Higgsfield API is not called.

## Workflow
1. GitHub Actions coordinates eleven specialist roles: AI Director, Story Architect, Screenwriter, World Builder, Character Designer, Storyboard Artist, Camera Director, Visual Prompt Engineer, Sound Designer, Editor and Quality Controller.
2. Each role makes a real sequential hosted model call to Zhipu GLM-4.7-Flash. If the API key is missing or a provider call fails, the workflow stops; it does not substitute a local/offline template and report AI success.
3. The composed prompt is submitted to Zhipu CogVideoX-Flash for cloud text-to-video generation.
4. GitHub Actions polls the asynchronous task and downloads the generated MP4.
5. FFmpeg normalizes the MP4; FFprobe checks the actual video stream, duration, dimensions and codec.
6. The MP4, production plan and QC report are uploaded as one run artifact.

## Required API secret
Add ZHIPU_API_KEY in Repository Settings → Secrets and variables → Actions. The same Zhipu BigModel API key is used for GLM-4.7-Flash text planning and CogVideoX-Flash video generation. Never place the key in code, workflow inputs, commits or chat.

Zhipu's published price table currently lists GLM-4.7-Flash and CogVideoX-Flash as free models. Free does not mean unlimited: account concurrency, rate limits, queueing and model availability still apply. No unlimited generation or guaranteed speed is promised.

## Run
Actions → Cloud AI Video Studio (No Blender) → Run workflow. Enter the video title and idea. After successful generation and QC, download the cloud-ai-video-RUN_ID artifact.

## Honest capability boundaries
- Eleven agents are eleven sequential hosted specialist model calls coordinated by one manager, not eleven separate machines.
- CogVideoX-Flash is the actual cloud video generator; the MP4 is not a procedural Blender render.
- Blender, Local AI/Ollama/Qwen, Google Colab and paid Higgsfield API are not used.
- FFmpeg is a media utility only; it does not generate the video.
- The first end-to-end target is one short generated clip. Actual duration, dimensions and audio presence are read from the returned MP4 and reported; they are not invented.
- Multi-shot story assembly, generated narration/music and permanent Google Drive storage are not claimed until implemented and verified.
- GitHub Actions artifacts are retained for 14 days.
- Source compile/unit tests validate code structure only. The full pipeline is MP4_VERIFIED only after a provider MP4 is uploaded and independent FFprobe QC passes.
