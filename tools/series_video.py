#!/usr/bin/env python3
"""Prepare, preview, narrate and render the numbered Living Pop-Up Encyclopedia series."""
import argparse
import base64
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import urllib.request
import wave
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
SERIES = ROOT / "series"
GPS = ROOT / "videos/gps-history/anim"
FPS, SECONDS, SR = 30, 60, 48000          # SECONDS: the longest a film may run
LEAD, GAP, CLOSE = .30, .15, 58.35
MAX_TEMPO = 1.12                          # the voice may be sped up this much, never slowed


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def catalog(bonus=False):
    rows = read(SERIES / "episodes.json")
    return rows + read(SERIES / "bonus.json") if bonus else rows


def episode(key):
    for row in catalog(True):
        if str(row["id"]) == str(key) or row["slug"] == key:
            return read(ROOT / row["input"])
    raise ValueError(f"Unknown episode: {key}")


def folder(ep):
    return ROOT / "videos" / ep["slug"]


def work(ep):
    return folder(ep) / "anim/series-work"


def validate():
    props = read(SERIES / "props.json")
    for key, svg in props.items():
        ET.fromstring('<svg xmlns="http://www.w3.org/2000/svg">'+svg+'</svg>')
    assert [r["id"] for r in catalog()] == list(range(1,30)), "numbering"
    for row in catalog(True):
        ep = episode(row["slug"])
        assert ep["id"] == row["id"] and ep["slug"] == row["slug"]
        assert ep["format"] == {"width":1080,"height":1920,"fps":30,"seconds":60}
        assert len(ep["scenes"]) == 6 and ep["sources"] and ep["music_prompt"]
        assert (ROOT / row["script"]).is_file()
        for i, scene in enumerate(ep["scenes"], 1):
            assert scene["scene"] == i
            assert scene["vo"].strip() and scene["picture"].strip()
            breaks = scene.get("caption_breaks", [])
            assert breaks == sorted(set(breaks)) and all(
                isinstance(index, int) and 0 < index < len(scene["vo"].split()) for index in breaks
            ), (ep["slug"], i, "invalid caption breaks")
        wc = sum(len(s["vo"].split()) for s in ep["scenes"])
        assert 90 <= wc <= 190, (ep["slug"], wc)
    print(f"Validated 29 numbered episodes + 1 bonus, {len(props)} cover emblems")


def run(args):
    subprocess.run([str(x) for x in args], check=True)


def fingerprint(ep, scene):
    return hashlib.sha256(json.dumps([ep["voice"], scene["vo"]], sort_keys=True,
                                     ensure_ascii=False).encode()).hexdigest()


