import React from "react";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame, useVideoConfig } from "remotion";

export type WhaleVideoProps = {
  title: string;
  contentFormat: string;
  durationMinutes: number;
  script: string;
  hasVoice: boolean;
};

const bubbles = Array.from({ length: 26 }, (_, i) => ({
  x: 70 + ((i * 137) % 940),
  y: (i * 173) % 1920,
  radius: 4 + (i % 5) * 2,
  speed: 0.45 + (i % 6) * 0.13,
}));

export const WhaleVideo: React.FC<WhaleVideoProps> = ({
  title,
  contentFormat,
  script,
  hasVoice,
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames, fps } = useVideoConfig();
  const drift = Math.sin(frame / 46) * 28;
  const tail = Math.sin(frame / 9) * 13;
  const whaleX = 540 + Math.sin(frame / 75) * 42;
  const sentences = script.split(/(?<=[.!?])\s+/).filter(Boolean);
  const activeSentence = sentences.length
    ? Math.min(sentences.length - 1, Math.floor((frame / durationInFrames) * sentences.length))
    : 0;
  const caption = sentences[activeSentence] ?? script;
  const elapsedSeconds = frame / fps;

  return (
    <AbsoluteFill style={{ backgroundColor: "#031b35", color: "white", overflow: "hidden", fontFamily: "Arial, sans-serif" }}>
      <svg width="100%" height="100%" viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
        <defs>
          <linearGradient id="ocean" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#0a5274" />
            <stop offset="48%" stopColor="#063653" />
            <stop offset="100%" stopColor="#010b20" />
          </linearGradient>
          <linearGradient id="whale" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#526b78" />
            <stop offset="100%" stopColor="#182c3c" />
          </linearGradient>
          <radialGradient id="light">
            <stop offset="0%" stopColor="#9be8f4" stopOpacity="0.42" />
            <stop offset="100%" stopColor="#9be8f4" stopOpacity="0" />
          </radialGradient>
        </defs>
        <rect width="1080" height="1920" fill="url(#ocean)" />
        <ellipse cx="540" cy="90" rx="600" ry="420" fill="url(#light)" />
        {bubbles.map((b, i) => {
          const y = ((b.y - frame * b.speed) % 2050 + 2050) % 2050;
          return <circle key={i} cx={b.x} cy={y} r={b.radius} fill="none" stroke="#9de8f2" strokeOpacity="0.34" strokeWidth="2" />;
        })}
        <path d="M0 1470 Q180 1410 360 1470 T720 1470 T1080 1470 V1920 H0Z" fill="#031329" opacity="0.68" />
        <g transform={`translate(${whaleX} ${980 + drift}) scale(1.08)`}>
          <path d="M-340 10 C-300 -125 -155 -190 70 -170 C220 -155 320 -75 355 -5 C300 95 170 150 -20 142 C-190 136 -305 95 -340 10Z" fill="url(#whale)" stroke="#a6c4cd" strokeWidth="7" />
          <path d="M-310 40 C-190 105 90 120 315 20 C260 145 100 184 -80 158 C-210 140 -285 105 -310 40Z" fill="#d3d9d6" opacity="0.9" />
          <path d={`M-335 0 Q-425 ${-55 + tail} -470 ${-150 + tail} Q-440 5 -490 ${150 + tail} Q-390 100 -335 40Z`} fill="#263e4d" stroke="#a6c4cd" strokeWidth="6" />
          <path d="M-80 105 Q-25 270 110 250 Q55 160 45 95Z" fill="#243b4b" stroke="#a6c4cd" strokeWidth="5" />
          <path d="M210 -95 Q290 -155 335 -100 Q310 -55 260 -48Z" fill="#6b8490" opacity="0.85" />
          <circle cx="235" cy="-48" r="10" fill="#071522" />
          <circle cx="238" cy="-51" r="3" fill="#ffffff" />
          <path d="M275 18 Q305 28 322 12" fill="none" stroke="#071522" strokeWidth="5" strokeLinecap="round" />
          <path d="M275 -148 Q310 -205 348 -215 Q340 -165 305 -135" fill="none" stroke="#b7e7ee" strokeWidth="7" strokeLinecap="round" opacity="0.7" />
        </g>
        <text x="540" y="170" textAnchor="middle" fill="#e9fbff" fontSize="48" fontWeight="700" letterSpacing="3">SPERM WHALE</text>
        <text x="540" y="225" textAnchor="middle" fill="#a8dbe7" fontSize="25" letterSpacing="2">{contentFormat.toUpperCase()}</text>
        <text x="540" y="1760" textAnchor="middle" fill="#dff8ff" fontSize="34" fontWeight="600">
          {title.length > 42 ? title.slice(0, 39) + "..." : title}
        </text>
        <foreignObject x="90" y="1790" width="900" height="110">
          <div xmlns="http://www.w3.org/1999/xhtml" style={{ color: "#ffffff", fontSize: "29px", lineHeight: 1.28, textAlign: "center", textShadow: "0 2px 8px #00111f", padding: "8px 20px" }}>
            {caption}
          </div>
        </foreignObject>
        <text x="540" y="1885" textAnchor="middle" fill="#9acbd8" fontSize="18">{Math.floor(elapsedSeconds / 60).toString().padStart(2, "0")}:{Math.floor(elapsedSeconds % 60).toString().padStart(2, "0")}</text>
      </svg>
      {hasVoice ? <Audio src={staticFile("voice.mp3")} /> : null}
    </AbsoluteFill>
  );
};
