"""Composition V2 Playable Slice R1: export favela_neighborhood_composition_test_v2.blend for Unity URP.

Read-only on the .blend: it is opened, objects are un-parented / converted IN MEMORY for the export, and the file is NEVER saved.
Reference pipeline: src/export_unity_test.py (V10 home export, kept untouched).

    blender --background --factory-startup --python-exit-code 1 --python src/export_unity_composition_v2_r1.py -- \
        --base blend/approved/favela_neighborhood_composition_test_v2.blend --out export/unity_comp_v2_playable_r1

Writes (dedicated export directory, versioned names)
    <out>/Favela_CompositionV2_R1.fbx        every visible, render-enabled mesh/text/curve object of Composition V2 (world transforms baked
                                              into object transforms; door leaves keep their hinge pivot) + 4 axis probes
    <out>/favela_comp_v2_r1_data.json        materials (from the node trees, viewport colour fallback), per-object role (static / door /
                                              visual), expected world bounds, door hinges + swing, sun/ambient, source md5
Excluded on purpose: cameras, lights, FX_Haze_PreviewOnly, the 1.75 m REF figures (Blender-only scale references).
"""
import hashlib
import json
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

SRC = Path(__file__).resolve().parent
sys.path.insert(0, str(SRC))
import lookdev_pass_a as la  # noqa: E402

FBX_NAME = "Favela_CompositionV2_R1.fbx"
DATA_NAME = "favela_comp_v2_r1_data.json"
EXPECTED_MD5 = "dbbc540cbca4bdfcd4ea0281bcef0492"   # composition_test_v2.blend as inspected on 2026-12-02
# moving door leaves of the approved V10.1 home (hinge = object origin) and the direction each swings INTO the house (world = block axes)
DOORS = {"BLD_Residential_001_Door_Front": (0.0, 1.0, 0.0), "BLD_Residential_001_Door_East": (-1.0, 0.0, 0.0)}
VISUAL_SUFFIX = ("_Decals", "_Window_Sash", "_Glass_Dark", "_Int_Liner", "_Interior_Cards", "_Sign_PTBR")
VISUAL_PARTS = ("_Fabric_", "Cable", "CABLE_", "SIGN_", "ALLEY_Decals")
EXCLUDE_PREFIX = ("FIG_", "FX_")
UNITY_SUN_INTENSITY = 1.6  # same starting value as the V10 Unity scene; NOT calibrated against Blender


def log(msg):
    print(f"[export_r1] {msg}")


def lin_to_srgb_hex(rgb):
    def enc(c):
        c = max(0.0, min(1.0, c))
        return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
    return "#" + "".join(f"{round(enc(c) * 255):02X}" for c in rgb[:3])


def material_spec(mat):
    """Same rules as export_unity_test.material_spec for image-based materials; procedural / blockout materials fall back to their
    viewport colour (temporary flat URP materials for this slice)."""
    spec = {"name": mat.name, "surface": "opaque", "baseMap": "", "normalMap": "", "maskMap": "",
            "colorHex": lin_to_srgb_hex(mat.diffuse_color), "tiling": [1.0, 1.0], "smoothness": 0.3, "metallic": 0.0, "alpha": 1.0,
            "source": "viewport_colour"}
    nt = mat.node_tree if mat.use_nodes else None
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None) if nt else None
    if bsdf is None:
        return spec
    images = {n.image.name: n for n in nt.nodes if n.type == "TEX_IMAGE" and n.image}
    for name in images:
        if name.endswith("_BaseColor.png"):
            spec["baseMap"] = name
        elif name.endswith("_Normal.png"):
            spec["normalMap"] = name
        elif name.endswith("_Mask.png"):
            spec["maskMap"] = name
    mapping = next((n for n in nt.nodes if n.type == "MAPPING"), None)
    if mapping is not None and spec["baseMap"]:
        s = mapping.inputs["Scale"].default_value
        spec["tiling"] = [round(s[0], 5), round(s[1], 5)]
    tint = next((n for n in nt.nodes if n.type == "VECT_MATH" and n.operation == "MULTIPLY"), None)
    if spec["baseMap"] and tint is not None:
        spec["colorHex"] = lin_to_srgb_hex(tint.inputs[1].default_value); spec["source"] = "texture+tint"
    elif spec["baseMap"]:
        spec["colorHex"] = "#FFFFFF"; spec["source"] = "texture"
    elif not bsdf.inputs["Base Color"].is_linked:
        spec["colorHex"] = lin_to_srgb_hex(bsdf.inputs["Base Color"].default_value); spec["source"] = "bsdf_base_colour"
    if not spec["maskMap"]:
        spec["smoothness"] = round(1.0 - bsdf.inputs["Roughness"].default_value, 3)
        spec["metallic"] = round(bsdf.inputs["Metallic"].default_value, 3)
    alpha_in = bsdf.inputs["Alpha"]
    if alpha_in.is_linked:
        spec["surface"] = "cutout" if alpha_in.links[0].from_node.type == "MATH" else "transparent"
    elif alpha_in.default_value < 0.999:
        spec["surface"] = "transparent"; spec["alpha"] = round(alpha_in.default_value, 3)
    trans = bsdf.inputs.get("Transmission Weight") or bsdf.inputs.get("Transmission")
    if spec["surface"] == "opaque" and trans is not None and not trans.is_linked and trans.default_value > 0.5:
        spec["surface"] = "transparent"; spec["alpha"] = 0.35
    return spec


