# Episode production review

Episode: ________    Reviewer/date: ________    Commit: ________

## Gate A — script and style

- [ ] Read script and factual references; distinguish uncertain anecdotes. JSON matches narration.
- [ ] View original cover and finished vertical movie or extracted frames, and negative references.
- [ ] Render actual new cover and representative spread. Compare side-by-side with GPS: leather, gold, title fit, paper, desk, camera, physical construction and safe zones.
- [ ] Every spread has a painted backdrop, a floor-page entry, and shaped object pieces at back, middle and front plus hanging pieces. No piece is a picture on a card, frame or tile.
- [ ] Every key story beat has a custom visual demonstration and visible mechanism, fired on the word that names it.
- [ ] User approves script and stills before paid generation.

## Gate B — first scene with sound

- [ ] Opening uses original physical tip, reveal and close camera. Voice begins ~0.3 s.
- [ ] Continuous voice and measured word timing; correct Baskerville torn-paper captions.
- [ ] Paper/mechanical sound effects and restrained music bed; no clipping, clipping of words or unexplained pauses.
- [ ] First scene preview under 30 MB inspected on phone. User approves before full render.

## Gate C — release

- [ ] All spreads have topic-specific stage action and mechanical linkages; no fallback placeholder art.
- [ ] Calendar page transitions, low camera, stable grain and lighting; no flash or flicker.
- [ ] Validate data, SVGs, frame count and MP4 with ffprobe; 1080×1920, 30 fps, 60 seconds or less, voice not slowed.
- [ ] Inspect safe areas, caption legibility, alignment, transitions and actual first/last frames. No key art hidden behind the caption strip in voiced frames.
- [ ] Music generated to the film's length from a brief timed to the spreads; takes measured with `tools/music_check.py`; brief and chosen take recorded in `script.md`.
- [ ] Listen to entire voice/music/effects; music ducks below voice, ends cleanly with loop.
- [ ] Full quality and phone copy under 30 MB. Check factual references and music rights.
- [ ] Record actual checks and user approval before marking released.

Status: [ ] storyboard only  [ ] style approved  [ ] sample approved  [ ] final approved

Do not tick a check based on code inspection alone when it requires rendered frames or listening.
