"""Finds and downloads public-domain (CC0) background music through the Openverse API and ranks it against the music
bed measured on the reference video: soft and melodic, no steady beat, little high-frequency energy, steady loudness,
no singing. Only the search words are sent.
usage: python music_fetch.py <out dir> [max candidates per query, default 4]
Writes <out>/<slug>.wav (stereo 48 kHz), <out>/<slug>_preview.mp3 (a 12 s excerpt from the middle),
<out>/credits.json and <out>/ranking.json (best first). You cannot hear them: the user picks."""
import sys, os, json, time, re, subprocess, urllib.request, urllib.parse
import numpy as np, imageio_ffmpeg

out = sys.argv[1]; per_q = int(sys.argv[2]) if len(sys.argv) > 2 else 4
os.makedirs(out, exist_ok=True); tmp = os.path.join(out, "_candidates"); os.makedirs(tmp, exist_ok=True)
UA = {"User-Agent": "music-fetch/1.0"}; FF = imageio_ffmpeg.get_ffmpeg_exe(); SR = 22050
QUERIES = ["calm piano", "gentle acoustic guitar", "soft ambient melody", "cheerful ukulele", "peaceful music box",
           "light happy background music", "relaxing marimba", "lofi chill instrumental",
           "happy piano", "acoustic guitar loop", "glockenspiel melody", "playful kids music", "cute game music", "whimsical"]
AVOID = ("vocal", "voice", "sing", "song with", "rap", "scream", "horror", "dark", "metal", "dubstep", "techno", "edm", "drum", "beat ", "noise", "sfx")


def get(url, binary=False):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        b = r.read(); return b if binary else json.loads(b)


def decode(path, sr=SR, ch=1):
    raw = subprocess.run([FF, "-v", "error", "-i", path, "-ac", str(ch), "-ar", str(sr), "-f", "s16le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def measure(x):
    """how close a track is to the reference bed: lower beat strength, lower high share, steadier level"""
    hop = SR // 20; fr = x[: len(x) // hop * hop].reshape(-1, hop)
    rms = np.sqrt((fr ** 2).mean(1)) + 1e-9
    spec = np.abs(np.fft.rfft(fr * np.hanning(hop), axis=1)); f = np.fft.rfftfreq(hop, 1 / SR)
    lo = spec[:, (f >= 20) & (f < 200)].sum(1); hi = spec[:, (f >= 5000) & (f < 11000)].sum(1); tot = spec.sum(1) + 1e-9
    on = np.maximum(0, np.diff(np.log(lo + 1e-6))); on = on - on.mean()
    ac = np.correlate(on, on, "full")[len(on) - 1:]; ac /= ac[0] + 1e-9
    lags = np.arange(len(ac)) * 0.05; rng = (lags > 0.3) & (lags < 1.5)
    beat = float(ac[rng].max()) if rng.any() else 0.0
    mid = rms[len(rms) // 6: len(rms) * 5 // 6]
    spread = float(np.std(20 * np.log10(mid)))
    silence = float((20 * np.log10(rms) < -45).mean())
    return {"beat": round(beat, 3), "high": round(float(np.median(hi / tot)), 3), "spread_db": round(spread, 1), "silence": round(silence, 3)}


cred_path = os.path.join(out, "credits.json")
credits = json.load(open(cred_path, encoding="utf-8")) if os.path.exists(cred_path) else {}
seen, rows = set(), []
for q in QUERIES:
    qs = urllib.parse.urlencode({"q": q, "license": "cc0", "page_size": 20})
    try:
        res = get("https://api.openverse.org/v1/audio/?" + qs).get("results", [])
    except Exception as e:
        print(f"[{q}] search failed: {e}"); continue
    time.sleep(1.2)
    took = 0
    for r in res:
        t = (r.get("title") or "").strip(); d = (r.get("duration") or 0) / 1000
        if not r.get("url") or r.get("license") != "cc0" or r["id"] in seen or not (25 <= d <= 400) or any(a in t.lower() for a in AVOID):
            continue
        seen.add(r["id"])
        slug = re.sub(r"[^a-z0-9]+", "_", t.lower()).strip("_")[:40] or r["id"][:8]
        f = os.path.join(tmp, f"{slug}.{(r.get('filetype') or 'mp3')[:4]}")
        try:
            open(f, "wb").write(get(r["url"], True)); x = decode(f)
        except Exception as e:
            print(f"  {t}: download failed ({e})"); continue
        time.sleep(0.6)
        if len(x) < SR * 20 or np.abs(x).max() < 0.05:
            continue
        m = measure(x)
        # distance to the reference bed (beat 0.15, high 0.05, spread small, no silence)
        score = 2.0 * max(0, m["beat"] - 0.15) + 4.0 * abs(m["high"] - 0.05) + 0.08 * m["spread_db"] + 3.0 * m["silence"]
        rows.append({"slug": slug, "title": t, "creator": r.get("creator"), "license": "CC0", "page": r.get("foreign_landing_url"),
                     "source": r.get("source"), "query": q, "duration": round(d, 1), "file": f, "score": round(score, 3), **m})
        print(f"[{q}] {t} ({d:.0f} s) score {score:.2f}  {m}")
        took += 1
        if took >= per_q:
            break

rows.sort(key=lambda r: r["score"])
keep = rows[:5]
for r in keep:
    wav = os.path.join(out, r["slug"] + ".wav"); mp3 = os.path.join(out, r["slug"] + "_preview.mp3")
    subprocess.run([FF, "-v", "error", "-y", "-i", r["file"], "-ac", "2", "-ar", "48000", wav], check=True)
    mid = max(0, r["duration"] / 2 - 6)
    subprocess.run([FF, "-v", "error", "-y", "-ss", str(mid), "-t", "12", "-i", r["file"], "-af", "afade=t=in:d=0.5,afade=t=out:st=11.3:d=0.7", "-ac", "2", "-b:a", "160k", mp3], check=True)
    r["wav"], r["preview"] = wav, mp3
    credits[r["slug"]] = {k: r[k] for k in ("title", "creator", "license", "page", "source")}
json.dump(credits, open(cred_path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
json.dump(rows, open(os.path.join(out, "ranking.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"\nkept {len(keep)} of {len(rows)} candidates (best first):")
for r in keep:
    print(f"  {r['slug']}: {r['title']} by {r['creator']} ({r['duration']} s) beat {r['beat']} high {r['high']} spread {r['spread_db']} dB")

