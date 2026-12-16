import fs from "node:fs";
import path from "node:path";

const root = process.cwd();
const kitDir = path.join(root, "video-project", "cartoon-shorts-kit");
const studioOut = path.join(root, "video-project", "sperm-whale-studio", "out");
const publicDir = path.join(kitDir, "public");

const contentFormat = process.env.CONTENT_FORMAT ?? "Deep-Sea Mystery";
const durationMinutes = Number(process.env.DURATION_MINUTES ?? "1");
const title = (process.env.VIDEO_TITLE ?? "").trim() || `Sperm Whale: ${contentFormat}`;
const script = (process.env.NARRATION_SCRIPT ?? "").trim();
const voicePathInput = (process.env.VOICE_MP3_PATH ?? "").trim();

if (![1, 5, 10].includes(durationMinutes)) {
  throw new Error("duration_minutes must be 1, 5, or 10.");
}
if (!script) {
  throw new Error("An English narration script is required. Generate or prepare it first, then paste it into the workflow input.");
}
if (script.length > 60000) {
  throw new Error("Narration script is too long for the workflow input (maximum 60,000 characters).");
}

fs.mkdirSync(studioOut, { recursive: true });
fs.mkdirSync(publicDir, { recursive: true });

let hasVoice = false;
if (voicePathInput) {
  const resolved = path.resolve(root, voicePathInput);
  if (!resolved.startsWith(root + path.sep)) {
    throw new Error("voice_mp3_path must point to a file inside this repository.");
  }
  if (!resolved.toLowerCase().endsWith(".mp3") || !fs.existsSync(resolved)) {
    throw new Error("voice_mp3_path must be an existing MP3 file inside the repository.");
  }
  fs.copyFileSync(resolved, path.join(publicDir, "voice.mp3"));
  hasVoice = true;
}

const props = {
  title,
  contentFormat,
  durationMinutes,
  script,
  hasVoice,
};
fs.writeFileSync(path.join(publicDir, "sperm-whale-props.json"), JSON.stringify(props, null, 2));
fs.writeFileSync(path.join(studioOut, "narration_script.txt"), script + "\n");
fs.writeFileSync(path.join(studioOut, "video_request.json"), JSON.stringify({
  title,
  content_format: contentFormat,
  duration_minutes: durationMinutes,
  resolution: "1080x1920",
  fps: 60,
  narration_script_file: "narration_script.txt",
  voice_mp3_attached: hasVoice,
}, null, 2) + "\n");
console.log(JSON.stringify({ title, contentFormat, durationMinutes, hasVoice, scriptCharacters: script.length }, null, 2));
