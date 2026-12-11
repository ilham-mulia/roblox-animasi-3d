# Panduan Lengkap: Monster v3, Cek Kamera Anti-Slop, Render 720p 60 fps

Dokumen ini menjelaskan secara rinci semua yang ditambahkan di pembaruan ini: cara kerjanya, cara memakainya, dan cara memperbaiki masalah yang paling sering muncul. Langkah dasar dari judul sampai paket TikTok ada di [ALUR.md](ALUR.md); dokumen ini adalah pelengkapnya.

**Daftar isi**
1. [Aturan tetap studio](#1-aturan-tetap-studio)
2. [Alur kerja lengkap satu video](#2-alur-kerja-lengkap-satu-video)
3. [Musik latar bawaan](#3-musik-latar-bawaan)
4. [Render 720p 60 fps](#4-render-720p-60-fps)
5. [Menata posisi tokoh: `stage.py`](#5-menata-posisi-tokoh-stagepy)
6. [Cek kamera: `camera_check.ts`](#6-cek-kamera-camera_checkts)
7. [Aturan kamera dan komposisi 9:16](#7-aturan-kamera-dan-komposisi-916)
8. [Animasi gaya studio](#8-animasi-gaya-studio)
9. [Monster v3](#9-monster-v3)
10. [Efek `burst`: retakan tanah dan cipratan air](#10-efek-burst-retakan-tanah-dan-cipratan-air)
11. [Karakter, hewan, dan dunia](#11-karakter-hewan-dan-dunia)
12. [Contoh lengkap: proyek `monster-hidup`](#12-contoh-lengkap-proyek-monster-hidup)
13. [Skill Claude](#13-skill-claude)
14. [Setup di laptop baru](#14-setup-di-laptop-baru)
15. [Masalah yang sering muncul](#15-masalah-yang-sering-muncul)

---

## 1. Aturan tetap studio

Semua aturan ini berlaku di **setiap** video, kecuali pemilik studio memintanya lain untuk video tertentu.

| # | Aturan | Di mana diatur |
|---|---|---|
| 1 | Lagu pilihan pemilik studio jadi musik latar, pelan di bawah suara narator | `lab/config.json` → `"music"` |
| 2 | Tidak boleh ada shot "slop": tokoh terpotong, saling menutupi, terlalu kecil atau dekat, kamera diam | `scripts/stage.py`, `scripts/camera_check.ts` |
| 3 | Hasil dicek sendiri (frame dilihat) sebelum dikirim | tahap 5b di [ALUR.md](ALUR.md) |
| 4 | Render 720 x 1280, 60 fps, cepat | `lab/config.json` → `"render"` |
| 5 | Tempat terbuka (kota, desa, pantai, sawah) selalu ada penghuninya, kecuali ceritanya memang sepi | cek `EMPTY` di `camera_check.ts` |
| 6 | Animasi mengikuti prinsip film animasi besar: antisipasi, overshoot, follow-through, easing | efek `animal`, kamera `easeInOutSine` |
| 7 | Hewan hidup diselipkan di sudut setiap cerita | efek `animal` |
| 8 | Semua desain orisinal, tidak meniru game, film, atau tokoh yang sudah ada | — |

---

## 2. Alur kerja lengkap satu video

```mermaid
flowchart TD
    A[Judul ✋] --> B[Naskah + tag ElevenLabs ✋]
    B --> C[Rekam suara ✋]
    C --> D[Lembar karakter ✋]
    D --> E[make_story.py: shot ditata dengan stage.py]
    E --> F[build-video.ts]
    F --> G{camera_check.ts}
    G -->|ada CHECK| E
    G -->|N/N shots clean| H[Lihat frame cek sendiri]
    H --> I[Storyboard ✋]
    I --> J[Efek suara + musik latar otomatis ✋]
    J --> K[Render 720p 60 fps]
    K --> L[Skor + pelajaran]
    L --> M[Paket TikTok]
```

Perintah berurutan, dari folder studio:

```powershell
# 1. tulis story.json dari generator
.venv/Scripts/python projects/<nama>/make_story.py

# 2. hitung waktu, tulis final.json (sudah 720p 60 fps) dan sounds.json
npx tsx scripts/build-video.ts projects/<nama>

# 3. cek kamera; ulangi langkah 1-3 sampai semua shot "OK"
npx tsx scripts/camera_check.ts projects/<nama>

# 4. campur audio (musik latar dipasang otomatis)
.venv/Scripts/python scripts/mix_audio.py projects/<nama>/audio/narration.wav projects/<nama>/words.json public/audio/<nama>.wav --sounds projects/<nama>/sounds.json --sfx-dir sfx

# 5. render
npx remotion render src/index.ts Final out/<nama>.mp4 --props=projects/<nama>/final.json --gl=angle --crf=20 --concurrency=6 --timeout=240000
```

Video lebih dari satu menit sebaiknya dirender per bagian, supaya kalau gagal cukup bagian itu yang diulang:

```powershell
bash scripts/render_parts.sh <nama> 4
```

---

## 3. Musik latar bawaan

`scripts/mix_audio.py` membaca bagian ini di `lab/config.json`:

```json
"music": {
  "default": "music/bg_default.wav",
  "bed_db": 16
}
```

- Kalau perintah mix **tidak** diberi `--music`, file `music/bg_default.wav` otomatis dipakai. Lagu diulang atau dipotong sesuai panjang video dan diletakkan **16 dB di bawah suara narator**, jadi terdengar pelan dan tidak menutupi narasi.
- Kalau satu video butuh lagu lain, tambahkan `--music file.wav`.
- Kalau satu video tidak boleh pakai musik, tambahkan `--no-bed`.
- Untuk video tanpa narasi, lagu tetap dipasang pada level yang sama.
- **Folder `music/` tidak ikut di Git.** Lagu tetap ada di laptop dan tidak dipublikasikan di repo publik. Hak pakai lagu di video yang diunggah dicek sendiri oleh pemilik video.

Memasang lagu di laptop baru:

```powershell
ffmpeg -i lagu.mp3 -ac 1 -ar 48000 music/bg_default.wav
```

Kalau hanya ingin mengganti musik video yang sudah jadi, tidak perlu render ulang: campur ulang audionya lalu tempelkan.

```powershell
ffmpeg -i out/<nama>.mp4 -i public/audio/<nama>.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k out/<nama>_musik.mp4
```

---

## 4. Render 720p 60 fps

### Pengaturan

```json
"render": { "width": 720, "fps": 60, "supersample": 1.5 }
```

| Kunci | Arti |
|---|---|
| `width` | lebar video keluaran. Tinggi mengikuti rasio cerita (9:16 → 1280) |
| `fps` | frame per detik keluaran |
| `supersample` | gambar dirender 1,5 kali lebih besar lalu diperkecil, supaya tepi halus tanpa anti-aliasing mahal |

Satu story bisa menimpa pengaturan ini, misalnya untuk versi 1080p:

```json
{ "render": { "width": 1080 } }
```

### Cara kerja 60 fps

Semua waktu cerita (`f0`, `f1`, `path`, `shake`, kata-kata narasi) **tetap dihitung dalam 30 fps**, jadi generator dan story lama tidak perlu diubah. Saat render 60 fps, setiap frame keluaran digambar tepat di waktu setengah-frame-nya (`CanvasHost.tsx`: `frame = useCurrentFrame() * 30 / fps`). Hasilnya gerakan dua kali lebih halus dengan kecepatan yang tetap sama.

`build-video.ts` menulis `outFps` dan `scale` ke `final.json`, lalu mencetak:

```
render: 720 x 1280 at 60 fps, supersample 1.5
```

### Kecepatan

Diukur di laptop 14 core dengan `--concurrency=6`:

| Video | Frame | Waktu render |
|---|---|---|
| 42 detik, 12 shot, 720p 60 fps | 2.522 | ±3,5 menit |

Patokannya **±5 menit per menit video**. Jangan sleep atau hibernate laptop saat render.

| Kalau | Lakukan |
|---|---|
| Render terlalu lambat | turunkan `supersample` ke 1.25, atau naikkan `--concurrency` ke 8 |
| Muncul galat timeout | naikkan `--timeout`, atau turunkan `--concurrency` |
| File terlalu besar | naikkan `--crf` (20 → 23) |

---

## 5. Menata posisi tokoh: `stage.py`

Masalah lama: koordinat dunia ditebak, sehingga tokoh sering terpotong, terlalu dekat lensa, atau berdiri tepat di depan monster. `stage.py` membalik caranya: **kamu menentukan di mana tokoh tampak di layar dan seberapa jauh dari kamera**, lalu skrip menghitung titik di tanahnya.

### Fungsi

| Fungsi | Kegunaan |
|---|---|
| `stand_at(A, ch, camera, (sx, jarak), yaw, face, clip)` | tokoh berdiri sepanjang shot |
| `run_at(A, ch, camera, (sx0, jarak0), (sx1, jarak1), face)` | tokoh berlari dari posisi awal (key kamera pertama) ke posisi akhir (key terakhir) |
| `at(camera, sx, jarak, key=0)` | titik tanah `[x, z]` untuk posisi layar dan jarak itu |
| `screen(camera, p, key=0)` | kebalikannya: posisi layar `(sx, sy)` dari titik dunia `p`. Berguna untuk tahu di mana monster tampak |
| `clean(camera)` | hapus catatan posisi sebelum kamera masuk ke story (sudah dipanggil otomatis di helper `S()`) |

- `sx` dihitung 0 dari kiri sampai 1 di kanan.
- `jarak` dalam stud, diukur mendatar dari kamera.

### Contoh

```python
import sys; sys.path.insert(0, "scripts")
from stage import run_at, stand_at, screen, clean

c = move([4, 2.2, 62], [70, 45, -150], [2, 2.2, 56], [72, 56, -160], 60)   # kamera setinggi mata
run_at(A, "paktani", c, (0.25, 26), (0.20, 15))      # lari dari 25 % kiri & 26 stud ke 20 % & 15 stud
stand_at(A, "nelayan", c, (0.78, 22), yaw=200, face="hollowShock", clip="pointUp")
```

### Yang dicek otomatis (galat langsung muncul saat generator jalan)

| Cek | Batas | Pesan kalau gagal |
|---|---|---|
| Kepala di area aman, mendatar | 12–88 % lebar layar | kepala keluar kiri atau kanan |
| Kepala di area aman, tegak | 20–66 % tinggi layar | kepala terlalu tinggi atau masuk area teks |
| Tinggi tubuh | maksimal 70 % tinggi layar | terlalu dekat kamera |
| Saling menutupi | lebar tokoh ±2,6 stud | tokoh A menutupi tokoh B |

Semua cek ini berlaku di key pertama **dan** terakhir, jadi tokoh yang berlari juga diperiksa di posisi akhirnya.

### Patokan jarak di frame 9:16 (lensa fov 48–60)

| Jarak | Kesan di layar |
|---|---|
| 8–10 stud | close-up setengah badan, hanya untuk satu tokoh |
| 12–15 stud | tokoh selebar ±40 % frame; maksimal dua tokoh berdampingan |
| 18–26 stud | tokoh utuh, cocok untuk pelarian di depan monster |
| 30+ stud | figuran, kerumunan |

Untuk dua tokoh atau lebih, **susun bertingkat ke belakang** (misalnya 15 dan 24 stud), jangan sejajar di jarak yang sama.

---

## 6. Cek kamera: `camera_check.ts`

```powershell
npx tsx scripts/camera_check.ts projects/<nama>
```

### Cara kerja

1. Membuat `projects/<nama>/check_cam.json`. Setiap shot dipecah jadi tiga gambar diam di **15 %, 50 %, dan 85 %** durasinya, dengan lebar 360 px supaya cepat.
2. Merender semuanya dengan mesin yang sama dengan video asli, lalu mengukur setiap tokoh dan monster di dalam mesin 3D: kotak yang benar-benar terlihat, dan sinar dari kamera ke titik-titik di tubuhnya.
3. Mencetak `OK` atau `CHECK` per shot, lalu menyimpan gambar di `out/<nama>_camcheck/`.
4. Keluar dengan kode 1 kalau ada masalah, jadi bisa dipakai sebagai penjaga otomatis.

Untuk 12 shot butuh sekitar 30 detik. Tambahkan `CAMCHECK_VERBOSE=1` untuk melihat ukuran setiap subjek.

### Contoh keluaran

```
OK    01 Cacing raksasa menembus tanah
CHECK 06 Megalodon lewat
        UPSTAGED: actor:nelayan looks bigger than the monster (46 % vs 25 % of the frame height)  (frames 16)
CHECK 12 Genderuwo dan jangkung
        BLOCKED animal:mata by animal:genderuwo x30, animal:jangkung x15 (58 % of 78 points hidden)  (frames 16)
10/12 shots clean; frames in out\monster-hidup_camcheck
```

### Daftar masalah dan cara memperbaikinya

| Kode | Artinya | Batas | Cara memperbaiki |
|---|---|---|---|
| `OFF_FRAME` | subjek keluar dari layar | — | geser subjek atau arahkan `target` kamera ke subjek; cek `path` monster yang melaju keluar |
| `CUT` | kepala terpotong tepi layar | — | pakai `stand_at` / `run_at`; kurangi `sx` yang terlalu ke tepi |
| `TOO_CLOSE` | subjek memenuhi layar | > 95 % | tambah jarak, atau perlebar `fov` |
| `TOO_SMALL` | subjek utama terlalu kecil | < 7 % tinggi layar | dekatkan kamera, perbesar `scale` monster, atau sempitkan `fov` |
| `FACE_LOW` | wajah masuk area teks di bawah | kepala > 66 % ke bawah | turunkan kamera ke setinggi mata (2,2–3,2) atau mundurkan tokoh |
| `BLOCKED` | subjek tertutup benda atau tokoh lain. Pesannya menyebut penutup dan persennya | 34 % untuk tokoh, 45 % untuk monster, 50 % kalau penutupnya sesama tokoh | pindahkan penutup, geser kamera ke samping, atau pindahkan subjek |
| `CLUTTER` | benda dekat (pohon, payung, rumah) memenuhi depan layar | > 12 % | pindahkan adegan ke area yang lebih lapang, atau putar kamera |
| `UPSTAGED` | di shot monster, ada orang yang tampak lebih besar dari monsternya | orang > 42 % dan > 90 % ukuran monster | mundurkan orang (lebih jauh dari kamera) atau perbesar monster |
| `STATIC` | kamera sama sekali tidak bergerak dan tidak bergoyang | — | beri push-in kecil (`move` dengan dua key) atau `shake` |
| `EMPTY` | tempat terbuka tanpa orang | — | tambah warga atau kerumunan; kalau ceritanya memang sepi, beri `"empty": true` |

### Kapan boleh `"empty": true`

- Close-up monster yang hanya menampilkan monster (contoh: shot 2, mulut cacing).
- Cerita yang memang tentang tempat kosong, misalnya kota yang ditinggalkan. Tulis alasannya di tabel beat.

Jangan pakai `empty` hanya supaya lolos cek. Kota tanpa penghuni terasa seperti kota mati.

### Setelah semuanya OK

Tetap **lihat gambar di `out/<nama>_camcheck/` sendiri**. Alat ini mengukur komposisi, bukan selera; warna yang kusam atau adegan yang membosankan tetap harus dinilai dengan mata. Untuk satu lembar ringkas:

```powershell
ffmpeg -start_number 0 -i "out/<nama>_camcheck/element-%02d.jpeg" -vf "select='eq(mod(n\,3)\,1)',scale=240:-1,tile=6x2" -frames:v 1 out/<nama>_cek.jpg
```

---

## 7. Aturan kamera dan komposisi 9:16

1. **Kamera setinggi mata (2,2–3,2 stud)** kalau ada orang di shot. Kepala mereka akan berada dekat garis horizon, seperti di film.
   - Kamera yang lebih tinggi dari kepala membuat semua orang tampak kecil dan berada di bawah frame.
   - Kamera di bawah yang mendongak membuat orang di dekat kamera memenuhi layar.
2. **Monster raksasa dilihat dengan mendongak sedikit**: naikkan `target`, jangan posisi kamera.
3. **Monster adalah bintangnya.** Orang berada di samping atau di depan bawah, lebih jauh dari kamera, tidak pernah menutupi monster. Hitung kolom layar monster dengan `screen()`, lalu taruh orang di luar kolom itu.
4. **Setiap shot bergerak**, setidaknya push-in pelan. Setiap key kamera memakai `"ease": "easeInOutSine"`.
5. **Goyangan kamera** dipakai saat monster muncul. `decay` harus di bawah 1 (pakai 0.975); nilai di atas 1 membuat goyangan makin besar.

   ```python
   "shake": [{"f0": 8, "f1": 80, "ampDeg": [0.9, 0.63], "mode": "random", "decay": 0.975}]
   ```
6. **Area teks**: baris teks ada di 71 % tinggi layar. Wajah dijaga di 45 % atas.
7. **Set pantai** (`pantai`): payung dan kursi ada di x −60..60, pohon kelapa mulai z 26 ke belakang. Adegan pantai yang lapang ada di |x| > 70; kalau tidak, cek akan memberi `CLUTTER`.

---

## 8. Animasi gaya studio

Prinsip yang dipakai film animasi besar, dan di mana prinsip itu ada di mesin:

| Prinsip | Wujudnya di sini |
|---|---|
| **Antisipasi** | Sebelum mengaum, kepala dan badan menarik ke belakang dulu (−35 %), baru menyerang |
| **Strike dan overshoot** | Terjangan melewati posisi akhir (110 %) lalu mengendap ke 100 % |
| **Hold** | Posisi puncak ditahan sebentar supaya terbaca penonton |
| **Release pelan** | Kembali ke posisi diam dengan perlahan |
| **Follow-through** | Gerakan merambat dari segmen badan ke kepala, dengan jeda 1,5 frame per segmen; kepala tertinggal 3 frame |
| **Overshoot saat muncul** | `rise` (keluar dari tanah atau air) memakai `easeOutBack`: monster naik melewati tinggi akhirnya lalu turun sedikit, sambil bergetar |
| **Tidak pernah beku** | Saat diam, badan bernapas, bergeser berat, dan kaki laba-laba berkedut |
| **Easing kamera** | Semua gerakan kamera `easeInOutSine` |

Semua ini diatur fungsi `beat(t, periode)` di `src/engine/vfx/index.ts`, yang menghasilkan satu siklus antisipasi, serang, overshoot, tahan, lalu lepas.

Untuk tokoh manusia:
- gestur dimulai tepat pada kata yang memicunya;
- ekspresi berganti pada kata yang memotivasinya;
- orang yang lari benar-benar berpindah tempat (`run_at`);
- kerumunan berjalan.

---

## 9. Monster v3

Ke-18 monster dibuat ulang di `assets/sculta/make_monsters.py` (bagian "v3"). Setiap monster di-build oleh sculta menjadi `public/models/<nama>.glb`.

![18 monster](examples/monster_kartu.jpg)

### Daftar monster dan kulitnya

| Monster | Bentuk | Kulit | Gerak bawaan yang cocok |
|---|---|---|---|
| `cacing_raksasa` | cacing beruas berbentuk S, mulut bulat bergigi tiga lapis, tanpa mata | daging basah | `roar` + `rise` dari tanah |
| `cacing` | versi kecil cacing raksasa | daging basah | `roar` |
| `labalaba_raksasa` | laba-laba raksasa, delapan kaki, mata merah | kitin mengilap | `walk` dengan `path` |
| `labalaba` | laba-laba ukuran biasa | kitin | `walk`, `idle` |
| `ikan_raksasa` | ikan abu-abu bermulut lebar, gigi rapi di gusi | sisik | `roar` + `rise` dari air, rahang menyambar |
| `hiu_biru` | monster hiu biru bermulut lebar | kulit halus | `roar`, rahang menyambar |
| `megalodon` | hiu purba raksasa | kulit halus | `swim` dengan `path` |
| `ikan_purba` | ikan berlapis zirah | sisik + pelat batu | `swim` |
| `ikan_lentera` | ikan laut dalam dengan lampu di kepala | kulit | `roar` / `swim`, malam |
| `paus` | paus | kulit | `swim` |
| `paus_pulau` | paus dengan pulau di punggung | kulit + batu | `swim`, skala besar |
| `purba_pulau` | ikan purba sepanjang kota, membawa kota | sisik + batu | `swim`, skala sangat besar |
| `kura_pulau` | kura-kura sebesar pulau, membawa desa di tempurung | sisik + batu berlumut | `walk` / `idle` |
| `raksasa` | raksasa batu berlumut dengan retakan bercahaya | batu | `roar` + `rise` |
| `genderuwo` | makhluk besar berbulu gelap, mata merah | bulu | `roar` |
| `jangkung` | sosok sangat tinggi dan kurus, tanpa wajah | daging pucat | `idle` |
| `mata` | bola daging penuh mata dengan tentakel | daging | `float` |
| `pocong` | hantu berbungkus kain | — | `hop` |
| `kunti` | perempuan bergaun putih melayang, rambut panjang | — | `float` |
| `peti` | peti hidup bergigi dengan empat kaki | kayu | `walk` |

### Kulit prosedural (`src/engine/core/skin.ts`)

Model sculta tidak punya UV, jadi teksturnya dihitung langsung dari posisi titik di model (shader `onBeforeCompile`). Kulit ikut bergerak bersama monsternya dan tidak bergeser.

| Jenis | Kesan |
|---|---|
| `scales` | sisik ikan atau reptil (pola voronoi) |
| `flesh` | daging basah berurat |
| `rock` | batu retak berlumut |
| `chitin` | cangkang serangga keras dan mengilap |
| `fur` | bulu kasar |
| `hide` | kulit halus berbintik (hiu, paus) |
| `wood` | serat kayu |

Pengaturan bawaan setiap monster ada di `MONSTER_SKINS`. Untuk satu adegan bisa ditimpa atau dimatikan:

```json
{ "type": "animal", "src": "genderuwo", "skin": { "main": { "kind": "fur", "scale": 2.0, "bump": 1.5 } } }
{ "type": "animal", "src": "peti", "skin": false }
```

Parameter: `kind`, `scale` (ukuran pola), `bump` (kedalaman tonjolan), `color2` (warna kedua), dan `mix` (seberapa kuat warna kedua).

### Memakai monster di story

Monster dipasang lewat efek `animal`:

```json
{ "type": "animal", "src": "cacing_raksasa", "pos": [80, 0, -170], "yaw": 341, "scale": 5.0,
  "act": "roar", "rise": { "f0": 8, "f1": 85, "depth": 30 } }
```

| Kunci | Arti |
|---|---|
| `pos` | `[x, z]` atau `[x, y, z]` (`y` negatif untuk monster yang setengah tenggelam di air) |
| `yaw` | arah hadap, dalam derajat |
| `scale` | ukuran |
| `act` | `idle`, `roar`, `walk`, `swim`, `float`, `hop`, `sit`, `peck`, `graze` |
| `path` | `[{ "f": 0, "pos": [x, z] }, { "f": 105, "pos": [x, z] }]`: berjalan atau berenang sepanjang shot; monster menghadap arah geraknya |
| `rise` | keluar dari tanah atau air: mulai frame `f0`, selesai `f1`, dari kedalaman `depth` |
| `snap` | rahang menyambar saat `roar` (bawaan untuk `ikan_raksasa` dan `hiu_biru`) |
| `wave` | kekuatan gelombang badan beruas (cacing), bawaan 1 |
| `subject` | `true` agar ikut dicek kamera walau ada beberapa monster di satu efek |

Penamaan bagian tubuh di sculta menentukan geraknya:
- `head*`, `jaw*`, `tail*`;
- `seg01`, `seg02`, … untuk badan beruas yang melengkung;
- `fin*L/R`, `arm*L/R`, `wing*`;
- `leg*` (FL/FR/BL/BR, atau L1..L4 / R1..R4 untuk laba-laba).

Monster baru yang mengikuti penamaan ini langsung bisa bergerak.

### Membuat atau mengubah monster

```powershell
cd tools/sculta; npm ci; cd ../..          # sekali saja
.venv/Scripts/python assets/sculta/make_monsters.py cacing_raksasa ikan_raksasa
```

Catatan teknis:
- Kerucut sculta (`cone()`) berpusat di tengahnya. Gigi harus digeser setengah panjangnya supaya pangkalnya menempel di gusi; kalau tidak, gigi tampak melayang.
- Lengan dan jari harus menempel ke bola tangan. Kalau tidak, sculta menolak model yang tidak manifold.

---

## 10. Efek `burst`: retakan tanah dan cipratan air

Dipakai tepat saat monster muncul, bersamaan dengan `rise`.

```json
{ "type": "burst", "kind": "ground", "pos": [80, 0.05, -170], "radius": 22, "f0": 6,
  "count": 90, "size": 4, "dust": 1.6 }
{ "type": "burst", "kind": "water", "pos": [71, 0.1, -105], "radius": 22, "f0": 8,
  "count": 160, "size": 1.6, "dust": 2.2 }
```

| Kunci | Arti |
|---|---|
| `kind` | `ground`: retakan yang menyebar, bongkahan batu terlempar, debu. `water`: dua cincin buih dan cipratan |
| `pos` | pusat ledakan; `y` sedikit di atas tanah atau air (0,05–0,1) |
| `radius` | jangkauan retakan atau cincin, sesuaikan dengan ukuran monster |
| `f0` | frame mulai, biasanya 2 frame sebelum `rise.f0` |
| `count` | jumlah bongkahan atau tetesan |
| `size` | ukuran bongkahan |
| `dust` | jumlah dan besar debu atau kabut cipratan |
| `glow` | retakan bercahaya (contoh: raksasa batu dengan magma) |
| `color`, `dustColor` | warna bongkahan dan debu |

---

## 11. Karakter, hewan, dan dunia

| Bahan | Jumlah | Lokasi | Lembar contoh |
|---|---|---|---|
| Warga dengan profesi (petani, nelayan, satpam, guru, …) | 20 | `projects/warga/cast.json` | [warga_20.jpg](examples/warga_20.jpg) |
| Karakter keren | 20 | `projects/karakter-keren/cast.json` | [karakter_keren_20.jpg](examples/karakter_keren_20.jpg) |
| Hewan hidup | 9 | efek `animal`, `assets/sculta/make_animals.py` | [hewan_9.jpg](examples/hewan_9.jpg) |
| Dunia hidup: kota, desa, pantai, gunung dalam 5 cuaca, dalam rumah | 5 dunia | `projects/dunia-hidup/worlds.py` | [dunia_hidup.jpg](examples/dunia_hidup.jpg) |
| Objek dunia (rumah, pohon, kapal, dermaga, …) | 49 | `assets/sculta/make_world.py` | [world_objs.jpg](examples/world_objs.jpg) |
| Monster v3 | 18 | `assets/sculta/make_monsters.py` | [monster_kartu.jpg](examples/monster_kartu.jpg) |
| Monster raksasa pembawa kota | — | `projects/monster-raksasa` | [monster_raksasa.jpg](examples/monster_raksasa.jpg) |
| Monster di dunia | — | `projects/monster-dunia` | [monster_dunia.jpg](examples/monster_dunia.jpg) |
| Model 3D siap pakai (`.glb`) | 129 | `public/models/` | — |

Memakai dunia di generator:

```python
import importlib.util
spec = importlib.util.spec_from_file_location("Wd", "projects/dunia-hidup/worlds.py"); Wd = importlib.util.module_from_spec(spec); spec.loader.exec_module(Wd)
D, P = Wd.desa(), Wd.pantai()
G, GN = Wd.gunung("cerah"), Wd.gunung("malam")   # cuaca gunung: cerah, malam, hujan, salju, api (hutan terbakar)
```

Setiap dunia mengembalikan `(setParams, vfx)`. Tanah, bangunan, pohon, hewan, dan warga yang berjalan sudah terisi, jadi tidak ada ujung dunia yang kosong.

---

## 12. Contoh lengkap: proyek `monster-hidup`

Pratinjau 42 detik, 12 adegan, 720p 60 fps, 12/12 shot lolos cek kamera.
- Video contoh (tanpa musik): [examples/monster_hidup_720p60.mp4](examples/monster_hidup_720p60.mp4)
- Frame cek kamera: ![cek kamera](examples/camcheck_sheet.jpg)

| # | Adegan | Dunia | Teknik yang dipakai |
|---|---|---|---|
| 1 | Cacing raksasa menembus tanah | desa | `burst ground` + `rise`, warga lari di bawah, goyangan kamera |
| 2 | Mulut cacing | senja | close-up monster, `empty: true` |
| 3 | Laba-laba raksasa | gunung | `walk` dengan `path`, dua pendaki lari melewati kamera |
| 4 | Ikan raksasa dari laut | pantai lapang (x > 70) | `burst water` + `rise`, rahang menyambar |
| 5 | Hiu biru di dermaga | pantai | nelayan lari di dermaga ke arah kamera |
| 6 | Megalodon lewat | pantai | `swim` dengan `path`, skala 3, orang dimundurkan supaya tidak `UPSTAGED` |
| 7 | Ikan lentera malam | pantai malam | `rise` di gelap, nelayan mengangkat tangan |
| 8 | Kura-kura pembawa kota | pantai | monster sebesar pulau, orang menengadah |
| 9 | Raksasa batu bangkit | desa senja | `burst ground` dengan retakan bercahaya, kabut tipis |
| 10 | Ikan purba bawa kota | laut senja | skala sangat besar, setengah tenggelam (`y` negatif) |
| 11 | Pocong dan kunti | lorong desa malam | hantu melompat dan melayang, warga lari |
| 12 | Genderuwo dan jangkung | tepi hutan malam | tiga makhluk disusun bertingkat; kamera diputar menjauhi api unggun supaya tidak `CLUTTER` |

Helper di `projects/monster-hidup/make_story.py` yang bisa disalin:

```python
def move(p0, t0, p1, t1, fov=50, shake=None):          # kamera dua key, easeInOutSine, goyangan opsional
def burst(kind, x, y, z, R, f0, **kw):                 # efek retakan / cipratan
def S(label, world, look, camera, actors=(), extra=(), ext=90, fog=None, empty=False):   # satu shot; look: day, dusk, night, ...
mon = MR.mon        # dari projects/monster-raksasa/make_story.py: mon(src, x, z, yaw, act, scale, y=0, **kw)
run   = lambda ch, c, s0, s1, face="scream": run_at(A, ch, c, s0, s1, face)
stand = lambda ch, c, s, yaw=None, face="hollowShock", clip="idle": stand_at(A, ch, c, s, yaw, face, clip)
```

Contoh satu shot utuh (shot 1):

```python
c = move([4, 2.2, 62], [70, 45, -150], [2, 2.2, 56], [72, 56, -160], 60, [(8, 80, 0.9)])
S("Cacing raksasa menembus tanah", D, "day", c,
  [run("paktani", c, (0.25, 26), (0.2, 15)), run("anaksd", c, (0.82, 30), (0.84, 20))],
  [burst("ground", 80, 0.05, -170, 22, 6, count=90, size=4, dust=1.6),
   mon("cacing_raksasa", 80, -170, 341, "roar", 5.0, rise={"f0": 8, "f1": 85, "depth": 30})],
  ext=260, fog=0.0008)
```

Membuat ulang dari nol:

```powershell
.venv/Scripts/python projects/monster-hidup/make_story.py
npx tsx scripts/build-video.ts projects/monster-hidup
npx tsx scripts/camera_check.ts projects/monster-hidup
npx remotion render src/index.ts Final out/monster_hidup_720p60.mp4 --props=projects/monster-hidup/final.json --gl=angle --crf=20 --concurrency=6 --timeout=240000
```

---

## 13. Skill Claude

Folder [`skill/blocky-3d-story-video`](skill/blocky-3d-story-video) berisi skill yang menjalankan seluruh alur dengan Claude.

| File | Isi |
|---|---|
| `SKILL.md` | 10 tahap beserta titik persetujuannya (✋), aturan tetap studio, dan bagian "Anti-slop: camera, staging, animation" |
| `references/catalogue.md` | semua pilihan karakter, set, look, efek (`animal`, monster, kulit, `burst`, salju, dunia), dan resep kamera |
| `references/examples.md` | perpustakaan contoh beserta lembar pratinjaunya |
| `references/style-guide.md` | gaya rumah: karakter, kota, monster, kamera, suara |
| `references/story-format.md` | format `story.json` |
| `references/qa-and-learning.md` | cara menilai dan mencatat pelajaran |
| `references/troubleshooting.md` | setup pertama dan galat umum |

Memasang di komputer baru:
1. Salin `skill/blocky-3d-story-video` ke `~/.claude/skills/`.
2. Salin isi repo ini ke folder `template/` di dalamnya, atau biarkan skill memakai folder studio yang sudah ada.
3. Panggil dengan `/blocky-3d-story-video` atau minta "bikin video" di folder studio.

`references/title-script-style.md` (analisis naskah sampel pribadi) tidak dipublikasikan. Skill tetap jalan tanpa file itu, tapi tahap naskah lebih kuat kalau file itu ada.

---

## 14. Setup di laptop baru

```powershell
git clone https://github.com/ilham-mulia/roblox-animasi-3d.git
cd roblox-animasi-3d
npm install
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
cd tools/sculta; npm ci; cd ../..          # hanya kalau mau membuat model 3D baru
ffmpeg -i lagu.mp3 -ac 1 -ar 48000 music/bg_default.wav   # musik latar
```

Yang perlu terpasang:
- Node.js 18 ke atas;
- Python 3.10 ke atas;
- FFmpeg;
- Git;
- Microsoft Visual C++ Runtime.

Render pertama mengunduh headless browser (±130 MB).

File `story.json` proyek besar tidak ikut di repo karena ukurannya beberapa MB. Buat ulang dengan menjalankan `make_story.py` proyeknya.

---

## 15. Masalah yang sering muncul

| Gejala | Penyebab | Perbaikan |
|---|---|---|
| Kamera "meledak" atau goyangan makin besar | `decay` goyangan ≥ 1 | pakai `decay: 0.975` |
| Galat `unknown easing inOutSine` | salah nama easing | pakai `easeInOutSine`, `easeOutCubic`, … |
| Gigi monster melayang di depan bibir | kerucut sculta berpusat di tengah | geser gigi setengah panjangnya, letakkan baris gigi di gusi |
| Kulit seperti kembang kol | `bump` terlalu besar untuk `flesh` | turunkan `bump` (0,7) dan `scale` (0,6) |
| Semua orang tampak kecil di bawah frame | kamera terlalu tinggi | kamera setinggi mata, 2,2–3,2 stud |
| Dua orang berdempetan memenuhi layar | jarak sama dan terlalu dekat | susun bertingkat (15 dan 24 stud) |
| `CLUTTER` di pantai | payung dan kelapa di depan | pindah ke pantai lapang, \|x\| > 70 |
| `CLUTTER` atau `BLOCKED` oleh gunung atau pohon di malam hari | kamera menghadap hutan atau api unggun | putar kamera, pindahkan monster ke ruang terbuka |
| `UPSTAGED` | orang lebih dekat ke kamera daripada monster | mundurkan orang 5–10 stud atau perbesar monster |
| `OFF_FRAME` pada monster yang berenang | `path` dimulai di luar layar | mulai `path` di dalam frame, cek dengan `screen()` |
| Monster yang muncul dari tanah dianggap `BLOCKED` | bagian bawah masih di dalam tanah | normal, sudah diabaikan otomatis sampai monster naik |
| Render 60 fps terasa lambat atau gerak lambat | `outFps` tidak terbaca | jalankan ulang `build-video.ts`, pastikan tercetak `render: 720 x 1280 at 60 fps` |
| Musik tidak terdengar | `music/bg_default.wav` belum ada di laptop ini | konversi lagu dengan perintah di [bagian 3](#3-musik-latar-bawaan) |
