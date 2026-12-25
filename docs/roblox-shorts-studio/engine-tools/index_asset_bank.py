import os, json

ROOT = r"D:\ROBLOX YOUTUBE ASSET"
OUT  = r"D:\blocky-project\tools\asset_catalog.json"

hdris = []
pbr_sets = {}   # dir_path -> list of image files
props = []
vdbs = []
vfx_files = []

for entry in os.listdir(ROOT):
    full = os.path.join(ROOT, entry)
    if not os.path.isdir(full):
        continue
    low = entry.lower()
    if low.startswith("hdri_"):
        for r, _, fs in os.walk(full):
            for f in fs:
                if f.lower().endswith((".hdr", ".exr")):
                    hdris.append(os.path.join(r, f))
    elif low.startswith("textures_"):
        for r, _, fs in os.walk(full):
            imgs = [f for f in fs if f.lower().endswith((".jpg", ".jpeg", ".png", ".tif", ".exr"))]
            if imgs:
                pbr_sets[r] = imgs
    elif low.startswith("props_"):
        for r, _, fs in os.walk(full):
            for f in fs:
                if f.lower().endswith((".glb", ".gltf", ".fbx", ".blend", ".obj")):
                    props.append(os.path.join(r, f))
    elif low.startswith("vfx_"):
        for r, _, fs in os.walk(full):
            for f in fs:
                fl = f.lower()
                if fl.endswith(".vdb"):
                    vdbs.append(os.path.join(r, f))
                elif fl.endswith((".png", ".jpg", ".exr", ".tga")):
                    vfx_files.append(os.path.join(r, f))

catalog = {
    "hdris": sorted(hdris),
    "pbr_dirs": {k: sorted(v) for k, v in sorted(pbr_sets.items())},
    "props": sorted(props),
    "vdbs": sorted(vdbs),
    "vfx_count": len(vfx_files),
    "vfx_sample": sorted(vfx_files)[:40],
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(catalog, f, indent=2)

print(f"TOTAL INDEXED: HDRIs={len(hdris)}, PBR Folders={len(pbr_sets)}, 3D Props={len(props)}, VDBs={len(vdbs)}, VFX Textures={len(vfx_files)}")

def show_matches(label, items, keywords, limit=15):
    hits = [x for x in items if any(k in x.lower() for k in keywords)]
    print(f"\n=== {label} ({len(hits)} matches) ===")
    for h in hits[:limit]:
        print("  ", h.replace(ROOT + "\\", ""))

show_matches("KITCHEN / SUNNY / INDOOR HDRIs", hdris, ["kitchen", "morning", "room", "interior", "sun", "window", "loft", "studio", "home", "dining", "cafe"], 18)
show_matches("MARBLE / TILE / WOOD / METAL / FABRIC PBRs", list(pbr_sets.keys()), ["marble", "tiles", "ceramic", "wood0", "oak", "metal0", "steel", "fabric", "plaster", "terrazzo", "porcelain"], 25)
show_matches("KITCHEN / HOUSEHOLD 3D PROPS", props, ["kitchen", "mug", "cup", "bowl", "plate", "spoon", "knife", "fork", "jar", "bottle", "toaster", "bread", "donut", "cake", "food", "table", "chair", "lamp", "clock", "pot", "pan", "kettle", "coffee", "milk", "fruit", "cabinet", "fridge", "sink"], 30)
show_matches("OPENVDB VOLUMETRIC FX", vdbs, [""], 20)
