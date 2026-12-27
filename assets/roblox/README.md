# Roblox assets (subset)
Subset seperlunya WhoaLab dari Drive ASSET ROBLOX VIDEO (user link 25 Des 2026): 15 wajah HD, Old Roblox Items.glb + tekstur, 8 VFX Kenney. Skill: docs/roblox-shorts-studio/. Paket penuh ~80GB tidak diunduh; ambil lagi dari Drive bila perlu. Lisensi per pack tetap berlaku (Kenney CC0; item/wajah Roblox milik pemiliknya).

## Provenance (Drive ASSET ROBLOX VIDEO, folder 1YqKj--EE_ZGpax0pm1Q2v6f5NDXfkXuC)
- starter-rigs/rigs/Starter_Boy_Rig.blend, Starter_Girl_Rig.blend, Starter_Blocky_Rig.blend
  <- Drive starter-rigs/Roblox Starter Rigs v1.2.zip -> Rigs/ (Softy & Paribes; personal+commercial use, no redistribution/resale of rigs)
- starter-rigs/rigs/RbxFacePanelRig_v0.1_MrXen0.blend <- Drive RbxFacePanelRig_v0.1_MrXen0/
- starter-rigs/faces/Roblox HD Faces/*.png <- Drive starter-rigs/Roblox HD Faces
- old-roblox-items/ <- Drive old-roblox-items (hair meshes, cadangan)
- vfx_kenney_particle_pack/ <- Drive vfx_kenney_particle_pack (Kenney CC0)
Karakter scene blocky (src/scene_blocky.py) memakai Starter_Blocky_Rig.blend asli di atas (2 instance, warna beda), wajah HD Epic Face + Crazy Happy, hair Bacon Hair Boy + BrownHair1 dari Old Roblox Items.glb. Rig Boy/Girl R15 smooth ditolak user 26 Des 2026 ("jelek robloxnya"), tidak dipakai di scene blocky. Environment obby prosedural Blender (bukan asset eksternal).

## Proof v3 (26 Des 2026, teknik riset town-story-engine + snx-style-skills)
- Teknik saja yang diambil (MIT): baju tekstur torso/kaki, animasi spring membal, potongan kamera cepat, wajah besar selalu terlihat. Asset baju/avatar bawaan repo riset TIDAK diambil.
- Baju: tekstur hoodie/jeans ORIGINAL digambar scripts/make_textures.py -> assets/textures/ (pack Drive tidak punya baju katalog). Tanah: tekstur rumput original tint hijau Roblox dari script yang sama.
- Rig/wajah/hair tetap dari Drive pack di atas. Wajah flipbook ekspresi per beat dari HD Faces pack.

## Proof v4 (27 Des 2026, user: v3 "masih kurang, revisi proof-nya lagi")
- Baju wrap penuh: atlas front|side|back original scripts/make_textures_v4.py -> assets/textures/*_wrap.png + *_sleeve.png, UV box-projection di mesh torso/kaki/lengan rig (bukan panel depan).
- Wajah ekspresi ganti persis di cut kamera (frame 61/121), keyframe hide_render CONSTANT, tidak ada beat kosong. Rambut tekstur asli GLB pack, duduk lebih tinggi. Panah chevron grafis dibuang, diganti foam collar menyatu kolom air. Rig/wajah/hair tetap Drive pack; tidak ada aset katalog/repo riset.
