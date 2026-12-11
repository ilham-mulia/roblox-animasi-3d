# Voice-over script with ElevenLabs tags, and the TikTok package

## 1. The script the user receives (stage 2)
The user makes the voice-over in ElevenLabs (v3), so the script you send carries **audio tags** in square brackets. Write it in the user's language (Indonesian by default, casual spoken style: "nggak", "bareng", "doang") unless they ask otherwise.

Two files per project:
- `projects/<name>/script_tts.txt`: the script **with tags**, the one you show the user to paste into ElevenLabs.
- `projects/<name>/script.txt`: the same words **without tags**, used by the checker, the aligner and the captions. Never write it by hand: make it with
  ```
  .venv/Scripts/python scripts/tts_tags.py projects/<name>/script_tts.txt
  ```
  It prints the word count, an estimated length, the tags used and any unusual tags.

### How to tag (the user's own format)
```
[serious] Di kota ini, matahari nggak pernah terbenam.
Panasnya bisa nembus atap, tembok, apa pun.
[whispers] Jangan pernah keluar dari bayangan.
[serious] Bayangan siapa? [pause] Bayangan dia.
[tense] Sampai suatu pagi… [pause] makhluk itu bergerak.
[curious] Kalau kamu jadi Leo… [pause] kamu bakal keluar dari bayangan itu, nggak?
```
- One sentence or beat per line. A tag at the start of a line sets the tone until the next tag. `[pause]` goes inside a line, where the beat needs a breath before a reveal.
- Tags the user uses: `[serious]` (the default narration), `[casual]` (everyday set-up, family), `[tense]` (danger building), `[whispers]` (the horrifying detail, the rule), `[softly]` (dialogue of a loved one), `[sad]` (loss), `[faster]` (escalation, lists of disasters), `[curious]` (the closing question), `[pause]`.
- Also understood by v3: `[excited]`, `[angry]`, `[scared]`, `[nervous]`, `[sighs]`, `[gasps]`, `[laughs]`, `[crying]`, `[shouts]`, `[sarcastic]`, `[mischievously]`, `[short pause]`, `[long pause]`, `[rushed]`, `[drawn out]`. v3 reads tags freely, so a clear descriptive word works too.
- Change the tag when the emotion changes, not on every line: about one tag per 2 to 3 lines, more in the climax. Put `[whispers]` on the single most shocking detail of each act, not on whole paragraphs.
- Pauses from punctuation also work: an ellipsis (`…`) slows down, a full stop and a new line give a beat. Put `[pause]` right before a pay-off line (a death, a reveal, the twist).
- **End on an open question to the viewer**, tagged `[curious]`, after the coda's callback line: it drives comments. The user's rule: **never a yes/no question and never a choice between two options** ("kamu bakal keluar, nggak?", "pilih A atau B?"). Ask something every viewer answers differently: what, which, who, how, why. For example: "Hal paling receh apa yang pasti bikin kamu ketawa, walau lagi dilarang?", "Kalau satu kenangan boleh kamu lepas ke langit, kenangan apa?", "Siapa orang pertama yang bakal kamu cari?" Tie it to the story's rule so the answers stay on topic. Suggest the question together with the title in stage 1.

### Language
The aligner must know the narration's language: `"language"` in `lab/config.json` (`"id"` for Indonesian, `"en"` for English), or `--lang` on `align.py`. The ranges in `script_check.py` and the 188 words per minute pace target were measured on English samples. For an Indonesian script, use them as a guide for the story's structure (parts, plants and pay-offs, sentence length) and not as hard limits on word counts. The copy check still applies. Measure the user's ElevenLabs pace on the first video and write it into `lab/lessons.md`.

## 2. The TikTok package (stage 10, after the render and the quality review)
Send the user three things with the MP4:

### Cover (thumbnail), 1080 x 1920
1. Choose the frame: the monster or threat big and readable, a face reacting, or the most striking image of the story. It should not spoil the ending. Good choices: the creature towering over the town, the rule ("the white line"), a hero in danger.
2. Render it at double size and make the cover:
   ```
   npx remotion still src/index.ts Final out/<name>_cover_frame.png --props=projects/<name>/final.json --frame=<n> --scale=2 --gl=angle
   .venv/Scripts/python scripts/thumbnail.py out/<name>_cover_frame.png "<TITLE with *key word*>" out/<name>_cover.jpg [--sub "Part 1"] [--focus 0.5] [--y 0.16]
   ```
3. The title: 2 to 6 words in capitals, a hook rather than a summary ("JANGAN PERNAH KELUAR DARI *BAYANGAN*", "KOTA INI *NGGAK PERNAH* MALAM"). Put one or two key words in stars to draw them yellow. The title sits in the upper part, clear of TikTok's buttons on the right and its caption at the bottom. If it covers the subject's face, move it with `--y` (0.08 to 0.5) or choose a frame with the subject lower.
4. Look at the cover before sending it.

### Caption
One or two short lines, at most about 150 characters, in the video's language. Make it a hook or a question, not a summary, and do not give away the ending. For example: "Satu langkah keluar dari bayangan = jadi abu. Kamu bakal ngapain? 😶". At most one emoji.

### Hashtags: exactly 3
1. The format or genre: `#ceritahoror`, `#animasi3d`, `#ceritafiksi`.
2. The theme of this video: `#makhlukraksasa`, `#kotaaneh`, `#apocalypse`.
3. The style or community: `#robloxstory`, `#robloxindonesia`, `#ceritaroblox`.
Pick tags that fit the video. No unrelated trending tags, and no more than three.

Write all three into `out/<name>_tiktok.txt`, with the cover's file name, the caption and the hashtags line, and send the user the cover image and the text in chat.
