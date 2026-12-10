"""A-STAGEA-B2-01: isolated export helper (pattern of verification/A-STAGEA-B1-01/scripts/export_r5_stagea_5a.py). Reuses
src/export_unity_composition_v2_r1.py unchanged and only redirects its fixed identifiers (source md5, FBX/JSON names).

The reused exporter deletes every other *.fbx in its output folder, and export/ holds the protected R3 / R4 / R5 FBX files, so it writes into
an empty temporary staging folder; only the two R6 files are then copied into export/ (never overwriting). The JSON version becomes
composition_v2_integrated_r6_stagea_5b; the c1_fix, hf_fix, integration, rear_facade_fix, mkt_interior_v2, cl08_pilot and stagea_5a blocks are
carried over from the R5 JSON unchanged and a stagea_5b block (with the CABLE_Pole_P_1 reroute note) is added.

    blender -b --factory-startup --python-exit-code 1 --python export_r6_stagea_5b.py -- \
        --base blend/active/favela_neighborhood_composition_v2_integrated_r6_stagea_5b.blend --md5 <r6 md5> --out export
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
FBX = "favela_composition_v2_integrated_r6_stagea_5b.fbx"
DATA = "favela_composition_v2_integrated_r6_stagea_5b.json"
R5_JSON = REPO / "export" / "favela_composition_v2_integrated_r5_stagea_5a.json"
PROTECTED = ["favela_composition_v2_integrated_r3_mkt_v2.fbx", "favela_composition_v2_integrated_r4_cl08.fbx",
             "favela_composition_v2_integrated_r5_stagea_5a.fbx", "favela_composition_v2_integrated_r5_stagea_5a.json"]
VD = REPO / "verification" / "A-STAGEA-B2-01" / "data"
assert hashlib.md5(base.read_bytes()).hexdigest() == want, "R6 source checksum differs from the verified one"
assert base.name == "favela_neighborhood_composition_v2_integrated_r6_stagea_5b.blend"
assert out == REPO / "export", f"unexpected destination {out}"
assert not (out / FBX).exists() and not (out / DATA).exists(), "refusing to overwrite an existing R6 export"
pre = json.loads((VD / "precheck_r6.json").read_text(encoding="utf-8"))
assert pre["result"] == "PASS" and pre["r6"]["md5"] == want, "pre-export gate has not passed on this R6 source"
log = json.loads((VD / "r6_source_log.json").read_text(encoding="utf-8"))
assert log["out"]["md5"] == want
r5 = json.loads(R5_JSON.read_text(encoding="utf-8"))
prot = {f: hashlib.md5((out / f).read_bytes()).hexdigest() for f in PROTECTED}

stage = Path(tempfile.mkdtemp(prefix="s5b_export_"))
assert not any(stage.iterdir())
sys.argv = [sys.argv[0], "--", "--base", str(base), "--out", str(stage)]
ex.EXPECTED_MD5 = want
ex.FBX_NAME = FBX
ex.DATA_NAME = DATA
ex.main()

dp = stage / DATA
data = json.loads(dp.read_text(encoding="utf-8"))
data["version"] = "composition_v2_integrated_r6_stagea_5b"
for k in ("c1_fix", "hf_fix", "integration", "rear_facade_fix", "mkt_interior_v2", "cl08_pilot", "stagea_5a"):
    data[k] = r5[k]
s5 = [o for o in data["objects"] if o["name"].startswith("S5B_")]
cab = log["cable"]
data["stagea_5b"] = {
    "task": "A-STAGEA-B2-01", "base": "composition_v2_integrated_r5_stagea_5a", "base_source_md5": r5["source_md5"],
    "plots": ["C01", "C02", "C03", "C04", "E01", "E02", "E03", "F01", "F02"],
    "clusters": {k: [k] for k in ("C01", "C02", "C03", "C04", "E01", "E02", "E03", "F01", "F02")},
    "collection": "NEW_STAGEA_5B", "prefix": "S5B_",
    "units": {k: {kk: v.get(kk) for kk in ("family", "ffl_plan", "storeys", "W", "D", "door_steps", "rear_drain", "porao")}
              for k, v in log["units"].items()},
    "e01_chamfer": log["units"]["E01"].get("chamfer"),
    "annexes": {k: {kk: v[kk] for kk in ("host", "kind", "floor_z", "host_ffl", "internal_risers", "length", "depth")}
                for k, v in log["annexes"].items()},
    "internal_risers_note": log["internal_risers_note"], "zfix_iterations": log["zfix"]["iterations"],
    "cable_reroute": {"object": cab["object"], "note": "D-6a: only authorized edit to an R5 object; spline re-routed from the pole tops "
                      "to facade brackets on F01 along the slab band; end points and spline settings unchanged",
                      "points_r5": len(cab["old_points"]), "points_r6": len(cab["new_points"]), "z_world": cab["z_world"],
                      "anchors_local": cab["anchors_local"]},
    "objects": [o["name"] for o in s5], "roles": sorted({o["role"] for o in s5}),
    "checks": "verification/A-STAGEA-B2-01/data/precheck_r6.json"}
assert len(s5) == log["new_objects"], (len(s5), log["new_objects"])
dp.write_text(json.dumps(data, indent=1), encoding="utf-8")
shutil.copy2(stage / FBX, out / FBX)
shutil.copy2(dp, out / DATA)
shutil.rmtree(stage)
for f, m in prot.items():
    assert hashlib.md5((out / f).read_bytes()).hexdigest() == m, f"protected export changed: {f}"
res = {"fbx": FBX, "fbx_bytes": (out / FBX).stat().st_size, "fbx_md5": hashlib.md5((out / FBX).read_bytes()).hexdigest(),
       "json": DATA, "json_md5": hashlib.md5((out / DATA).read_bytes()).hexdigest(), "objects": len(data["objects"]), "s5b_objects": len(s5),
       "roles": data["stagea_5b"]["roles"], "protected_export_md5_unchanged": prot}
(VD / "export_r6_log.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
print("R6_EXPORT_DONE", json.dumps(res))
