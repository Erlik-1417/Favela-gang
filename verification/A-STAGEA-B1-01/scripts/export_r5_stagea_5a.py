"""A-STAGEA-B1-01: isolated export helper (pattern of verification/A-CL08-PILOT-01/phase4b/scripts/export_r4_cl08.py). Reuses
src/export_unity_composition_v2_r1.py unchanged and only redirects its fixed identifiers (source md5, FBX/JSON names).

The reused exporter deletes every other *.fbx in its output folder, and export/ holds the protected R3 / R4 FBX files, so it writes into an
empty temporary staging folder; only the two R5 files are then copied into export/ (never overwriting). The JSON version becomes
composition_v2_integrated_r5_stagea_5a; the c1_fix, hf_fix, integration, rear_facade_fix, mkt_interior_v2 and cl08_pilot blocks are carried
over from the R4 JSON unchanged and a stagea_5a block is added.

    blender -b --factory-startup --python-exit-code 1 --python export_r5_stagea_5a.py -- \
        --base blend/active/favela_neighborhood_composition_v2_integrated_r5_stagea_5a.blend --md5 <r5 md5> --out export
"""
import hashlib, json, shutil, sys, tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "src"))
import export_unity_composition_v2_r1 as ex  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
base = Path(argv[argv.index("--base") + 1]).resolve()
want = argv[argv.index("--md5") + 1]
out = Path(argv[argv.index("--out") + 1]).resolve()
FBX = "favela_composition_v2_integrated_r5_stagea_5a.fbx"
DATA = "favela_composition_v2_integrated_r5_stagea_5a.json"
R4_JSON = REPO / "export" / "favela_composition_v2_integrated_r4_cl08.json"
PROTECTED = ["favela_composition_v2_integrated_r3_mkt_v2.fbx", "favela_composition_v2_integrated_r4_cl08.fbx"]
VD = REPO / "verification" / "A-STAGEA-B1-01" / "data"
assert hashlib.md5(base.read_bytes()).hexdigest() == want, "R5 source checksum differs from the verified one"
assert base.name == "favela_neighborhood_composition_v2_integrated_r5_stagea_5a.blend"
assert out == REPO / "export", f"unexpected destination {out}"
assert not (out / FBX).exists() and not (out / DATA).exists(), "refusing to overwrite an existing R5 export"
pre = json.loads((VD / "precheck_r5.json").read_text(encoding="utf-8"))
assert pre["result"] == "PASS" and pre["r5"]["md5"] == want, "pre-export gate has not passed on this R5 source"
log = json.loads((VD / "r5_source_log.json").read_text(encoding="utf-8"))
assert log["out"]["md5"] == want
r4 = json.loads(R4_JSON.read_text(encoding="utf-8"))
prot = {f: hashlib.md5((out / f).read_bytes()).hexdigest() for f in PROTECTED}

stage = Path(tempfile.mkdtemp(prefix="s5a_export_"))
assert not any(stage.iterdir())
sys.argv = [sys.argv[0], "--", "--base", str(base), "--out", str(stage)]
ex.EXPECTED_MD5 = want
ex.FBX_NAME = FBX
ex.DATA_NAME = DATA
ex.main()

dp = stage / DATA
data = json.loads(dp.read_text(encoding="utf-8"))
data["version"] = "composition_v2_integrated_r5_stagea_5a"
for k in ("c1_fix", "hf_fix", "integration", "rear_facade_fix", "mkt_interior_v2", "cl08_pilot"):
    data[k] = r4[k]
s5 = [o for o in data["objects"] if o["name"].startswith("S5A_")]
data["stagea_5a"] = {
    "task": "A-STAGEA-B1-01", "base": "composition_v2_integrated_r4_cl08", "base_source_md5": r4["source_md5"],
    "plots": ["B01", "B02", "B03", "B04", "D05", "D06"], "clusters": {"CL01": ["B01", "B02"], "CL03": ["B03", "B04"], "CL10": ["D05", "D06"]},
    "collection": "NEW_STAGEA_5A", "prefix": "S5A_",
    "units": {k: {kk: v[kk] for kk in ("family", "ffl_plan", "storeys", "door_steps", "rear_drain", "stepped_base")} for k, v in log["units"].items()},
    "annexes": {k: {kk: v[kk] for kk in ("host", "kind", "floor_z", "host_ffl", "internal_risers", "door_end")} for k, v in log["annexes"].items()},
    "closures": {k: {kk: v[kk] for kk in v if kk != "objects"} for k, v in log["closures"].items()},
    "internal_risers_note": log["internal_risers_note"], "zfix_iterations": log["zfix"]["iterations"],
    "objects": [o["name"] for o in s5], "roles": sorted({o["role"] for o in s5}),
    "checks": "verification/A-STAGEA-B1-01/data/precheck_r5.json"}
assert len(s5) == log["new_objects"], (len(s5), log["new_objects"])
dp.write_text(json.dumps(data, indent=1), encoding="utf-8")
shutil.copy2(stage / FBX, out / FBX)
shutil.copy2(dp, out / DATA)
shutil.rmtree(stage)
for f, m in prot.items():
    assert hashlib.md5((out / f).read_bytes()).hexdigest() == m, f"protected export changed: {f}"
res = {"fbx": FBX, "fbx_bytes": (out / FBX).stat().st_size, "fbx_md5": hashlib.md5((out / FBX).read_bytes()).hexdigest(),
       "json": DATA, "json_md5": hashlib.md5((out / DATA).read_bytes()).hexdigest(), "objects": len(data["objects"]), "s5a_objects": len(s5),
       "roles": data["stagea_5a"]["roles"], "protected_fbx_md5_unchanged": prot}
(VD / "export_r5_log.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
print("R5_EXPORT_DONE", json.dumps(res))
