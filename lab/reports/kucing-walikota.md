# kucing-walikota — "Kucing Adalah Wali Kota Di Sini"

Rendered 2026-12-08. 91 shots, 143.17 s (4295 frames), 360 words, Fajar voice. Render time about 19 min.

## Score
Final **71.7** (measured 71.6 x 0.7 + visual 72 x 0.3). Previous: naga-menara 68.1.

| Category | kucing | naga | Note |
|---|---|---|---|
| detail | 35 | 21 | market stalls, crowds and roof cats helped; ground and walls still plain |
| camera | 44 | 29 | sideways drift on close-ups helped; frame change median 1.98 vs 9.62 |
| colour | 77 | 77 | unchanged |
| pacing | 78 | 77 | 38 cuts/min vs 40 |
| narration | 80 | 72 | |
| arc | 81 | 86 | coda in late afternoon, question at dusk |
| captions | 93 | 94 | |
| sound | 99 | 98 | no synthesised pad (user asked), 160 placed sounds |

## Visual review (72)
- Good: Si Belang reads at once (calico, glowing eyes, open mouth on "ngeong"); the giant bird reads; the market is busy;
  the liftHigh / bow / bowSneeze clips read; the mass bow under the bird is the strongest beat.
- Weak: the wind-season sky texture is blotchy; a few close shots still have a body filling the foreground (police in
  the gutter shot, the wedding guests); many close-ups are still near-static; the wind act is long and samey in colour.

## What went wrong in production
- First storyboard pass: 25 of 91 shots blocked or wrong. Cameras inside houses (outer-grid houses sat on the south
  road), a parked car in Broto's path, crowds between camera and actor, a held kitten floating 2 studs above the hands,
  characters at a door seen only from behind. Three review rounds fixed them.
- The synthesised music pad was disliked by the user ("tuuu tuuu"): now `mix_audio.py --no-bed`.
- Four of nine downloaded sounds were wrong (a woman's scream for the bird, a faucet for the hose, indoor wind, a
  purring adult cat for the kitten). Fixed with `avoid` words and `--redo`.
