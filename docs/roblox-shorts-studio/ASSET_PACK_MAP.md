# Peta Paket Asset 60GB (`ROBLOX YOUTUBE ASSET`)

Referensi cepat isi seluruh folder di dalam `<ASSET_ROOT>` agar AI agent maupun kreator tahu persis aset apa saja yang sudah tersedia sebelum mulai membuat custom asset atau download tambahan.

---

## Ringkasan Indeks Cepat (`asset_catalog.json`)
- **943** Poly Haven **4K HDRI** (`.hdr` / `.exr`)
- **843** Set Tekstur **PBR 2K** (AmbientCG, TextureCan, CGBookcase)
- **161+** Prop & Environment **3D AAA** (`.glb` / `.gltf` / `.blend`)
- **4** Simulasi Volumetrik **OpenVDB** (`.vdb`)
- **181+** Sprite / Tekstur **VFX & Flipbook**
- **1.900+** Klip Animasi / **Mocap** (`.bvh` / `.fbx` / `.glb`)
- **10** Rambut & Topi **Roblox Asli** (`Old Roblox Items.glb`)
- **9** Wajah HD Roblox dasar + kedip (`nb_*.png`)

---

## Detail per Kategori & Nama Folder

### 1. HDRI Sky & Pencahayaan (`hdri_polyhaven_part01` – `part07`)
- **943 file 4K HDRI** mencakup:
  - Siang/cerah: `clarens_midday_4k.hdr`, `kloofendal_48d_partly_cloudy_puresky_4k.hdr`, `chapel_day_4k.hdr`
  - Pagi/sore/sunset: `kiara_3_morning_4k.hdr`, `belfast_sunset_4k.hdr`, `bambanani_sunset_4k.hdr`, `aarfontein_dusk_4k.hdr`
  - Malam **tanpa bola bulan silau** (aman buat AgX Bloom!): `satara_night_no_lamps_4k.hdr`, `moonless_golf_4k.hdr`
  - Alam/hutan/gunung: `misty_pines_4k.hdr`, `autumn_forest_01_4k.hdr`, `drakensberg_solitary_mountain_4k.hdr`
  - Interior/studio: `art_studio_4k.hdr`, `cayley_interior_4k.hdr`, `events_hall_interior_4k.hdr`
- ⚠️ **Hati-hati:** `rogland_moonlit_night_4k.hdr` punya piringan bulan sangat terang yang bisa terlihat seperti matahari siang saat Bloom aktif!

### 2. Tekstur PBR 2K & Decals
- `textures_ambientcg_part01` – `part06`: **800+ set lengkap** (`Color`, `AO`, `Roughness`, `Metalness`, `NormalGL`) — `Bricks*`, `Concrete*`, `Asphalt*`, `PaintedWood*`, `PaintedPlaster*`, `Marble*`, `Tiles*`, `Fabric*`, `Carpet*`, `Wallpaper*`, `Metal*`, `Bark*`, `Grass*`.
- `textures_atlas`: Atlas tekstur siap pakai.
- `textures_cgbookcase`: Tekstur interior & arsitektur tambahan.
- `textures_texturecan`: Tekstur permukaan PBR tambahan.
- `textures_decals-006`: **118 decal** (retakan, kotoran, bekas tapak, dll.).

### 3. 3D Assets, Props & Environment
- `props_sketchfab` (**242 file**, termasuk rumah, kamar tidur, kantor, gudang, Backrooms, sekolah, parkiran, kendaraan, TV, monitor, CCTV, pohon pinus/oak, pagar, lampu jalan, topeng Kitsune/kucing, perosotan playground, panggung sirkus, gumball machine, megafon, jam dinding, dll.).
- `props_polyhaven` (**176 file**, termasuk `ArmChair_01`, `CashRegister_01`, `Camera_01`, `Chandelier_01..03`, `CoffeeCart_01`, `CoffeeTable_01`, `GothicBed_01`, `Lantern_01`, `Megaphone_01`, aset laut & dermaga).
- `props_khronos` (**13 file**, contoh: `BoomBox.glb`, `ToyCar.glb`, `GlamVelvetSofa.glb`, `SheenChair.glb`, `DiffuseTransmissionTeacup.glb`).
- `props_smithsonian` (**6 file**, scan museum/kursi antik resolusi tinggi).
- ⚠️ **Catatan:** Folder `kenney_city` saat ini **kosong (`0` file)** — jika butuh gedung kota modern, bangun fasad modular 2K PBR atau download terpisah.

### 4. Bank Animasi / Mocap (Total 3.000+ File!)
- `animation_100STYLE_100STYLE` (**1.727 file**): 100+ gaya jalan, mengendap, panik, lari, mabuk, robot, dll. (sempurna buat anti-robot multi-NPC!).
- `animation_aperta_daily_life_bvh_database` (**119 file**): Aktivitas harian (duduk, mengetik, makan, rebahan, dll.).
- `animation_kaykit_KayKit_Character_Animations_1.1_Free` (**37 file**)
- `animation_quaternius_Universal_Animation_Library[Standard]` / `quaternius1` (**9 file**) & `quaternius2` (**13 file**) — termasuk `sprint`, `run`, `idle`, `talk`.
- `animation_cmu` (**997 file**), `animation_cmu_gapfill` (**34 file**), `animation_accad` (**304 file**), `animation_zenodo_ergonomic_lab_LAB` (**810 file**).

### 5. VFX, Partikel & Volumetrik
- `vfx_openvdb_samples` (**4 file**): `explosion.vdb`, `fire.vdb`, `smoke.vdb`, `smoke2.vdb`.
- `vfx_kenney_particle_pack` (**97 file**): sprite lingkaran, asap, api, percikan, debu, bintang.
- `vfx_kenney_splat_pack` (**113 file**): bercak/cipratan organik.
- `vfx_unity_labs_flipbooks` (**18 file**): animasi flipbook api/asap/ledakan.

### 6. Karakter, Rambut, Aksesoris & Wajah HD
- `starter-rigs\Roblox HD Faces\`: 9 wajah ekspresi HD transparan (`nb_happy.png`, `nb_half_blink.png`, `nb_blink.png`, `nb_shocked.png`, `nb_angry.png`, `nb_crying.png`, `nb_smug.png`, `nb_laughing.png`, `nb_dizzy.png`).
- `old-roblox-items\source\Old Roblox Items\Old Roblox Items.glb`: **10 rambut & topi Roblox asli** (sudah terkalibrasi otomatis oleh `npc_factory.py`: `green Cap`, `Bacon Hair Boy`, `BlondHair2`, `BrownHair1`, `Roblox Cap`, `Blue Hair`, `BlondHair1`, `Jadeneck`, `BaconHair2`, `RedHair`).
- `RbxFacePanelRig_v0.1_MrXen0` & `roblox-woman-rig`: rig referensi tambahan.

### 7. Lookdev, Fonts & Audio
- `fonts` (**225 file**): Koleksi font grafis/display. (Untuk subtitle kinetic Shorts disarankan `ARLRDBD.TTF` / Arial Rounded MT Bold dari Windows Fonts.)
- `lookdev_camera_shake` (**1 file**) & `lookdev_ies_9035_ies_profiles_v21` (**118 profil IES** lampu realistis).
- `TEMPOREX - Numbers (Instrumental Perfect intro loop).mp3`: BGM instrumen khas seri (untuk looping dinamis & *dead-silence drop* sebelum twist).
