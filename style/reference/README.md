# Canonical visual references

These original reference PNGs are committed here as byte-for-byte copies of the GPS project's existing images. The **finished vertical movie** is the highest authority; these are supporting references, not a substitute for inspecting it. Some stills are earlier landscape or vertical tests. Use the cover still for its materials and tooling, not as a vertical camera prescription.

| Reference | What to study | Original |
|---|---|---|
| [Book cover](book-cover.png) | Burgundy leather, gold ornaments, frame and typographic hierarchy | [popup-01-cover.png](../../videos/gps-history/frame/popup-01-cover.png) |
| [Pop-up illustration](pop-up-illustration.png) | Paper forms, visible mechanisms, engraving, shadow and depth | [popup-04.png](../../videos/gps-history/frame/popup-04.png) |
| [Vertical open spread](vertical-open-spread.png) | Native vertical staging and frame filling | [vertical-scene1-full.png](../../videos/gps-history/frame/vertical-scene1-full.png) |
| [Vertical scene test](vertical-scene-test.png) | Early vertical composition and theatre proportions | [vertical-test-scene1.png](../../videos/gps-history/frame/vertical-test-scene1.png) |

![Original cover](book-cover.png)

![Vertical spread](vertical-open-spread.png)

## The approved series look: episode 1

[episode-01-the-noise.png](episode-01-the-noise.png) shows twelve frames from the finished, approved episode 1 (THE NOISE), with captions. It is the model for every series episode: each spread is a paper world with a painted backdrop, a floor-page entry, and shaped pieces at the back, middle and front, with key art kept above the caption strip. Its code is [videos/cosmic-pigeons/anim/scenes.py](../../videos/cosmic-pigeons/anim/scenes.py). The cards in `style/rejected/episode-01-cards.png` are what it replaced.

## Actual frames from the finished film

The [1080×1920 completed GPS movie](../../videos/gps-history/output/gps-history-vertical.mp4) is already checked into the repo. Extract 11 full-resolution stills and an overview contact sheet on the local production machine:

```bash
python3 tools/extract_style_frames.py
```

Open `style/reference/film-frames/contact-sheet.png` and the individual PNGs, including the opening cover, the tip and opening, several spreads, the closing and final loop. The script writes a manifest identifying the exact source movie by SHA-256 and requested sample times. Generated extracts are intentionally local; no duplicate video assets or re-created approximations are needed. Samples are approximate named moments; inspect the frames and adjust sampling if necessary to find a specific transition or mechanism.

These stills have not been extracted by the repository change itself. The existing reference images above are available immediately.

## Negative examples

Read [rejected examples](../rejected/README.md) before choosing a camera and illustration treatment.
