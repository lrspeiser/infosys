# How to make a new video

Every video in this repo is a one-minute "Living Pop-Up Encyclopedia" short: an illustrated book whose pages unfold into paper worlds that move on visible tabs, wires and struts, with a narrator, word-by-word captions and a music bed. Each one lives in its own folder under `videos/`. The finished GPS film, [videos/gps-history](videos/gps-history), is the working example to build from. Read [CLAUDE.md](CLAUDE.md) and the [house style guide](style/STYLE_GUIDE.md), inspect the [reference and rejected images](style/reference/README.md), and extract the finished-film frames with `python3 tools/extract_style_frames.py` before producing a new episode. For the 29-episode data-driven draft workflow, use [SERIES_PRODUCTION.md](SERIES_PRODUCTION.md).

## 1. Start the folder

```bash
python3 tools/new_video.py my-topic "Working title"
```

This creates `videos/my-topic/` with a script template, an empty `output/` folder, and a copy of the latest film's code and `build.sh` (book, camera, page flips, pop-up pieces, captions, sound mix, renderer, checks). The copied scene code still tells the GPS story: it's the starting point to rewrite, not something to run as it is. Narration, music and finished films are not copied. Add the new video to the table in [README.md](README.md).

For one of the numbered series episodes, the folder already exists. Its spreads go in `videos/<slug>/anim/scenes.py`; start from [videos/cosmic-pigeons/anim/scenes.py](videos/cosmic-pigeons/anim/scenes.py) (episode 1) and read section 3 first.

## 2. Ask for the video

Paste this into a new Claude Code session opened in this repo, and fill in the brackets:

> Make a **60-second "Living Pop-Up Encyclopedia" film** about **[TOPIC]** in `videos/[folder]`.
>
> **Story:** tell one surprising turn, not a timeline: **[THE TWIST]**. Check it's true and name the real people. If my version is wrong, tell me before writing.
>
> **Format:** vertical 9:16 (1080×1920, 30 fps) for Instagram Stories/Reels and YouTube Shorts. [Also a 16:9 cut for YouTube: yes/no.]
>
> **Style:** a book with **[TITLE]** tooled on the cover falls flat and opens; each scene is one spread, a small paper world like a real pop-up book. The upright page is a painted backdrop (sky, landscape, room); the floor page carries an encyclopedia entry; and the story's objects themselves (buildings, machines, people, animals, hills), each cut to its own outline, stand all over the spread at several depths, with more hanging on wires from the top. Never pictures printed on cards or in frames. Every moving piece is driven by something you can see: struts, glue tabs, pull-tabs, wires, brass tracks, pivots, cranks, levers, lazy tongs. Hand-coloured engraving look on aged paper. Low camera, close in, so paper fills the frame; never top-down. Grand movements.
>
> **Voice:** ElevenLabs voice `rPZcDAY6w7P5W4oOXZYc` (key in the Keychain, service `elevenlabs`). **Text:** each narration line shown word by word on a paper strip, in time with the voice.
>
> **Music:** an instrumental track from the ElevenLabs music generator, made after the narration to the film's exact length from a brief timed to the spreads, ending on the last shot, ducked under the voice (SERIES_PRODUCTION.md, Music).
>
> **Work in steps and stop for my OK at each:** (1) the script with sources plus one still frame of the style, (2) scene 1 animated with sound, (3) the whole film. Send me a phone copy under 30 MB each time. No long pauses and no flicker.
>
> Follow HOW_TO_MAKE_A_VIDEO.md and build on `videos/gps-history`.

## 3. What a spread is made of

A spread is a small paper world, not a slide with pictures on it. Look at any GPS spread (`style/reference/film-frames/05-lab.png`) or episode 1 (`videos/cosmic-pigeons/anim/scenes.py`): every spread has all five of these.

1. **A painted backdrop page.** The upright page is the place: a night sky, dusk over a town, deep space, a lab wall. It fills the frame behind everything.
2. **An encyclopedia entry on the floor page.** A headword ("HORN ANTENNA, *n.*") and three lines of real fact text, like a page of the book.
3. **The objects themselves, cut out.** Each object in the story is its own piece cut to its own outline: the horn antenna, a hill, a building, two scientists, a pigeon, a chart recorder. A piece is never a rectangle, card, frame or tile with a picture printed on it, and different objects never share one card shape. Spread the pieces over the whole page, about 5 to 9 per spread:
   - **back** (just in front of the backdrop): hills, skylines, buildings and big machines on parallel folds, held by paper struts;
   - **middle:** the main object of the beat, often standing on the hills;
   - **front:** people, instruments and props that stand up on pull-tabs, with name tags on brass posts;
   - **above:** what hangs on wires from the top of the page: the banner with the place and year, a moon, a medal, a bird in flight. Paper tags pop out on cue.
