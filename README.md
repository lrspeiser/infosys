# infosys — Living Pop-Up Encyclopedia

Educational short films about the unexpected connections, accidents and insights behind discoveries, inventions, business and culture. Each film is an illustrated book whose pages unfold into moving paper worlds, with visible tabs, wires and struts, narration, synchronized word-by-word captions and music.

**Target format:** vertical 9:16, 1080 × 1920, 30 fps, up to 60 seconds (length follows the narration), plus a phone-friendly copy under 30 MB.

## Finished films

| Film | Story | Availability |
|---|---|---|
| [The Flip](videos/gps-history) | How tracking Sputnik's beep led to satellite navigation and GPS | [Vertical, 55.6 s](videos/gps-history/output/gps-history-vertical.mp4) · [Vertical phone copy](videos/gps-history/output/gps-history-vertical-share.mp4) · [Landscape, 59.9 s](videos/gps-history/output/gps-history.mp4) |
| [The Noise](videos/cosmic-pigeons) (series episode 1) | Why two pigeons helped reveal the early universe | Built locally (53.2 s); [frames from the finished film](style/reference/episode-01-the-noise.png) |
| [The Wrong Flash](videos/vela-starbursts) (series episode 2) | How treaty-monitoring satellites discovered cosmic explosions | Built locally (57.4 s, 11.85 MB phone copy). [Production notes](videos/vela-starbursts/script.md) |
| [The Echo Problem](videos/wifi-from-space) (series episode 3) | How research into tiny black holes helped make Wi-Fi faster | [Phone MP4, 53.3 s](https://github.com/lrspeiser/infosys/releases/download/episode-03/the-echo-problem-phone.mp4) |

The original GPS film is complete and remains the visual reference for the series. Its finished files and default rebuild behavior are preserved.

## House style and Claude Code

Start with [CLAUDE.md](CLAUDE.md) (automatic project instructions), the [house style guide](style/STYLE_GUIDE.md), [original reference images](style/reference/README.md), [rejected examples](style/rejected/README.md) and [review checklist](style/REVIEW_CHECKLIST.md). The series engine (`series/popup.py`) uses the original gold-tooled cover design, book geometry, camera, calendar page turns, caption strips and paper/mechanical sound palette. Only the title, subtitle, volume mark and central engraving change per volume. Each episode draws its own pop-up spreads in `anim/scenes.py`: shaped objects at several depths on a painted backdrop, never cards ([how a spread is made](HOW_TO_MAKE_A_VIDEO.md#3-what-a-spread-is-made-of)).

Generate an exact-frame reference pack from the completed vertical film on the production Mac:

```bash
python3 tools/extract_style_frames.py
```

This creates 11 full-resolution sampled stills and a contact sheet under `style/reference/film-frames/`. The existing cover and vertical reference PNGs are already committed.

## 29-story series

All 29 episodes are scripted, with six spreads each, editorial notes, source links, narration and music direction. Episodes 1–3 have finished films with animated spreads, narration, synchronized captions and original scores. Episodes 4–29 are scripted and in line for production.

| # | Episode | Story | Production input |
|---:|---|---|---|
| 1 | [THE NOISE](videos/cosmic-pigeons/script.md) | Why two pigeons helped reveal the early universe | [JSON](videos/cosmic-pigeons/episode.json) |
| 2 | [THE WRONG FLASH](videos/vela-starbursts/script.md) | How treaty-monitoring satellites discovered cosmic explosions | [JSON](videos/vela-starbursts/episode.json) |
| 3 | [THE ECHO PROBLEM](videos/wifi-from-space/script.md) | The search for tiny black holes helped engineers develop high-speed Wi-Fi | [JSON](videos/wifi-from-space/episode.json) |
| 4 | [THE COMPUTER THAT FIXED ITSELF](videos/hamming-code/script.md) | A ruined weekend inspired error-correcting codes | [JSON](videos/hamming-code/episode.json) |
| 5 | [THE OCEAN'S TAPE RECORDER](videos/magnetic-seafloor/script.md) | The seafloor recorded the movement of continents | [JSON](videos/magnetic-seafloor/episode.json) |
| 6 | [THE BACTERIAL LIBRARY](videos/crispr-bacterial-memory/script.md) | Bacteria kept a record of their attackers, inspiring gene editing | [JSON](videos/crispr-bacterial-memory/episode.json) |
| 7 | [LITTLE GREEN MEN](videos/pulsar-scruff/script.md) | A tiny scribble on a chart revealed a cosmic lighthouse | [JSON](videos/pulsar-scruff/episode.json) |
| 8 | [THE INVISIBLE ROOM](videos/pyramid-muons/script.md) | How cosmic rays revealed an unknown void inside a pyramid | [JSON](videos/pyramid-muons/episode.json) |
| 9 | [THE INVISIBLE SLICE](videos/ct-reconstruction/script.md) | How adding up shadows gave doctors a picture inside the body | [JSON](videos/ct-reconstruction/episode.json) |
| 10 | [THE ACTUAL BUG](videos/computer-moth/script.md) | Why a real moth became the world's most famous software bug | [JSON](videos/computer-moth/episode.json) |
| 11 | [THE SECRET SUITCASE](videos/tizard-mission/script.md) | How Britain shared scientific secrets with America in 1940 | [JSON](videos/tizard-mission/episode.json) |
| 12 | [THE MELTED SNACK](videos/microwave-oven/script.md) | A radar engineer noticed that microwaves could cook food | [JSON](videos/microwave-oven/episode.json) |
| 13 | [A WORD FROM MARS](videos/grok-from-mars/script.md) | A fictional Martian word became the name of an AI | [JSON](videos/grok-from-mars/episode.json) |
| 14 | [THE VIKING IN YOUR PHONE](videos/bluetooth-viking/script.md) | Bluetooth's name and logo come from a medieval king | [JSON](videos/bluetooth-viking/episode.json) |
| 15 | [LINES IN THE SAND](videos/barcode-in-sand/script.md) | Morse code on a beach inspired the barcode | [JSON](videos/barcode-in-sand/episode.json) |
| 16 | [THE BOX THAT CHANGED THE WORLD](videos/shipping-container/script.md) | A trucker's idea transformed global shipping | [JSON](videos/shipping-container/episode.json) |
| 17 | [WHY TIRES RATE RESTAURANTS](videos/michelin-stars/script.md) | A tire company created one of the world's famous dining guides | [JSON](videos/michelin-stars/episode.json) |
| 18 | [THE ARGUMENT BOOK](videos/guinness-records/script.md) | An argument about birds inspired a record book | [JSON](videos/guinness-records/episode.json) |
| 19 | [THE GAME THAT BACKFIRED](videos/monopoly-paradox/script.md) | The game intended to expose landlord advantages evolved into Monopoly | [JSON](videos/monopoly-paradox/episode.json) |
| 20 | [THE SUPERMARKET FACTORY](videos/toyota-supermarket/script.md) | Toyota adapted the supermarket restocking idea to manufacturing | [JSON](videos/toyota-supermarket/episode.json) |
| 21 | [THE GLUE THAT WOULDN'T STICK](videos/post-it-glue/script.md) | A disappointing adhesive became a useful removable note | [JSON](videos/post-it-glue/episode.json) |
| 22 | [THE DAY OF TWO NOONS](videos/railroad-time/script.md) | Railroad scheduling changed how towns kept time | [JSON](videos/railroad-time/episode.json) |
| 23 | [THE BETTER WRONG MAP](videos/tube-map/script.md) | Harry Beck improved navigation by distorting geography | [JSON](videos/tube-map/episode.json) |
| 24 | [THE INSULT THAT STUCK](videos/impressionism-insult/script.md) | A sarcastic review helped name Impressionism | [JSON](videos/impressionism-insult/episode.json) |
| 25 | [THE FIRST ROBOT](videos/robot-word/script.md) | A Czech play gave engineers the word robot | [JSON](videos/robot-word/episode.json) |
| 26 | [THE UNLIKELY SPORTS BRA](videos/jogbra-invention/script.md) | Two jockstraps helped inspire a new form of sportswear | [JSON](videos/jogbra-invention/episode.json) |
| 27 | [THE INTERNET'S COFFEE POT](videos/coffee-pot-webcam/script.md) | Scientists avoiding a wasted walk created an iconic webcam | [JSON](videos/coffee-pot-webcam/episode.json) |
| 28 | [THE INTERNET'S FREE OCR](videos/recaptcha-books/script.md) | CAPTCHA typing became a way to digitize books | [JSON](videos/recaptcha-books/episode.json) |
| 29 | [WHEN CODE WAS PAPER](videos/paper-tape-code/script.md) | Patches, loops and reusable routines once had physical forms | [JSON](videos/paper-tape-code/episode.json) |
| 0 | [THE FLIP (bonus)](videos/sputnik-flip-60/script.md) | Optional new 60-second Sputnik/GPS version | [JSON](videos/sputnik-flip-60/episode.json) |

See the [episode catalog](series/README.md) and [machine-readable catalog](series/episodes.json). Episode 0 is excluded from the default batch.

## Quick start

Use the production Mac configured for the original film (Python 3.11+, numpy, Pillow, ffmpeg/ffprobe, Google Chrome, macOS fonts and an ElevenLabs speech key in Keychain). See [HOW_TO_MAKE_A_VIDEO.md](HOW_TO_MAKE_A_VIDEO.md) for the original workflow and [SERIES_PRODUCTION.md](SERIES_PRODUCTION.md) for the shared pipeline.

```bash
git pull --ff-only
python3 -m pip install -r requirements.txt
python3 tools/series_video.py validate
python3 -m unittest series.test_series series.test_style
python3 tools/series_video.py list
```

### Make the next episode

Follow [SERIES_PRODUCTION.md, "Make the next episode, step by step"](SERIES_PRODUCTION.md#make-the-next-episode-step-by-step): check the story, design the six spreads as pop-up worlds, draw them in `anim/scenes.py` (copying episode 1), preview, record the narration, generate music timed to the spreads, build and check. The short version:

```bash
python3 tools/series_video.py preview 4                                  # eight stills to review
python3 tools/series_video.py build 4 --silent                            # silent draft
SSL_CERT_FILE=/etc/ssl/cert.pem python3 tools/series_video.py voice 4      # narration (credits)
python3 tools/series_video.py timing 4                                    # film length and spread times
python3 tools/music_check.py 4 take1.mp3 take2.mp3 take3.mp3 take4.mp3     # pick the music take
python3 tools/series_video.py sample 4                                    # voiced opening for review
python3 tools/series_video.py build 4                                     # the finished film
```

The film and its phone copy are written to the episode's `output/` folder.

## Repository layout

```text
README.md
CLAUDE.md                Permanent Claude Code instructions
style/                   House style, reference PNGs, rejected examples, cover titles
HOW_TO_MAKE_A_VIDEO.md     Original film guide and house style
SERIES_PRODUCTION.md      Shared series production guide
tools/
  new_video.py            Scaffold for bespoke films from the GPS code
  series_video.py         List, validate, preview, voice, timing, sample, build, batch
  music_check.py          Measure music takes against an episode's spread times
  extract_style_frames.py Extract exact master frames locally
series/
  README.md               Episode catalog
  episodes.json           Numbered episode index
  bonus.json              Optional GPS remake
  props.json              Gold cover emblems
  popup.py                Film engine: book, camera, page turn, ending, captions
  house_style.py          Canonical cover, spine and captions
  sound.py                Shared paper/mechanical effects
  test_series.py          Static validation tests
videos/
  _template/              Original new-film template
  gps-history/            Original completed film and build.sh
  <slug>/
    README.md             Episode overview
    script.md             Narration, storyboard and sources
    episode.json          Machine-readable scene and voice specification
    anim/scenes.py        The six pop-up spreads (required to preview or build)
    anim/music/score.mp3  Supply locally before scored render
    anim/series-work/     Generated audio, timing and frame intermediates
    output/               Generated video files
```

## Make another bespoke film

```bash
python3 tools/new_video.py my-topic "Working title"
```

Follow the [original production guide](HOW_TO_MAKE_A_VIDEO.md) for custom animation and approval stages. The scaffold contains GPS-specific scene code that must be rewritten for the new topic. Use the shared series catalog and renderer for data-driven episodes.

Keep API keys and generated series audio, frames and MP4s out of Git history. Published phone copies are available as release assets. The original committed GPS cuts remain available.
