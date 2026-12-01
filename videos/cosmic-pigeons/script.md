# THE NOISE
### Why two pigeons helped reveal the early universe — 60 seconds

**Surprising turn:** A persistent equipment problem was really ancient radiation.

**Style:** Living Pop-Up Encyclopedia, tooled leather cover, hand-coloured engraving, top-bound vertical paper theatre. Each spread is a paper world: a painted backdrop, an encyclopedia entry on the floor page, and the objects themselves cut to shape at several depths, moved by visible tabs, wires, struts, pivots and tongs. First narration begins about 0.3 s; end on the first cover shot. The spreads are drawn in [anim/scenes.py](anim/scenes.py).

**Format:** vertical 1080 × 1920, 30 fps, 60 s. **Voice:** ElevenLabs `rPZcDAY6w7P5W4oOXZYc`, one unbroken read per spread. **Music direction:** Whimsical woodwinds, faint brushed percussion, expanding luminous strings.

**Narration:** 147 words. Target storyboard timing; actual scene durations follow the measured voice.

| # | Target time | Narration (VO) | Picture |
|---|---|---|---|
| 1 | 0:00–0:10 | What do pigeon droppings have to do with the Big Bang? In nineteen sixty-four, two Bell Labs researchers couldn't get rid of a mysterious radio hiss. | Holmdel, 1964. Night-sky backdrop. Green hills rise on struts; the Holmdel horn antenna stands on Crawford Hill beside its receiver cab, a pigeon perched on its rim, red static rolling out of its mouth. The HOLMDEL · 1964 banner drops on two wires. At "researchers" a chart recorder stands up on a pull-tab: rollers turn, the tape scrolls, the pen scribbles noise. A "?" tag pops at "mysterious". Opening: a paper pigeon peeks out of the closed book's pages before it tips over. |
| 2 | 0:10–0:20 | Arno Penzias and Robert Wilson checked their giant horn antenna and their equipment. The unwanted signal seemed to come from every direction in the sky. | Bell Labs. Taller hills; the horn on its turntable. Penzias and Wilson stand up on a pull-tab, their name tags rising on brass posts as they are named. A checklist rises and Horn, Receiver, Cables are ticked as the voice names them. At "unwanted signal" the horn swings across the sky on its elevation ring and a red hiss mark is pinned to the sky wherever it points, until the sky is full of them. |
| 3 | 0:20–0:30 | They even discovered pigeons living inside the antenna, removed them, and cleaned up the mess. But the signal didn't go away. | The pigeons. Close-up of the horn on a front hill. At "discovered" an inspection door in the horn swings open on a twig nest with two pigeons and white droppings. At "removed" the pigeons fly up out of frame on wires; at "cleaned" a broom on a pivot sweeps the mess away. The hiss never stops; a "still hissing" tag pops at "But". |
| 4 | 0:30–0:40 | Meanwhile, physicists at Princeton were looking for faint radiation left over from the hot early universe. The annoying noise was exactly the kind of signal they expected. | Princeton at dusk. On the left hill, the Gothic physics building with a small radiometer horn on its roof; on the right hill, the Bell Labs horn facing it. The four physicists stand up at "physicists"; their chalkboard rises with the predicted signal drawn as a dashed chalk wave. At "annoying noise" red hiss runs down a wire from the horn to the board; at "exactly" a red paper wave slides along a brass slot into the dashed outline and fits; "a perfect match" pops at "expected". |
| 5 | 0:40–0:50 | As the universe expanded, that ancient light stretched into microwaves. Penzias and Wilson had discovered the cosmic microwave background, powerful evidence for the Big Bang. | The oldest light. Deep-space backdrop. The early universe is a hot paper ball; at "universe expanded" its rings and galaxies are pushed outward on brass spokes. Below, a light wave is hooked to the joints of folded lazy tongs ("hot light"); at "stretched" a pull-tab opens the tongs and the wave stretches long and turns red ("microwaves"). On the hill below, the horn hears it; a "cosmic microwave background" tag pops at "cosmic". |
| 6 | 0:50–1:00 | The discovery earned them a Nobel Prize in nineteen seventy-eight. Sometimes the noise isn't hiding the answer. Sometimes the noise is the answer. | Stockholm, 1978. The horn on its hill; the STOCKHOLM · 1978 banner drops. At "Nobel" a gold medal drops on a wire and swings. Penzias and Wilson stand up on a pull-tab. A paper "?" hanging by the horn turns over to "!" on the last "answer". Then the book closes and stands back up on the opening shot, so the film loops. |

### Music

Made after the narration was recorded. `python3 tools/series_video.py timing 1` gave a film of 53.2 s with spreads starting at 0, 9.1, 17.0, 24.1, 33.3 and 43.8 s and the book closing at 51.5 s. ElevenLabs Music v2.5, instrumental, `duration_seconds` 53.2, four takes from this brief:

> Whimsical chamber-orchestral score with a warm storybook feel, around 92 bpm, led by pizzicato strings, clarinet and bassoon, with celesta, harp and soft brushed snare, intimate close-mic production. 0-9 s: a curious, tiptoeing woodwind tune over light pizzicato. 9-17 s: busier and inquisitive, a ticking clockwork pulse with muted plucks. 17-24 s: playful flutter of flute trills and a comic bassoon figure, ending on a puzzled pause. 24-33 s: a hushed, mysterious turn with low strings and harp arpeggios building quiet anticipation. 33-44 s: slow swelling luminous strings and shimmering celesta that open out wide and spacious. 44-51 s: warm, joyful full strings and soft French horns rising to a satisfied resolution. 51-53 s: one gentle sustained final chord that rings out and ends cleanly.

`tools/music_check.py` rejected two takes (one faded out at 46 s, one dropped out at 12 s) and picked the third: it plays through to the book closing and brightens from spread to spread. That take is `anim/music/score.mp3`, and in the mix it sits about 9 dB under the voice.

### Fact notes
Measurements began in 1964; publication in 1965. CMB is cooled radiation from the early universe, not the literal sound of the Big Bang.

### Sources
- https://www.nokia.com/bell-labs/about/history/innovation-stories/confirming-big-bang/
- https://www.aps.org/apsnews/2002/07/discovery-cosmic-microwave-background

### Review gates
1. Approve script and still; 2. approve scene one with sound; 3. approve whole film. See [series production guide](../../SERIES_PRODUCTION.md).