4. **A visible mechanism for every movement.** Pieces rise on folds and pull-tabs, swing on pivots, slide along brass tracks, travel down wires, stretch on lazy tongs or turn with a crank. The best mechanism acts out the idea: in episode 1 the light wave stretches because the lazy tongs it is hooked to are pulled open.
5. **Motion timed to the words.** Each beat fires on the word that names it ("pigeons" opens the door on the nest, "removed" sends them up their wires, "stretched" pulls the tongs).

**The test:** if a spread could be swapped for two pictures on cards without losing anything, it isn't finished. Never use icon cards, clip-art symbols, or the same card shape with a different picture on it.

**How it's built in code.** `series/popup.py` is the shared film engine: the GPS book, camera, opening, calendar page turn, ending and captions. Each episode's `anim/scenes.py` supplies `backdrop(k)`, `floor(k)` and `stage(k, F, tl, al, c)` for its six spreads. Inside `stage`, use the GPS film's own helpers (from `videos/gps-history/anim/vfilm.py` and `film.py`):

| Helper | What it makes |
|---|---|
| `piece(F, d, x0, w, h, art, outline, al, theta=..., lift=..., struts=..., stalk=...)` | A shaped paper piece standing `d` in front of the spine; `outline` is its cut shape. Without `theta` it rises with the page on a parallel fold; with `theta=pull(...)` it stands up on its own pull-tab. Returns a function that gives the 3D position of any point on the piece, for attaching wires. |
| `hills_art`, `plate`, `floor_art` | Rolling paper hills with trees; painted backdrop plates (night, dusk, space); the encyclopedia entry. |
| `fplace`, `on_back`, `fwire`, `wire3d` | Art hung in front of the backdrop on wires; art printed on the backdrop; wires between 3D points. |
| `vbanner`, `vtag`, `fh.person`, `fh.paper_tag` | The place-and-year banner that drops on two wires; pop-out paper tags; little engraved people. |
| `c.at("word")` | When the narrator says that word, from the voice's own timing (estimated in silent drafts). |

