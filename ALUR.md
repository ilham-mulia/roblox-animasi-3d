# Alur Pembuatan Video

Penjelasan rinci tiap alat (stage.py, camera_check, monster, efek, render, musik) ada di [PANDUAN.md](PANDUAN.md).

Satu video dibuat dalam 10 tahap. Setiap tahap yang bertanda ✋ berhenti dulu sampai disetujui, baru lanjut ke tahap berikutnya. Contoh di setiap tahap diambil dari video **Monster Takut Pada Kucing** (`projects/kucing-monster`).

```mermaid
flowchart TD
    A[1. Judul ✋] --> B[2. Naskah + tag ElevenLabs ✋]
    B --> C[3. Rekam suara ✋]
    C --> D[4. Lembar karakter ✋]
    D --> E[5. Beat dan storyboard ✋]
    E --> K[5b. Cek kamera anti-slop: stage.py + camera_check]
    K -->|ada CHECK| E
    K -->|semua bersih| F[6. Efek suara, musik, file proyek ✋]
    F --> G[7. Render MP4]
    G --> H[8. Skor kualitas]
    H --> I[9. Catat pelajaran]
    I --> J[10. Paket TikTok]
    I -. pelajaran dipakai di video berikutnya .-> A
```

## Ringkasan

| # | Tahap | Hasil | Contoh di repo |
|---|---|---|---|
| 1 | Judul | 10 ide judul, pilih satu | "Monster Takut Pada Kucing 🐈" |
| 2 | Naskah | naskah bertag untuk ElevenLabs | [`script_tts.txt`](projects/kucing-monster/script_tts.txt), [`script.txt`](projects/kucing-monster/script.txt) |
| 3 | Suara | rekaman + waktu tiap kata | [`words.json`](projects/kucing-monster/words.json) |
| 4 | Karakter | `cast.json` + lembar karakter | [`cast.json`](projects/kucing-monster/cast.json), [lembar karakter](examples/kucing-monster_karakter.jpg) |
| 5 | Storyboard | tabel beat + satu frame per shot | [`beats.md`](projects/kucing-monster/beats.md), [storyboard](examples/kucing-monster_storyboard.jpg) |
| 6 | File proyek | efek suara + audio campuran | [`sounds.json`](projects/kucing-monster/sounds.json), [`sfx_wanted.json`](projects/kucing-monster/sfx_wanted.json) |
| 5b | Cek kamera | setiap shot lolos `camera_check` | [contoh laporan](#5b-cek-kamera-anti-slop) |
| 7 | Render | MP4 720 x 1280, 60 fps (bawaan) | [video 540p](examples/kucing-monster_540p.mp4), [pratinjau monster 720p60](examples/monster_hidup_720p60.mp4) |
| 8 | Skor | nilai dibanding video target | [`lab/scores.csv`](lab/scores.csv) |
| 9 | Pelajaran | laporan + `lessons.md` | [`lab/reports/kucing-monster.md`](lab/reports/kucing-monster.md), [`lab/lessons.md`](lab/lessons.md) |
| 10 | TikTok | cover, caption, 3 hashtag | [cover](examples/kucing-monster_cover.jpg), [teks](examples/tiktok/kucing-monster_tiktok.txt) |

---

## 1. Judul ✋
Buat 10 judul. Setiap judul menyatakan **aturan dunia** sebagai fakta atau peringatan, panjangnya 3 sampai 6 kata, dan diakhiri satu emoji. Setiap ide harus punya:
- **aturan** (cukup satu kalimat pendek, muat di papan pengumuman),
- **akibat** bagi pelanggar, biasanya dari monster, ditunjukkan tanpa darah,
- **narator**, yaitu anak dengan kekurangan yang nanti justru menyelamatkan semua orang,
- **set** yang dipakai.

> Contoh: **Monster Takut Pada Kucing 🐈**
> Aturan: keluar malam wajib gendong kucing. Akibat: pelanggar diambil tangan panjang dari balik pagar, yang tersisa hanya HP-nya. Narator: "Anak Kolong" yang hafal semua kucing di kota.

## 2. Naskah ✋
Naskah dunia panjangnya sekitar 370 sampai 435 kata (±2 menit) dan mengikuti 12 bagian cerita: premis, cara kerja dunia, aturan, detail aneh, narator, ejekan, pesan keluarga, titik balik, semua gagal, pembalikan makna, aksi, dan penutup. Tag ElevenLabs (`[serious]`, `[whispers]`, `[tense]`, `[pause]`) ditulis langsung di naskah.

```
.venv/Scripts/python scripts/tts_tags.py projects/<nama>/script_tts.txt      # bikin script.txt tanpa tag
.venv/Scripts/python scripts/script_check.py projects/<nama>/script.txt      # cek angka dan kemiripan
```

Contoh baris dari [`script_tts.txt`](projects/kucing-monster/script_tts.txt):
```
[serious] Di kota ini, monster takut sama kucing.
[whispers] Aturannya cuma satu. Keluar malam, wajib gendong kucing.
[softly] Nenek selalu bilang satu hal.
```

## 3. Rekam suara ✋
Rekam naskah di ElevenLabs atau pakai suara sendiri, lalu simpan sebagai `projects/<nama>/audio/narration.wav`.

```
.venv/Scripts/python scripts/align.py projects/<nama>/audio/narration.wav projects/<nama>/script.txt projects/<nama>/words.json
.venv/Scripts/python scripts/voice_check.py projects/<nama>/audio/narration.wav projects/<nama>/words.json
```
`align.py` mencatat waktu setiap kata dengan faster-whisper (bahasa diambil dari `lab/config.json`). `voice_check.py` mengecek kecepatan bicara (target ±188 kata per menit), panjang jeda, dan suara pecah. Kalau jedanya terlalu panjang, pakai `scripts/tighten_pauses.py`.

## 4. Lembar karakter ✋
Tulis `cast.json` (kulit, rambut, baju, celana, sepatu), lalu render lembar karakter dan lembar ekspresi wajah.

```
npx tsx scripts/sheet-props.ts projects/<nama> sheet.cast
npx remotion still src/index.ts CastSheet out/<nama>_cast.png --props=projects/<nama>/sheet.json --gl=angle
npx tsx scripts/sheet-props.ts projects/<nama> sheet.faces
npx remotion still src/index.ts FaceSheet out/<nama>_faces.png --props=projects/<nama>/sheet.json --gl=angle
```

| Lembar karakter | 20 contoh karakter |
|---|---|
| ![karakter](examples/kucing-monster_karakter.jpg) | ![20 karakter](examples/contoh_20_karakter.jpg) |

## 5. Beat dan storyboard ✋
Shot ditulis lewat generator `make_story.py`, yang menghasilkan `story.json`. Hampir setiap kalimat mendapat shot baru, kamera selalu bergerak pelan (push-in), wajah karakter hidup, dan karakter yang berjalan benar-benar berpindah tempat.

```
.venv/Scripts/python projects/<nama>/make_story.py
npx tsx scripts/build-video.ts projects/<nama>
npx tsx scripts/storyboard.ts projects/<nama>
npx remotion render src/index.ts Final out/<nama>_board --props=projects/<nama>/storyboard.json --sequence --image-format=jpeg --gl=angle --concurrency=1 --timeout=180000
.venv/Scripts/python scripts/board_sheet.py projects/<nama> out/<nama>_board out/<nama>_storyboard.jpg
```

Contoh baris dari [`beats.md`](projects/kucing-monster/beats.md) (85 shot, 151 detik):

| # | Mulai | Kata | Siapa | Kamera | Suara |
|---|---|---|---|---|---|
| 6 | 11.63 | Aturannya cuma satu. | — | close-up, push-in 35 % | riser_fear, crickets |
| 11 | 22.27 | Sebuah tangan panjang keluar | bimo [smug → blank] | medium, push-in 15 % | riser_fear |
| 12 | 23.97 | dari balik pagar. | bimo [hollowShock → scream] | close-up, shake | — |

![storyboard](examples/kucing-monster_storyboard.jpg)

## 5b. Cek kamera anti-slop
Aturan pemilik studio: tidak boleh ada shot "slop", yaitu orang terpotong, saling menutupi, terlalu kecil atau dekat, kamera diam, atau kota yang kosong.

**Tata posisi lewat layar, jangan menebak koordinat.** Di `make_story.py`:
```python
sys.path.insert(0, "scripts"); from stage import run_at, stand_at, screen, clean
c = move([4, 2.2, 62], [70, 45, -150], [2, 2.2, 56], [72, 56, -160], 60)   # kamera setinggi mata
run_at(A, "paktani", c, (0.25, 26), (0.2, 15))      # lari: 25 % dari kiri & 26 stud -> 20 % & 15 stud
stand_at(A, "nelayan", c, (0.76, 13), yaw=200, face="hollowShock", clip="pointUp")
```
`stage.py` menolak posisi yang membuat kepala keluar dari area aman (12-88 % lebar, 20-66 % tinggi), memenuhi layar lebih dari 70 %, atau menutupi tokoh lain. Pesan galatnya menyebut apa yang harus diubah.

**Lalu cek semua shot:**
```
npx tsx scripts/camera_check.ts projects/<nama>
```
Mesin merender tiap shot di 15 %, 50 % dan 85 % durasinya, lalu melapor:

```
CHECK 04 Ikan raksasa dari laut
        BLOCKED animal:ikan_raksasa by actor:nelayan x24 (63 % of 38 points hidden)  (frames 52)
        CLUTTER model:kelapa+... covers 13 % in front  (frames 52)
OK    05 Hiu biru di dermaga
...
12/12 shots clean; frames in out/<nama>_camcheck
```
Perbaiki sampai semuanya `OK`, lalu lihat sendiri frame di `out/<nama>_camcheck/`. Tempat terbuka (kota, desa, pantai, sawah) harus ada orangnya. Kalau ceritanya memang sepi, beri `"empty": true` pada shot itu.

Animasi mengikuti prinsip film animasi besar:
- antisipasi sebelum gerakan besar (monster menarik kepala sebelum mengaum);
- overshoot lalu mengendap (monster yang keluar dari tanah naik melewati tinggi akhirnya lalu turun sedikit);
- follow-through (terjangan merambat dari badan ke kepala);
- kamera selalu `easeInOutSine`.

![cek kamera](examples/camcheck_sheet.jpg)

## 6. Efek suara, musik, file proyek ✋
Efek suara diambil dari `sfx/` (daftarnya ada di [`sfx/usage.md`](sfx/usage.md)). Suara yang belum ada ditulis di `sfx_wanted.json`, lalu diunduh dari sumber CC0 **setelah disetujui**.

```
.venv/Scripts/python scripts/sfx_fetch.py projects/<nama>/sfx_wanted.json sfx
.venv/Scripts/python scripts/mix_audio.py projects/<nama>/audio/narration.wav projects/<nama>/words.json public/audio/<nama>.wav --sounds projects/<nama>/sounds.json --sfx-dir sfx [--music music.wav]
```
**Musik latar bawaan:** lagu pilihan pemilik studio (`music/bg_default.wav`) otomatis dipasang pelan di setiap video, 16 dB di bawah suara narator (diatur di `lab/config.json` bagian "music"). File musik tidak ikut di repo. Di laptop baru, taruh lagunya di `music/bg_default.wav`:
```
ffmpeg -i lagu.mp3 -ac 1 -ar 48000 music/bg_default.wav
```
Untuk musik lain di satu video, tambahkan `--music file.wav`. Hak pakai musik dicek sendiri oleh pemilik video.

## 7. Render
**Bawaan: 720 x 1280, 60 fps** (`lab/config.json` bagian "render"). Waktu cerita tetap dihitung 30 fps; setiap frame keluaran digambar tepat di waktu setengah-frame-nya, jadi gerakannya halus dan tidak melambat. Kalau perlu versi 1080p, isi `"render": {"width": 1080}` di story. Kecepatannya di laptop ini (14 core, `--concurrency=6`): video 42 detik di 720p 60 fps (2.522 frame) selesai dalam ±3,5 menit, jadi kira-kira **5 menit per menit video**. Video yang lebih dari 1 menit dirender per bagian supaya kalau gagal, cukup bagian itu yang diulang. **Jangan sleep atau hibernate laptop saat render.**

```
npx remotion render src/index.ts Final out/<nama>.mp4 --props=projects/<nama>/final.json --gl=angle --crf=20 --concurrency=6 --timeout=240000
bash scripts/render_parts.sh <nama> 4        # versi per bagian
```

## 8. Skor kualitas
Video dinilai dari 8 kategori: warna, detail, tempo, kamera, teks, suara, narasi, dan alur. Nilai akhir = 70 % angka terukur + 30 % penilaian visual. Target nilainya 85.

```
.venv/Scripts/python scripts/qa_score.py score out/<nama>.mp4 lab/target/profile.json out/<nama>_qa
.venv/Scripts/python scripts/qa_score.py log out/<nama>_qa/report.json lab --name <nama> --visual <nilai visual>
```

| Video | Skor akhir | Kategori terlemah |
|---|---|---|
| naga-menara | 68.1 | detail 21, kamera 29 |
| kucing-walikota | 71.7 | detail 35, kamera 44 |
| kucing-monster | 68.2 | kamera 42, detail 56 |

## 9. Catat pelajaran
Laporan disimpan di `lab/reports/<nama>.md`, lalu pelajarannya ditambahkan ke [`lab/lessons.md`](lab/lessons.md). File ini dibaca di awal setiap video berikutnya, jadi kualitas video naik sedikit demi sedikit.

## 10. Paket TikTok
- **Cover** 1080 x 1920: frame dirender dua kali lebih besar, ditambah judul pendek dengan 1 atau 2 kata kunci berwarna kuning (`scripts/thumbnail.py`).
- **Caption** maksimal ±150 karakter, berisi hook atau pertanyaan terbuka, tanpa spoiler.
- **Tepat 3 hashtag.**

Contoh ([`kucing-monster_tiktok.txt`](examples/tiktok/kucing-monster_tiktok.txt)):
```
Di kota ini, keluar malam wajib gendong kucing. Tapi kucing ke-101 itu... kok nggak pernah kedip? 🐈
#ceritahoror #kucing #robloxindonesia
```

---

## Versi singkat: video 10 detik tanpa narasi
Contoh **GLEK!** (`projects/glek-10`) terdiri dari 6 shot, hanya efek suara, dan satu kata di layar. Tahap 2 sampai 3 dilewati. Langsung ke karakter, storyboard, render, lalu cover.

| Frame | Cover | Video |
|---|---|---|
| ![frame glek](examples/glek-10_frames.jpg) | ![cover glek](examples/glek-10_cover.jpg) | [video 540p](examples/glek-10_540p.mp4) |

## Bahan yang tersedia
Semua karakter, map, hewan dan monster ada di repo ini dan di skill (`skill/blocky-3d-story-video/references/catalogue.md`).

| 20 warga (profesi) | 20 karakter keren | 9 hewan |
|---|---|---|
| ![warga](examples/warga_20.jpg) | ![karakter](examples/karakter_keren_20.jpg) | ![hewan](examples/hewan_9.jpg) |
| `projects/warga/cast.json` | `projects/karakter-keren/cast.json` | efek `animal` |

| Dunia hidup: kota, desa, pantai, gunung 5 cuaca, dalam rumah | 49 objek dunia |
|---|---|
| ![dunia hidup](examples/dunia_hidup.jpg) | ![objek](examples/world_objs.jpg) |
| `projects/dunia-hidup/worlds.py` | `assets/sculta/make_world.py` |

| 18 monster v3 (kulit bertekstur, bergerak) | Monster raksasa pembawa kota | Monster di dunia |
|---|---|---|
| ![monster v3](examples/monster_kartu.jpg) | ![raksasa](examples/monster_raksasa.jpg) | ![monster dunia](examples/monster_dunia.jpg) |
| `assets/sculta/make_monsters.py`, `projects/monster-kartu` | `projects/monster-raksasa` | `projects/monster-dunia` |

Pratinjau gerak monster (12 adegan, efek retakan tanah dan cipratan air, 720p 60 fps): [video](examples/monster_hidup_720p60.mp4), proyek `projects/monster-hidup`.

| Dunia dan set lama | Kota modern | 12 monster dari props |
|---|---|---|
| ![dunia](examples/contoh_dunia.jpg) | ![kota](examples/contoh_kota.jpg) | ![monster](examples/contoh_monster.jpg) |

## Skill Claude
Folder [`skill/blocky-3d-story-video`](skill/blocky-3d-story-video) berisi skill yang menjalankan alur ini: `SKILL.md`, katalog, panduan gaya, aturan anti-slop, dan contoh. Studio ini sendiri adalah templatenya. Untuk memasang di komputer baru, salin folder itu ke `~/.claude/skills/`. Lalu salin isi repo ini ke folder `template/` di dalamnya, atau biarkan skill memakai studio ini langsung.

## Setup di laptop baru
```
npm install
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
```
Untuk membuat model 3D baru (monster, objek): `cd tools/sculta && npm ci`.

Yang perlu dipasang: Node.js 18 ke atas, Python 3.10 ke atas, FFmpeg, Git, dan Microsoft Visual C++ Runtime (dibutuhkan `faster-whisper`). Render pertama akan mengunduh headless browser (±130 MB).
