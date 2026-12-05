"""A-CL08-PILOT-01B: isolated export helper (pattern of verification/A-MKT-INT-01/scripts/export_r3_mkt_v2.py). Reuses
src/export_unity_composition_v2_r1.py unchanged and only redirects its fixed identifiers (source md5, FBX/JSON names).

The reused exporter deletes every other *.fbx in its output folder, and export/ holds the protected R3 FBX, so it writes into an empty
temporary staging folder; only the two R4 files are then copied into export/ (never overwriting). The JSON version becomes
composition_v2_integrated_r4_cl08; the c1_fix, hf_fix, integration, rear_facade_fix and mkt_interior_v2 blocks are carried over from the
R3 JSON unchanged and a cl08_pilot block is added.

    blender -b --factory-startup --python-exit-code 1 --python export_r4_cl08.py -- \
        --base blend/active/favela_neighborhood_composition_v2_integrated_r4_cl08.blend --md5 <r4 md5> --out export
"""
import hashlib, json, shutil, sys, tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "src"))
import export_unity_composition_v2_r1 as ex  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
base = Path(argv[argv.index("--base") + 1]).resolve()
want = argv[argv.index("--md5") + 1]
out = Path(argv[argv.index("--out") + 1]).resolve()
FBX = "favela_composition_v2_integrated_r4_cl08.fbx"
DATA = "favela_composition_v2_integrated_r4_cl08.json"
R3_JSON = REPO / "export" / "favela_composition_v2_integrated_r3_mkt_v2.json"
assert hashlib.md5(base.read_bytes()).hexdigest() == want, "R4 source checksum differs from the verified one"
assert base.name == "favela_neighborhood_composition_v2_integrated_r4_cl08.blend"
assert out == REPO / "export", f"unexpected destination {out}"
assert not (out / FBX).exists() and not (out / DATA).exists(), "refusing to overwrite an existing R4 export"
pre = json.loads((REPO / "verification/A-CL08-PILOT-01/phase4b/data/precheck_r4.json").read_text(encoding="utf-8"))
assert pre["result"] == "PASS" and pre["r4"]["md5"] == want, "pre-export gate has not passed on this R4 source"
log = json.loads((REPO / "verification/A-CL08-PILOT-01/phase4b/data/r4_source_log.json").read_text(encoding="utf-8"))
assert log["out"]["md5"] == want
r3 = json.loads(R3_JSON.read_text(encoding="utf-8"))
r3_fbx_md5 = hashlib.md5((REPO / "export" / "favela_composition_v2_integrated_r3_mkt_v2.fbx").read_bytes()).hexdigest()

stage = Path(tempfile.mkdtemp(prefix="cl08_export_"))
assert not any(stage.iterdir())
sys.argv = [sys.argv[0], "--", "--base", str(base), "--out", str(stage)]
ex.EXPECTED_MD5 = want
ex.FBX_NAME = FBX
ex.DATA_NAME = DATA
ex.main()

dp = stage / DATA
data = json.loads(dp.read_text(encoding="utf-8"))
data["version"] = "composition_v2_integrated_r4_cl08"
for k in ("c1_fix", "hf_fix", "integration", "rear_facade_fix", "mkt_interior_v2"):
    data[k] = r3[k]
cl = [o for o in data["objects"] if o["name"].startswith("CL08_")]
data["cl08_pilot"] = {
    "task": "A-CL08-PILOT-01B", "base": "composition_v2_integrated_r3_mkt_v2", "base_source_md5": r3["source_md5"],
    "plots": ["D01", "D02", "D03", "D04"], "collection": "NEW_CL08", "prefix": "CL08_",
    "units": {k: {kk: v[kk] for kk in ("family", "ffl_plan", "storeys", "door_steps", "recess")} for k, v in log["units"].items()},
    "annexes": {k: {kk: v[kk] for kk in ("host", "kind", "floor_z", "host_ffl", "internal_risers", "drain")} for k, v in log["annexes"].items()},
    "wedges": {k: {kk: v[kk] for kk in v if kk != "objects"} for k, v in log["wedges"].items()},
    "internal_risers_note": log["internal_risers_note"], "zfix": log["zfix"],
    "objects": [o["name"] for o in cl], "roles": sorted({o["role"] for o in cl}),
    "checks": "verification/A-CL08-PILOT-01/phase4b/data/precheck_r4.json"}
assert len(cl) == log["new_objects"], (len(cl), log["new_objects"])
dp.write_text(json.dumps(data, indent=1), encoding="utf-8")
shutil.copy2(stage / FBX, out / FBX)
shutil.copy2(dp, out / DATA)
shutil.rmtree(stage)
assert hashlib.md5((REPO / "export" / "favela_composition_v2_integrated_r3_mkt_v2.fbx").read_bytes()).hexdigest() == r3_fbx_md5
res = {"fbx": FBX, "fbx_bytes": (out / FBX).stat().st_size, "fbx_md5": hashlib.md5((out / FBX).read_bytes()).hexdigest(),
       "json": DATA, "json_md5": hashlib.md5((out / DATA).read_bytes()).hexdigest(), "objects": len(data["objects"]), "cl08_objects": len(cl),
       "r3_fbx_md5_unchanged": r3_fbx_md5}
(REPO / "verification/A-CL08-PILOT-01/phase4b/data/export_r4_log.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
print("R4_EXPORT_DONE", json.dumps(res))
