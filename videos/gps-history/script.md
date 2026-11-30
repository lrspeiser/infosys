# THE FLIP
### How GPS was found by accident — about 60 seconds

**Film:** `output/gps-history.mp4` (1920×1080, 30 fps, 59.9 s), with narration, background music, on-screen text and sound effects. `output/gps-history-share.mp4` is a 22 MB copy for phones.

**Style: Living Pop-Up Encyclopedia.** A thick leather encyclopedia with **GPS** tooled in gold on the cover stands on a desk under a lamp. It tips over, falls flat and flops open. Every scene is one spread of the book: paper pieces rise out of the pages and move. Every moving piece is driven by something you can see: folded paper struts, glue tabs, pull-tabs, wires, brass wire tracks with paper clips, a crank and rod, a lever arm. The pictures look like hand-coloured engravings on aged paper.

**Camera:** low and nearly side-on, as if you were sitting at the desk. Once the book is open, the camera stays close, so paper fills the frame. At each page turn it dips toward the pages to watch the leaf sweep over.

**Scene changes:** every new scene is a page turn. The current pop-up folds flat, the leaf turns over the spine, and the next scene's pieces rise out of the new spread. Scene 7 opens with three pages riffling past.

**On-screen text:** each narration line appears on a paper strip at the bottom of the frame, word by word, in time with the voice.

**Narration:** ElevenLabs voice `rPZcDAY6w7P5W4oOXZYc` (model `eleven_multilingual_v2`, speed 1.15 to keep the film near a minute). Each scene is read as one passage by `anim/vo_eleven.py`. Scenes 2–8 play that read as one unbroken file (cutting it at the text timings made words like "submarines" flicker); scene 1 is cut into lines at the quietest 10 ms measured in the audio. The on-screen words follow ElevenLabs' own word timings. `python3 vo_eleven.py --recut` re-cuts the saved recordings in `anim/vo11/` without calling the API. The API key is read from the macOS Keychain (service `elevenlabs`). Re-record with `SSL_CERT_FILE=/etc/ssl/cert.pem python3 vo_eleven.py`; the film's timeline follows the new line lengths.

**Music:** "Tracing the Sky" (60 s), made with the ElevenLabs music generator, at `anim/music/tracing-the-sky.mp3`. Its ending lines up with the end of the film; it fades in over the first 1.2 s and is ducked under the voice (fast attack, slow release) in `anim/film_sfx.py`. The mix is stereo.

**Vertical film (Instagram Stories/Reels, YouTube Shorts):** `output/gps-history-vertical.mp4` (1080×1920, 30 fps, 55.6 s) and a phone copy `output/gps-history-vertical-share.mp4`. Same story, voice and music, rebuilt for a tall screen:
- The book is bound at the top like a pop-up theatre: the lower page lies flat as the stage floor and the upper page stands up as a tall backdrop; pieces stand on parallel folds tied to the backdrop by paper struts.
- It opens on the GPS cover with a tiny Sputnik peeking out and beeping; the voice starts at 0.25 s.
- Between scenes the floor page swings up like a calendar leaf: the old pop-up folds flat behind it and the new one rises with it. The voice starts 0.3 s into each flip and each scene's read plays as one unbroken recording, so there are no long pauses and no joins inside a scene.
- Captions are larger, sit just above the apps' buttons, wrap into even rows, and stay up between lines of the same scene instead of blinking.
- At the end the book closes and stands back up, so the last frame matches the first and the film loops.

---

