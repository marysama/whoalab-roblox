# whoalab-roblox (repo baru)

WhoaLab gaya Roblox, produksi terpisah dari storytelling-studio.
Trial PIL datar sebelumnya (1/100) dibuang.

## Isi
- `docs/roblox-shorts-studio/` — skill roblox-shorts-studio (SKILL.md, setup, asset map, engine-tools)
- `assets/roblox/` — asset terkurasi dari Drive ASSET ROBLOX VIDEO (~6,6 MB, bukan 80 GB):
  15 wajah HD, Old Roblox Items.glb + tekstur, 8 VFX Kenney. Lisensi per pack di assets/roblox/README.md.
- `src/scene_waterfall.py` — scene Blender EEVEE 720x1280: karakter R6 blocky
  memakai wajah HD asli + hair mesh GLB asli (auto-fit), baseplate ber-studs,
  tebing part plastik, air terjun naik (droplet/streak bergerak ke atas),
  spray + sprite Kenney, pulau obby melayang, kamera push pelan.
- `.github/workflows/render.yml` — render di GitHub Actions (Blender 4.2.9),
  hasil mp4 + still sebagai artifact. Render lokal tidak dipakai.

## Episode proof: reverse waterfall
Kinder Downfall, Peak District: angin barat >75 km/jam meniup air balik ke
atas tebing 30 m. Frame 0 "FALLING UP?!", taruhan A gravity glitch /
B the wind / C camera trick, pin: "You picked gravity, wind, or camera
trick — which one?". Proof 8 detik tanpa narasi; episode penuh 42-48 detik
menunggu penilaian user atas proof ini. Jangan upload sebelum dinilai.

## Status 25 Des 2026 malam — koreksi user
Render proof sebelumnya DITOLAK user karena dirender dari staging di repo lama.
Repo ini pure baru: hanya skill + asset terkurasi Drive + scene/workflow baru,
tanpa data/episode/asset desain L lama. Belum ada hasil render yang sah.
Render berikutnya hanya dari repo GitHub baru marysama/whoalab-roblox.
