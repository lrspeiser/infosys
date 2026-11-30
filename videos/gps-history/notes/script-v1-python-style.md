# WHERE AM I?
### A Brief and Mostly Accurate History of GPS — 60 seconds

**Style:** Kubo meets Escher meets Monty Python.
- **Kubo:** everything is folded washi paper and origami, shot like stop-motion (12 fps jitter, visible puppet threads), warm lantern light against an indigo night.
- **Escher:** impossible geometry: Penrose stairs, the impossible triangle, rooms where gravity points three ways, tessellations that morph.
- **Monty Python:** Victorian cut-out figures with hinged jaws, a giant hand from the clouds, a deadpan British narrator, captions that undercut him.

**Narrator:** pompous, deadpan, BBC. ElevenLabs voice `rPZcDAY6w7P5W4oOXZYc`. About 157 words. A test read with the Mac's "Daniel" voice runs 62.7 s; a real narrator at a brisk pace lands on 60.

**Example frame:** `frame/frame-07.png` (scene 7), built from separate paper layers in `frame/make_frame.py` so the same pieces can be animated.

---

| # | Time | Narration (VO) | Picture | Sound / caption |
|---|------|----------------|---------|-----------------|
| 1 | 0:00–0:05 | "For ten thousand years, we navigated by the stars. The stars were not helpful." | Indigo paper night. A cut-out sailor with a hinged jaw climbs a Penrose staircase to get closer to the stars and arrives back at the bottom. A paper star unhooks from its thread and bonks him. | Plucked shamisen. *Bonk.* |
| 2 | 0:05–0:12 | "In 1714, Britain offers a fortune for finding longitude at sea. A clockmaker cracks it. Eventually." | A wall of identical bewigged Admiralty heads, tessellated like an Escher print. A clockmaker holds up a sea watch; every wig lifts off like a lid. | CAPTION: *"FORTY YEARS. PAID IN INSTALMENTS. GRUDGINGLY."* |
| 3 | 0:12–0:21 | "1957. Sputnik goes *beep*. Physicists track the beep, then flip it: know where the satellite is, and you know where you are." | An origami Sputnik folds itself out of a newspaper headline and climbs a thread into the sky. Two physicists in headphones; their ears swell into radar dishes. On "flip it", the whole frame turns over like a page: the hut hangs from the sky, the satellite sits on the ground. | *Beep… beep…* falling in pitch (Doppler). CAPTION: *"GUIER & WEIFFENBACH, JOHNS HOPKINS. THEIR BOSS DID THE FLIPPING."* |
| 4 | 0:21–0:28 | "1973. A dozen officers design GPS over Labor Day weekend. Nobody had plans." | The Pentagon's corridors as an endless Escher staircase. Officers march round it forever, holding coffee. One pins up a drawing of satellites; it folds itself into a paper crane and flies off. | CAPTION: *"HISTORIANS CALL IT 'THE LONELY HALLS MEETING'. REALLY."* |
| 5 | 0:28–0:37 | "Each satellite carries an atomic clock. Up there, thanks to Einstein, time runs fast. So they set the clocks slow before launch." | An Escher room where gravity points three ways. Clocks with little legs walk up, down and sideways on the stairs. The orbiting clock races ahead; a giant cut-out hand reaches in and turns a knob labelled *SLOWER, PLEASE.* | Ticking at three speeds. CAPTION: *"LEFT ALONE: 10 KM OF ERROR A DAY. PHYSICS, OUTWITTED BY A KNOB."* |
| 6 | 0:37–0:46 | "1983. After a lost airliner is shot down, GPS is promised to everyone. Mostly. Civilians get it blurred, on purpose." | **Tone beat, no gag:** music drops out; a single paper aeroplane drifts across the dark and folds away. Then a general stamps *MOSTLY* across a map. A paper sheep stands in a field; the *YOU ARE HERE* sign points at the field next door. | Silence, then a rubber-stamp *thunk*. CAPTION: *"ABOUT 100 METRES OFF. ON PURPOSE."* |
| 7 | 0:46–0:52 | "Until May 2000, when somebody flips the switch. Overnight, it's ten times sharper." | **(Example frame.)** A giant Victorian hand descends from a paper cloud and throws a brass switch on an origami satellite: *SELECTIVE AVAILABILITY — OFF.* The world snaps into focus; the sign swings round to point at the sheep. | An enormous *CLUNK*. One sheep: *"Baa."* |
| 8 | 0:52–1:00 | "Today, thirty-one satellites and Einstein himself work together… to find you a coffee shop." PHONE: *"Recalculating."* SAILOR: *"Still lost, then."* | Pull back: paper-crane satellites circle the Earth in an Escher tessellation, cranes becoming satellites and back again. Push in to a phone in someone's hand, standing on the same Penrose staircase as the opening. The sailor from scene 1 peers over their shoulder. | Brass band and shamisen together. END CARD: *WHERE AM I?* |

---

### Fact notes (what the jokes rest on)
- **Longitude:** Britain's Longitude Act (1714) offered up to £20,000. John Harrison's sea clocks solved it; Parliament paid him in pieces, the last in 1773, about forty years after he started.
- **Sputnik:** In 1957 William Guier and George Weiffenbach at the Johns Hopkins Applied Physics Lab worked out Sputnik's orbit from the Doppler shift of its beep. Their boss, Frank McClure, turned it around: a known satellite can locate you. That led to the Navy's Transit system.
- **1973:** The "Lonely Halls" meeting at the Pentagon over Labor Day weekend, 1973, led by Bradford Parkinson, produced the NAVSTAR GPS design. The first GPS satellite launched in 1978.
- **Relativity:** GPS clocks gain about 38 microseconds a day relative to the ground (orbit speed slows them, weaker gravity speeds them up more). Left uncorrected, positions drift about 10 km a day, so the clocks are tuned slightly slow before launch.
- **1983:** After Korean Air Lines Flight 007 strayed into Soviet airspace and was shot down (269 people died), President Reagan announced GPS would be opened to civilian use. Scene 6 treats this beat straight.
- **Fuzz:** "Selective Availability" deliberately degraded civilian accuracy to about 100 m. It was switched off on 2 May 2000, and civilian accuracy improved roughly tenfold overnight.
- **Today:** The US constellation has about 31 working satellites.