def voice(ep, force=False):
    d = work(ep) / "voice"
    d.mkdir(parents=True, exist_ok=True)
    key = None
    voice = ep["voice"]
    for i, scene in enumerate(ep["scenes"], 1):
        mp3, meta = d/f"scene{i}.mp3", d/f"scene{i}.json"
        sig = fingerprint(ep, scene)
        if not force and mp3.is_file() and meta.is_file() and read(meta).get("hash") == sig:
            print(f"{ep['slug']} scene {i}: cached")
            continue
        if key is None:
            key = subprocess.check_output(
                ["security","find-generic-password","-s","elevenlabs","-w"], text=True).strip()
        body = {"text":scene["vo"], "model_id":voice["model"],
                "voice_settings":{"speed":voice["speed"],"stability":.5,"similarity_boost":.75}}
        url = ("https://api.elevenlabs.io/v1/text-to-speech/"+voice["id"]+
               "/with-timestamps?output_format=mp3_44100_128")
        req = urllib.request.Request(url, data=json.dumps(body).encode(),
                    headers={"xi-api-key":key,"Content-Type":"application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=180) as res:
            result = json.load(res)
        alignment = result.get("alignment")
        if not alignment:
            raise ValueError("ElevenLabs did not return word alignment")
        words(alignment)  # reject incomplete responses before caching
        mp3.write_bytes(base64.b64decode(result["audio_base64"]))
        meta.write_text(json.dumps({"hash":sig,"alignment":alignment},ensure_ascii=False))
        print(f"{ep['slug']} scene {i}: recorded")


def words(alignment):
    chars = alignment["characters"]
    starts = alignment["character_start_times_seconds"]
    ends = alignment["character_end_times_seconds"]
    if not (len(chars)==len(starts)==len(ends)) or not chars:
        raise ValueError("Invalid character alignment")
    # API returns one character per element; reject unexpected encoding.
    if any(len(c)!=1 for c in chars):
        raise ValueError("Unexpected alignment token")
    out = [(m.group(), float(starts[m.start()]), float(ends[m.end()-1]))
           for m in re.finditer(r"\S+", "".join(chars))]
    if not out or any(not math.isfinite(a+b) or a<0 or b<a for _,a,b in out):
        raise ValueError("Invalid word times")
    if any(out[i][1]<out[i-1][1] for i in range(1,len(out))):
        raise ValueError("Non-monotonic word times")
    return out


def ffmpeg(*args):
    run(["ffmpeg","-hide_banner","-loglevel","error","-y",*args])


def loadwav(p):
    import numpy as np
    with wave.open(str(p),"rb") as f:
        assert f.getsampwidth()==2 and f.getframerate()==SR
        channels = f.getnchannels()
        x = np.frombuffer(f.readframes(f.getnframes()), dtype="<i2").astype("float32")/32768
        return x.reshape(-1,channels)


def savewav(p, data):
    import numpy as np
    with wave.open(str(p),"wb") as f:
        f.setnchannels(data.shape[1])
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes((np.clip(data,-.999,.999)*32767).astype("<i2").tobytes())


def draft_timeline(ep):
    return [{"t0":i*9.7,"start":i*9.7+LEAD,"end":min(CLOSE-.15,(i+1)*9.7-.15),
             "words":[]} for i in range(6)]


def prepare(ep, silent=False, music=None, no_music=False):
    import numpy as np
    d = work(ep)
    d.mkdir(parents=True, exist_ok=True)
    from series.sound import closing
    if silent:
        timeline = draft_timeline(ep)
        data = np.zeros((round(closing(timeline)[-1]*SR),2), dtype="float32")
        return timeline, data
    raw, align = [], []
    for i, scene in enumerate(ep["scenes"],1):
        mp3 = d/"voice"/f"scene{i}.mp3"
        meta = d/"voice"/f"scene{i}.json"
        if not mp3.is_file() or not meta.is_file() or read(meta).get("hash") != fingerprint(ep,scene):
            raise ValueError(f"Missing or stale narration: scene {i}. Run voice first.")
        p = d/f"decoded{i}.wav"
        ffmpeg("-i",mp3,"-ac",1,"-ar",SR,"-c:a","pcm_s16le",p)
        raw.append(p)
        align.append(words(read(meta)["alignment"]))
    # The film runs as long as the voice at its own pace (like the GPS master), up to SECONDS.
    # The read is never slowed down; it is sped up only if it would run past SECONDS.
    after = closing([{"end":0.}])[-1]
    budget = SECONDS-after-len(raw)*LEAD-(len(raw)-1)*GAP
    speech = sum(len(loadwav(p))/SR for p in raw)
    tempo = max(1.,speech/budget)
    if tempo>MAX_TEMPO:
        raise ValueError(f"Narration runs {speech:.1f}s, over the {budget:.1f}s that fits; shorten it.")
    timeline = []
    data = np.zeros((SR*SECONDS,2), dtype="float32")
    t0 = 0.
    for i,(p,w) in enumerate(zip(raw,align),1):
        fit = d/f"fit{i}.wav"
        ffmpeg("-i",p,*(["-af",f"atempo={tempo:.8f}"] if tempo>1 else []),"-ac",1,"-ar",SR,"-c:a","pcm_s16le",fit)
        a = loadwav(fit)
        start = t0+LEAD
        end = start+len(a)/SR
        if end>SECONDS-after+.01:
            raise ValueError("Narration overlaps closing animation; revise or re-record.")
        rms = float(np.sqrt(np.mean(a*a)))
        if rms < .001:
            raise ValueError(f"Silent narration in scene {i}")
        a *= min(.115/rms, .85/max(.001,float(np.max(np.abs(a)))))
        k = round(start*SR)
        data[k:k+len(a)] += a
        timeline.append({"t0":t0,"start":start,"end":end,
                         "words":[(word,st/tempo,en/tempo) for word,st,en in w]})
        t0 = end+GAP
    total = closing(timeline)[-1]
    data = data[:round(total*SR)]
    print(f"Narration tempo: {tempo:.3f}x; last word ends at {timeline[-1]['end']:.2f}s; film runs {total:.2f}s")
    if not no_music:
        music = Path(music) if music else folder(ep)/"anim/music/score.mp3"
        if not music.is_file():
            raise ValueError(f"Missing music: {music}. Add the score or explicitly pass --no-music.")
        score = d/"score.wav"
        ffmpeg("-i",music,"-ac",2,"-ar",SR,"-c:a","pcm_s16le",score)
        bed = loadwav(score)
        n = len(data)                      # the score ends with the film's last frame
        if len(bed)<n:
            bed = np.pad(bed,((n-len(bed),0),(0,0)))
        bed = bed[-n:]
        rms = float(np.sqrt(np.mean(bed*bed)))
        if rms < .0001:
            raise ValueError("Music is silent")
        bed *= min(.047/rms, .5/max(.001,float(np.max(np.abs(bed)))))
        # Fade score in/out, lower during speech with a 100 ms ramp.
        gain = np.ones(len(bed),dtype="float32")
        ramp = int(.10*SR)
        for s in timeline:
            a,b = round(s["start"]*SR),round(s["end"]*SR)
            gain[a:b] = .72
            n = min(ramp,a)
            gain[a-n:a] = np.minimum(gain[a-n:a],np.linspace(1,.72,n))
            n = min(ramp,len(bed)-b)
            gain[b:b+n] = np.minimum(gain[b:b+n],np.linspace(.72,1,n))
        fade = int(.65*SR)
        gain[:fade] *= np.linspace(0,1,fade)
        gain[-fade:] *= np.linspace(1,0,fade)
        data += bed*gain[:,None]
    from series.sound import mix_effects
    mix_effects(data,timeline,ep["id"],ep["scenes"])
    data *= min(1., .97/max(.001,float(np.max(np.abs(data)))))
    return timeline,data


def timing(ep):
    """After the voice is recorded: the film's length and each spread's start, for the music brief."""
    from series.sound import closing
    timeline,_ = prepare(ep,no_music=True)
    c0,_,_,_,total = closing(timeline)
    for i,(s,scene) in enumerate(zip(timeline,ep["scenes"]),1):
        print(f"{s['t0']:5.1f}-{(timeline[i]['t0'] if i<len(timeline) else c0):5.1f} s  spread {i}: {scene['label']}")
    print(f"{c0:5.1f}-{total:5.1f} s  the book closes and stands up\nFilm length: {total:.2f} s (music duration_seconds)")


def clean(p):
    if p.exists():
        shutil.rmtree(p)
    p.mkdir(parents=True)
    return p


def render_frames(svg, png, workers):
    run([sys.executable,GPS/"render.py",svg,png,str(workers)])


def preview(ep,args):
    from series.popup import PopupFilm
    d = work(ep)/"preview"
    svg = clean(d/"svg")
    film = PopupFilm(ep,draft_timeline(ep))
    # the cover, the book opening, then each spread late in its read (pull-tab pieces up)
    for i,t in enumerate((0.,2.3,7.6,17.3,27.0,36.7,46.4,56.4)):
        s = film.frame(t)
        ET.fromstring(s)
        (svg/f"f{i:04d}.svg").write_text(s)
    if not args.svg_only:
        render_frames(svg,clean(d/"png"),args.workers)
    print(f"Review eight frames in {d}")


def build(ep,args,sample=False):
    from series.popup import PopupFilm
    timeline, data = prepare(ep,args.silent,args.music,args.no_music)
    d = work(ep)/("sample" if sample else "full")
    svg,png = clean(d/"svg"),clean(d/"png")
    count = math.ceil((timeline[0]["end"]+.12)*FPS) if sample else round(len(data)/SR*FPS)
    film = PopupFilm(ep,timeline)
    for i in range(count):
        frame = film.frame(i/FPS)
        ET.fromstring(frame)
        (svg/f"f{i:04d}.svg").write_text(frame)
    wav = d/"mix.wav"
    savewav(wav,data[:round(count/FPS*SR)])
    (d/"timeline.json").write_text(json.dumps(timeline,indent=2))
    render_frames(svg,png,args.workers)
    expected = {f"f{i:04d}.png" for i in range(count)}
    actual = {p.name for p in png.glob("*.png")}
    if actual!=expected:
        raise ValueError(f"Missing or unexpected rendered frames: {len(actual)} of {count}")
    run([sys.executable,GPS/"flicker_check.py",png])
    out = folder(ep)/"output"
    out.mkdir(exist_ok=True)
    name = ep["slug"]+"-vertical"+("-sample" if sample else "")+("-draft" if args.silent else "")
    full,share = out/(name+".mp4"),out/(name+"-share.mp4")
    # No -frames:v here: with x264's look-ahead it ends the file before the last ~2.8 s of audio.
    ffmpeg("-framerate",FPS,"-i",png/"f%04d.png","-i",wav,
           "-c:v","libx264","-preset","slow","-crf",18,
           "-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-movflags","+faststart",full)
    ffmpeg("-i",full,"-c:v","libx264","-crf",26,"-preset","medium",
           "-c:a","aac","-b:a","128k","-movflags","+faststart",share)
    if share.stat().st_size>=30_000_000:
        ffmpeg("-i",full,"-c:v","libx264","-b:v","3000k","-maxrate","3300k","-bufsize","3300k",
               "-c:a","aac","-b:a","128k","-movflags","+faststart",share)
    if share.stat().st_size>=30_000_000:
        raise ValueError("Phone copy still exceeds 30 MB; lower bitrate.")
    info=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(full)]))
    video=next(s for s in info["streams"] if s["codec_type"]=="video")
    audio=next(s for s in info["streams"] if s["codec_type"]=="audio")
    assert abs(float(audio["duration"])-count/FPS)<.10, f"audio runs {audio['duration']} s of {count/FPS:.2f} s"
    assert (video["width"],video["height"])==(1080,1920)
    assert int(video["nb_frames"])==count
    assert abs(float(info["format"]["duration"])-count/FPS)<.10
    if not sample:
        assert count<=SECONDS*FPS
    print(f"Rendered {full} and {share}; review flicker report and picture/audio before release.")


