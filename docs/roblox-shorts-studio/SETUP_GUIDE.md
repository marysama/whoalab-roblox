# Panduan Setup & Cara Pakai Skill `roblox-shorts-studio` + Asset 60GB

Panduan singkat ini buat lu yang baru terima **folder skill ini** + **paket asset 60GB (`ROBLOX YOUTUBE ASSET`)** supaya bisa langsung bikin video **Roblox 3D Animated YouTube Shorts (`1080×1920`, `30fps`)** dengan kualitas studio yang sama persis!

---

## 1. Software yang Wajib Diinstall
1. **Blender 5.3+** (disarankan install di `D:\Blender\` biar gak makan disk C)
2. **Python 3.10+** (dengan paket: `pillow`, `numpy`, `faster-whisper` atau `openai-whisper`)
   ```powershell
   pip install pillow numpy faster-whisper
   ```
3. **FFmpeg (build terbaru yang mendukung `-/filter_complex`)** — cek dengan `ffmpeg -version`
4. **Akun / MCP ElevenLabs** (opsional tapi sangat direkomendasikan untuk VO `eleven_v3` + efek suara SFX otomatis)

---

## 2. Struktur Folder yang Disarankan (Jangan Taruh di Disk C Kalau Kecil!)
```text
D:\
├── ROBLOX YOUTUBE ASSET\         <-- Ekstrak paket asset 60GB ke sini
├── blocky-project\
│   ├── tools\                    <-- Copy semua isi folder engine-tools\ ke sini!
│   ├── characters\               <-- Rig karakter utama (inmytoilet / karakter lu sendiri)
│   └── episode-01\               <-- Script Blender, audio, texture, frames tiap episode
└── ANTIGRAVITY PROJECT\
    ├── ElevenLabs\               <-- Output mentah VO & SFX ElevenLabs
    └── roblox\
        └── 01 - <Judul Episode>\
            └── EN\               <-- Hasil akhir MP4 HD + metadata_EN.txt
```

---

## 3. Pasang Skill ke Antigravity / AI Agent
1. Copy folder **`roblox-shorts-studio`** ke folder skills global lu:
   - Windows (Antigravity): `C:\Users\<NAMA_USER>\.gemini\config\skills\roblox-shorts-studio\`
2. Copy seluruh file `.py` di dalam `roblox-shorts-studio\engine-tools\` ke `D:\blocky-project\tools\`.
3. **(Wajib sekali di awal!)** Buka `D:\blocky-project\tools\index_asset_bank.py`, pastikan variabel `ROOT` dan `OUT` cocok dengan path lu:
   ```python
   ROOT = r"D:\ROBLOX YOUTUBE ASSET"
   OUT  = r"D:\blocky-project\tools\asset_catalog.json"
   ```
   Lalu jalankan:
   ```powershell
   python D:\blocky-project\tools\index_asset_bank.py
   ```
   Ini akan membuat indeks `asset_catalog.json` (943 HDRI, 843 PBR, 161 3D prop, 4 OpenVDB, 181+ VFX) supaya AI bisa langsung nyari aset dalam hitungan milidetik!

> **Catatan Path:** Kalau lu naruh asset bukan di `D:\ROBLOX YOUTUBE ASSET\`, cukup ubah path `CATALOG_PATH` di `pbr_library.py` dan `ROBLOX_ITEMS_GLB` di `npc_factory.py` (serta kasih tahu AI path baru lu di prompt pertama).

---

## 4. Cara Mulai Bikin Episode Pertama (Contoh Prompt)
Tinggal kirim prompt ke AI agent lu:

```text
Pakai skill roblox-shorts-studio ya!
Path lokal gue:
- ASSET_ROOT: D:\ROBLOX YOUTUBE ASSET
- ENGINE_ROOT: D:\blocky-project
- OUTPUT_ROOT: D:\ANTIGRAVITY PROJECT\roblox
- BLENDER_EXE: D:\Blender\blender.exe

Kasih gue 3 ide cerita hybrid "In This World..." pake formula retensi 700K+ (jangan horor melulu, rotasi foil unik).
Ingat alur 3-Gate: jangan langsung render, kasih naskah + durasi dulu buat gue ACC!
```

### Alur Kerjanya Otomatis 3 Tahap:
1. **Gate 1:** AI kasih naskah lengkap + estimasi durasi (`60–70s`) + audit pacing jujur → lu **ACC**.
2. **Gate 2:** AI bikin **Storyboard visual 8 panel** + **tabel audit 7 kategori asset** (mana yang udah ada di 60GB vs mana yang kurang/custom) → lu **ACC**.
3. **Gate 3:** AI produksi penuh: VO (`eleven_v3`, `+3st`) + BGM dinamis (mati total pas twist) + SFX → build 3D PBR + animasi mocap → cek QA stills → render HD `1080×1920` (1 GPU worker) → subtitle kinetic → Self-QC tonton 3 klip audio+video → **MP4 siap upload!**

---

## 5. Tips Emas Biar Hasilnya Langsung "Studio-Cut"
- **Jangan pernah jalanin 2 Blender EEVEE GPU barengan** — 1 GPU worker jauh lebih kenceng (~1.3–1.7 detik/frame) daripada 2 barengan (bisa melambat 8x!).
- **Kalau ada revisi pasca-render HD**, minta AI **partial re-render** frame yang bermasalah aja — hemat puluhan menit!
- **Biar makin cepet** (dan kuota mencukupi), bisa pakai `/swarm` untuk membagi kerja antara `audio-director`, `ui-artist`, `scene-builder`, `assembler`, dan `qc-verifier`.
- **Untuk audio khas viral:** Jangan lupa wajib pakai `:normalize=0` di FFmpeg `amix`, `-/filter_complex` di FFmpeg baru, dan **matikan BGM total (`0.0`)** 2–3 detik sebelum *punchline/twist* terakhir!
