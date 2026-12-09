# Roblox Animasi 3D

Studio untuk membuat video cerita pendek (TikTok / Reels / Shorts, 1080 x 1920) bergaya karakter balok ala Roblox, dengan kota 3D, satu kata teks di layar, dan potongan shot cepat. Semuanya dirender dari kode (Three.js + Remotion), tanpa generator gambar atau video AI.

## Contoh

| Monster Takut Pada Kucing | Kucing Adalah Wali Kota Di Sini | Naga Tidur Di Atas Menara Jam |
|---|---|---|
| ![cover monster](examples/kucing-monster_cover.jpg) | ![cover kucing](examples/kucing-walikota_cover.jpg) | ![cover naga](examples/naga-menara_cover.jpg) |
| [video 540p](examples/kucing-monster_540p.mp4) | [video 540p](examples/kucing-walikota_540p.mp4) | [video 540p](examples/naga-menara_540p.mp4) |

- Storyboard: [monster](examples/kucing-monster_storyboard.jpg), [kucing](examples/kucing-walikota_storyboard.jpg), [naga](examples/naga-menara_storyboard.jpg)
- Lembar karakter: [monster](examples/kucing-monster_karakter.jpg), [kucing](examples/kucing-walikota_karakter.jpg), [20 contoh karakter](examples/contoh_20_karakter.jpg)
- Video 10 detik tanpa narasi, **GLEK!**: [cover](examples/glek-10_cover.jpg), [frame](examples/glek-10_frames.jpg), [video 540p](examples/glek-10_540p.mp4)
- Bahan: [dunia dan set](examples/contoh_dunia.jpg), [kota modern](examples/contoh_kota.jpg), [12 contoh monster](examples/contoh_monster.jpg)
- Paket TikTok (caption dan hashtag): [`examples/tiktok/`](examples/tiktok/)

## Alur

Langkah lengkap dari judul sampai paket TikTok, dengan perintah dan contoh di setiap tahap, ada di **[ALUR.md](ALUR.md)**.

judul → naskah → suara → karakter → storyboard → efek suara → render → skor → pelajaran → TikTok

## Isi

| Folder | Isi |
|---|---|
| `src/` | engine: karakter, set, pencahayaan, efek, kamera, teks (Three.js di dalam Remotion) |
| `scripts/` | alat bantu: build video, storyboard, align suara, mix audio, cover, skor kualitas |
| `projects/` | satu folder per video: naskah, `words.json`, `cast.json`, generator shot (`make_story.py`) |
| `lab/` | pelajaran dari tiap video, laporan dan skor |
| `examples/` | cover, storyboard, video contoh berukuran kecil, lembar bahan, paket TikTok |

## Cara pakai singkat

```
npm install
python -m venv .venv && .venv/Scripts/pip install -r requirements.txt

.venv/Scripts/python projects/kucing-walikota/make_story.py      # tulis story.json
npx tsx scripts/build-video.ts projects/kucing-walikota           # final.json + sounds.json
npx remotion render src/index.ts Final out/kucing-walikota.mp4 --props=projects/kucing-walikota/final.json --gl=angle --crf=16 --concurrency=2 --timeout=180000
```

File suara (narasi dan efek suara) tidak ikut di repo ini; `sfx/credits.json` mencatat sumber rekaman CC0 yang dipakai, dan `sfx/usage.md` daftar suaranya. Font Poppins memakai lisensi OFL (`public/fonts/OFL-Poppins.txt`).
