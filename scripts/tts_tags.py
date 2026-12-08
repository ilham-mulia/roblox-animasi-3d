"""Turns the voice-over script with ElevenLabs audio tags into the clean script the pipeline uses.
usage: python tts_tags.py projects/<name>/script_tts.txt [--wpm 175]

Reads   script_tts.txt  the script as sent to the user: one sentence or beat per line, tags like [serious] [whispers] [pause]
Writes  script.txt      the same words without tags (what align.py, script_check.py and the captions use)
Prints  word count, estimated length, the tags used, and tags that are not in the common list (allowed: v3 tags are free-form)."""
import os, re, sys
from collections import Counter

TAG = re.compile(r"\[([^\[\]]+)\]")
COMMON = {
    # emotion / tone
    "serious", "casual", "tense", "sad", "sorrowful", "curious", "excited", "happy", "happily", "angry", "scared", "nervous",
    "worried", "mysterious", "calm", "dramatic", "sarcastic", "mischievously", "playful", "awe", "shocked", "surprised", "cold",
    # delivery
    "whispers", "whispering", "softly", "quietly", "shouts", "shouting", "faster", "rushed", "slowly", "drawn out", "emphasized",
    # pauses and non-verbal
    "pause", "short pause", "long pause", "sighs", "laughs", "chuckles", "gasps", "crying", "breathes", "exhales", "gulps",
}

args = sys.argv[1:]
wpm = 175.0
if "--wpm" in args:
    i = args.index("--wpm"); wpm = float(args[i + 1]); del args[i:i + 2]
if not args:
    sys.exit(__doc__)
src = args[0]
text = open(src, encoding="utf-8-sig").read().strip()

tags = [t.strip().lower() for t in TAG.findall(text)]
clean_lines = []
for line in text.splitlines():
    c = re.sub(r"\s{2,}", " ", TAG.sub(" ", line)).strip()
    c = re.sub(r"\s+([,.!?…])", r"\1", c)
    if c:
        clean_lines.append(c)
clean = "\n".join(clean_lines) + "\n"
out = os.path.join(os.path.dirname(src), "script.txt")
open(out, "w", encoding="utf-8").write(clean)

words = re.findall(r"[^\s]+", clean)
words = [w for w in words if re.search(r"\w", w)]
untagged = [l for l in text.splitlines() if l.strip() and not l.strip().startswith("[")]
pauses = sum(1 for t in tags if "pause" in t)
print(f"clean script -> {out}")
print(f"{len(words)} words, {len(clean_lines)} lines; about {len(words) / wpm * 60 + pauses * 0.6:.0f} s at {wpm:.0f} words/min with {pauses} pauses")
print("tags: " + ", ".join(f"[{t}] x{n}" for t, n in Counter(tags).most_common()))
odd = sorted({t for t in tags if t not in COMMON})
if odd:
    print("not in the common list (fine if intended; v3 reads tags freely): " + ", ".join(f"[{t}]" for t in odd))
if untagged:
    print(f"{len(untagged)} lines start without a tag (they keep the previous tone)")
