"""A-STAGEB-MAT-01: deterministic, seamless Stage B2 textures (the only new sets; everything else reuses Assets/Favela/Textures/T_*).

Run with Blender 5.3's bundled Python (ships numpy), from the worktree root:
    blender -b --factory-startup --python-exit-code 1 --python verification/A-STAGEB-MAT-01/scripts/gen_stageb2_textures.py -- [--force]

Reuses the frozen Pass A helpers (spectral noise, normal_from_height, ao, write_png, save_set) from src/gen_textures_passA.py by import
(that module only runs main() under __main__), so the channel layout is identical to the approved Home V10.1 suite:
    T_*_BaseColor.png  sRGB RGB          T_*_Normal.png  linear, OpenGL +Y          T_*_Mask.png  linear RGBA: R metal, G AO, B 0, A smoothness
Outputs (unity/FavelaURPTest/Assets/Favela/Textures/StageB2/):
    T_B2_Asphalt_{BaseColor,Normal,Mask}.png     512 px, tile 3.0 m  worn Brazilian asphalt: aggregate grain, patch repairs, cracks, faded wheel band
    T_B2_Corrugated_{BaseColor,Normal,Mask}.png  512 px, tile 1.0 m  galvanized corrugated zinc, 13 ridges/m (76 mm pitch), valley rust runoff
    T_B2_BKD_FacadeWindows.png                   256 px, 4 x 4 bays (material tiling 0.25 -> one cell per 3.0 x 2.85 m backdrop bay)
                                                 muted warm-dark-grey openings of varied size, shutters / curtains, plaster slab bands
Also verifies the Mask packing of the existing T_*_Mask.png on disk and writes data/mask_channel_check.json.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "src"))
import gen_textures_passA as pa  # noqa: E402  (helpers only)

OUT = REPO / "unity" / "FavelaURPTest" / "Assets" / "Favela" / "Textures" / "StageB2"
TEX = REPO / "unity" / "FavelaURPTest" / "Assets" / "Favela" / "Textures"
DATA = HERE.parent / "data"
SEED = 20261213
FORCE = "--force" in sys.argv


def tex_asphalt(rng, out, n=512):
    """Worn Brazilian street asphalt. Tile 3.0 m (5.9 mm/px)."""
    T = 3.0
    low = pa.spectral(rng, n, n, beta=3.2, lo=1.5)
    mid = pa.spectral(rng, n, n, beta=2.0, lo=10)
    grain = pa.spectral(rng, n, n, beta=0.6, lo=180)
    aggr = pa.white_dots(rng, n, 0.7, 2.3, 2.9)              # exposed light aggregate (worn binder)
    dark = pa.white_dots(rng, n, 0.9, 2.4, 3.0)              # dark binder-rich pits
    patch = pa.smoothstep(1.0, 1.25, pa.spectral(rng, n, n, beta=3.6, lo=2.5))   # newer, darker repair patches
    cracks = pa.crack_walk(rng, n, 3, 300, spread=0.32) * 0.6
    stain = pa.smoothstep(1.3, 2.2, pa.spectral(rng, n, n, beta=3.0, lo=4))      # oil / water stains
    faded = pa.hexrgb("#5A5652")
    base = faded * (1.0 + 0.06 * low + 0.035 * mid + 0.05 * grain)[..., None]
    base = pa.lerp(base, pa.hexrgb("#3E3C3A") * (1.0 + 0.03 * mid)[..., None], patch * 0.9)
    base = pa.lerp(base, pa.hexrgb("#8C8780"), aggr * (1.0 - patch) * 0.55)
    base = pa.lerp(base, pa.hexrgb("#2E2C2A"), dark * 0.5)
    base = pa.lerp(base, pa.hexrgb("#35302C"), stain * 0.35)
    base = base * (1.0 - 0.32 * cracks)[..., None]
    h = 0.0012 * low + 0.0004 * mid + 0.0004 * aggr - 0.0004 * dark + 0.0006 * patch - 0.0025 * cracks + 0.00015 * grain
    rough = np.clip(0.86 + 0.04 * mid - 0.12 * stain - 0.04 * patch, 0, 1)
    pa.save_set(out, "B2_Asphalt", base, h, T / n, rough, 0.0, normal_strength=1.0, ao_sigma=3.0, ao_gain=400.0)


def tex_corrugated(rng, out, n=512):
    """Galvanized corrugated zinc sheet, ridges along V (vertical on walls). 13 ridges per 1.0 m tile (76.9 mm pitch)."""
    T = 1.0
    ridges = 13
    u = (np.arange(n) + 0.5) / n
    U = np.repeat(u[None, :], n, axis=0)
    phase = 2 * np.pi * U * ridges
    prof = np.sin(phase)                                       # +1 crest, -1 valley
    valley = pa.smoothstep(-0.2, -0.9, prof)
    spangle = np.round(pa.blur(rng.standard_normal((n, n)), 4.0) / 0.03) * 0.010
    low = pa.spectral(rng, n, n, beta=3.0, lo=2)
    streak = pa.spectral(rng, n, n, beta=2.2, lo=3, sy=8.0)   # stretched along V: vertical runoff streaks
    white = pa.smoothstep(1.0, 2.0, pa.spectral(rng, n, n, beta=2.0, lo=6, sy=3.0))
    rust = np.clip(pa.smoothstep(0.6, 1.6, streak) * (0.35 + 0.65 * valley) + pa.smoothstep(2.3, 2.7, pa.spectral(rng, n, n, beta=2.0, lo=14)), 0, 1)
    base = pa.hexrgb("#9FA3A2") * (1.0 + np.clip(spangle, -0.03, 0.03) + 0.04 * low + 0.06 * prof)[..., None]
    base = pa.lerp(base, pa.hexrgb("#B8B8B0"), white * 0.35)
    base = pa.lerp(base, pa.hexrgb("#7C4E30"), rust * 0.75)
    metal = np.clip(0.75 - 0.5 * white - 0.8 * rust, 0, 1)
    rough = np.clip(0.48 + 0.25 * white + 0.38 * rust + 0.03 * low, 0, 1)
    h = 0.009 * (prof * 0.5 + 0.5) - 0.0002 * rust
    pa.save_set(out, "B2_Corrugated", base, h, T / n, rough, metal, normal_strength=0.55, ao_sigma=10.0, ao_gain=60.0)


def tex_backdrop_windows(rng, out, cells=4, c=64):
    """4 x 4 varied backdrop bays (each cell = one 3.0 m x 2.85 m bay; materials tile 0.25). Near-white so the per-material tint carries the
    colour. Openings are muted warm dark grey (0.30-0.42, not 0.07 black), smaller and varied, some shuttered / curtained, plus a slab band."""
    S = cells * c
    img = np.zeros((S, S, 3))
    s = (np.arange(c) + 0.5) / c
    X, Y = np.meshgrid(s, s)                                    # row 0 = bottom (write_png flips)
    for cy in range(cells):
        for cx in range(cells):
            wall = 0.88 + 0.035 * pa.spectral(rng, c, c, beta=2.5, lo=2) * 0.5
            cell = np.repeat(wall[..., None], 3, axis=2) * pa.hexrgb("#F2EEE6")
            kind = rng.integers(0, 6)
            ww = rng.uniform(0.22, 0.38); wh = rng.uniform(0.26, 0.40)
            x0 = rng.uniform(0.18, 0.82 - ww); y0 = rng.uniform(0.30, 0.78 - wh)
            if kind == 5:                                       # blank wall bay
                pass
            else:
                win = (X > x0) & (X < x0 + ww) & (Y > y0) & (Y < y0 + wh)
                frame = (X > x0 - 0.03) & (X < x0 + ww + 0.03) & (Y > y0 - 0.04) & (Y < y0 + wh + 0.02) & ~win
                cell[frame] = cell[frame] * 0.86
                g = rng.uniform(0.30, 0.42)
                opening = pa.hexrgb("#4E4741") * (g / 0.30)        # warm dark grey, never black
                if kind == 1:                                   # closed shutter: mid grey-brown with slats
                    opening = pa.hexrgb("#7D7268") * (1.0 - 0.10 * (np.sin(Y * 2 * np.pi * 22) > 0.6))[..., None]
                    cell[win] = opening[win]
                elif kind == 2:                                 # curtain: lighter warm cloth on the upper half
                    cell[win] = opening
                    cur = win & (Y > y0 + wh * 0.45)
                    cell[cur] = pa.hexrgb("#9A8C7C")
                else:
                    cell[win] = opening
                    sill = (X > x0 - 0.04) & (X < x0 + ww + 0.04) & (Y > y0 - 0.07) & (Y <= y0 - 0.04)
                    cell[sill] = cell[sill] * 0.80
            slab = Y < 0.06                                     # laje band at each floor
            cell[slab] = cell[slab] * 0.80
            img[cy * c:(cy + 1) * c, cx * c:(cx + 1) * c] = cell
    pa.write_png(out / "T_B2_BKD_FacadeWindows.png", np.clip(img, 0, 1))
    lum = img @ np.array([0.2126, 0.7152, 0.0722])
    print(f"  T_B2_BKD_FacadeWindows: {S}px, luminance min {lum.min():.2f} mean {lum.mean():.2f}")
    return float(lum.min()), float(lum.mean())


def read_png_rgba(path):
    """Read a PNG through Blender as raw (Non-Color) floats, rows bottom-up; statistics only."""
    import bpy
    im = bpy.data.images.load(str(path), check_existing=False)
    im.colorspace_settings.name = "Non-Color"
    w, h = im.size
    a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)
    ch = im.channels
    bpy.data.images.remove(im)
    return a[..., :max(ch, 1)] if ch in (3, 4) else a


def mask_check():
    res = {}
    for name in ["BrickCeramic", "PlasterPaint", "ConcreteCast", "ConcreteGround", "DirtGround", "MetalGalvanized", "MetalPainted", "MetalRust", "WoodWeathered"]:
        a = read_png_rgba(TEX / f"T_{name}_Mask.png")[::4, ::4].astype(float)
        res[name] = {"channels": int(a.shape[2]), **{k: [round(float(a[..., i].min()), 3), round(float(a[..., i].mean()), 3), round(float(a[..., i].max()), 3)]
                                                     for i, k in enumerate("RGBA"[:a.shape[2]])}}
    return res


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    DATA.mkdir(parents=True, exist_ok=True)
    targets = [OUT / f"T_B2_{s}_{m}.png" for s in ("Asphalt", "Corrugated") for m in ("BaseColor", "Normal", "Mask")] + [OUT / "T_B2_BKD_FacadeWindows.png"]
    if any(t.exists() for t in targets) and not FORCE:
        raise SystemExit("refusing to overwrite existing StageB2 textures (use --force for this task's own outputs)")
    print(f"STAGEB2_TEXTURES seed={SEED} out={OUT}")
    tex_asphalt(np.random.default_rng(SEED + 0), OUT)
    tex_corrugated(np.random.default_rng(SEED + 1), OUT)
    lmin, lmean = tex_backdrop_windows(np.random.default_rng(SEED + 2), OUT)
    sizes = {t.name: t.stat().st_size for t in targets}
    mc = mask_check()
    report = {"seed": SEED, "files": sizes, "total_bytes": sum(sizes.values()), "backdrop_luminance_min_mean": [round(lmin, 3), round(lmean, 3)],
              "existing_mask_channel_stats_min_mean_max": mc,
              "mask_layout_conclusion": "R metallic (0 on non-metals, high on galvanized), G occlusion (<1 in crevices), B unused (0), A smoothness (1 - roughness)"}
    (DATA / "stageb2_textures.json").write_text(json.dumps(report, indent=1))
    print("STAGEB2_TEXTURES total bytes", report["total_bytes"])
    for k, v in mc.items():
        print("  MASK", k, v)


main()
