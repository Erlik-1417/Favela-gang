"""A-R1-INTEGRATE-01: isolated export helper. Reuses src/export_unity_composition_v2_r1.py unchanged (imported as a module) and only
redirects its fixed R1 identifiers: expected source md5 and FBX/JSON names (destination given by --out, asserted). After export the JSON
'version' is set to composition_v2_integrated_r1 and both fixes are recorded. The source .blend is never saved.

    blender --background --factory-startup --python-exit-code 1 --python export_integrated_r1.py -- \
        --base blend/active/favela_neighborhood_composition_v2_integrated_r1.blend --out export/unity_comp_v2_integrated_r1
"""
import hashlib, json, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "src"))
import export_unity_composition_v2_r1 as ex  # noqa: E402

INT_MD5 = "7fd203177b768b722ae0deb12b85c304"   # verified by verify_integrated_source.py
argv = sys.argv[sys.argv.index("--") + 1:]
base = Path(argv[argv.index("--base") + 1]).resolve()
out = Path(argv[argv.index("--out") + 1]).resolve()
assert hashlib.md5(base.read_bytes()).hexdigest() == INT_MD5, "integrated source checksum changed"
assert out.name == "unity_comp_v2_integrated_r1" and out.parent.name == "export" and out.parents[1] == REPO, f"unexpected destination {out}"
ex.EXPECTED_MD5 = INT_MD5
ex.FBX_NAME = "Favela_CompositionV2_IntegratedR1.fbx"
ex.DATA_NAME = "favela_comp_v2_integrated_r1_data.json"
ex.main()

dp = out / ex.DATA_NAME
data = json.loads(dp.read_text(encoding="utf-8"))
data["version"] = "composition_v2_integrated_r1"
data["c1_fix"] = {"task": "A-R1-C1-FIX-01", "object": "BLD_M1_Mercadinho_Shell", "panel_front_blender_x": 49.005, "wall_blender_x": 49.0,
                  "panel_rear_blender_x": 48.94, "panel_y": [14.2, 15.1], "panel_z": [1.05, 3.15]}
data["hf_fix"] = {"task": "A-R1-HOME-FACADE-FIX-01", "object": "BLD_Residential_001_Concrete_Gray",
                  "columns": {"MID": {"bbox_x": [24.0, 24.22], "plane": {"-Y": [17.6, 17.595]}},
                              "SW": {"bbox_x": [22.595, 22.82], "plane": {"-X": [22.6, 22.595], "-Y": [17.6, 17.595]}}},
                  "z": [5.5, 8.3], "moved_vertices": 30}
data["integration"] = {"task": "A-R1-INTEGRATE-01", "c1_source_md5": "3134f408831eb862237c3a2f13b51865", "hf_source_md5": "353451ed03ba73a2a0d8f341caf17df8"}
dp.write_text(json.dumps(data, indent=1), encoding="utf-8")
print("INT_EXPORT_DONE", ex.FBX_NAME, ex.DATA_NAME)
