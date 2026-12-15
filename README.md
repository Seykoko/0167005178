# Voxel Shorts Studio — Higgsfield AI Edition

GitHub Actions workflow that sends a written prompt to the official Higgsfield API, waits for generation, downloads the resulting MP4, verifies it with FFprobe, and uploads it as an Actions artifact.

## Video workflow

1. ChatGPT prepares the creative brief and production-ready prompt.
2. GitHub Actions receives the prompt through **Actions → Higgsfield AI Video → Run workflow**.
3. Python submits the prompt to Higgsfield Wan 2.7 Text-to-Video.
4. The worker polls the request until it completes or fails.
5. The worker downloads the MP4 and verifies that it contains a video stream.
6. GitHub uploads the verified MP4 as the `higgsfield-ai-video` artifact.

Blender is not used in this video-generation workflow. FFmpeg is installed only as a media utility; the current workflow uses FFprobe to verify the downloaded video.

## Required one-time setup

Create an API key at https://open.higgsfield.ai/api-keys, then add the complete credential as a repository Actions secret:

- Repository → Settings → Secrets and variables → Actions → New repository secret
- Name: `HF_API_KEY`
- Secret: paste the complete Higgsfield API credential exactly as issued.

Never commit the API key to the repository or put it in workflow inputs. The key is read only from the GitHub Actions secret.

Higgsfield API is separate from the consumer website subscription and uses a prepaid USD balance. A website subscription or website credits do not automatically fund API usage.

## Run

1. Open the repository's **Actions** tab.
2. Select **Higgsfield AI Video**.
3. Choose **Run workflow**.
4. Edit the title, prompt, duration (2–15 seconds), and resolution.
5. Start the workflow and wait for the job to finish.
6. Download the `higgsfield-ai-video` artifact.

The workflow is manual-only to avoid accidental paid generations on every push.

## Current scope and limitations

- Uses the documented Higgsfield `wan/v2.7/text-to-video` endpoint.
- One generated clip per workflow run; duration is 2–15 seconds per clip.
- Portrait 9:16 output.
- No Blender rendering.
- No automatic multi-clip story assembly, voice-over, or music mix yet.
- A successful GitHub workflow requires a valid `HF_API_KEY` secret and sufficient Higgsfield API balance.
- API access, billing, and live generation have not been verified from this repository until a run completes with an uploaded MP4 artifact.
