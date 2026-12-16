# Sperm Whale Video Studio

A Sperm-Whale-only video workflow using the pinned `cartoon-shorts-kit` Remotion toolchain.

## Workflow inputs

Open **Actions → Sperm Whale Video Studio → Run workflow**.

- **Content format:** Deep-Sea Mystery, Giant Squid Hunt, Whale Communication, Amazing Biology, Myth vs Fact, Ocean Conservation, Cinematic Survival Story, or Science Explained.
- **Duration:** 1, 5, or 10 minutes.
- **Title:** optional English title.
- **Narration script:** required original English script. ChatGPT can draft it after the format and duration are chosen; paste the approved text here.
- **Voice MP3 path:** optional path to an MP3 already committed in this repository, for example `audio/sperm-whale-voice.mp3`.

The rendered composition is 1080×1920 at 60 fps. The MP4, narration text, request settings, and FFprobe QC report are uploaded as a GitHub Actions artifact for 14 days.

## Content rules

- The subject is always the **Sperm Whale**. No unrelated animal or general-topic video.
- Original English narration for a US audience.
- The selected content format controls the editorial angle, not a claim that the format is currently a top-ranked trend.
- Use accurate, source-checked whale facts. Do not invent animal behavior or scientific measurements.
- Do not copy another channel's script, character art, or footage.

## Audio

The kit does not include voice recordings, music, or sound effects. You may add your own recorded narration MP3 to the repository and enter its path in the workflow. The voice track should match the chosen duration; the workflow does not generate a voice.

## Important limits — read before running

- This workflow renders a new **2D animated Sperm Whale visual composition** with captions and an optional MP3 voice track. It is a starter visual sequence, not yet a fully storyboarded multi-scene documentary with a different animation for every narration sentence.
- The workflow does **not** generate an original script by itself. The narration script must be prepared and pasted into the workflow input. Ask ChatGPT to create an original English script for the selected category and duration.
- The upstream skill's production guidance is designed around a 55–65 second narrated short. Five- and ten-minute videos exceed its validated short-form workflow; those durations are enabled here as extended renders, but long-form scene pacing and multi-scene continuity are not validated by the upstream skill.
- GitHub-hosted runners use software rendering here, not a dedicated GPU. Long 1080p60 renders may take a long time and can hit GitHub Actions time/quota limits.
- A successful workflow run and MP4 QC prove only that a file with the requested dimensions and frame rate was rendered. They do not prove audience popularity or scientific accuracy of a user-supplied script.

## Upstream source

- [WinkLore/cartoon-shorts-kit](https://github.com/WinkLore/cartoon-shorts-kit)
- Pinned submodule commit: `168c53569d7c27954de164ecb1cb3d7e1672560f`
