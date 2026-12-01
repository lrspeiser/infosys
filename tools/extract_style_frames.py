#!/usr/bin/env python3
"""Extract reference stills from the canonical completed GPS vertical movie.

No network access or API keys. Requires ffmpeg and ffprobe. The generated
contact sheet is an index, not a replacement for reviewing the full movie.
"""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT/"videos/gps-history/output/gps-history-vertical.mp4"
OUT = ROOT/"style/reference/film-frames"
SAMPLES = [
    ("01-cover",0.0),("02-book-tipping",1.0),("03-book-opening",2.2),
    ("04-open-spread",5.7),("05-lab",13.0),("06-doppler",20.0),
    ("07-mid-film",28.0),("08-late-spread",40.0),("09-late-film",50.0),
]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path,default=SOURCE)
    p.add_argument("--out",type=Path,default=OUT)
    args=p.parse_args()
    source=args.source.resolve()
    out=args.out.resolve()
    if not source.is_file():
        p.error(f"Missing reference movie: {source}")
    info=json.loads(subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0",
        "-show_entries","stream=width,height,avg_frame_rate,duration,nb_frames:format=duration",
        "-of","json",str(source)]))
    stream=info["streams"][0]
    if (stream["width"],stream["height"])!=(1080,1920):
        p.error("Expected the full-quality 1080x1920 vertical GPS movie, not a landscape cut.")
    dur=float(stream.get("duration") or info["format"]["duration"])
    samples=SAMPLES+[("10-closing",max(0.,dur-.8)),("11-loop",max(0.,dur-.10))]
    if any(t>=dur for _,t in samples):
        p.error("Source is shorter than the canonical film.")
    out.mkdir(parents=True,exist_ok=True)
    records=[]
    for name,t in samples:
        dst=out/(name+".png")
        subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-ss",f"{t:.3f}",
                        "-i",str(source),"-frames:v","1","-threads","1",str(dst)],check=True)
        if not dst.is_file() or dst.stat().st_size==0:
            raise RuntimeError(f"Missing frame at {t}s")
        records.append({"file":dst.name,"requested_seconds":round(t,3)})
    try:
        from PIL import Image, ImageDraw
        sheet=Image.new("RGB",(4*250,3*475),"#221a16")
        draw=ImageDraw.Draw(sheet)
        for i,record in enumerate(records):
            x,y=(i%4)*250,(i//4)*475
            with Image.open(out/record["file"]) as im:
                im.thumbnail((240,426))
                sheet.paste(im,(x+(250-im.width)//2,y+5))
            draw.text((x+8,y+438),f'{record["file"][:-4]} | {record["requested_seconds"]:.2f}s',fill="white")
        sheet.save(out/"contact-sheet.png")
    except ImportError:
        print("Pillow unavailable; individual stills extracted, no contact sheet.")
    (out/"manifest.json").write_text(json.dumps({"source":str(source),"sha256":hashlib.sha256(source.read_bytes()).hexdigest(),
        "duration_seconds":dur,"width":1080,"height":1920,"frames":records},indent=2)+"\n")
    print(f"Extracted {len(records)} canonical film stills to {out}")


if __name__=="__main__":
    main()
