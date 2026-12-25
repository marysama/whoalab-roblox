---
name: roblox-shorts-studio
description: >-
  Complete end-to-end production playbook, 9-point 700K+ viral storytelling
  formula, Blender 5.3 EEVEE procedural 3D animation engine, 60GB local PBR/HDRI/
  Prop/Mocap/VFX asset bank integration, Nano Banana face flipbooks and
  UV-guided texturing, signature audio mixing (+3st ElevenLabs v3 VO + dynamic
  BGM ducking), FFmpeg assembly, independent A/V QC checklist, and optional
  multi-agent swarm workflow for creating studio-grade 3D Roblox Animated
  YouTube Shorts (1080x1920, 30fps). Use whenever planning, scripting,
  storyboarding, building, animating, rendering, mixing, or reviewing a 3D
  Roblox Shorts episode.
---

# Roblox 3D Animated YouTube Shorts — Studio Production Skill

A complete, battle-tested production system distilled from 17 studio-grade 3D Roblox animated Shorts episodes. Designed to pair with the **60GB `ROBLOX YOUTUBE ASSET` library** and **Blender 5.3+ EEVEE**.

> **Companion files in this skill folder:**
> - `SETUP_GUIDE.md` — Step-by-step installation, folder mapping, and first-episode prompt (Indonesian).
> - `ASSET_PACK_MAP.md` — Full inventory of the 60GB asset pack (HDRIs, PBRs, 3D props, mocap, VFX, Roblox hairs/faces, fonts).
> - `engine-tools/` — Ready-to-use Python modules for Blender (`pbr_library.py`, `npc_factory.py`, `vfx_fx.py`, `nb_face_flipbook.py`, `nb_uv_texturer.py`, `smooth_cam.py`, `index_asset_bank.py`).

## Path Conventions (Configure Once per Machine)

Replace these placeholders with the user's actual local paths (keep heavy assets, renders, and `.blend` files on a drive with plenty of free space, e.g. `D:\`):

