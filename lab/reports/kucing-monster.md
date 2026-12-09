# kucing-monster — "Monster Takut Pada Kucing"

Rendered 2026-12-09. 85 shots, 151.40 s (4542 frames), original voice (2:31). Render in 4 parts took about 2 h 10 min.
The first render was paused by suspending its processes, then failed on resume with a timeout and had to start again.

## Score
Final **68.2** (measured 68.7 x 0.7 + visual 67 x 0.3). Previous: kucing-walikota 71.7, naga-menara 68.1.

| Category | monster | walikota | Note |
|---|---|---|---|
| camera | 42 | 44 | frame change median 2.02 vs 9.62; 11 % nearly still frames (static crouch shots, held close-ups) |
| detail | 56 | 35 | best yet: roof cats, cat crowds, props; empty night roads still plain |
| arc | 63 | 81 | night in the middle and day at the end, while the target goes bright to dark-warm |
| colour | 65 | 77 | mostly night, so darker (luma 75 vs 101) and cooler (warmth 0.86 vs 1.71) |
| pacing | 78 | 78 | 32 cuts/min vs 40; shot mean 1.85 s vs 1.46 |
| captions | 82 | 93 | 2.9 word changes/s vs 4.6 (slower voice) |
| narration | 94 | 80 | 188 wpm, the same as the target |
| sound | 100 | 99 | |

Timing check: all 84 cuts on the exact frame, 357/360 caption changes exact, part joins clean.

## Visual review (done by Claude itself, not by a fresh sub-agent)
| Item | Score | Evidence |
|---|---|---|
| Character style | 8 | blocky, flat colours, drawn faces, consistent across the video |
| World style | 7 | textured town and fence, but night shots lose the haze and the lit surfaces |
| Framing | 6 | many big face and cat close-ups; the target uses more medium shots with crowds |
| Camera angles | 7 | eye level for people, low for the monster, under-object shots for peeking |
| Camera movement | 5 | static crouch shots and held close-ups (11 % still frames) |
| Staging | 6 | the target fills frames with crowds; our night roads are empty |
| Lighting and colour | 6 | night dominates and reads dark; the glowing cat eyes work |
| Effects | 7 | glow eyes and monster teeth read well; nothing blown out |
| Captions and faces | 8 | captions clear of faces; faces change on the words |
| Overall | 7 | the same series, but darker and slower than the target |

## What to change next time
1. **Every shot moves:** give every `C()` at least `push=0.08` or a `drift`, crouch and close-up shots included (camera 42).
2. **Night is brighter and warmer:** raise NIGHT_EMBER fill (hemi 1.35 → about 1.7) and add warm street-lamp light. Plan scripts so the night comes last (day → dusk → night) where the story allows (colour 65, arc 63).
3. **Night streets need life:** add parked cars, lit windows and cats on every night-road shot (detail, staging).
4. **Cut faster:** about 40 cuts/min. Split shots longer than 2 s on clause starts (pacing 78).
5. **Speed:** show the storyboard within about an hour. Render long videos with `scripts/render_parts.sh` and never suspend a render.
