# GitHub → Colab GPU bridge (initial wiring)

## What this adds
- `.github/workflows/queue-colab-video.yml`: manually queue a video prompt through GitHub Actions.
- `colab/wan21_gpu_runner.ipynb`: Colab notebook that checks GPU availability and polls the public queue.
- `colab-queue/request.json`: current queued request (created by the workflow).

## Honest runtime limitation
GitHub Actions cannot start a new Google Colab hosted runtime through a supported public Colab API. A user must start the notebook runtime once. While it remains connected, it can receive new GitHub queue requests. Colab Free may disconnect or deny GPU availability.

## Setup / use
1. Open `colab/wan21_gpu_runner.ipynb` in Google Colab.
2. Select a GPU runtime if available, then run all cells.
3. In GitHub, open Actions → **Queue request for Colab GPU** → Run workflow and enter a prompt.
4. The notebook should print the request as **RECEIVED_ONLY**.

## Current limitation
This is only the dispatch/queue bridge and GPU detection. It does **not** yet load the Q4 GGUF generator, UMT5 encoder, and VAE into a compatible ComfyUI WanVideo workflow, and it does not generate MP4. That inference stage must be added and tested separately before claiming video generation works.

The queue file is public because the repository is public. Never put passwords, access tokens, private prompts, or personal data in it.
