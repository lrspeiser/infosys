# Living Pop-Up Encyclopedia — mandatory project instructions

Every film is another volume in the same physical encyclopedia. Do not reinvent the house style. The original GPS film is the visual and sonic master, not a generic example.

## Read and inspect before working

- Read [style/STYLE_GUIDE.md](style/STYLE_GUIDE.md), [style/reference/README.md](style/reference/README.md), [HOW_TO_MAKE_A_VIDEO.md](HOW_TO_MAKE_A_VIDEO.md) and [SERIES_PRODUCTION.md](SERIES_PRODUCTION.md).
- Watch the completed [vertical GPS film](videos/gps-history/output/gps-history-vertical.mp4) with sound. If direct video viewing is unavailable, run `python3 tools/extract_style_frames.py`, open the resulting contact sheet and full-resolution frames, and inspect the source animation/timing/audio code. Do not claim to have watched or inspected an asset you could not open.
- View `style/reference/book-cover.png`, `pop-up-illustration.png`, `vertical-open-spread.png` and `vertical-scene-test.png` in that directory. Review the images in `style/rejected/` to understand what to avoid. The finished film wins any conflict with earlier stills.
- Read the selected episode's `script.md` and `episode.json`; the JSON drives the current renderer. Keep them synchronized.

## Non-negotiable visual and audio rules

- Reuse the canonical cover in `videos/gps-history/anim/scene1.py:cover_art`, and the original spine, dimensions, geometry, desk, shadows, gold tooling, paper, lighting and fonts. Change only the subject title, subtitle, volume mark and central gold engraving. `style/covers.json` contains the short subject titles. Use `series/house_style.py` rather than creating another cover or caption template.
- The book tips onto the desk, opens as a top-bound theatre and uses the calendar-leaf transition. The old pop-up folds as the new one rises. End on the same cover shot so the movie loops. Use the shared book mechanisms/camera and original GPS reference timing, not abrupt cuts or simple slides.
- Illustrations must be richly hand-colored engraved paper scenery, not emoji, modern vector icons, clip art, floating 2D cards or stock infographic slides. Give subjects convincing depth, ink detail, cut edges, shadows and period accuracy.
- Every meaningful movement is caused by a visible mechanical attachment: paper hinge, tab, pull-strip, glue foot, folded strut, brass track, wire, pivot, crank, lever or gear. The device should explain the concept. Use original GPS geometry and shadows; add custom scene artwork and mechanisms where needed.
- The shared `series/props.json` motifs and generic `BookFilm.mechanism` choreography are **storyboard placeholders**, not production-quality approved animation. For final release, replace generic stage cards with story-specific pop-up worlds and animate the causal mechanism. Never call a stock-card batch render release-ready.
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
