"""Record every narration line with the stand-in voice and note how long each one runs.

Each line is a caption on screen and one audio file. When the ElevenLabs read exists, replace
the files in vo/ (same names) and re-run film.py; the timeline follows the new lengths.
Writes vo/s{scene}_{line}.wav and vo/lines.json.
"""
import json
import subprocess
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "vo"
VOICE, RATE = "Daniel", "205"

# (scene, text shown on screen, text spoken)
LINES = [
    (1, "October 1957.", "October nineteen fifty-seven."),
    (1, "The Soviets launch Sputnik.", None),
    (1, "It does one thing.", None),
    (1, "It beeps.", None),
    (2, "At Johns Hopkins, two young physicists,", None),
    (2, "William Guier and George Weiffenbach,", None),
    (2, "tune in, just out of curiosity.", None),
    (3, "The beep’s pitch slides as Sputnik passes over.", "The beep's pitch slides as Sputnik passes over."),
    (3, "The Doppler effect.", None),
    (3, "And from that slide alone,", None),
    (3, "they work out exactly where Sputnik is.", None),
    (4, "Then their boss, Frank McClure, asks:", None),
    (4, "what if we flip it?", None),
    (4, "If you know where the satellite is,", None),
    (4, "can its beep tell you where you are?", None),
    (5, "The Navy needs exactly that:", None),
    (5, "submarines, hidden at sea,", None),
    (5, "that must know where they are.", None),
    (6, "So the lab builds Transit,", None),
    (6, "the first satellite navigation system.", None),
    (6, "By 1964, it’s guiding the fleet.", "By nineteen sixty-four, it's guiding the fleet."),
    (7, "Transit is the grandfather of GPS.", "Transit is the grandfather of G P S."),
    (7, "Today, thirty-one satellites do the same trick", None),
    (7, "for every phone on Earth.", None),
    (8, "All because two people wondered where Sputnik was.", None),
]


def main():
    OUT.mkdir(exist_ok=True)
    meta = []
    counts = {}
    for scene, shown, spoken in LINES:
        counts[scene] = counts.get(scene, 0) + 1
        name = f"s{scene}_{counts[scene]}"
        aiff, wav = OUT / f"{name}.aiff", OUT / f"{name}.wav"
        subprocess.run(["say", "-v", VOICE, "-r", RATE, "-o", str(aiff), spoken or shown], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(aiff), "-ar", "48000", "-ac", "1", str(wav)], check=True)
        with wave.open(str(wav)) as w:
            dur = w.getnframes() / w.getframerate()
        meta.append({"scene": scene, "file": wav.name, "text": shown, "spoken": spoken or shown, "dur": round(dur, 3)})
        print(f"{name}  {dur:5.2f}s  {shown}")
    (OUT / "lines.json").write_text(json.dumps(meta, indent=1))
    print("total", round(sum(m["dur"] for m in meta), 2), "s")


if __name__ == "__main__":
    main()
