# House style: Living Pop-Up Encyclopedia

## Canonical reference and hierarchy

1. [Completed vertical GPS master](../videos/gps-history/output/gps-history-vertical.mp4) and its audio: primary authority. Generate the exact-frame pack locally with `python3 tools/extract_style_frames.py` and inspect it.
2. [Reference images and rejected examples](reference/README.md): original artwork, preserved byte-for-byte.
3. Original implementation: [cover and drawing primitives](../videos/gps-history/anim/scene1.py), [vertical theatre](../videos/gps-history/anim/vertical.py), [book opening](../videos/gps-history/anim/vscene1.py), [full choreography and captions](../videos/gps-history/anim/vfilm.py), [sound design](../videos/gps-history/anim/vfilm_sfx.py), [desk/camera/paper SVG definitions](../videos/gps-history/frame/make_popup_frame.py).
4. Shared series code: [house style](../series/house_style.py), [film engine](../series/popup.py), [episode 1 spreads](../videos/cosmic-pigeons/anim/scenes.py), [sound library](../series/sound.py), [cover subject titles](covers.json). If a draft diverges from the master, fix the draft, not the master.

## Identity and physical world

| Component | Fixed standard | Permitted variation |
|---|---|---|
| Cover | Original burgundy leather #5c1a15, mottle, embossed gold gradient, double border and original corner ornaments; 652×864 drawing scaled by 1.25, top-bound book | Short subject title, subtitle, volume number, central gold line engraving |
| Cover typography | Big Caslon/Baskerville, gold with dark embossed shadow; rules at y=418 and y=612; encyclopedia inscription unchanged | Resize subject title to fit, up to two lines |
| Desk and light | Original warm lamp, wood plank desk, vignette, stable paper grain and shadows from GPS | None without explicit approval |
| Paper | Aged ivory/cream #f6eedb, ink #2a1d14, muted reds/blues/greens, brass #d8b24f and dark #5a4316 | Topic-specific hand-colored plates and landscape details |
| Camera | Low, cinematic, nearly side-on, native vertical, close paper theatre with foreground/backdrop depth | Subtle slow moves to reveal the mechanism; no top-down or landscape crop |
| Movement | Physical page folds, attached pop-up layers, rails, tabs, cranks, struts and wires; 0.62 s calendar leaf turn | Mechanisms and timing specific to the story |
| Captions | Original paper strip, shadow, deckled outline, Baskerville ~68 px, near y=1420; actual voice alignment | One or two balanced rows, reveal words in sync |
| Opening/closing | Original physical tip and opening motion; return to first standing book cover | A small attached subject-specific teaser, if approved |
| Narrator | Original ElevenLabs voice, model, 1.15 rate; first words ~0.3 s | Script and pacing |
| Music/FX | Instrumental, warm, cinematic, ducked; original band-limited paper and mechanical sounds | Unique instrumental theme and justified subject-specific effects |

The vertical safe area is approximately x=0–950, y=250–1500, allowing space for app overlays. Captions use the original placement; review all long/two-row captions on a phone and move them slightly upward if needed to keep them clear of controls.

## Art direction: actual paper engineering, not slides

**Anatomy of a spread** (details in [HOW_TO_MAKE_A_VIDEO.md](../HOW_TO_MAKE_A_VIDEO.md) section 3): a painted backdrop page that is the place; an encyclopedia entry on the floor page; about 5–9 pieces that are the objects themselves, each cut to its own outline, standing at the back (hills, buildings, big machines on struts), middle (the main object) and front (people and props on pull-tabs); and pieces hanging on wires from the top (the place-and-year banner, a moon, a medal, a bird). Never icon cards, framed pictures, or one card shape with different images.

Every spread is an illustration made physical. Draw the historical object, person, room or landscape with crosshatching, ink detail, paper edges, texture and believable depth. Mechanisms remain visible. A laboratory can rise on parallel folds; a dial can turn on a pinned axle; a wire-guided satellite moves along a track; a diagram unfolds on tabs; a hand crank or lever makes a transformation explicit. If a key scene could be replaced by two generic labeled picture cards without losing anything, it is not yet ready for release.

Each episode draws its own spreads in `anim/scenes.py` on the shared engine `series/popup.py`; there is no generic card generator. Preserve the canonical cover and book rig. Favor one strong visual revelation over visual noise.

## Motion and audio

- Strong opening image, narrator starts ~0.3 s; book tips and opens in the original timing family. Hold only long enough to comprehend the action.
- Calendar turns fold the old pieces away as the next page rises; do not close the entire book between scenes. Slow bounces, not per-frame jitter. Use deterministic textures and unique SVG IDs.
- Read each spread continuously, use the actual alignment. Keep caption strip stable within the phrase. Do not cut at potentially drifting text timings. Check the last word and loop.
- Same physical paper sound palette: landing thump, opening whoosh, turn whoosh, click/pop of a mechanism, closing thump. The original GPS score is not automatically reused in other episodes. Supply a licensed score; balance music below voice and end with the film.

## Approval and QA

Review cover, stills and first scene against the canonical film, then the complete film. See [review checklist](REVIEW_CHECKLIST.md). At every stage document what was actually rendered and inspected. An automatically produced MP4 or validated JSON does not mean the visual style has been approved.
