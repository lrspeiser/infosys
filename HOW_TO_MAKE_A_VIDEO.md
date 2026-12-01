# How to make a new video

Every video in this repo is a one-minute "Living Pop-Up Encyclopedia" short: an illustrated book whose pages unfold into paper worlds that move on visible tabs, wires and struts, with a narrator, word-by-word captions and a music bed. Each one lives in its own folder under `videos/`. The finished GPS film, [videos/gps-history](videos/gps-history), is the working example to build from. Read [CLAUDE.md](CLAUDE.md) and the [house style guide](style/STYLE_GUIDE.md), inspect the [reference and rejected images](style/reference/README.md), and extract the finished-film frames with `python3 tools/extract_style_frames.py` before producing a new episode. For the 29-episode data-driven draft workflow, use [SERIES_PRODUCTION.md](SERIES_PRODUCTION.md).

## 1. Start the folder

```bash
python3 tools/new_video.py my-topic "Working title"
```

This creates `videos/my-topic/` with a script template, an empty `output/` folder, and a copy of the latest film's code and `build.sh` (book, camera, page flips, pop-up pieces, captions, sound mix, renderer, checks). The copied scene code still tells the GPS story: it's the starting point to rewrite, not something to run as it is. Narration, music and finished films are not copied. Add the new video to the table in [README.md](README.md).

## 2. Ask for the video

Paste this into a new Claude Code session opened in this repo, and fill in the brackets:

> Make a **60-second "Living Pop-Up Encyclopedia" film** about **[TOPIC]** in `videos/[folder]`.
>
> **Story:** tell one surprising turn, not a timeline: **[THE TWIST]**. Check it's true and name the real people. If my version is wrong, tell me before writing.
>
> **Format:** vertical 9:16 (1080×1920, 30 fps) for Instagram Stories/Reels and YouTube Shorts. [Also a 16:9 cut for YouTube: yes/no.]
>
> **Style:** a book with **[TITLE]** tooled on the cover falls flat and opens; each scene is one spread whose paper pieces rise, unfold and move. Every moving piece is driven by something you can see: struts, glue tabs, pull-tabs, wires, brass tracks, cranks, levers. Hand-coloured engraving look on aged paper. Low camera, close in, so paper fills the frame; never top-down. Grand movements.
>
> **Voice:** ElevenLabs voice `rPZcDAY6w7P5W4oOXZYc` (key in the Keychain, service `elevenlabs`). **Text:** each narration line shown word by word on a paper strip, in time with the voice.
>
> **Music:** an instrumental track from the ElevenLabs music generator, sized to the film, ending on the last shot, ducked under the voice.
>
> **Work in steps and stop for my OK at each:** (1) the script with sources plus one still frame of the style, (2) scene 1 animated with sound, (3) the whole film. Send me a phone copy under 30 MB each time. No long pauses and no flicker.
>
> Follow HOW_TO_MAKE_A_VIDEO.md and build on `videos/gps-history`.

## 3. How the pieces are made, and which tool does what

| Step | What happens | Tool |
|---|---|---|
| Research | Find the true story, people and dates; write `script.md` with a scene table (time, narration, picture), fact notes and sources. | Claude Code, web search and page fetch |
| Style frame | One still in the house style, approved before any animation. | Python writes an SVG; headless Chrome turns it into a PNG |
| Voice | Each scene is read in one go by ElevenLabs with word timestamps (`vo_eleven.py`, model `eleven_multilingual_v2`, speed 1.15). The word timings set the timeline and the on-screen words. | ElevenLabs text-to-speech API (the key in the Keychain is restricted to speech) |
| Animation | `vfilm.py` (vertical) or `film.py` (landscape) draws every frame as an SVG: a 3D camera, the book, paper pieces hinged on the pages, wires and struts, page flips, the caption strip. Scene lengths follow the voice. | Python (numpy; Pillow to measure caption text) |
| Render | About 1,700 frames in parallel (`render.py`, 14 workers, about 6 minutes; a hung Chrome is killed and retried). | Headless Google Chrome |
| Music | An instrumental track the length of the film. The ElevenLabs connector has a **Music** node (`eleven_music_v2_5`, instrumental, set the duration) and a **Video to Music** node that scores a silent cut to its pacing; or make it on the ElevenLabs site and drop the mp3 into `anim/music/`. | ElevenLabs (uses credits) |
| Sound | `vfilm_sfx.py` / `film_sfx.py`: each scene's read as one unbroken file, effects made in code (beeps, page whooshes, thumps, clicks; the ElevenLabs **Sound Effects** node can make richer ones), the music lined up to end on the last frame and ducked under the voice, stereo, peak-limited. | Python (numpy) and ffmpeg |
| Check | `flicker_check.py` flags one-frame blinks and missing frames; also tile frames from across the film and measure voice and music levels. | Python (Pillow, numpy) |
| Encode | Full quality (crf 18) and a phone copy (crf 26, under 30 MB) into `output/`. | ffmpeg (`build.sh` does render → check → encode) |

## 4. Rules learned on the GPS film

**Story and look**
- **Story first, checked.** One twist, real names, sources in `script.md`; dates the sources disagree on stay out of the narration.
- **Show the mechanism.** Nothing floats: every move has a visible tab, wire, strut or crank behind it.
- **Camera low and close.** Paper fills the frame; never top-down.

**Vertical (9:16)**
- **Build vertical from the start.** Cropping or letterboxing a 16:9 film leaves the picture tiny or cuts half of it away (`videos/gps-history/frame/vertical-problem.png`).
- **Book layout:** bound at the top like a pop-up theatre. The spine runs across the frame; the lower page lies flat as the stage floor and the upper page stands up as a tall backdrop. Pieces stand on parallel folds tied to the backdrop by paper struts.
- **Stack the action vertically:** sky and satellites at the top, ground and people at the bottom.
- **Keep clear of the apps' buttons:** nothing important in the top ~250 px, the bottom ~420 px or the right ~130 px. Captions sit just above the bottom zone, about 68 px type, in one or two even rows.
- **Hook in the first second:** a strong picture and the voice by about 0.3 s.
- **Loop:** end on the same shot as the first frame (the GPS film closes the book and stands it back up), so a Reel or Short replays without a jump.
- 60 seconds fits one Story clip, a Reel and a Short.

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

## 5. What you need on the machine

- macOS (the scripts use its Baskerville, Big Caslon and Arial fonts and the Keychain).
- Python 3.11 or newer with `pip install -r requirements.txt` (numpy, Pillow).
- ffmpeg, and Google Chrome in `/Applications`.
- For new narration: an ElevenLabs key in the Keychain. The python.org build of Python on macOS needs `SSL_CERT_FILE=/etc/ssl/cert.pem` in front of `python3 vo_eleven.py`.
