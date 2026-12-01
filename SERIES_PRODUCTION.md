# The Living Pop-Up Encyclopedia — production guide

This is the 29-story series developed from the original discovery-story list. The original Sputnik/GPS film stays intact; episode 0 is a separate optional remake. See the [series catalog](series/README.md). The [project instructions](CLAUDE.md), [house style](style/STYLE_GUIDE.md), [reference PNGs](style/reference/README.md), [how a spread is made](HOW_TO_MAKE_A_VIDEO.md#3-what-a-spread-is-made-of) and [review checklist](style/REVIEW_CHECKLIST.md) are mandatory for production.

**Episode 1, THE NOISE ([videos/cosmic-pigeons](videos/cosmic-pigeons)), is finished and approved: copy how it was made.** Its spreads are drawn in [anim/scenes.py](videos/cosmic-pigeons/anim/scenes.py), its script records the music brief and the take that was used, and [style/reference/episode-01-the-noise.png](style/reference/episode-01-the-noise.png) shows frames from the finished film.

## Make the next episode, step by step

Stop for the user's OK at the three gates. Steps that spend ElevenLabs credits are marked.

1. **Read first.** CLAUDE.md; HOW_TO_MAKE_A_VIDEO.md section 3; the style guide; the reference and rejected images; episode 1's `script.md` and `anim/scenes.py`. Run `python3 tools/extract_style_frames.py` and look at the GPS frames.
2. **Pick the episode.** `python3 tools/series_video.py list`. The next one is the lowest number whose folder has no `anim/scenes.py`.
3. **Check the story.** Verify the narration's facts against reliable sources, name the real people, keep one surprising turn, and leave out anything the sources disagree on. Edit the narration in both `episode.json` (`vo`) and `script.md`. Keep each spread's read to one or two sentences, about 150 words in all.
4. **Design the six spreads.** Each spread's picture note in `script.md` and `episode.json` gives only its beat. Rewrite every one as a pop-up world: the backdrop, the floor-page entry, the objects cut to shape at the back, middle and front, what hangs on wires, and for each beat the mechanism that moves and the word that fires it. Episode 1's notes show the level of detail.
5. **Draw them.** Copy `videos/cosmic-pigeons/anim/scenes.py` into the new episode's `anim/` folder and replace the art and stages: `ENTRIES` (floor-page entries), `backdrop(k)`, the art functions, `sc1`…`sc6`, and `peek` (the specimen peeking out of the closed book). Time every move with `c.at("word")`. Then `python3 tools/series_video.py preview <n>` writes eight stills (cover, opening, one per spread) to `videos/<slug>/anim/series-work/preview/png/`. Look at every still and compare with the GPS frames and episode 1. Fix overlaps, empty areas, pieces cut off at the edges and art in the apps' button zones, and repeat.
6. **Gate 1, the look.** Show the user the stills, and a silent draft from `python3 tools/series_video.py build <n> --silent` (about 6 minutes). Get an OK before spending credits.
7. **Narration (credits).** `SSL_CERT_FILE=/etc/ssl/cert.pem python3 tools/series_video.py voice <n>`. Each spread is read in one go by the house voice; the reads and their word timings are cached in `anim/series-work/voice/`. The key is in the macOS Keychain (service `elevenlabs`) and only works for speech.
8. **Timing.** `python3 tools/series_video.py timing <n>` prints the film's length and when each spread starts. The film runs as long as the voice at its own pace plus the closing. Episode 1 came out at 53.2 s.
9. **Music (credits).** See [Music](#music) below: write a brief timed to the spreads, generate four takes at exactly the film's length, measure them with `tools/music_check.py`, and save the best as `videos/<slug>/anim/music/score.mp3`. Record the brief and the chosen take in `script.md`.
10. **Build.** `python3 tools/series_video.py build <n>` renders every frame with headless Chrome (about 6–8 minutes). It mixes the voice, the score (ducked about 10 dB under the voice, ending on the last frame) and the paper sound effects. It writes `output/<slug>-vertical.mp4` and a phone copy under 30 MB, `-share.mp4`.
11. **Check.** Read the flicker report; tile frames from across the film, including some with captions; confirm the last frame equals the first; open the phone copy. See [Release checks](#release-checks).
12. **Gate 2, the film.** Send the user the phone copy. Release only on their OK.
13. **Commit.** Commit `anim/scenes.py`, `script.md`, `episode.json` and any guide changes, then add the episode to the README table. Generated audio, frames and MP4s stay local (`.gitignore`). Commit as the repo's configured user and keep keys out: the repo is public.

## Music

The music is generated for each episode with ElevenLabs Music v2.5, to the film's exact length, from a brief that follows the spreads.

**Write the brief.** Describe the sound, not the pictures; the model doesn't see the film. Use one opening sentence for the palette: genre, tempo in bpm, lead instruments, production. Then add one clause per spread with its time range from `timing`, saying how the music sounds there, and finish with a clean final chord over the closing. Start from the episode's `music_prompt`. Episode 1's brief, for a 53.2-second film:

> Whimsical chamber-orchestral score with a warm storybook feel, around 92 bpm, led by pizzicato strings, clarinet and bassoon, with celesta, harp and soft brushed snare, intimate close-mic production. 0-9 s: a curious, tiptoeing woodwind tune over light pizzicato. 9-17 s: busier and inquisitive, a ticking clockwork pulse with muted plucks. 17-24 s: playful flutter of flute trills and a comic bassoon figure, ending on a puzzled pause. 24-33 s: a hushed, mysterious turn with low strings and harp arpeggios building quiet anticipation. 33-44 s: slow swelling luminous strings and shimmering celesta that open out wide and spacious. 44-51 s: warm, joyful full strings and soft French horns rising to a satisfied resolution. 51-53 s: one gentle sustained final chord that rings out and ends cleanly.

**Generate four takes.** Settings: model `eleven_music_v2_5`, `instrumental: true`, `lyrics_type: instrumental`, `duration_seconds` = the film length to one decimal. A 53-second take costs about 800 credits, so four cost about 3,200.

- *In Claude with the ElevenLabs connector* (tools named `creative_*`): `creative_create_flow` (name it "<Title> - score"); `creative_add_flow_node` with `node_type: "music"`, `model_id: "eleven_music_v2_5"`, `model_parameters: {"duration_seconds": L, "instrumental": true, "lyrics_type": "instrumental"}` and the brief as `prompt`; then `creative_run_flow_nodes` on that node, which starts four takes. Read `creative_get_flow_node` (its `generations`) until all four say `completed`, then `creative_get_generations` for each take's `full_res_url`. Download each with `curl` into a scratch folder outside the repo. (`creative_generate_in_flow` can't set the duration, so use the node path.)
- *Without the connector:* on elevenlabs.io open Music, paste the brief, set the length and instrumental, generate, and download the takes as mp3. The Keychain key can't make music.

**Choose one.** The model follows the time marks only loosely, so measure the takes:

    python3 tools/music_check.py <n> take1.mp3 take2.mp3 take3.mp3 take4.mp3

For each take it prints each spread's loudness, brightness and note density. It rejects takes that drop out while the film runs or fade out before the last spread ends, and names the best fit: the take still playing fully when the book closes, then the one that brightens most toward the end. For episode 1, two of the four takes were rejected (one faded out at 46 s, one dropped out at 12 s); the third was used. Listen to the winner if you can, then:

    cp <best take> videos/<slug>/anim/music/score.mp3

and note the brief, the length and the chosen take in the episode's `script.md` under **Music**. If no take passes, regenerate with a clearer brief rather than building with a bad one. To build without music for a test, pass `--no-music`.

## Release checks

- **Format:** 1080 × 1920, 30 frames/s. The film runs as long as the narration at its natural pace plus the closing: about 50–60 seconds, like the GPS master's 55.6 s. The voice is never slowed down to fill time. If a read would run past 60 seconds it is sped up (at most 1.12×); beyond that the tool stops and asks for shorter narration. The music is generated to the film's measured length and ends on its last frame.
- **Choreography:** the cover opens into six spreads joined by calendar-leaf page turns, and the film returns to the opening cover. Narration enters about 0.3 seconds into each page turn, and captions reveal words at the voice's own timings.
- **Sound:** the music is level-adjusted and ducked, with page-turn whooshes, pops as pieces stand up, and the closing thump. The full MP4 and the phone copy are checked for dimensions, frame count and duration.
- **Flicker:** the flicker checker lists suspect frames; look at each one (a fast but smooth move, like the book closing, is fine). Its report is not proof of visual quality.
- **Facts:** the source notes flag simplified or disputed anecdotes. Review the references before publishing, particularly biographies and modern corporate claims.

## Reference

- `videos/<slug>/script.md`: story, scene table (narration and pop-up picture notes), fact notes, sources, music brief.
- `videos/<slug>/episode.json`: narration, picture notes and voice settings; the builder reads the narration from here. Keep it in step with `script.md`.
- `videos/<slug>/anim/scenes.py`: the six pop-up spreads. Required: preview and build stop without it.
- `videos/<slug>/anim/music/score.mp3`: the chosen take (local, not committed).
- `videos/<slug>/anim/series-work/`: cached narration, timings and rendered frames (local).
- `videos/<slug>/output/`: the finished film and phone copy (local).
- `series/popup.py`: the film engine (GPS book, opening, camera, page turn, closing, captions). `series/house_style.py`: cover, spine, caption strip. `series/sound.py`: paper and mechanical effects and the closing timing. `series/props.json`: gold cover emblems. `style/covers.json`: cover titles.
- `tools/series_video.py`: `list`, `validate`, `preview`, `voice`, `timing`, `sample`, `build`, `batch`. `tools/music_check.py`: measure music takes. `tools/extract_style_frames.py`: GPS reference frames.

Setup, on the Mac that made the GPS film: Python 3.11+ with numpy and Pillow, ffmpeg/ffprobe, Google Chrome in /Applications, the macOS Baskerville and Big Caslon fonts, and the ElevenLabs speech key in the Keychain. `python3 tools/series_video.py validate` and `python3 -m unittest series.test_series series.test_style` run without credits.

`batch` runs `preview`, `voice`, `sample` or `build` over several episodes (`--ids 2,3`). It only works for episodes that already have their `scenes.py`, and voice and music cost credits, so use it after each episode's look is approved.
