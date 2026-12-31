"""Build the demo video: an AI voice reads each line, the line is drawn as a caption on its frame, ffmpeg joins them.

    uv run report.py                                   # numbers -> video/build/results.json
    BU_NAME=ctxcon browser-harness < video/capture.py  # raw frames
    uv run video/build.py prep                         # narration lines + AI voice
    BU_NAME=ctxcon browser-harness < video/captions.py # captioned frames
    uv run video/build.py render                       # -> video/build/dejafix-demo.mp4
"""

import json
import subprocess
import sys
from pathlib import Path

from openai import OpenAI

ROOT = Path(__file__).resolve().parent.parent
B = ROOT / "video" / "build"
VOICE, TTS_MODEL = "ash", "gpt-4o-mini-tts"
INSTRUCT = "A calm, clear product-demo narrator. Even pace, friendly, not salesy."


def prep():
    nums = json.loads((B / "results.json").read_text())
    scenes = json.loads((ROOT / "video" / "script.json").read_text())
    lines = []
    for sc in scenes:
        kind, name = sc["frame"].split(":")
        raw = {"slide": f"slide-{name}", "page": f"page-{name}", "meko": f"meko-{name}"}[kind]
        for t in sc["lines"]:
            lines.append({"raw": raw, "text": t.format(**nums)})
    (B / "audio").mkdir(parents=True, exist_ok=True)
    client = OpenAI()
    for i, l in enumerate(lines):
        mp3 = B / "audio" / f"{i:03d}.mp3"
        if not mp3.exists():
            with client.audio.speech.with_streaming_response.create(model=TTS_MODEL, voice=VOICE, input=l["text"],
                                                                     instructions=INSTRUCT, response_format="mp3") as r:
                r.stream_to_file(mp3)
        l["audio"] = str(mp3)
        l["seconds"] = float(subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp3)]).strip())
    (B / "lines.json").write_text(json.dumps(lines, indent=1))
    print(len(lines), "lines,", round(sum(l["seconds"] for l in lines) + 0.4 * len(lines)), "seconds")


def render():
    lines = json.loads((B / "lines.json").read_text())
    seg = B / "seg"
    seg.mkdir(exist_ok=True)
    parts = []
    for i, l in enumerate(lines):
        out = seg / f"{i:03d}.mp4"
        dur = l["seconds"] + 0.4
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", "30", "-i", str(B / "frames" / f"{i:03d}.png"),
                        "-i", l["audio"], "-af", "apad=pad_dur=0.4", "-t", f"{dur:.2f}", "-c:v", "libx264", "-tune", "stillimage",
                        "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", str(out)], check=True)
        parts.append(out)
    lst = B / "list.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in parts))
    final = B / "dejafix-demo.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                    "-movflags", "+faststart", str(final)], check=True)
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(final)]).strip())
    print(final, round(d, 1), "seconds")
    # captions as a sidecar file too
    t, srt = 0.0, []
    fmt = lambda s: f"{int(s // 3600):02d}:{int(s % 3600 // 60):02d}:{int(s % 60):02d},{int(s * 1000 % 1000):03d}"
    for i, l in enumerate(lines, 1):
        srt.append(f"{i}\n{fmt(t)} --> {fmt(t + l['seconds'])}\n{l['text']}\n")
        t += l["seconds"] + 0.4
    (B / "dejafix-demo.srt").write_text("\n".join(srt))


if __name__ == "__main__":
    {"prep": prep, "render": render}[sys.argv[1]]()
