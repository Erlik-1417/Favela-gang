"""A-SCENE1-LANE-02: heights of the old ground along the two open edges of the first stair, from the dump of the last delivery (read-only).
Blender's python: extract_stair_edges.py <dump folder of A-SCENE1-LANE-01>   writes ../data/stair_edges.json
south: ground just south of y = 15.65, every 2 cm from x = 20.20 to 22.00. east: ground just east of x = 22.00 and at x = 22.36, every 5 cm from y = 15.65 to 19.15. Only TERRAIN_* objects count; the thin cement patch S1_Patch_1 lies on top."""
import json, sys
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H))
from geo import Geo
g = Geo(sys.argv[1])
top = lambda x, y: next(round(h, 4) for h, n in g.down(x, y, 3.2, 3) if n.startswith("TERRAIN_"))
xs = [round(20.20 + .02 * i, 3) for i in range(91)]; ys = [round(15.65 + .05 * i, 3) for i in range(71)]
out = dict(task="A-SCENE1-LANE-02", source="TERRAIN_* in the scene dump of A-SCENE1-LANE-01", south=dict(y=15.65, x=xs, z=[top(max(x, 20.205), 15.648) for x in xs]), east=dict(x=22.0, y=ys, z=[top(22.004, y) for y in ys]), east_end=dict(x=22.36, y=ys, z=[top(22.36, y) for y in ys]))
(H.parent / "data/stair_edges.json").write_text(json.dumps(out) + "\n", encoding="utf-8", newline="\n"); print(out["south"]["z"][::6], out["east"]["z"][::6], out["east_end"]["z"][::6])