def options(p):
    p.add_argument("--workers",type=int,default=14)
    p.add_argument("--svg-only",action="store_true",help="preview SVGs without Chrome")
    p.add_argument("--force",action="store_true",help="re-record voice instead of using cache")
    p.add_argument("--music",type=Path)
    p.add_argument("--no-music",action="store_true")
    p.add_argument("--silent",action="store_true",help="silent draft, never a release output")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command",required=True)
    sub.add_parser("list")
    sub.add_parser("validate")
    for cmd in ("preview","voice","sample","build","timing"):
        a = sub.add_parser(cmd)
        a.add_argument("episode")
        options(a)
    b = sub.add_parser("batch")
    b.add_argument("stage",choices=["preview","voice","sample","build"])
    b.add_argument("--ids",help="comma-separated IDs or slugs; defaults to 1–29")
    options(b)
    args = p.parse_args()
    if args.command=="validate":
        validate()
        return
    if args.command=="list":
        for r in catalog(True):
            print(f'{r["id"]:02d} {r["slug"]:26} {r["title"]}')
        return
    if args.workers<1:
        p.error("--workers must be positive")
    cmd = args.stage if args.command=="batch" else args.command
    ids = (args.ids.split(",") if args.ids else [r["slug"] for r in catalog()]) if args.command=="batch" else [args.episode]
    if args.command=="batch" and args.music:
        p.error("Use per-episode music files for batch runs")
    for key in ids:
        ep = episode(str(key).strip())
        print(f"\n=== {ep['slug']} ===",flush=True)
        if cmd=="voice":
            voice(ep,args.force)
        elif cmd=="timing":
            timing(ep)
        elif cmd=="preview":
            preview(ep,args)
        else:
            build(ep,args,cmd=="sample")


if __name__ == "__main__":
    main()
