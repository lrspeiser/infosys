# Living Pop-Up Encyclopedia — mandatory project instructions

Every film is another volume in the same physical encyclopedia. Do not reinvent the house style. The original GPS film is the visual and sonic master, not a generic example.

## Read and inspect before working

- Read [style/STYLE_GUIDE.md](style/STYLE_GUIDE.md), [style/reference/README.md](style/reference/README.md), [HOW_TO_MAKE_A_VIDEO.md](HOW_TO_MAKE_A_VIDEO.md) and [SERIES_PRODUCTION.md](SERIES_PRODUCTION.md).
- Watch the completed [vertical GPS film](videos/gps-history/output/gps-history-vertical.mp4) with sound. If direct video viewing is unavailable, run `python3 tools/extract_style_frames.py`, open the resulting contact sheet and full-resolution frames, and inspect the source animation/timing/audio code. Do not claim to have watched or inspected an asset you could not open.
- View `style/reference/book-cover.png`, `pop-up-illustration.png`, `vertical-open-spread.png` and `vertical-scene-test.png` in that directory. Review the images in `style/rejected/` to understand what to avoid. The finished film wins any conflict with earlier stills.
- Read the selected episode's `script.md`, `episode.json` and, if it exists, `anim/scenes.py`. The JSON holds the narration and timing; `scenes.py` draws the spreads. Keep the three in step. Episodes not yet drawn have picture notes that name each beat only: design and write each spread as a pop-up world (HOW_TO_MAKE_A_VIDEO.md section 3) before drawing.

## Non-negotiable visual and audio rules

- Reuse the canonical cover in `videos/gps-history/anim/scene1.py:cover_art`, and the original spine, dimensions, geometry, desk, shadows, gold tooling, paper, lighting and fonts. Change only the subject title, subtitle, volume mark and central gold engraving. `style/covers.json` contains the short subject titles. Use `series/house_style.py` rather than creating another cover or caption template.
- The book tips onto the desk, opens as a top-bound theatre and uses the calendar-leaf transition. The old pop-up folds as the new one rises. End on the same cover shot so the movie loops. Use the shared book mechanisms/camera and original GPS reference timing, not abrupt cuts or simple slides.
- Illustrations must be richly hand-colored engraved paper scenery, not emoji, modern vector icons, clip art, floating 2D cards or stock infographic slides. Give subjects convincing depth, ink detail, cut edges, shadows and period accuracy.
- **Each spread is a paper world, never cards.** A painted backdrop page, an encyclopedia entry on the floor page, and about 5–9 pieces that are the objects themselves cut to their own outlines (hills, buildings, machines, people, animals), spread over the page at the back, middle and front, plus pieces hanging on wires from the top. Never a picture printed on a rectangle, card, frame or tile, and never one card shape reused with different images. See [HOW_TO_MAKE_A_VIDEO.md](HOW_TO_MAKE_A_VIDEO.md) section 3 and the worked example [videos/cosmic-pigeons/anim/scenes.py](videos/cosmic-pigeons/anim/scenes.py).
- Every meaningful movement is caused by a visible mechanical attachment: paper hinge, tab, pull-strip, glue foot, folded strut, brass track, wire, pivot, crank, lever or gear. The device should explain the concept. Use original GPS geometry and shadows; add custom scene artwork and mechanisms where needed.
- Series episodes render through `series/popup.py` (the GPS book, camera, page turn, ending and captions) with the episode's own `videos/<slug>/anim/scenes.py`. The old card renderer is gone and there is no generic fallback: an episode without `scenes.py` will not preview or build. `series/props.json` now only supplies the gold cover emblems.
- Native vertical 1080×1920, 30 fps, about 60 seconds (new series targets 1,800 frames). Frame from a low, close camera, use depth and vertical staging. Keep important art/text outside the top ~250 px, bottom ~420 px and right ~130 px. No top-down camera or landscape crops.
- Use the original Baskerville torn-paper caption strips (about 68 px) in one or two rows with actual ElevenLabs alignment, no guessed timestamps for release. Retain continuous voice reads, the original voice `rPZcDAY6w7P5W4oOXZYc`, model `eleven_multilingual_v2`, speed 1.15, and onset about 0.3 s. Do not trim syllables. Avoid long pauses or flicker.
- Music is episode-specific, instrumental, with a comparable warm cinematic palette; retain paper whooshes, book thumps and mechanical clicks. Use the common sound library and add topic sounds only where narratively justified. Duck music 7–10 dB below voice. No automatic paid calls without approval. Keys stay in Keychain.

## Storytelling and approval gates

1. Verify the facts and build a single surprising turn. Identify uncertainty rather than presenting anecdotes as established fact.
2. Render the cover and a representative spread. Compare side by side with the GPS master and rejected examples; show actual PNGs, not promises. Ask for approval before paid narration or complete production.
3. Implement bespoke visual demonstrations for all key beats. E.g. Hamming: one bit flips, checks isolate it, a lever corrects it; barcode: Morse dots/dashes physically elongate; Monopoly: shared and rent-extraction rules transform the same board. Keep the original book rig.
4. Animate first scene, record only approved narration, add effects and music; deliver a review clip under 30 MB. Get approval before full batch production.
5. Build the 60-second film. Run static validation, style tests, flicker check, inspect safe zones and captions, listen to the whole audio, verify closing/first frame match and actual MP4 dimensions, frame count, duration, and phone-copy size. Report limitations and actual test outcomes. Never mark a draft approved without the user.

The user may explicitly waive individual review steps; otherwise keep these gates. Never change the original finished GPS files or their default rebuild behavior to make a new episode fit. Store each episode's custom scene code under its own folder or shared reusable mechanisms when genuinely general. Keep reference artwork and instructions version-controlled, generated intermediates local.
