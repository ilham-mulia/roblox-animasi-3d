"""Prints a project's words.json sentence by sentence: first word index, start time, words (with each index).
usage: .venv/Scripts/python scripts/list_sentences.py projects/<name>/words.json"""
import json, sys

W = json.load(open(sys.argv[1], encoding="utf-8-sig"))["words"]
line, start = [], 0
for i, w in enumerate(W):
    if not line:
        start = i
    line.append(f"{w['w']}[{i}]")
    if w["w"].rstrip('"”').endswith((".", "!", "?")):
        print(f"{start:3d} {W[start]['t']:6.2f}s | " + " ".join(line)); line = []
if line:
    print(f"{start:3d} {W[start]['t']:6.2f}s | " + " ".join(line))
print(f"end {W[-1].get('end', W[-1]['t']):.2f}s, {len(W)} words")
