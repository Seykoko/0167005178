# Cloud AI Video Studio — Higgsfield-Quality Reference (No Blender)

Higgsfield is a visual-quality reference only. This project does not call the paid Higgsfield API.

## Pipeline

1. AI Director coordinates 11 sequential specialist calls to Zhipu's hosted GLM-4.7-Flash text model.
2. Specialist outputs create a continuity-aware production plan and composed video prompt.
3. Zhipu CogVideoX-Flash performs cloud text-to-video generation.
4. GitHub Actions polls the asynchronous task and downloads the provider MP4.
5. FFmpeg normalizes the MP4; FFprobe checks that a real video stream exists.
6. GitHub uploads the MP4, 11-agent plan and QC JSON as one run artifact.

No Blender, local AI, Ollama, Qwen, Google Colab or paid Higgsfield API is used.

## Free model and limits

Zhipu's published API price list currently lists both GLM-4.7-Flash text inference and CogVideoX-Flash video generation as free. Free does not mean unlimited: account concurrency, service load, rate limits, model availability and provider policy still apply. Requests can be queued or rejected, including with HTTP 429. No unlimited throughput or guaranteed generation time is promised.

An API key is required even when the model price is zero. The key must belong to a Zhipu BigModel account with access to both models.

## One-time setup

1. Create/sign in to a Zhipu BigModel account at https://bigmodel.cn/.
2. Create an API key from the platform console.
3. In GitHub open Seykoko/0167005178 → Settings → Secrets and variables → Actions.
4. Add a repository secret named ZHIPU_API_KEY with the complete key.
5. Never paste the key into workflow inputs, source files, commits or chat.

## Run

1. Open the repository Actions tab.
2. Select Cloud AI Video Studio (No Blender).
3. Select Run workflow, enter the title and idea, and start.
4. Wait for the 11 hosted-agent calls, CogVideoX cloud generation, FFmpeg normalization and FFprobe QC.
5. Download the run artifact cloud-ai-video-<run id>.

## Output and verification

The artifact contains output/video/final_video.mp4, output/video/video_qc.json and output/production_plan.json.

The workflow fails closed if the API key is missing, any hosted specialist call fails, the video provider rejects the request, or the final MP4 has no valid video stream. It does not substitute an offline template and call that AI success.

The first end-to-end target is one short cloud-generated clip. Actual duration and dimensions are read from the returned MP4; the pipeline does not invent a duration or claim a target length the provider did not return. Multi-shot assembly and audio generation are not claimed unless separately implemented and verified.

GitHub Actions artifacts are retained for 14 days. Permanent Google Drive storage is not configured.
