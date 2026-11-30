# The Flip: how GPS was found by accident

A one-minute "Living Pop-Up Encyclopedia" short. In 1957 two physicists at Johns Hopkins tracked Sputnik from the pitch of its beep; their boss asked them to flip the problem around, and that became Transit, the forerunner of GPS.

| Cut | File | Size |
|---|---|---|
| Vertical 9:16 (Instagram Stories/Reels, YouTube Shorts), 55.6 s | [output/gps-history-vertical.mp4](output/gps-history-vertical.mp4) | 1080×1920, 44 MB |
| Vertical, phone copy | [output/gps-history-vertical-share.mp4](output/gps-history-vertical-share.mp4) | 16 MB |
| Landscape 16:9 (YouTube), 59.9 s | [output/gps-history.mp4](output/gps-history.mp4) | 1920×1080, 60 MB |
| Landscape, phone copy | [output/gps-history-share.mp4](output/gps-history-share.mp4) | 22 MB |

The story, scene by scene, with the narration, what's on screen, fact notes and sources: [script.md](script.md).

## Rebuild

```bash
./build.sh vertical
```

```bash
./build.sh landscape
```

Each run builds the frames, mixes the soundtrack, renders with headless Chrome (about 6 minutes on 14 workers), checks every frame for blinks, and writes the film and a phone copy into `output/`. Nothing calls ElevenLabs unless you re-record the voice.

## What's in this folder

| Path | What it is |
|---|---|
| `script.md` | The script: story, style, scene table, fact notes, sources. |
| `build.sh` | One command to rebuild a cut. |
| `anim/vfilm.py` | The vertical film: timeline from the voice, the top-bound book, calendar page flips, scenes 2–8, captions, the closing loop. |
| `anim/vscene1.py` | Vertical scene 1: the book standing, tipping over, opening, the rocket and Sputnik. |
| `anim/vertical.py` | The top-bound "pop-up theatre" book: hinge, parallel-fold layers, shadows on floor and backdrop, banners, test frames. |
| `anim/film.py` | The landscape film, and the shared art (lab, people, Sputnik, dial, chart recorder, waves, submarine, globe, satellites, phone). |
| `anim/scene1.py` | Landscape scene 1, and the book, camera and pop-up machinery the other files build on. |
| `anim/vfilm_sfx.py`, `anim/film_sfx.py`, `anim/vsfx1.py` | Soundtracks: voice, synthesized effects and the music bed, ducked under the voice. |
| `anim/vo_eleven.py` | Records the narration with ElevenLabs (one read per scene, with word timings) and cuts scene 1 into lines at measured silences. |
| `anim/vo.py` | The narration lines (and a Mac stand-in voice for drafts). |
| `anim/vo/` | The narration as used: per-line and per-scene WAVs plus `lines.json` with word timings. |
| `anim/vo11/` | The raw ElevenLabs recordings and their alignment, so `python3 vo_eleven.py --recut` works without the API. |
| `anim/music/tracing-the-sky.mp3` | Background music, made with the ElevenLabs music generator. |
| `anim/render.py` | Renders SVG frames to PNG with headless Chrome in parallel (retries a hung Chrome). |
| `anim/flicker_check.py` | Finds one-frame blinks and missing frames in a render. |
| `frame/` | `make_popup_frame.py` (camera and shared drawing helpers) and the style frames approved along the way. |
| `notes/` | Earlier drafts (the first, rejected style). |
| `output/` | The finished films. |

Rendered frames (`anim/svgF`, `anim/pngF`, `anim/vsvgF`, `anim/vpngF`, test folders) and the mixed `.wav` soundtracks are not kept in git; the scripts rebuild them.
