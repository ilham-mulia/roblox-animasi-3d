# naga-menara — "Naga Tidur Di Atas Menara Jam" (2026-12-08)

- Length 2:47 (5028 frames, 30 fps, 720 x 960), 102 shots, 407 captions, 145 sounds (user pack + 11 CC0 world sounds).
- Voice: the user's ElevenLabs "Fajar - Casual and Steady", kept at original speed (the user's choice over 1.12x).
- Render: 20.8 minutes at concurrency 2 (the town is about 1000 props).

## Score
Final **68.1** = measured 67.3 x 0.7 + visual 70 x 0.3 (visual review by the producing agent; no sub-agent).

| Category | Score | Measured |
|---|---|---|
| detail | 21 | edge density 4.3 % vs 13.6 % |
| camera | 29 | frame change 1.49 vs 9.62; 16 % near-still frames |
| narration | 72 | 170 wpm vs 188; pause median 0.44 s vs 0.36 |
| colour | 77 | luma 106 vs 101, warmth 1.66 vs 1.71 |
| pacing | 77 | mean shot 1.80 s vs 1.46; 33 cuts/min vs 40 |
| arc | 86 | brightness x0.61 (target x0.74) |
| captions | 94 | on spec |
| sound | 98 | hold 1.06 s |

Timing check (`verify_final.py`): every cut on its expected frame; audio ends with a 1.06 s silent hold.

## Visual review
Good: nine distinct places, readable dragon with glowing eyes, live faces, story beats clear shot by shot, blue-sky
day act, warm night act, magenta dusk coda.
Weak: the belfry act repeats one front close-up of the narrator; many clock-face close-ups with nothing else in frame;
close-ups barely move.

## Why it fell below rain-liars (measured 82-84)
Camera and detail. See the five new lessons in `lab/lessons.md` (camera drift on close-ups, no flat prop filling the
frame, vary set-ups in one location, ~40 shots per minute, check sound names).
