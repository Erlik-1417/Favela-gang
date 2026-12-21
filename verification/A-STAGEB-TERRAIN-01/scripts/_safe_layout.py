"""Import guard (copied unchanged from verification/A-CL08-PILOT-01/phase4b/scripts for A-STAGEA-B1-01 and A-STAGEA-B2-01; origin A-CL08-PILOT-01B): load src/neighborhood_layout_v3.py with its pickle cache redirected to a temp copy, so that
importing favela_res can never rewrite the tracked src/_layout_v3.pkl (its mtime equals the source's in a fresh worktree).
Call install(REPO) before `import favela_res...`; check(REPO) afterwards asserts the protected pickle is unchanged."""
import hashlib, os, shutil, sys, tempfile, time, types
from pathlib import Path

PKL_MD5 = "5d91a5b3f312043d14ba118eaffbad60"


def install(repo):
    repo = Path(repo)
    src = repo / "src" / "neighborhood_layout_v3.py"
    pkl = repo / "src" / "_layout_v3.pkl"
    assert hashlib.md5(pkl.read_bytes()).hexdigest() == PKL_MD5, "protected layout pickle changed"
    tmp = Path(tempfile.mkdtemp(prefix="cl08_layout_"))
    shutil.copy2(pkl, tmp / pkl.name)
    t = time.time() + 60
    os.utime(tmp / pkl.name, (t, t))
    code = src.read_text(encoding="utf-8")
    needle = "os.path.dirname(os.path.abspath(__file__))"
    assert code.count(needle) == 1
    code = code.replace(needle, repr(str(tmp)))
    mod = types.ModuleType("neighborhood_layout_v3")
    mod.__file__ = str(src)
    sys.modules["neighborhood_layout_v3"] = mod
    if str(repo / "src") not in sys.path:
        sys.path.insert(0, str(repo / "src"))
    exec(compile(code, str(src), "exec"), mod.__dict__)
    return mod


def check(repo):
    pkl = Path(repo) / "src" / "_layout_v3.pkl"
    assert hashlib.md5(pkl.read_bytes()).hexdigest() == PKL_MD5, "protected layout pickle changed"
