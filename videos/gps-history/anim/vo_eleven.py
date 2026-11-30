"""Record the narration with the ElevenLabs voice and keep each word's timing.

Each scene is read as one continuous passage (so the delivery flows), then cut back into its
on-screen lines in the middle of the silences between them, with short fades, so no cut ever
touches a word. Played back to back, a scene's lines reproduce the original read exactly.
Writes vo/s{scene}_{n}.wav and vo/lines.json (with "words": [[word, seconds from line start]]).
The API key is read from the macOS Keychain (service "elevenlabs"); it is never written to disk.

  SSL_CERT_FILE=/etc/ssl/cert.pem python3 vo_eleven.py           record and cut
  python3 vo_eleven.py --recut                                   re-cut the saved recordings in vo11/
"""
import base64
import json
import subprocess
import sys
import urllib.request

import numpy as np
from pathlib import Path

import vo as standin

HERE = Path(__file__).resolve().parent
OUT = HERE / "vo"
RAW = HERE / "vo11"
VOICE = "rPZcDAY6w7P5W4oOXZYc"
MODEL = "eleven_multilingual_v2"
SPEED = 1.15          # ElevenLabs speaking-rate setting; keeps the film near 60 s
FADE = 0.012          # seconds of fade at every cut (the cuts sit in silence anyway)


def api_key():
    return subprocess.run(["security", "find-generic-password", "-s", "elevenlabs", "-w"],
                          capture_output=True, text=True, check=True).stdout.strip()


def tts(text, key):
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps?output_format=mp3_44100_128",
        data=json.dumps({"text": text, "model_id": MODEL, "voice_settings": {"speed": SPEED}}).encode(),
        headers={"xi-api-key": key, "Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)


def scene_lines():
    scenes = {}
    for scene, shown, _ in standin.LINES:
        scenes.setdefault(scene, []).append(shown.replace("’", "'"))
    return scenes


def cut_scene(scene, lines, align, mp3):
    text = " ".join(lines)
    assert "".join(align["characters"]) == text, f"scene {scene}: alignment text differs"
    t0s, t1s = align["character_start_times_seconds"], align["character_end_times_seconds"]
    total = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp3)],
                                 capture_output=True, text=True).stdout)
    offs, o = [], 0
    for ln in lines:
        offs.append(o)
        o += len(ln) + 1
    # the whole read, used as one piece for scenes whose lines play back to back
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp3), "-ar", "48000", "-ac", "1", str(OUT / f"scene{scene}.wav")], check=True)
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp3), "-f", "f32le", "-ac", "1", "-ar", "48000", "-"],
                         capture_output=True, check=True).stdout
    x = np.abs(np.frombuffer(pcm, dtype=np.float32))
    win = 480   # 10 ms

    def quietest(lo, hi):
        """The quietest 10 ms in [lo, hi] seconds, judged by the audio itself, not the text timing."""
        a, b = int(lo * 48000), max(int(hi * 48000), int(lo * 48000) + win + 1)
        e = np.convolve(x[a:b], np.ones(win) / win, mode="valid")
        return (a + int(np.argmin(e)) + win // 2) / 48000

    cuts = [0.0]
    for i in range(1, len(lines)):
        lo, hi = t1s[offs[i] - 2] - 0.03, t0s[offs[i]] + 0.08
        cuts.append(quietest(lo, hi))
    cuts.append(total)
    meta = []
    for i, ln in enumerate(lines):
        a, b = cuts[i], cuts[i + 1]
        name = f"s{scene}_{i + 1}.wav"
        fade = f"afade=t=in:st=0:d={FADE},afade=t=out:st={max(0.0, b - a - FADE):.3f}:d={FADE}"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", str(mp3),
                        "-af", fade, "-ar", "48000", "-ac", "1", str(OUT / name)], check=True)
        words, pos = [], offs[i]
        for w in ln.split(" "):
            words.append([w.replace("'", "’"), round(t0s[pos] - a, 3)])
            pos += len(w) + 1
        meta.append({"scene": scene, "file": name, "text": ln.replace("'", "’"), "spoken": ln,
                     "dur": round(b - a, 3), "speech_end": round(t1s[offs[i] + len(ln) - 1] - a, 3),
                     "words": words, "source": "elevenlabs", "scene_file": f"scene{scene}.wav"})
        print(f"s{scene}_{i + 1}  {b - a:5.2f}s  {ln}")
    return meta


def main():
    recut = "--recut" in sys.argv
    key = None if recut else api_key()
    OUT.mkdir(exist_ok=True)
    RAW.mkdir(exist_ok=True)
    meta = []
    for scene, lines in scene_lines().items():
        mp3, al = RAW / f"scene{scene}.mp3", RAW / f"scene{scene}.json"
        if not recut:
            d = tts(" ".join(lines), key)
            mp3.write_bytes(base64.b64decode(d["audio_base64"]))
            al.write_text(json.dumps(d["alignment"]))
        meta += cut_scene(scene, lines, json.loads(al.read_text()), mp3)
    (OUT / "lines.json").write_text(json.dumps(meta, indent=1))
    print("total", round(sum(m["dur"] for m in meta), 2), "s")


if __name__ == "__main__":
    main()
