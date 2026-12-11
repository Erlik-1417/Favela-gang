"""A-STAGEA-B3-01: backwards-compatibility check (copy of verification/A-STAGEA-B2-01/scripts/check_compat_5b.py, extended to the Batch 5B data
set). Batch 5C edits no shared helper (src/favela_res/unit.py and annex.py are unchanged; the 5C data module only adds two kiosk-only OPEN keys
"counter14" / "counter16" that no existing spec uses), so this proves every existing spec still builds byte-identically with the 5C data
module imported:
Builds every existing spec with the committed module (git HEAD, passed as --head-unit / --head-annex) and with the working module, on the
same ground functions (a deterministic synthetic one and the protected layout's L.ground_z), and compares every component's vertices,
faces and materials exactly plus the returned info:
  units:   composition_v2_units.UNITS (R1/R2) + cl08_pilot.UNITS (CL08, R4) + stagea_5a.UNITS (Batch 5A, R5) + stagea_5b.UNITS (Batch 5B, R6);
  annexes: cl08_pilot / stagea_5a / stagea_5b ANNEXES (build_annex), QUINTAL_WALL + B03_GAP_GATE (build_boundary_wall), INFILL (build_infill).
Revision 1 (Owner Play Mode, 2026-12-12): stagea_5b.py F02 gains a floor-1 balcony (authorized). With --head-5b (git HEAD stagea_5b.py) the
check also compares every Batch 5B unit / annex spec dict with HEAD's: all non-F02 specs must be identical, F02 may differ only in "balcony".
Pure Python (Blender's interpreter):
    blender -b --factory-startup --python-exit-code 1 --python check_compat_5c.py -- --head-unit <file> --head-annex <file> --out <json>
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
from favela_res.data import composition_v2_units as CU, cl08_pilot as CL, stagea_5a as S5A, stagea_5b as S5B  # noqa: E402
from favela_res.data import stagea_5c as S5C  # noqa: E402,F401  (imported first-hand: its OPEN additions must not change any spec)

argv = sys.argv[sys.argv.index("--") + 1:]
A = {k: Path(argv[argv.index("--" + k) + 1]).resolve() for k in ("head-unit", "head-annex", "out") + (("head-5b",) if "--head-5b" in argv else ())}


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
    for src, units in (("composition_v2_units", CU.UNITS), ("cl08_pilot", CL.UNITS), ("stagea_5a", S5A.UNITS), ("stagea_5b", S5B.UNITS)):
        for u in units:
            ok, sa, sb = same(OLD_U.build_unit, NEW_U.build_unit, u, g)
            rows.append(dict(kind="unit", source=src, id=u["id"], ground=gname, identical=ok, head=sa, new=sb))
    for src, ans in (("cl08_pilot", CL.ANNEXES), ("stagea_5a", S5A.ANNEXES), ("stagea_5b", S5B.ANNEXES)):
        for an in ans:
            ok, sa, sb = same(OLD_A.build_annex, NEW_A.build_annex, an, g)
            rows.append(dict(kind="annex", source=src, id=an["id"], ground=gname, identical=ok, head=sa, new=sb))
    for src, fn, spec in (("cl08_pilot", "build_boundary_wall", CL.QUINTAL_WALL), ("cl08_pilot", "build_infill", CL.INFILL),
                          ("stagea_5a", "build_boundary_wall", S5A.B03_GAP_GATE), ("stagea_5a", "build_boundary_wall", S5A.QUINTAL_WALL),
                          ("stagea_5a", "build_infill", S5A.INFILL)):
        ok, sa, sb = same(getattr(OLD_A, fn), getattr(NEW_A, fn), spec, g)
        rows.append(dict(kind=fn, source=src, id=spec["id"], ground=gname, identical=ok, head=sa, new=sb))
spec_rows = []
if "head-5b" in A:                                   # Revision 1: Batch 5B spec data vs git HEAD (F02 balcony is the only allowed change)
    import types
    H5B = types.ModuleType("favela_res.data.stagea_5b_head")
    H5B.__package__, H5B.__file__ = "favela_res.data", str(A["head-5b"])
    code = A["head-5b"].read_text(encoding="utf-8")
    needle = "ROOT = Path(__file__).resolve().parents[3]"
    assert code.count(needle) == 1
    exec(compile(code.replace(needle, f"ROOT = Path({str(REPO)!r})"), str(A["head-5b"]), "exec"), H5B.__dict__)   # HEAD file read from a temp copy
    js = lambda d: json.dumps(d, sort_keys=True, default=str)  # noqa: E731
    for kind, new_l, old_l in (("unit_spec", S5B.UNITS, H5B.UNITS), ("annex_spec", S5B.ANNEXES, H5B.ANNEXES)):
        old_d = {d["id"]: d for d in old_l}
        for d in new_l:
            o = old_d[d["id"]]
            diff = sorted(k for k in set(d) | set(o) if js(d.get(k)) != js(o.get(k)))
            allowed = ["balcony"] if (kind == "unit_spec" and d["id"] == "F02") else []
            spec_rows.append(dict(kind=kind, source="stagea_5b", id=d["id"], identical=not diff, diff_keys=diff, ok=diff == allowed))
        assert sorted(old_d) == sorted(x["id"] for x in new_l)
n_ok = sum(r["identical"] for r in rows)
res = dict(checked=len(rows), identical=n_ok, passed=n_ok == len(rows) and all(r["ok"] for r in spec_rows),
           spec_data=dict(checked=len(spec_rows), non_f02_identical=sum(r["identical"] for r in spec_rows if r["id"] != "F02"),
                          non_f02=sum(1 for r in spec_rows if r["id"] != "F02"), all_ok=all(r["ok"] for r in spec_rows),
                          head_5b_md5=hashlib.md5(A["head-5b"].read_bytes()).hexdigest() if "head-5b" in A else None, rows=spec_rows), head_unit_md5=hashlib.md5(A["head-unit"].read_bytes()).hexdigest(),
           head_annex_md5=hashlib.md5(A["head-annex"].read_bytes()).hexdigest(), rows=rows)
SL.check(REPO)
A["out"].parent.mkdir(parents=True, exist_ok=True)
A["out"].write_text(json.dumps(res, indent=1), encoding="utf-8")
print("COMPAT_5C", res["passed"], f"{n_ok}/{len(rows)}", "spec_data", json.dumps({k: v for k, v in res["spec_data"].items() if k != "rows"}))