The world: x runs across the page (about -390 to 390; keep key art left of 290 for the apps' buttons), `d` from the spine toward the camera (0 to 1050), z up the backdrop (0 to 1040). On screen, a point lands at roughly y = 1450 + 0.34·d − 1.38·z.

**Keep every piece's important part above the caption band.** The caption strip covers screen y ≈ 1320–1520 whenever the narrator speaks, and silent drafts don't show it, so check frames from a voiced build. Front pieces (d ≈ 550–650) need `lift` of about 220–260, so their faces, dials and boards sit at y ≈ 1000–1300 with only stalks and legs behind the caption. Raise the hills behind them to match (crest at z ≈ 270–360), so the middle objects stand above the front pieces. In episode 1's first voiced build the chalkboard, checklist and recorder were hidden behind the captions and had to be raised.

## 4. How the pieces are made, and which tool does what

| Step | What happens | Tool |
|---|---|---|
| Research | Find the true story, people and dates; write `script.md` with a scene table (time, narration, picture), fact notes and sources. | Claude Code, web search and page fetch |
| Style frame | One still in the house style, approved before any animation. | Python writes an SVG; headless Chrome turns it into a PNG |
| Voice | Each scene is read in one go by ElevenLabs with word timestamps (`vo_eleven.py`, model `eleven_multilingual_v2`, speed 1.15). The word timings set the timeline and the on-screen words. | ElevenLabs text-to-speech API (the key in the Keychain is restricted to speech) |
| Animation | `vfilm.py` (vertical) or `film.py` (landscape) draws every frame as an SVG: a 3D camera, the book, paper pieces hinged on the pages, wires and struts, page flips, the caption strip. Scene lengths follow the voice. Series episodes: `series/popup.py` with the episode's `anim/scenes.py` (section 3). | Python (numpy; Pillow to measure caption text) |
| Render | About 1,700 frames in parallel (`render.py`, 14 workers, about 6 minutes; a hung Chrome is killed and retried). | Headless Google Chrome |
| Music | Record the voice first, then run `python3 tools/series_video.py timing <episode>` for the film's length and each scene's start. Ask the ElevenLabs **Music** node (`eleven_music_v2_5`, instrumental, `duration_seconds` = the film's length) for a score whose brief describes the sound and how it changes at each scene's time, for example "0-9 s: a curious, tiptoeing woodwind tune over light pizzicato … 33-44 s: slow swelling luminous strings". Describe the music, not the pictures. It returns four takes: keep the one whose changes land on the scene times and whose ending is clean, as `anim/music/score.mp3`. (The **Video to Music** node can instead score an uploaded silent cut.) | ElevenLabs connector (about 800 credits a take) |
| Sound | `vfilm_sfx.py` / `film_sfx.py`: each scene's read as one unbroken file, effects made in code (beeps, page whooshes, thumps, clicks; the ElevenLabs **Sound Effects** node can make richer ones), the music lined up to end on the last frame and ducked under the voice, stereo, peak-limited. | Python (numpy) and ffmpeg |
| Check | `flicker_check.py` flags one-frame blinks and missing frames; also tile frames from across the film and measure voice and music levels. | Python (Pillow, numpy) |
| Encode | Full quality (crf 18) and a phone copy (crf 26, under 30 MB) into `output/`. | ffmpeg (`build.sh` does render → check → encode) |

## 5. Rules learned on the GPS film

**Story and look**
- **Story first, checked.** One twist, real names, sources in `script.md`; dates the sources disagree on stay out of the narration.
- **Show the mechanism.** Nothing floats: every move has a visible tab, wire, strut or crank behind it.
- **Objects, not cards.** Every piece is cut to the shape of the thing it is, and the spread is a whole scene with a backdrop, back, middle and front layers and hanging pieces (section 3). Episode 1's first draft used one card shape with a different icon on each; it was rejected.
- **Camera low and close.** Paper fills the frame; never top-down.

**Vertical (9:16)**
- **Build vertical from the start.** Cropping or letterboxing a 16:9 film leaves the picture tiny or cuts half of it away (`videos/gps-history/frame/vertical-problem.png`).
- **Book layout:** bound at the top like a pop-up theatre. The spine runs across the frame; the lower page lies flat as the stage floor and the upper page stands up as a tall backdrop. Pieces stand on parallel folds tied to the backdrop by paper struts.
- **Stack the action vertically:** sky and satellites at the top, ground and people at the bottom.
- **Keep clear of the apps' buttons:** nothing important in the top ~250 px, the bottom ~420 px or the right ~130 px. Captions sit just above the bottom zone, about 68 px type, in one or two even rows, and cover y ≈ 1320–1520: no key art there either (section 3).
- **Hook in the first second:** a strong picture and the voice by about 0.3 s.
- **Loop:** end on the same shot as the first frame (the GPS film closes the book and stands it back up), so a Reel or Short replays without a jump.
- Up to 60 seconds fits one Story clip, a Reel and a Short. Let the narration set the length; never slow the voice to fill a minute.

**Pacing**
- **No long pauses.** Change scenes with a calendar-style page flip that folds the old pop-up away while the new one rises; start the voice about 0.3 s into the flip; hold about 0.15 s after a scene's last word.

**Sound**
- **Never cut a voice read at the text timings.** ElevenLabs' timings drift on soft sounds and the cut clips the word (it was heard on "submarines"). Play each scene's read as one file; where lines must be split, cut at the quietest 10 ms in the audio itself.
- **Captions follow the voice's own word timings**, not estimates.
- **Music about 7–10 dB under the voice**, ending on the last frame.

**No flicker**
- Camera shakes are slow bounces (about 3 Hz), never per-frame jitter.
- A caption strip stays up between lines of the same read, with the next line's first word already on it.
- Every clip path and gradient id in a frame is unique.
- Run `flicker_check.py` on the rendered frames before sending anything.

**Keys**
- The ElevenLabs key stays in the macOS Keychain (`security add-generic-password -s elevenlabs -a elevenlabs -w`). Never put it in a file, a URL or a chat. This repo is public.

## 6. What you need on the machine

- macOS (the scripts use its Baskerville, Big Caslon and Arial fonts and the Keychain).
- Python 3.11 or newer with `pip install -r requirements.txt` (numpy, Pillow).
- ffmpeg, and Google Chrome in `/Applications`.
- For new narration: an ElevenLabs key in the Keychain. The python.org build of Python on macOS needs `SSL_CERT_FILE=/etc/ssl/cert.pem` in front of `python3 vo_eleven.py`.
