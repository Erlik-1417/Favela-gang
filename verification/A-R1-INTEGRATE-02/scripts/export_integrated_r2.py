"""A-R1-INTEGRATE-02: isolated export helper (adapted from A-R1-INTEGRATE-01/scripts/export_integrated_r1.py). Reuses
src/export_unity_composition_v2_r1.py unchanged and only redirects its fixed identifiers (source md5, FBX/JSON names; destination asserted).
The JSON version becomes composition_v2_integrated_r2; c1_fix, hf_fix and integration blocks are preserved; rear_facade_fix is added.
    blender -b --factory-startup --python-exit-code 1 --python export_integrated_r2.py --         --base blend/active/favela_neighborhood_composition_v2_integrated_r2.blend --out export/unity_comp_v2_integrated_r2
"""
import hashlib, json, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "src"))
import export_unity_composition_v2_r1 as ex  # noqa: E402

R2_MD5 = "ff6f234f62e29eb3bd38784a65a9919e"   # verified by verify_r2_source.py
argv = sys.argv[sys.argv.index("--") + 1:]
base = Path(argv[argv.index("--base") + 1]).resolve()
out = Path(argv[argv.index("--out") + 1]).resolve()
assert hashlib.md5(base.read_bytes()).hexdigest() == R2_MD5, "R2 source checksum changed"
assert out.name == "unity_comp_v2_integrated_r2" and out.parent.name == "export" and out.parents[1] == REPO, f"unexpected destination {out}"
assert not out.exists() or not any(out.iterdir()), f"refusing to overwrite {out}"
r1_json = json.loads((REPO / "export/unity_comp_v2_integrated_r1/favela_comp_v2_integrated_r1_data.json").read_text(encoding="utf-8"))
ex.EXPECTED_MD5 = R2_MD5
ex.FBX_NAME = "Favela_CompositionV2_IntegratedR2.fbx"
ex.DATA_NAME = "favela_comp_v2_integrated_r2_data.json"
ex.main()

dp = out / ex.DATA_NAME
data = json.loads(dp.read_text(encoding="utf-8"))
data["version"] = "composition_v2_integrated_r2"
for k in ("c1_fix", "hf_fix", "integration"):
    data[k] = r1_json[k]
data["rear_facade_fix"] = {
    "task": "A-R1-INTEGRATE-02", "base": "composition_v2_integrated_r1", "base_source_md5": "7fd203177b768b722ae0deb12b85c304",
    "upper_columns": {"object": "BLD_Residential_001_Concrete_Gray", "z": [5.5, 8.3], "moved_vertices": 36,
                      "NW": {"bbox_x": [22.595, 22.82], "bbox_y": [24.78, 25.005], "plane": {"-X": [22.6, 22.595], "+Y": [25.0, 25.005]}},
                      "NE": {"bbox_x": [29.78, 30.005], "bbox_y": [24.78, 25.005], "plane": {"+X": [30.0, 30.005], "+Y": [25.0, 25.005]}}},
    "ground_corners": {"object": "BLD_Residential_001_Brick_Red", "z": [2.4, 5.3], "moved_vertices": 72, "plane": {"+Y": [25.0, 24.78]},
                       "west_x": [22.6, 22.82], "east_x": [29.78, 30.0], "islands": 6}}
dp.write_text(json.dumps(data, indent=1), encoding="utf-8")
print("R2_EXPORT_DONE", ex.FBX_NAME, ex.DATA_NAME)
