"""A-STAGEA-B2-01: backwards-compatibility check of the shared-helper edit (copy of verification/A-STAGEA-B1-01/scripts/check_compat_5a.py,
extended to the Batch 5A data set):
  * src/favela_res/unit.py  - opt-in entrance_recess entry key steps="outward" (a spec without it builds exactly as before);
  * src/favela_res/annex.py - unchanged in this task (checked anyway).
Builds every existing spec with the committed module (git HEAD, passed as --head-unit / --head-annex) and with the working module, on the
same ground functions (a deterministic synthetic one and the protected layout's L.ground_z), and compares every component's vertices,
faces and materials exactly plus the returned info:
  units:   composition_v2_units.UNITS (R1/R2) + cl08_pilot.UNITS (CL08, R4) + stagea_5a.UNITS (Batch 5A, R5);
  annexes: cl08_pilot / stagea_5a ANNEXES (build_annex), QUINTAL_WALL + B03_GAP_GATE (build_boundary_wall), INFILL (build_infill).
Pure Python (Blender's interpreter):
    blender -b --factory-startup --python-exit-code 1 --python check_compat_5b.py -- --head-unit <file> --head-annex <file> --out <json>
"""
import copy, hashlib, importlib.util, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE))
import _safe_layout as SL  # noqa: E402
L = SL.install(REPO)
import favela_res  # noqa: E402
from favela_res import unit as NEW_U, annex as NEW_A  # noqa: E402
from favela_res.data import composition_v2_units as CU, cl08_pilot as CL, stagea_5a as S5A  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
A = {k: Path(argv[argv.index("--" + k) + 1]).resolve() for k in ("head-unit", "head-annex", "out")}


def load(path, name):
    spec = importlib.util.spec_from_file_location("favela_res." + name, path)
    m = importlib.util.module_from_spec(spec)
    m.__package__ = "favela_res"
    spec.loader.exec_module(m)
    return m


OLD_U, OLD_A = load(A["head-unit"], "unit_head"), load(A["head-annex"], "annex_head")


def gz_syn(x, y):
    return -0.35 + 0.047 * x - 0.031 * y + 0.01 * ((x * 7 + y * 3) % 5)


def sig(c):
    h = hashlib.md5()
    for k in sorted(c):
        mb = c[k]
        h.update(repr((k, [tuple(round(v, 9) for v in p) for p in mb.v], mb.f, mb.m, mb.mats)).encode())
    return h.hexdigest()


def same(fa, fb, spec, *gz):
    ra, rb = fa(copy.deepcopy(spec), *gz), fb(copy.deepcopy(spec), *gz)
    sa, sb = sig(ra[0]), sig(rb[0])
    info = lambda r: json.dumps(r[1:], sort_keys=True, default=str)
    return sa == sb and info(ra) == info(rb), sa, sb


def wl_ground(x, y):
    return L.ground_z(x, y)


rows = []
for gname, g in (("synthetic", gz_syn), ("layout_ground_z", wl_ground)):
    for src, units in (("composition_v2_units", CU.UNITS), ("cl08_pilot", CL.UNITS), ("stagea_5a", S5A.UNITS)):
        for u in units:
            ok, sa, sb = same(OLD_U.build_unit, NEW_U.build_unit, u, g)
            rows.append(dict(kind="unit", source=src, id=u["id"], ground=gname, identical=ok, head=sa, new=sb))
    for src, ans in (("cl08_pilot", CL.ANNEXES), ("stagea_5a", S5A.ANNEXES)):
        for an in ans:
            ok, sa, sb = same(OLD_A.build_annex, NEW_A.build_annex, an, g)
            rows.append(dict(kind="annex", source=src, id=an["id"], ground=gname, identical=ok, head=sa, new=sb))
    for src, fn, spec in (("cl08_pilot", "build_boundary_wall", CL.QUINTAL_WALL), ("cl08_pilot", "build_infill", CL.INFILL),
                          ("stagea_5a", "build_boundary_wall", S5A.B03_GAP_GATE), ("stagea_5a", "build_boundary_wall", S5A.QUINTAL_WALL),
                          ("stagea_5a", "build_infill", S5A.INFILL)):
        ok, sa, sb = same(getattr(OLD_A, fn), getattr(NEW_A, fn), spec, g)
        rows.append(dict(kind=fn, source=src, id=spec["id"], ground=gname, identical=ok, head=sa, new=sb))
n_ok = sum(r["identical"] for r in rows)
res = dict(checked=len(rows), identical=n_ok, passed=n_ok == len(rows), head_unit_md5=hashlib.md5(A["head-unit"].read_bytes()).hexdigest(),
           head_annex_md5=hashlib.md5(A["head-annex"].read_bytes()).hexdigest(), rows=rows)
SL.check(REPO)
A["out"].parent.mkdir(parents=True, exist_ok=True)
A["out"].write_text(json.dumps(res, indent=1), encoding="utf-8")
print("COMPAT_5B", res["passed"], f"{n_ok}/{len(rows)}")