def world_bbox(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    return [round(hi[i] - lo[i], 5) for i in range(3)], [round((hi[i] + lo[i]) / 2, 5) for i in range(3)]


def add_probe(name, center, mat, coll):
    me = bpy.data.meshes.new(name + "_mesh")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * 0.1 + center[0], v.co.y * 0.1 + center[1], v.co.z * 0.1 + center[2]))
    bm.to_mesh(me); bm.free()
    me.uv_layers.new(name="UVMap")
    me.materials.append(mat)
    obj = bpy.data.objects.new(name, me)
    coll.objects.link(obj)
    return obj


def role_of(name):
    if name in DOORS:
        return "door"
    if name.startswith(("TEST_",)) or name.endswith(VISUAL_SUFFIX) or any(p in name for p in VISUAL_PARTS):
        return "visual"
    return "static"


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    base = Path(argv[argv.index("--base") + 1] if "--base" in argv else Path(__file__).resolve().parents[1] / "blend/approved/favela_neighborhood_composition_test_v2.blend").resolve()
    out = Path(argv[argv.index("--out") + 1] if "--out" in argv else "export/unity_comp_v2_playable_r1").resolve()
    assert base.is_file(), f"base not found: {base}"
    md5 = hashlib.md5(base.read_bytes()).hexdigest()
    assert md5 == EXPECTED_MD5, f"source checksum changed: {md5} (expected {EXPECTED_MD5}); re-inspect before exporting"
    out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(base))
    log(f"opened {base} md5 {md5} (will NOT be saved)")
    vl = bpy.context.view_layer
    dg = bpy.context.evaluated_depsgraph_get()

    cands = [o for o in bpy.data.objects
             if o.type in ("MESH", "FONT", "CURVE") and not o.hide_render and o.visible_get() and not o.name.startswith(EXCLUDE_PREFIX)]
    skipped = sorted(o.name for o in bpy.data.objects if o.type in ("MESH", "FONT", "CURVE") and o not in cands)
    log(f"{len(cands)} candidate objects, skipped {skipped}")
    exp_coll = bpy.data.collections.new("ZZ_Export_R1")
    bpy.context.scene.collection.children.link(exp_coll)

    # text / curve objects -> real meshes with the same name and world transform (in memory only)
    export_objs = []
    converted = []
    for o in cands:
        if o.type == "MESH":
            export_objs.append(o)
            continue
        ev = o.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg)
        if not me.uv_layers:
            me.uv_layers.new(name="UVMap")
        name, mw = o.name, o.matrix_world.copy()
        o.name = name + "__src"
        n = bpy.data.objects.new(name, me)
        exp_coll.objects.link(n)
        n.matrix_world = mw
        export_objs.append(n)
        converted.append(name)
    # bake world transforms into each object's own transform (parents are empties that are not exported)
    for o in export_objs:
        mw = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = mw
    vl.update()

    probe_mat = bpy.data.materials["M_Plastic_OffWhite"]
    markers = {"TEST_Origin": (0, 0, 0), "TEST_Axis_X": (1, 0, 0), "TEST_Axis_Y": (0, 1, 0), "TEST_Axis_Z": (0, 0, 1)}
    export_objs += [add_probe(n, c, probe_mat, exp_coll) for n, c in markers.items()]

    for o in vl.objects:
        o.select_set(False)
    for o in export_objs:
        o.hide_set(False)
        o.select_set(True)
    vl.objects.active = export_objs[0]
    fbx = out / FBX_NAME
    for stale in out.glob("*.fbx"):
        if stale != fbx:
            stale.unlink()
    bpy.ops.export_scene.fbx(
        filepath=str(fbx), use_selection=True, object_types={"MESH"},
        apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", global_scale=1.0,
        axis_forward="-Z", axis_up="Y", use_space_transform=True, bake_space_transform=True,
        mesh_smooth_type="FACE", use_mesh_modifiers=True, use_custom_props=False,
        path_mode="STRIP", embed_textures=False, add_leaf_bones=False, bake_anim=False)
    assert fbx.is_file(), "FBX export failed"
    log(f"exported {len(export_objs)} objects -> {fbx} ({fbx.stat().st_size} bytes)")

    mats = sorted({m.name for o in export_objs for m in o.data.materials if m})
    objects = []
    for o in export_objs:
        dims, center = world_bbox(o)
        role = role_of(o.name)
        door = ({"hinge": [round(v, 5) for v in o.matrix_world.translation], "swing": list(DOORS[o.name])} if role == "door" else None)
        objects.append({"name": o.name, "role": role, "door": door, "dims": dims, "center": center,
                        "polygons": len(o.data.polygons), "materials": [m.name for m in o.data.materials if m]})
    assert all(n in [x["name"] for x in objects] for n in DOORS), "door leaves missing"
    assert "BLD_Residential_001_Gate_Balcony" in [x["name"] for x in objects], "balcony gate missing"
    gate = bpy.data.objects["BLD_Residential_001_Gate_Balcony"]

    rig = la.RIGS["warm"]
    sun = bpy.data.objects["SUN_Warm"]
    sun_dir = sun.matrix_world.to_quaternion() @ Vector((0, 0, -1))
    specs = [material_spec(bpy.data.materials[n]) for n in mats]
    textures = sorted({s[k] for s in specs for k in ("baseMap", "normalMap", "maskMap") if s[k]})
    missing_tex = [t for t in textures if not (Path(__file__).resolve().parents[1] / "textures" / t).is_file()]
    assert not missing_tex, f"textures missing on disk: {missing_tex}"
    data = {
        "version": "composition_v2_playable_r1", "fbx": fbx.name, "source_blend": base.name, "source_md5": md5,
        "materials": specs, "objects": objects, "converted_to_mesh": converted, "skipped": skipped,
        "markers": [{"name": n, "loc": list(c)} for n, c in markers.items()],
        "balconyGateHinge": [round(v, 5) for v in gate.matrix_world.translation],
        "sunDir": [round(v, 6) for v in sun_dir], "sunTempK": rig["sun_temp"], "sunIntensity": UNITY_SUN_INTENSITY,
        "ambientSky": rig["sky"], "ambientEquator": rig["equator"], "ambientGround": rig["ground"],
        "ambientScale": rig["ambient"], "fogColor": rig["haze_color"], "fogDensity": rig["haze_density"],
        "textures": textures,
    }
    (out / DATA_NAME).write_text(json.dumps(data, indent=1), encoding="utf-8")
    roles = {r: sum(1 for x in objects if x["role"] == r) for r in ("static", "door", "visual")}
    log(f"data: {len(mats)} materials, {len(objects)} objects {roles}, {len(textures)} textures, converted {converted}")
    print("EXPORT_DONE", json.dumps({"fbx": str(fbx), "objects": len(export_objs), "materials": len(mats), "roles": roles,
                                     "tris": sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in export_objs)}))


if __name__ == "__main__":
    main()
