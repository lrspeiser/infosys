# infosys

Educational shorts, made and kept in one place. Each video is a one-minute "Living Pop-Up Encyclopedia" film: an illustrated book whose pages unfold into paper worlds that move on visible tabs, wires and struts, with narration, word-by-word captions and music.

## Videos

| Video | What it's about | Cuts | Folder |
|---|---|---|---|
| **The Flip** | How tracking Sputnik's beep turned into GPS | [vertical 9:16, 55.6 s](videos/gps-history/output/gps-history-vertical.mp4) · [landscape 16:9, 59.9 s](videos/gps-history/output/gps-history.mp4) | [videos/gps-history](videos/gps-history) |

## Make a new one

Read [HOW_TO_MAKE_A_VIDEO.md](HOW_TO_MAKE_A_VIDEO.md): the prompt to start from, which tool does what (Claude Code, ElevenLabs voice and music, Python, headless Chrome, ffmpeg), the rules learned so far, and what the machine needs. Then:

```bash
python3 tools/new_video.py my-topic "Working title"
```

## Layout

```
HOW_TO_MAKE_A_VIDEO.md   the guide and the prompt
tools/new_video.py       starts a new video folder from the latest film's code
videos/
  _template/             what a new video folder starts with
  gps-history/           one folder per video
    README.md            the video's card: cuts, rebuild command, what each file is
    script.md            story, scene table, fact notes, sources
    build.sh             render, check and encode a cut
    anim/                code, narration (vo/, vo11/) and music
    frame/               shared drawing helpers and approved style frames
    output/              the finished films
```

Rendered frames and mixed soundtracks are rebuilt by each video's `build.sh` and are not kept in git.


## 29-story vertical series

See the [episode catalog](series/README.md) and [production guide](SERIES_PRODUCTION.md). The existing GPS movie and its original workflow are unchanged. The new shared runner is `python3 tools/series_video.py`.
