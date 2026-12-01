# The Living Pop-Up Encyclopedia — production guide

This is the 29-story series developed from the original discovery-story list. The original Sputnik/GPS film stays intact; episode 0 is a separate optional 60-second remake. See [series catalog](series/README.md). The [project instructions](CLAUDE.md), [house style](style/STYLE_GUIDE.md), [reference PNGs](style/reference/README.md) and [review checklist](style/REVIEW_CHECKLIST.md) are mandatory for production.

## Repository layout

- videos/<slug>/script.md: editorial script, fact notes, sources, six timed visual beats and score direction.
- videos/<slug>/episode.json: machine-readable narration, visuals, mechanics and voice settings; this is the renderer's source of truth. Keep script.md synchronized when editing narration.
- videos/<slug>/anim/scenes.py: the episode's six pop-up spreads (backdrop, floor entry, shaped pieces and mechanisms). Required; see HOW_TO_MAKE_A_VIDEO.md section 3 and the episode 1 example.
- series/popup.py: the film engine: the GPS book, opening, camera, calendar-leaf page turn, ending and captions, driving each episode's scenes.py.
- series/props.json: the gold cover emblems.
- series/house_style.py: parameterized original cover, spine and caption strip.
- series/sound.py: common paper and mechanical effects derived from the GPS sound design.
- style/covers.json: short cover subjects and individual central emblems; the exact original GPS cover is retained for episode 0.
- style/reference/: original reference PNGs; run `python3 tools/extract_style_frames.py` for the finished-film reference pack.
- tools/series_video.py: validation, stills, narration, sample, full and batch commands.
- videos/<slug>/anim/series-work/: local cached audio, timings, SVG/PNG render intermediates.
- videos/<slug>/anim/music/score.mp3: supply a per-episode instrumental score.
- videos/<slug>/output/: generated MP4s, including phone copy.

## Setup (same Mac as the original GPS movie)

Python 3, numpy, Pillow, ffmpeg/ffprobe, Chrome at the path in the existing render.py, Mac Baskerville fonts, and the original GPS assets. Follow HOW_TO_MAKE_A_VIDEO.md for the Keychain service elevenlabs. The key never goes in the repo; a paid speech call happens only on an explicit voice command. Music is supplied separately; there is no automatic paid music generation.

    python3 tools/series_video.py validate
    python3 -m unittest series.test_series series.test_style
    python3 tools/extract_style_frames.py
    python3 tools/series_video.py list

## Approve a single story

First read its script and inspect the cover and all six spreads. For example, episode 10 is the computer moth:

    python3 tools/series_video.py preview 10
    python3 tools/series_video.py preview 10 --svg-only

Preview and build need the episode's `anim/scenes.py`; until it exists they stop and say so. The eight stills (cover, opening, one per spread) are in videos/<slug>/anim/series-work/preview/. Inspect legibility, subject framing, paper hinges, and historical imagery, and compare the cover and a spread side by side with the finished GPS master.

Approve the script and images before recording. Then, when ready to spend speech credits:

    SSL_CERT_FILE=/etc/ssl/cert.pem python3 tools/series_video.py voice 10

Each spread is read as a complete passage, with character alignment from ElevenLabs. Unchanged reads are cached by narration and voice settings; --force regenerates them.

Generate or obtain a licensed instrumental score using the per-episode music_prompt and place it at videos/<slug>/anim/music/score.mp3. Alternatively, use --music /path/to/music.mp3 for a single episode. The builder does not download or generate score music.

    python3 tools/series_video.py sample 10 --no-music
    python3 tools/series_video.py build 10

The sample gives the first spread with narration and is separate from the final output. The final build defaults to requiring music; use --no-music explicitly if you want narration and effects only.

To test movement without paying for narration or music:

    python3 tools/series_video.py sample 10 --silent
    python3 tools/series_video.py build 10 --silent

Silent files have -draft in their name and contain no estimated voice captions. Do not publish those as final videos.

## Batch production

Once the look is approved, start with a small group. Each batch is sequential, stops on error, and is safe to restart; voice recordings with matching hashes are reused. The optional GPS remake is not included unless its ID (0) is explicitly requested.

    python3 tools/series_video.py batch preview --ids 1,2,3,10,11,12
    python3 tools/series_video.py batch voice --ids 1,2,3
    python3 tools/series_video.py batch sample --ids 1,2,3 --no-music
    python3 tools/series_video.py batch build --ids 1,2,3

Omit --ids to select all 29 numbered episodes. Use --workers 4 or another appropriate value if Chrome rendering strains your machine. Batch voice can incur substantial API charges; review scripts first. Supply every episode's score before running a scored batch.

## Format and release gates

- 1080 x 1920, 30 frames/s, 1,800 frames, target exact 60 seconds. The measured speech duration is fitted using FFmpeg atempo without removing words. The tool stops if the needed tempo is excessive or speech overlaps the closing animation.
- Cover opens into six mechanically linked paper spreads and returns to the opening cover. Narration enters at about 0.3 seconds; captions reveal words at returned speech timestamps, transformed by the audio tempo.
- Music is level-adjusted and ducked, with page-turn effects and a closing fade. Full MP4 and a compressed phone copy under 30 MB are checked for dimensions, frame count, and duration.
- The inherited flicker checker reports suspect frames. Review its output, listen for speech clipping and caption drift, and inspect safe areas and the final loop. Its report is not a certification of visual quality.
- The source notes identify simplified or disputed anecdotes. Review references before publication, particularly biographies and modern corporate claims.

Episode 1 (THE NOISE) is the first episode drawn this way and the example to copy. The catalog and assets can be checked without calling a paid API. End-to-end rendering and speech/music generation require the production Mac and its configured services. No rendered movies are committed by this series change.
