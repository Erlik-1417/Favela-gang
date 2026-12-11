"""A-STAGEA-B3-01: isolated export helper (pattern of verification/A-STAGEA-B2-01/scripts/export_r6_stagea_5b.py). Reuses
src/export_unity_composition_v2_r1.py unchanged and only redirects its fixed identifiers (source md5, FBX/JSON names).

The reused exporter deletes every other *.fbx in its output folder, and export/ holds the protected R3 / R4 / R5 / R6 FBX files, so it writes
into an empty temporary staging folder; only the two R7 files are then copied into export/ (never overwriting). The JSON version becomes
composition_v2_integrated_r7_stagea_final; the c1_fix ... stagea_5b blocks are carried over from the R6 JSON unchanged and a stagea_5c block
(kiosks, street-edge curbs, CABLE_S4_Service reroute note) is added.

    blender -b --factory-startup --python-exit-code 1 --python export_r7_stagea_final.py --         --base blend/active/favela_neighborhood_composition_v2_integrated_r7_stagea_final.blend --md5 <r7 md5> --out export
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
FBX = "favela_composition_v2_integrated_r7_stagea_final.fbx"
DATA = "favela_composition_v2_integrated_r7_stagea_final.json"
R6_JSON = REPO / "export" / "favela_composition_v2_integrated_r6_stagea_5b.json"
PROTECTED = ["favela_composition_v2_integrated_r3_mkt_v2.fbx", "favela_composition_v2_integrated_r4_cl08.fbx",
             "favela_composition_v2_integrated_r5_stagea_5a.fbx", "favela_composition_v2_integrated_r5_stagea_5a.json",
             "favela_composition_v2_integrated_r6_stagea_5b.fbx", "favela_composition_v2_integrated_r6_stagea_5b.json"]
VD = REPO / "verification" / "A-STAGEA-B3-01" / "data"
assert hashlib.md5(base.read_bytes()).hexdigest() == want, "R7 source checksum differs from the verified one"
assert base.name == "favela_neighborhood_composition_v2_integrated_r7_stagea_final.blend"
assert out == REPO / "export", f"unexpected destination {out}"
assert not (out / FBX).exists() and not (out / DATA).exists(), "refusing to overwrite an existing R7 export"
pre = json.loads((VD / "precheck_r7.json").read_text(encoding="utf-8"))
assert pre["result"] == "PASS" and pre["r7"]["md5"] == want, "pre-export gate has not passed on this R7 source"
log = json.loads((VD / "r7_source_log.json").read_text(encoding="utf-8"))
assert log["out"]["md5"] == want
r6 = json.loads(R6_JSON.read_text(encoding="utf-8"))
prot = {f: hashlib.md5((out / f).read_bytes()).hexdigest() for f in PROTECTED}

stage = Path(tempfile.mkdtemp(prefix="s5c_export_"))
assert not any(stage.iterdir())
sys.argv = [sys.argv[0], "--", "--base", str(base), "--out", str(stage)]
ex.EXPECTED_MD5 = want
ex.FBX_NAME = FBX
ex.DATA_NAME = DATA
ex.main()

dp = stage / DATA
data = json.loads(dp.read_text(encoding="utf-8"))
data["version"] = "composition_v2_integrated_r7_stagea_final"
for k in ("c1_fix", "hf_fix", "integration", "rear_facade_fix", "mkt_interior_v2", "cl08_pilot", "stagea_5a", "stagea_5b"):
    data[k] = r6[k]
s5 = [o for o in data["objects"] if o["name"].startswith("S5C_")]
cab = log["cable"]
data["stagea_5c"] = {
    "task": "A-STAGEA-B3-01", "base": "composition_v2_integrated_r6_stagea_5b", "base_source_md5": r6["source_md5"],
    "plots": sorted(log["units"]), "collection": "NEW_STAGEA_5C", "prefix": "S5C_",
    "units": {k: {kk: v.get(kk) for kk in ("family", "use", "ffl_built", "W", "D", "shift_x", "shift_y", "door_steps", "sheet_roof", "drains", "porao")}
              for k, v in log["units"].items()},
    "street_edge": {"rule": log["street_edge_rule"], "stats": log["street_edge_stats"],
                    "hosts": {k: dict(batch=v["batch"], panels=len(v["panels"])) for k, v in log["street_edge"].items()}},
    "zfix_iterations": log["zfix"]["iterations"],
    "cable_reroute": {"object": cab["object"], "note": "D-6a: only authorized edit to an R6 object; spline re-routed from pole P_1 to facade "
                      "brackets on A04's front parapet, then to the V2 S4 service bracket from the street side; end points and spline settings unchanged",
                      "points_r6": len(cab["old_points"]), "points_r7": len(cab["new_points"]), "z_world": cab["z_world"],
                      "anchors_local": cab["anchors_local"]},
    "objects": [o["name"] for o in s5], "roles": sorted({o["role"] for o in s5}),
    "checks": "verification/A-STAGEA-B3-01/data/precheck_r7.json",
    "revision_1": {"note": "Owner Play Mode: kiosks A01-A03 removed; S5B_F02 rebuilt in place with a floor-1 cantilevered balcony + steel "
                   "railing in front of the floor-1 door (the stagea_5b block above is the R6 record)", "f02": log.get("f02_rebuild")}}
assert len(s5) == log["new_objects"], (len(s5), log["new_objects"])
dp.write_text(json.dumps(data, indent=1), encoding="utf-8")
shutil.copy2(stage / FBX, out / FBX)
shutil.copy2(dp, out / DATA)
shutil.rmtree(stage)
for f, m in prot.items():
    assert hashlib.md5((out / f).read_bytes()).hexdigest() == m, f"protected export changed: {f}"
res = {"fbx": FBX, "fbx_bytes": (out / FBX).stat().st_size, "fbx_md5": hashlib.md5((out / FBX).read_bytes()).hexdigest(),
       "json": DATA, "json_md5": hashlib.md5((out / DATA).read_bytes()).hexdigest(), "objects": len(data["objects"]), "s5c_objects": len(s5),
       "roles": data["stagea_5c"]["roles"], "protected_export_md5_unchanged": prot}
(VD / "export_r7_log.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
print("R7_EXPORT_DONE", json.dumps(res))
