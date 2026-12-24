"""A-STAGEA2-PLAN-01: export exact 1200x1200 (1 px = 5 cm) RGB base rasters from data/site_rasters.npz
using pure Python + numpy (no PIL/matplotlib dependency).

    "C:\Program Files\Blender Foundation\Blender 5.3\5.3\python\bin\python.exe" verification/A-STAGEA2-PLAN-01/scripts/export_base_rasters.py
"""
import json
import struct
import zlib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TASK = HERE.parent
DATA = TASK / "data"
MAPS = TASK / "maps"
MAPS.mkdir(parents=True, exist_ok=True)


def save_png_rgb(path: Path, rgb: np.ndarray) -> None:
    """Write HxWx3 uint8 array to PNG (standard RGB, zlib level 9)."""
    h, w, c = rgb.shape
    assert c == 3 and rgb.dtype == np.uint8
    raw = b"".join(b"\x00" + rgb[y].tobytes() for y in range(h))

    def chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
    path.write_bytes(png)


ras = np.load(DATA / "site_rasters.npz")
surf = ras["surf"]          # 1200x1200 [ix, iy] (0=soil,1=asphalt,2=sidewalk,3=path,4=plaza,5=stair,6=bld,7=wall)
h6 = ras["h_ground"]        # 600x600 [ix, iy]
is_bld6 = ras["is_bld"]     # 600x600

# Upsample ground elevation 600->1200 via repeat for clean hillshade + 1m contour lines
h12 = np.repeat(np.repeat(h6, 2, axis=0), 2, axis=1)
gx = np.gradient(h12, 0.05, axis=0)
gy = np.gradient(h12, 0.05, axis=1)
# NW sun hillshade
nx, ny, nz = -gx, -gy, np.ones_like(gx)
norm = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
shade = np.clip(((-0.55 * nx + 0.55 * ny + 0.63 * nz) / norm), 0.55, 1.12)

# Base palette (muted architectural drafting colors so annotations pop cleanly!)
# surf codes: 0=soil/grass, 1=asphalt, 2=sidewalk, 3=concrete path, 4=plaza, 5=stair, 6=building, 7=wall
palette = np.array([
    [164, 179, 134],  # 0: exposed soil / tropical grass (muted sage-olive)
    [76, 80, 88],     # 1: asphalt road (Rua Principal)
    [186, 184, 176],  # 2: sidewalk
    [214, 206, 192],  # 3: concrete alley / lane
    [228, 212, 166],  # 4: Plaza largo paving
    [224, 152, 92],   # 5: exterior stairs
    [180, 128, 102],  # 6: building roof/footprint (terracotta-warm)
    [110, 96, 86],    # 7: retaining walls / structures
], dtype=np.float32)

img = palette[np.clip(surf, 0, 7)].copy()

# Apply subtle hillshade to ground/paving (codes 0..5)
ground_mask = surf <= 5
img[ground_mask] *= shade[ground_mask, None]

# Draw crisp 1.0 m topographic contour lines on exposed soil/ground (surf == 0)
h_floor = np.floor(h12)
contour = np.zeros_like(surf, dtype=bool)
contour[:-1, :] |= (h_floor[:-1, :] != h_floor[1:, :])
contour[:, :-1] |= (h_floor[:, :-1] != h_floor[:, 1:])
contour &= (surf == 0)
img[contour] = img[contour] * 0.78

# Shade buildings by storey count from site_survey.json (light terracotta 1F -> warm ochre-brown 2F -> deep brick 3F/4F)
survey = json.loads((DATA / "site_survey.json").read_text(encoding="utf-8"))
storey_colors = {
    0: np.array([140, 132, 124], dtype=np.float32),
    1: np.array([218, 176, 132], dtype=np.float32),
    2: np.array([196, 134, 96], dtype=np.float32),
    3: np.array([162, 94, 74], dtype=np.float32),
    4: np.array([124, 64, 58], dtype=np.float32),
}
bld_mask = (surf == 6)
for bname, bv in survey["buildings_all"].items():
    if bname.startswith(("PROP_", "SIGN_")):
        continue
    bb = bv["bbox"]
    st = min(4, max(0, int(bv["est_storeys"])))
    if st == 0:
        continue
    x0 = max(0, int(bb[0] * 20))
    x1 = min(1200, int(bb[3] * 20) + 1)
    y0 = max(0, int(bb[1] * 20))
    y1 = min(1200, int(bb[4] * 20) + 1)
    sub = bld_mask[x0:x1, y0:y1]
    img[x0:x1, y0:y1][sub] = storey_colors[st]

# Dark crisp 1-px outline around every building footprint
bld_edge = np.zeros_like(bld_mask)
bld_edge[1:, :] |= bld_mask[1:, :] & ~bld_mask[:-1, :]
bld_edge[:-1, :] |= bld_mask[:-1, :] & ~bld_mask[1:, :]
bld_edge[:, 1:] |= bld_mask[:, 1:] & ~bld_mask[:, :-1]
bld_edge[:, :-1] |= bld_mask[:, :-1] & ~bld_mask[:, 1:]
img[bld_edge] = np.array([62, 42, 34], dtype=np.float32)

# Subtle 5 m coordinate grid lines (every 100 px)
for g in range(100, 1200, 100):
    img[g, :, :] = img[g, :, :] * 0.88 + 255 * 0.12
    img[:, g, :] = img[:, g, :] * 0.88 + 255 * 0.12

# Convert [ix, iy] (Blender X right, Y up) -> image [row, col] (Y top-down, X left-right)
rgb_clean = np.clip(img, 0, 255).astype(np.uint8)
rgb_img = np.transpose(rgb_clean, (1, 0, 2))[::-1, :, :].copy()

# Save clean 1200x1200 base raster (used by render_plan_maps.ps1 to create all annotated maps + final D1_site_survey_5cm.png)
tmp_base = MAPS / "_base_5cm_1200.png"
save_png_rgb(tmp_base, rgb_img)
print(f"Exported base 1200x1200 (5cm/px) PNG -> {tmp_base} ({tmp_base.stat().st_size // 1024} KB)")
