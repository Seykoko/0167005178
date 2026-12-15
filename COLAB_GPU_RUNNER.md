# GitHub → Colab GPU → Wan2.1 MP4

## What this adds
- `.github/workflows/queue-colab-video.yml`: manually queue a video prompt through GitHub Actions.
- `colab/wan21_gpu_runner.ipynb`: checks CUDA, loads Wan2.1 T2V-1.3B through Diffusers, polls the public queue, and renders an MP4 for each new request.
- `colab-queue/request.json`: current queued request.

## Run it
1. Open [the Colab notebook](https://colab.research.google.com/github/Seykoko/0167005178/blob/main/colab/wan21_gpu_runner.ipynb).
2. In Runtime → Change runtime type, select GPU (T4 or better if available).
3. Run all cells. The dependency cell may take several minutes. If it upgrades core packages and asks for a runtime restart, restart and run all again.
4. Wait until the model cell prints `MODEL_READY`. Keep the final polling cell running.
5. In GitHub Actions, open **Queue request for Colab GPU**, choose **Run workflow**, and enter a prompt.
6. When a new request arrives, the notebook generates an MP4 and prints `VIDEO_GENERATION_PASS`, the file path, and byte size. The file is in `/content/wan21_outputs/` in the Colab runtime.

## Model distinction
The notebook currently uses the official Diffusers checkpoint `Wan-AI/Wan2.1-T2V-1.3B`. It does **not** load the previously downloaded community quantized GGUF Q4 pack. That GGUF pack needs a separate compatible ComfyUI/WanVideoWrapper integration and has not been wired into this notebook.

## Limitations
- A user must start the Colab runtime. GitHub Actions cannot start a new hosted Colab runtime through a supported public API.
- Colab Free may disconnect or deny GPU access; T4 availability is not guaranteed.
- Model download and generation can take a long time and may fail from memory/runtime limits.
- Queue prompts are public because the repository is public. Never put secrets, private prompts, or personal data in them.
- A successful GitHub queue validation is not proof of video generation. Only `VIDEO_GENERATION_PASS` plus a non-trivial MP4 file confirms an inference run.
