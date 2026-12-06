"""A-CL08-PILOT-01B: backwards-compatibility check of src/favela_res/unit.py (opt-in 1.1 keys). Builds every existing unit spec of
favela_res.data.composition_v2_units with the committed unit.py (git HEAD, passed as --head) and with the working unit.py, on the same
deterministic ground function, and compares every component's vertices, faces and materials exactly. Pure Python (Blender's interpreter).
    python check_unit_compat.py --head <unit.py at HEAD> --out verification/A-CL08-PILOT-01/phase4b/data/unit_compat.json
"""
import hashlib, importlib.util, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(HERE))
import _safe_layout as SL  # noqa: E402
SL.install(REPO)
import favela_res  # noqa: E402
from favela_res import unit as NEW  # noqa: E402
from favela_res.core import COMP  # noqa: E402
from favela_res.data import composition_v2_units as CU  # noqa: E402
argv = sys.argv[1:]
head = Path(argv[argv.index("--head") + 1]).resolve()
out = Path(argv[argv.index("--out") + 1]).resolve()
spec = importlib.util.spec_from_file_location("favela_res.unit_head", head, submodule_search_locations=None)
OLD = importlib.util.module_from_spec(spec)
OLD.__package__ = "favela_res"
spec.loader.exec_module(OLD)


def gz(x, y):
    return -0.35 + 0.047 * x - 0.031 * y + 0.01 * ((x * 7 + y * 3) % 5)


def sig(c):
    h = hashlib.md5()
    for k in COMP:
        mb = c[k]
        h.update(repr((k, [tuple(round(v, 9) for v in p) for p in mb.v], mb.f, mb.m, mb.mats)).encode())
    return h.hexdigest()


rows, same = [], 0
for u in CU.UNITS:
    a, ia = OLD.build_unit(u, gz)
    b, ib = NEW.build_unit(u, gz)
    sa, sb = sig(a), sig(b)
    ok = sa == sb and json.dumps(ia, sort_keys=True, default=str) == json.dumps(ib, sort_keys=True, default=str)
    same += ok
    rows.append(dict(unit=u["id"], identical=ok, head=sa, new=sb))
res = dict(units=len(rows), identical=same, passed=same == len(rows), head_md5=hashlib.md5(head.read_bytes()).hexdigest(), rows=rows)
SL.check(REPO)
out.write_text(json.dumps(res, indent=1), encoding="utf-8")
print("UNIT_COMPAT", res["passed"], f"{same}/{len(rows)}")