- `<ASSET_ROOT>` — Root folder of the 60GB asset pack (e.g. `D:\ROBLOX YOUTUBE ASSET\`).
- `<ENGINE_ROOT>` — Workspace folder containing `tools/`, `characters/`, and per-episode scripts/renders (e.g. `D:\blocky-project\`).
- `<OUTPUT_ROOT>` — Final deliverables root (e.g. `D:\ANTIGRAVITY PROJECT\roblox\`), organized as `NN - <Episode Title>\EN\` and `\ID\` with 2-digit sequential numbering.
- `<AUDIO_ROOT>` — Raw TTS & SFX downloads (e.g. `D:\ANTIGRAVITY PROJECT\ElevenLabs\<episode_slug>\`).
- `<BLENDER_EXE>` — Blender 5.x executable (e.g. `D:\Blender\blender.exe`).
- `<FFMPEG_EXE>` — FFmpeg binary (must support modern `-/filter_complex` flag).

---

## 0. Mandatory 3-Gate Approval Workflow (NEVER Skip Gates!)

Whenever the user picks a new episode idea, **DO NOT jump straight into generating audio, building 3D worlds, or rendering**. Always stop and get user sign-off (`ACC`) at each gate in order:

1. **Gate 1 — Script, Estimated Duration & Honest Pacing Audit**
   - Write the full script broken into timed beats (`Panel 1..N`), visual action summary, and total estimated duration (hard max **120s** for YouTube Shorts; sweet spot **60–70s** for layered stories, **35–55s** for single-gag absurd comedy).
   - **Honest pacing evaluation:** Explicitly tell the user whether the script is *too fast*, *just right*, or *too slow* for the number of beats and comic/suspense holds, and recommend the ideal duration.
   - **STOP** and wait for user approval before generating VO or opening Blender.

2. **Gate 2 — Visual Storyboard (Nano Banana / Image Generator) + 7-Category Asset Library Audit**
   - Once Gate 1 is approved, generate two `2x2` storyboard sheets (8 panels total, `16:9` landscape grid) showing frame `0:00`, camera angles, protagonist outfit consistency, expressions, sets/props, UI inserts, and the ending twist.
   - **Audit all 7 asset categories** against `<ASSET_ROOT>` (via `asset_catalog.json` + folder scan):
     1. **3D Assets & Props** (buildings, rooms, vehicles, furniture, hero props)
     2. **PBR Textures & Decals** (AmbientCG, TextureCan, CGBookcase, Atlas, Decals)
     3. **HDRI Sky & Lighting** (Poly Haven 4K HDRI)
     4. **Animations / Mocap Banks** (`100STYLE`, Quaternius UAL1/2, KayKit, Aperta Daily Life)
     5. **VFX & Volumetrics** (`OpenVDB` fire/smoke/explosion, particle sprites, flipbooks)
     6. **Characters, Hairs, Accessories & Faces** (`old-roblox-items`, `starter-rigs`, `Roblox HD Faces`)
     7. **Audio / BGM / SFX** (local BGM/reusable files vs new SFX needed)
   - Present a transparent **IN LIBRARY (✅) vs MISSING (❌)** table. Never silently improvise missing hero assets — let the user choose whether to download them first or have them built custom (Blender / Nano Banana UV / ElevenLabs SFX).
   - Declare **1–2 brand-new Signature Camera Moves** unique to this episode.
   - **STOP** and wait for user approval.

3. **Gate 3 — Full Production Pipeline**
   - Execute strictly in order: **VO & SFX → Whisper Audit & `beats.json` → 2D UI & Custom Faces → 3D World & Animation Build → 8-Panel QA Stills Inspection (+ optional 360x640 15fps motion check) → Full 1080x1920 HD Render (Single GPU Worker) → FFmpeg Mix & Kinetic Captions → 3-Part Audio+Video Self-QC → Final Delivery & Metadata**.

---

## 1. Storytelling & Retention Blueprint (9-Point 700K+ Formula — All Genres!)

This formula works for **comedy, absurd sci-fi, adventure, mystery, AND thriller/horror** — it is a *curiosity chain*, NOT a horror-only template.

### Core Rules
1. **Hybrid Hook at `0:00` (Person + Strange Everyday Rule/Event):**
   - Keep the signature **"In this world..."** branding if desired, **BUT never lecture rules slowly**. Within the first **3 seconds**, collide the world rule with an immediate action or bizarre object so viewers ask *"Wait—WHY?!"*
   - *Weak (1K view jail):* `"In this world, there is one rule you must follow..."`
   - *Strong (700K+):* `"In this city, everyone uses AI to make viral videos—everyone except me. So I finally gave in."` or `"In this world, every grocery item has a countdown timer—and my milk only had 45 seconds left."`
2. **Everyday Objects First, Twist Later:** Anchor hooks on relatable things (doorbell, grocery milk, webcam, TV remote, gumball machine, bus ticket). Save the big reveal/twist for the climax.
3. **Curiosity Chain (Every Sentence Opens a New Question):** Zero filler atmosphere shots without escalation. Every 2–4 seconds introduces a new complication, discovery, or reversal.
4. **One Sentence = One Clear Idea:** Punchy, simple sentences understandable in a single listen (and by non-native English viewers).
5. **Dynamic Second-Character / Foil Rotation (Anti-Template!):**
   - Do **NOT** force a "skeptical laughing friend" into every episode (viewers quickly spot the copy-paste formula). Rotate the dramatic foil to fit the genre:
     - *Deadpan NPC* (e.g., ultra-slow cashier calmly scanning a cow at `0:00`)
     - *Cunning Rival* (e.g., rich kid cutting in line for a golden prize)
     - *Panicking Stranger* (hands you a ticking briefcase at `0:00` and flees)
     - *Solo vs System/AI/Machine* (e.g., protagonist vs hijacked `.exe` channel / autonomous AI)
     - *Paranoid Foil* (protagonist is chill while the NPC freaks out)
     - *Skeptical Friend* (use sparingly when fitting thriller/mystery)
6. **Chekhov's Gun (Plant Early → Pay Off in the Twist):** Plant one small visual/dialogue detail in the first 10–15 seconds (e.g., unplugging a USB webcam, a `"NO REFUNDS AFTER 0:00"` sign, a sticky note) and pay it off sharply in the ending.
7. **Short Reversing Twist:** Close in 1–2 razor-sharp lines that recontextualize the opening — no long explanation.
8. **ZERO Subscribe / Comment CTA Inside the Video:** Stop right on the final twist word (+ ~1.5–2.0s eerie/comic hold if desired) and **hard-cut loop cleanly back to `0:00`**. Put engagement questions strictly in the **Pinned Comment**.
9. **Sweet-Spot Duration (`60–70s`):** Tight, breathable pacing (`1.04x–1.085x`). Shorter (`35–55s`) is fine for pure 1-gag absurd shorts.

### Visual-First & Anti-Cliché Rules
- **Mute-Test Frame `0:00`:** The weirdest/most striking visual must be unmistakable in `<1s` even with sound muted.
- **ZERO Static Top Banners:** Only clean kinetic lower-center subtitles.
- **Never Reuse Previous City Layouts or NPC Poses Across Days/Acts:** Every time jump/day change requires fresh camera framing, lighting shift, and relocated NPCs.
- **No Cliché Premises:** Avoid overdone tropes (*Floor is Lava*, *Midas Touch*).

---

## 2. Signature Audio Pipeline (VO + BGM + SFX + Loudness)

### Voiceover (Consistent Channel Identity)
- **Model:** ElevenLabs `eleven_v3` (primary voice example: `Will` — `bIHbv24MWmeRgasZH58o`, or chosen channel voice).
- **Expressive Acting:** Break monotonous reads using inline `eleven_v3` audio tags matching each beat (`[amazed]`, `[sighs]`, `[frustrated]`, `[gasps]`, `[excited]`, `[panicked]`, `[whispering]`, `[laughing]`) and lower/creative stability (`0.0–0.5`, speed `~1.05x`).
- **Signature `+3 Semitones` Pitch Lift (Preserves 1:1 Timing!):**
  ```text
  asetrate=44100*1.1892071,aresample=44100,atempo=0.8408964,highpass=f=85,treble=g=2.2:f=5500,loudnorm=I=-15:TP=-1.5:LRA=9
  ```
  Apply to the paced VO (`vo_en_paced.wav` -> `vo_epXX_EN_sig3st.wav`) so every timestamp stays 100% locked.

### Dynamic BGM Ducking & Dead-Silence Drop
- Loop the channel signature instrumental track (e.g. `TEMPOREX - Numbers (Instrumental Perfect intro loop).mp3`) cleanly across the video.
- **Volume Envelope Pattern:**
  - Setup / playful curiosity (early beats): `~0.092–0.095`
  - Suspense / escalation (mid beats): `~0.042–0.048`
  - **DEAD SILENCE (`0.0`)** right before the final twist / reveal sentence (`bgm_cut_s` in `beats.json`) so the horror sting or deadpan punchline hits with maximum contrast!

### SFX & Mixing Hygiene
- **12–18+ On-Beat Non-Vocal SFX:** Generate crisp foley via ElevenLabs `text_to_sound_effects` (or local library), peak-level to `-2.5 dBFS`, convert to 44.1kHz WAV, and **measure exact onset offset** (e.g. trim leading silence in FFmpeg so clicks/pings hit dead-on frame!).
- **Anti-Double-Vocal Rule:** If `eleven_v3` VO already voices a sneeze, gasp, scream, or `"PING!"`, NEVER layer a human vocal SFX on top — use pure non-vocal impacts (whoosh, chime, air-blast, sub-bass).
- **MANDATORY `:normalize=0` on FFmpeg `amix`:**
  Always use:
  ```text
  amix=inputs=N:duration=longest:dropout_transition=0:normalize=0,alimiter=limit=0.92:level=disabled
  ```
  Without `:normalize=0`, FFmpeg divides VO volume by the number of active SFX streams — making the narrator start super quiet and swell louder as SFX end!
- **Target Loudness:** Integrated **`-14.5` to `-13.5 LUFS`**, True Peak **`<= -0.5 dBFS`**, and **6-second RMS curve spread `<= 4.0 dB`** (ideally `~2.0 dB`).

### Whisper Word Audit & `beats.json`
- Transcribe `vo_epXX_EN_sig3st.wav` with Whisper/faster-whisper to produce `epXX_vo_words.json`.
- **Manually audit 100% of words:** fix misheard proper nouns (`inmytoilet`, `inmytoilet.exe`, `Robloxian`), split/merge hyphenated numbers, and fix zero-duration whispered tokens so captions never disappear.
- Save exact panel boundaries (seconds & 30fps frames), micro-cues, and `bgm_cut_s` into `epXX_beats.json` as the **single source of truth** shared by `scene-builder`, `assembler`, and `qc-verifier`.

---

## 3. Engine Architecture & Nano Banana Modules (`engine-tools/`)

After placing `engine-tools/` inside `<ENGINE_ROOT>\tools\`:

1. **`index_asset_bank.py` — One-Time 60GB Asset Catalog Builder**
   - Edit `ROOT` -> `<ASSET_ROOT>` and `OUT` -> `<ENGINE_ROOT>\tools\asset_catalog.json`, then run once:
     `python index_asset_bank.py`
   - Indexes all HDRIs, PBR texture folders, 3D props (`.glb`/`.gltf`/`.fbx`/`.blend`/`.obj`), OpenVDBs, and VFX sprites.

2. **`pbr_library.py` — AAA Asset Bank Loader**
   - `apply_polyhaven_hdri(scene, query, strength=1.0, rot_z_deg=0.0)`
   - `load_pbr_mat(name, query, scale=0.25, box_project=True, normal_strength=0.65, coat=0.0)` — auto-wires Color + AO + Roughness + Metalness + NormalGL.
   - `import_asset_prop(...)` — imports cataloged `.glb`/`.blend` props cleanly.

3. **`npc_factory.py` — Beveled R6 NPC Factory & Anti-Moonwalk Math**
   - `yaw_to(p0, p1)` & `unwrap_yaw(prev_deg, target_deg)` — **NEVER guess yaw manually!** `bd.spawn_char` faces `+Y` at `yaw=0°`, `-Y` at `180°`, `+X` at `-90°`, `-X` at `+90°`.
   - `spawn_studio_npc(..., glb_item=...)` — attaches authentic Roblox 3D hairs/caps from `Old Roblox Items.glb` (`green Cap`, `Bacon Hair Boy`, `BlondHair2`, `BrownHair1`, `Roblox Cap`, `Blue Hair`, `BlondHair1`, `Jadeneck`, `BaconHair2`, `RedHair`), exactly mannequin-calibrated to Head-local coordinates (`0.000m` error!).

4. **`nb_face_flipbook.py` — Expressive 2D Face Flipbooks + Auto-Blinks**
   - 9 base HD faces (`nb_happy`, `nb_half_blink`, `nb_blink`, `nb_shocked`, `nb_angry`, `nb_crying`, `nb_smug`, `nb_laughing`, `nb_dizzy`) live in `<ASSET_ROOT>\starter-rigs\Roblox HD Faces\`.
   - For episode-specific expressions (e.g., `ep17_sleeping.png`, `ep17_cold_terror.png`): generate a 3x3 sheet (or single face) on flat `#F5CD30` yellow background with ZERO grid lines via image generator -> `slice_face_sheet(...)` chroma-keys cleanly to transparent RGBA PNGs.
   - Always call `enable_abs_face_paths(bd)`, `build_blink_timeline(...)`, and `make_face_swaps_stepped()` (CONSTANT interpolation — zero ghosting!).

5. **`nb_uv_texturer.py` — UV-Guided Prop & Building Texturing**
   - Give distinct flat base-color guide materials via `make_guide_mat(...)`.
   - Run `export_uv_guides(obj, out_dir, prefix=...)` -> exports `<prefix>_uv_target.png` & `<prefix>_uv_edge_guide.png`.
   - Paint the atlas via image generator using BOTH guide images for exact UV island alignment.
   - Apply back with `apply_painted_uv(obj, painted_path, ..., relief_path=..., emission_mask_path=...)`.
   - **Gotcha:** Separate wall props from floor props before baking, and **avoid `smart_project` on signage/neon text** (prevents mirrored/upside-down text!).

6. **`smooth_cam.py` — Gimbal-Damped Auto-Tracking Camera**
   - `bake_smooth_track_cam(cam_obj, cam_data, target_obj, f_start, f_end, cam_offset, look_offset, lens=28.0, smooth_radius=7)` — zero-phase Gaussian smoothing kills mocap step-jitter and locks Z so foot-bounce never shakes the horizon.

7. **`vfx_fx.py` — Organic VFX & Blender 5.3 Compositor**
   - `setup_studio_compositor(scene, bloom_threshold=1.15, bloom_size=7)` — enables Blender 5.3 AgX Fog Glow Bloom.
   - `create_metaball_milk_splash(...)`, `create_toaster_fire_fx(...)`, `create_crumb_trail(...)`, `create_sunbeam_dust_motes(...)`.

---

## 4. Studio-Cut Visual, Camera & Animation Standards

### Camera Language (Anti-"Still Camera")
- **Never place 2 consecutive shots at the same angle/height/axis.**
- **Real Parallax Travel (`1.2m–5.0m` move or `30°–120°` orbit):** Never leave a camera completely static for `>2.5s`.
- **Add 1–2 NEW Signature Camera Moves per episode** born from the story concept. Examples:
  - *Holographic UI Pop-Out Dolly-Through* (weave between floating 3D glowing cards).
  - *Match-Cut Calendar-Flip Whip → Infinite Screen-Inside-Screen Pullback* (true multi-pass Droste recursion!).
  - *CCTV Monitor-Inside-Frame Dual Reality*, *14mm Ultra-Wide Doorbell Fisheye*, *SnorriCam*, *Object-POV*, *Through-The-Object Framing*, *Dutch-Tilt (`±6°–12°`)*, *Dolly-Zoom (Vertigo)*.

### Character, NPC & Mocap Hygiene
- **Crowd Variety (6–10+ NPCs):** Never spawn just 2 clones — fill worlds with varied outfits, heights, skin tones, and `Old Roblox Items.glb` hairs/hats. **ZERO plain gray heads!**
- **Active Background NPCs:** Give 2–4 NPCs real walk/activity paths.
- **Organic Mocap (`bend=0.70–0.85`):** Never leave characters stiff (`DEFAULT_BEND=0.0`).
- **Anti-Robot Squads:** Give every NPC in a group a **different `100STYLE` clip**, randomized phase offset, staggered start/stop, speed variation (`0.95–1.25`), and mixed mirroring.
- **Mandatory `lock_master_xy()`:** When animating `arm.location` along a path with `100STYLE` clips, zero out `pose.bones["Master"].location` indices `0` & `2` (keep index `1` for vertical bounce!) so characters never accumulate drift and teleport ("blink") on clip transitions.
- **Full-Stride Running:** For high-speed chases, prefer `run_scared`/`run` (`KK_MoveBasic`, `~133°` leg swing) or `sprint` (`UAL1`, `~100°`) + vertical bounce over narrow-stride `100STYLE _FR` clips.
- **Locked Handheld Props:** Update props (`phone`, `spoon`, `flashlight`, `megaphone`, `remote`) every frame using evaluated `arm.matrix_world @ arm.pose.bones["Hand.R"].tail` (or `Hand.L`) — ZERO lagging/floating props! Verify prop orientation (e.g. megaphones, signs) facing camera.
- **Anti-Spoiler Hiding:** Keep twist characters/props `hide_render=True` (or deleted after plate pre-render!) until the exact reveal frame.
- **Exact Stairs:** Compute character ground elevation from `stair_z(y)` so feet never clip through steps.

### World Building, Lighting & Blender 5.3 EEVEE Hygiene
- **Zero Flat Solid Exterior Walls:** Always apply 2K PBR materials (`Bricks*`, `Concrete*`, `PaintedPlaster*`, `PaintedWood*`, `Asphalt*`), beveled hero props (`Bevel Modifier`), reflective recessed windows, and exterior sky/tree backgrounds behind interior windows.
- **Spatial Zone Isolation:** Place distinct locations far apart in X (e.g. `X=0`, `X=80`, `X=160`, `X=240`, `X=340`) so lighting never bleeds between scenes.
- **EEVEE Shadow Buffer Hygiene:** Set `use_shadow = False` on secondary fill/accent/strobe point & area lights (keep `use_shadow = True` only on main Key & Sun lights) to avoid `Shadow buffer full` slowdowns.
- **No Fake Specular Dots:** Set `specular_factor = 0.03–0.12` on interior/night area & point lights so glossy floors/cobblestones don't show bright round lamp dots.
- **HDRI Day/Night Trap Warning:** Check night HDRIs for bright overexposed moon disks — they trigger AgX Bloom and look like a midday **sun**! For pitch-dark starry 2 AM skies, use `satara_night_no_lamps_4k.hdr` (or `moonless_golf_4k`) multiplied by deep indigo tint.
- **Blender Embedded Python Note:** Pillow (`PIL`) may be missing inside Blender's Python — run Pillow UI generation via system Python externally, and use pure `numpy` + `bpy.data.images` inside Blender scripts!

---

## 5. Real Render-Inside-Render Screens, Captions & FFmpeg Assembly

### Real 3D Monitor / Phone / TV Plates
- Render live 3D camera views from the scene into intermediate plates (e.g., empty porch CCTV, sleeping-in-bed video, cereal-eating phone Short, or 3-pass recursive **Droste TV-inside-TV**!).
- Composite ultra-sharp **transparent-center RGBA HUD overlays** (drawn in system Python Pillow: zero typos, zero clipping!) cleanly onto the screen planes.

### Kinetic Subtitles (`.ass`)
- Font: **`ARLRDBD.TTF` (`Arial Rounded MT Bold`)**, bold white with crisp black outline.
- **1–2 words per pop**, lower-center placement (`MarginV≈420–460` on `1080x1920`) avoiding character faces & bottom TV credits. **ZERO static top banner.**
- Color-code punch words: bright gold/yellow (`#FFE14D`) for numbers/hooks/hype (`AI`, `MILLION`, `LIVE`, `PING!`) and crimson red (`#FF4242`) for danger/twist (`ZERO`, `UNPLUGGED`, `.exe`, `YOUR AI.`).
- Clamp subtitle end times strictly before hard panel cuts.

### Modern FFmpeg Encoding
- Always use **`-/filter_complex`** (modern FFmpeg builds removed `-filter_complex_script`!).
- Encode final master: `1080x1920`, `30fps`, `libx264 -crf 17 -preset medium -pix_fmt yuv420p`, `aac -b:a 192k -ar 48000 -ac 2`, **`-movflags +faststart`**.
- Output `metadata_EN.txt` (and `metadata_ID.txt` if dual-language) containing: `TITLE` (Primary + Curiosity variant), `DESCRIPTION` with hashtags, and `PINNED COMMENT`.

---

## 6. Single-GPU Render, QA Stills & Independent Self-QC

### Hardware Rule (8x Speed Difference!)
- **NEVER run 2 Blender EEVEE GPU instances simultaneously** (VRAM contention turns `~1.3s/f` into `9.5s/f` each!). Use **1 single uncontended GPU worker**.

### Pre-Render QA Gate (Saves Hours!)
- Before launching the full HD render (`1,800–2,100 frames`), render **8–12 low-res QA stills** (1+ per panel, `540x960`) plus an optional fast `360x640` 15fps motion check and visually inspect every still for:
  - Camera/glasses/wall/counter clipping
  - Floating or lagging handheld props
  - Unwanted background/hidden helper meshes (delete temporary plate actors after baking plates!)
  - Unreadable UI text, wrong yaw/moonwalk, dark/blown-out exposure, or daylight sky in night scenes.
- When fixing defects post-HD-render, **only partially re-render the affected frame ranges** — never waste GPU time re-rendering clean panels!

### Mandatory Post-Assembly Self-QC
1. Slice the final MP4 into **3 overlapping ~23–25s audio+video clips** (`qc_part1.mp4`, `qc_part2.mp4`, `qc_part3.mp4` at `480x854` + AAC 128k).
2. **Watch ALL 3 clips WITH AUDIO** — verify every beat, SFX onset, BGM dead-silence drop, lip/face timing, caption sync, and loop cut.
3. Verify the **6-second RMS loudness curve** (`spread <= 4.0 dB`, average `-15` to `-13 dBFS`).
4. Verify exact `total_frames`, `0` missing/corrupt PNGs, `faststart` metadata, and zero end subscribe CTA.

---

## 7. Optional Multi-Agent Swarm Architecture (Parallel Production)

For fast studio turnaround on complex episodes, split work into 5 non-colliding roles (+ optional stall monitor):

| Role | Owns | Hands Off To |
|---|---|---|
| `audio-director` | VO (`eleven_v3` + `+3st`), 12+ SFX WAVs, Whisper audit, `epXX_beats.json` | `@scene-builder @assembler` |
| `ui-artist` | 2D HUD overlays (transparent centers), hologram cards, calendars, custom RGBA faces | `@scene-builder` |
| `scene-builder` | Blender `.blend`, 4 isolated PBR zones, mocap, plates, QA stills, single-GPU HD render | `@assembler` |
| `assembler` | Kinetic `.ass` captions, FFmpeg mix (`:normalize=0`), `metadata.txt`, 3 Self-QC clips | `@qc-verifier` |
| `qc-verifier` | **Read-only** auditor: watches all 3 clips + audio, audits LUFS/RMS & frame grabs, files defects or signs off | defect owner or `@coordinator` |

*Key collision rule:* Never let `qc-verifier` edit scene/assembly files — it reports exact frame/line defects so the owning author fixes and re-renders cleanly.

---

## 8. Upload, Metrics & Growth Playbook

- **Quality > Frequency:** Skipping days is fine; never ship a weak hook just to hit a schedule.
- **Target Metrics (Escape 1K View Jail):**
  - **Viewed vs Swiped Away:** **`>= 70%`** (if lower, fix frame `0:00` visual & hook line).
  - **Average Percentage Viewed (APV):** **`>= 95–110%`** (if lower, cut mid-video filler).
- **Median Streak Rule:** Track the median views of the last 20 Shorts. When one episode hits **`>= 3x–5x median`**, make the **next 5 episodes** in that exact same format/vibe with fresh twists.
- **Upload Timing (Routine Only):** `20:00–21:30 WIB` or `02:30–04:00 WIB` for neat scheduling — 90% of results come from the **idea, `0:00` frame, and curiosity chain**.
- **Long-Term Monetization Safety:** Keep protagonist branding distinctive and consider compiling hit stories into **16:9 long-form** episodes.
