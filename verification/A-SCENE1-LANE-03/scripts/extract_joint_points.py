"""A-SCENE1-LANE-02: border points of the visible ground of the corner in the last delivery on the two edges it shares with the lower lane. The grid lines of the lower lane run through them; with the same points the lane stays the same away from the stairs, although the second stair now covers a part of these edges.
blender -b --factory-startup --python-exit-code 1 --python extract_joint_points.py -- <worktree of A-SCENE1-LANE-01>     adds "joint" to ../data/stair_edges.json (run extract_stair_edges.py first)"""
import bpy, json, sys, numpy as np
from pathlib import Path
f = Path(__file__).resolve().parent.parent / "data/stair_edges.json"; bpy.ops.wm.open_mainfile(filepath=sys.argv[-1] + "/blend/active/favela_scene1_corner_r1.blend"); p = np.array([v.co[:] for v in bpy.data.objects["S1_Lane"].data.vertices], float); d = json.loads(f.read_text(encoding="utf-8"))
d["joint"] = dict(source="S1_Lane in blend/active/favela_scene1_corner_r1.blend of A-SCENE1-LANE-01", y=32.4, x=np.unique(p[(abs(p[:, 1] - 32.4) < 1e-5) & (p[:, 0] > 13.02), 0].round(5)).tolist(), x_edge=15.6, y_on_x_edge=np.unique(p[(abs(p[:, 0] - 15.6) < 1e-5) & (p[:, 1] < 34.4), 1].round(5)).tolist())
f.write_text(json.dumps(d) + "\n", encoding="utf-8", newline="\n"); print("JOINT", len(d["joint"]["x"]), len(d["joint"]["y_on_x_edge"]))