| # | Time | Narration (VO) | Picture |
|---|------|----------------|---------|
| 1 | 0:00–0:09 | "October 1957. The Soviets launch Sputnik. It does one thing. It beeps." | The GPS book stands on the desk, a tiny paper Sputnik peeking out of its pages. It tips over and lands with a thump, a shake and a puff of paper flecks, then flops open. The night sky rises on folded struts; the *OCTOBER 1957* banner drops on two wires; a paper moon swings in on a pendulum wire; the Earth's edge folds up; a brass orbit ring lifts off the page on support wires; clouds slide in. A paper rocket clipped to a curved brass launch wire rides it across the sky, its nose cone pops off, and Sputnik transfers onto the ring and swings round to the front. On "It beeps", big paper rings and *beep* tags pop out. |
| 2 | 0:09–0:17 | "At Johns Hopkins, two young physicists, William Guier and George Weiffenbach, tune in, just out of curiosity." | Page turn. The sky stands up under a *JOHNS HOPKINS · 1957* banner; hills fold up; Sputnik slides along a slot cut across the sky, beeping. The brick lab rises, its radio mast telescopes up through the roof and the windows light. Guier and Weiffenbach pop up in headphones at their receiver, and name tags flip up on brass posts. A tuning dial rises; a pull-tab turns its pointer to 20 megacycles, and the beep starts running down a wire from Sputnik to the mast. |
| 3 | 0:17–0:25 | "The beep's pitch slides as Sputnik passes over. The Doppler effect. And from that slide alone, they work out exactly where Sputnik is." | Page turn. *THE DOPPLER EFFECT.* Sputnik rides a brass track across the sky, throwing off beep rings that bunch up ahead of it and spread out behind. A strip-chart recorder's pen draws the pitch sliding down. A paper strip unrolls from the lab's mast up to Sputnik (*WHERE IS IT?*), a red line traces the orbit, and a pin drops on Sputnik: *FOUND*. |
| 4 | 0:25–0:34 | "Then their boss, Frank McClure, asks: what if we flip it? If you know where the satellite is, can its beep tell you where *you* are?" | Page turn. Sputnik hangs on a wire over the lab; the *WHERE IS IT?* strip unrolls up to it. McClure pops up, and a speech bubble unfolds: *"What if we flip it?"* The *THE FLIP* banner flips over. A hill rises on the right with a lost traveller holding a map; a second strip unrolls from Sputnik down to them (*WHERE AM I?*), a question mark pops up, and a pin drops: *YOU ARE HERE*. |
| 5 | 0:34–0:40 | "The Navy needs exactly that: submarines, hidden at sea, that must know where they are." | Page turn. *THE U.S. NAVY.* A dusk sea of paper waves, rocked by a crank and rod at the front. A submarine rises through a slot between the waves; its periscope slides up and looks left and right. Question marks pop; a compass card rises with its needle spinning, lost. |
| 6 | 0:40–0:47 | "So the lab builds Transit, the first satellite navigation system. By 1964, it's guiding the fleet." | Page turn. *TRANSIT.* A paper globe on a brass stand; three brass wire orbits grow around it; Transit satellites unfold and clip on. Red pins with little ships pop onto the oceans, and a rubber stamp on a long brass arm swings in and stamps *1964 · IN SERVICE* onto the sky, with a shake. |
| 7 | 0:47–0:55 | "Transit is the grandfather of GPS. Today, thirty-one satellites do the same trick for every phone on Earth." | Three pages riffle past. *GPS · TODAY.* Six tilted orbit wires grow around the globe; 31 satellites pop on one after another while a flip counter counts to 31. The globe folds away, a paper phone rises, and a blue dot drops onto its map on a wire, next to a coffee shop. |
| 8 | 0:55–1:02 | "All because two people wondered where Sputnik was." | Page turn back to night: the lab, Guier and Weiffenbach looking up, Sputnik passing overhead. The pop-up folds flat, the book closes with a thump, and the camera pulls back to the *GPS* cover. A tiny Sputnik slips out of the pages and floats up, beeping. Fade out. |

---

### Fact notes
- **Sputnik:** launched 4 October 1957. It transmitted near 20 and 40 MHz and circled the Earth about every 96 minutes.
- **Guier and Weiffenbach:** physicists at the Johns Hopkins Applied Physics Laboratory (APL, founded 1942). They listened to Sputnik on a receiver near 20 MHz, saw that its frequency slid with the Doppler shift, and showed that a satellite's whole orbit could be worked out from the Doppler shift heard at one known place. They published in *Nature* in 1958.
- **The flip:** Frank McClure, chairman of APL's Research Center, proposed running it backwards: with a known orbit, the same Doppler shift gives the receiver's position. Sources differ on when he asked (fall 1957 or early 1958), so the narration gives no date.
- **Why the Navy cared:** the idea was aimed at Polaris submarines, which needed an exact position at sea.
- **Transit:** Richard Kershner led and named the program at APL. The first launch failed to reach orbit; the first Transit satellite reached orbit in 1960, and the Navy began using the system in 1964. Transit used near-polar orbits and is the forerunner of GPS.
- **Today:** the US GPS constellation has about 31 working satellites in six orbital planes inclined about 55°. A receiver needs signals from four or more to fix its position.

Sources: [APL Technical Digest, Guier (vol. 18 no. 2)](https://secwww.jhuapl.edu/techdigest/Content/techdigest/pdf/V18-N02/18-02-Guier.pdf), [APL Technical Digest, Guier (vol. 2 no. 1)](https://secwww.jhuapl.edu/techdigest/Content/techdigest/pdf/V02-N01/02-01-Guier.pdf), [Smithsonian: Using Frequency to Find Position](https://timeandnavigation.si.edu/satellite-navigation/reliable-global-navigation/first-satellite-navigation-system/transit-satellites), [Smithsonian: Experts Discussing Doppler Tracking](https://timeandnavigation.si.edu/multimedia-asset/experts-discussing-doppler-tracking), [MIT Technology Review: Space Tracker](https://cdn.technologyreview.com/s/403435/space-tracker).

### How it's built
See [README.md](README.md) in this folder for what each file does and how to rebuild either cut (`./build.sh vertical` or `./build.sh landscape`).
