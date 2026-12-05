"""A-MKT-INT-01: isolated export helper (adapted from A-R1-INTEGRATE-02/scripts/export_integrated_r2.py). Reuses
src/export_unity_composition_v2_r1.py unchanged and only redirects its fixed identifiers (source md5, FBX/JSON names; destination asserted).
The JSON version becomes composition_v2_integrated_r3_mkt_v2; c1_fix, hf_fix, integration and rear_facade_fix blocks are preserved from R2;
mkt_interior_v2 is added.
    blender -b --factory-startup --python-exit-code 1 --python export_r3_mkt_v2.py -- \
        --base blend/active/favela_neighborhood_composition_v2_integrated_r3_mkt_v2.blend --md5 <r3 md5> --out export
"""
import hashlib, json, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "src"))
import export_unity_composition_v2_r1 as ex  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
base = Path(argv[argv.index("--base") + 1]).resolve()
want = argv[argv.index("--md5") + 1]
out = Path(argv[argv.index("--out") + 1]).resolve()
FBX = "favela_composition_v2_integrated_r3_mkt_v2.fbx"
DATA = "favela_composition_v2_integrated_r3_mkt_v2.json"
assert hashlib.md5(base.read_bytes()).hexdigest() == want, "R3 source checksum differs from the verified one"
assert base.name == "favela_neighborhood_composition_v2_integrated_r3_mkt_v2.blend"
assert out == REPO / "export", f"unexpected destination {out}"
assert not (out / FBX).exists() and not (out / DATA).exists(), "refusing to overwrite an existing R3 export"
assert not list(out.glob("*.fbx")), "export/ top level holds other FBX files; the reused exporter would delete them"
r2_json = json.loads((REPO / "export/unity_comp_v2_integrated_r2/favela_comp_v2_integrated_r2_data.json").read_text(encoding="utf-8"))
log = json.loads((REPO / "verification/A-MKT-INT-01/data/r3_source_edit_log.json").read_text(encoding="utf-8"))
ex.EXPECTED_MD5 = want
ex.FBX_NAME = FBX
ex.DATA_NAME = DATA
ex.main()

dp = out / DATA
data = json.loads(dp.read_text(encoding="utf-8"))
data["version"] = "composition_v2_integrated_r3_mkt_v2"
for k in ("c1_fix", "hf_fix", "integration", "rear_facade_fix"):
    data[k] = r2_json[k]
data["mkt_interior_v2"] = {
    "task": "A-MKT-INT-01", "layout": "Alternative A (classic Brazilian neighborhood grocery)", "base": "composition_v2_integrated_r2",
    "base_source_md5": "ff6f234f62e29eb3bd38784a65a9919e", "shell": {k: log["shell"][k] for k in ("r2_faces", "r3_faces", "added_partition_faces",
                                                                                                  "material_slots_r3", "doorway")},
    "fixtures": {k: {"faces": v["faces"], "materials": v["materials"]} for k, v in log["objects"].items()},
    "checks": "verification/A-MKT-INT-01/data/precheck_r3.json"}
dp.write_text(json.dumps(data, indent=1), encoding="utf-8")
print("R3_EXPORT_DONE", FBX, DATA)
