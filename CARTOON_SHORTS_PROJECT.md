# Cartoon Shorts — GitHub Cloud Render Project

This project adds the uploaded **cartoon-shorts-kit** to the repository as a pinned Git submodule and provides a GitHub Actions workflow to render its example video on a GitHub-hosted runner.

## What is included

- Source kit: `video-project/cartoon-shorts-kit` (upstream repository pinned to commit `168c53569d7c27954de164ecb1cb3d7e1672560f`).
- Rendering stack: Three.js + Remotion. **No Blender, local AI, Ollama/Qwen, Google Colab, or paid Higgsfield API.**
- Cloud workflow: `.github/workflows/cartoon-shorts-render.yml`.
- Output: a 10-second, 540×960 example MP4, plus FFprobe metadata, uploaded as a GitHub Actions artifact.

## Run it

1. Open the repository's **Actions** tab.
2. Select **Cartoon Shorts — Cloud Render**.
3. Choose **Run workflow** on the branch containing this change.
4. Open the completed run and download the `cartoon-shorts-demo` artifact.

The workflow installs the kit's locked npm dependencies, fetches the kit's CC0 environment assets, runs its type and scene checks, renders the example using Remotion's software WebGL backend, and verifies the MP4 with FFprobe.

## Important limits

- The upstream example is one 10-second shot, not a finished 60-second short.
- The kit's own README states that its full-short production layer (multi-shot assembly, transitions, beats, and captions) is not implemented yet.
- GitHub-hosted runners are CPU/software-rendered here; this is not a dedicated GPU service. Runtime and free Actions quota are subject to GitHub account limits.
- This workflow validates the starter example only. A successful render does not prove a full multi-shot production system.
- The upstream kit is maintained by WinkLore and is included as a pinned public Git submodule. Its original license and notices remain in that submodule.

## Source

- Upstream: https://github.com/WinkLore/cartoon-shorts-kit
- Pinned commit: https://github.com/WinkLore/cartoon-shorts-kit/commit/168c53569d7c27954de164ecb1cb3d7e1672560f
