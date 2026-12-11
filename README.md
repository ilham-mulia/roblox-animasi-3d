# Roblox Animasi 3D

Studio untuk membuat video cerita pendek (TikTok / Reels / Shorts, portrait 9:16; render bawaan 720 x 1280, 60 fps) bergaya karakter balok ala Roblox, dengan kota 3D, satu kata teks di layar, dan potongan shot cepat. Semuanya dirender dari kode (Three.js + Remotion), tanpa generator gambar atau video AI.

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
- **Baru:** 20 warga, 20 karakter keren, 9 hewan, dunia hidup (kota, desa, pantai, gunung 5 cuaca, dalam rumah), 49 objek dunia, 18 monster bertekstur dan bergerak, monster raksasa pembawa kota: lihat [Bahan yang tersedia](ALUR.md#bahan-yang-tersedia)
- **Pratinjau gerak monster** 720p 60 fps (efek retakan tanah dan cipratan air, kamera lolos cek anti-slop): [video](examples/monster_hidup_720p60.mp4), [frame cek kamera](examples/camcheck_sheet.jpg)
- **Skill Claude** untuk menjalankan semuanya: [`skill/blocky-3d-story-video`](skill/blocky-3d-story-video)

## Alur

Langkah lengkap dari judul sampai paket TikTok, dengan perintah dan contoh di setiap tahap, ada di **[ALUR.md](ALUR.md)**. Penjelasan rinci tentang monster, cek kamera anti-slop, render 720p 60 fps, musik latar, dan semua bahan ada di **[PANDUAN.md](PANDUAN.md)**.

judul → naskah → suara → karakter → storyboard → **cek kamera anti-slop** → efek suara + musik latar → render 720p 60 fps → skor → pelajaran → TikTok

## Isi

| Folder | Isi |
|---|---|
| `src/` | engine: karakter, set, pencahayaan, efek, kamera, teks (Three.js di dalam Remotion) |
| `scripts/` | alat bantu: build video, storyboard, tata posisi lewat layar (`stage.py`), cek kamera (`camera_check.ts`), align suara, mix audio, cover, skor kualitas |
| `projects/` | satu folder per video: naskah, `words.json`, `cast.json`, generator shot (`make_story.py`) |
| `lab/` | pelajaran dari tiap video, laporan dan skor |
| `examples/` | cover, storyboard, video contoh berukuran kecil, lembar bahan, paket TikTok |
| `assets/sculta/` | sumber model 3D (objek dunia, hewan, monster) yang dibangun dengan sculta menjadi `public/models/*.glb` |
| `skill/` | skill Claude yang menjalankan seluruh alur |

## Cara pakai singkat

```
npm install
python -m venv .venv && .venv/Scripts/pip install -r requirements.txt

.venv/Scripts/python projects/kucing-walikota/make_story.py      # tulis story.json
npx tsx scripts/build-video.ts projects/kucing-walikota           # final.json + sounds.json
npx tsx scripts/camera_check.ts projects/kucing-walikota          # cek kamera anti-slop
npx remotion render src/index.ts Final out/kucing-walikota.mp4 --props=projects/kucing-walikota/final.json --gl=angle --crf=20 --concurrency=6 --timeout=240000
```

File suara (narasi dan efek suara) tidak ikut di repo ini; `sfx/credits.json` mencatat sumber rekaman CC0 yang dipakai, dan `sfx/usage.md` daftar suaranya. Font Poppins memakai lisensi OFL (`public/fonts/OFL-Poppins.txt`).
