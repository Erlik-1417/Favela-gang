using System.Collections.Generic; using System.Globalization; using System.Linq; using UnityEngine;
namespace Scene1Mockup
{
    /// <summary>A-SCENE1-CORNER-01 plan data (from mockup_layout.json) the safety net and the reachable floor. Coordinates are Blender metres; Unity = (-X, Z, -Y).</summary>
    public class S1Data
    {
        public class Row { public string key, id; public float[] v; }
        public readonly List<Row> rows = new List<Row>();
        public S1Data(string text)
        {
            foreach (var l in text.Split('\n')) { var p = l.Trim('\r').Split('\t'); if (p.Length < 2) continue; rows.Add(new Row { key = p[0], id = p[1], v = p.Skip(2).Select(x => float.Parse(x, CultureInfo.InvariantCulture)).ToArray() }); }
        }
        public IEnumerable<Row> All(string k) => rows.Where(r => r.key == k);
        public Row One(string k) => rows.First(r => r.key == k);
        public static Vector3 U(float x, float y, float z) => new Vector3(-x, z, -y);
        public static Vector3 U(Vector3 b) => new Vector3(-b.x, b.z, -b.y);
        public static Vector3 B(Vector3 u) => new Vector3(-u.x, -u.z, u.y);
        /// <summary>Unity yaw that looks along a Blender azimuth.</summary>
        public static float Yaw(float az) { float a = az * Mathf.Deg2Rad; return Mathf.Atan2(-Mathf.Cos(a), -Mathf.Sin(a)) * Mathf.Rad2Deg; }
        public static List<Vector3> Line3(float[] v) { var r = new List<Vector3>(); for (int i = 0; i + 2 < v.Length; i += 3) r.Add(new Vector3(v[i], v[i + 1], v[i + 2])); return r; }
        public Vector3[] Line(string k) { var v = One(k).v; var r = new Vector3[v.Length / 3]; for (int i = 0; i < r.Length; i++) r[i] = new Vector3(v[3 * i], v[3 * i + 1], v[3 * i + 2]); return r; }
        public static Vector2[] Poly(float[] v, int from = 0) { var r = new Vector2[(v.Length - from) / 2]; for (int i = 0; i < r.Length; i++) r[i] = new Vector2(v[from + 2 * i], v[from + 2 * i + 1]); return r; }

        // ---------- terrace edge ----------
        float[][] front;   // the eleven pieces that face the street, west to east
        /// <summary>y of the terrace edge at x; NaN beside the terrace.</summary>
        public float EdgeY(float x)
        {
            if (front == null) front = All("edge").Take(11).Select(r => r.v).Where(v => v[2] > v[0] + .01f).ToArray();
            foreach (var v in front) if (x >= v[0] && x < v[2]) return Mathf.Lerp(v[1], v[3], (x - v[0]) / (v[2] - v[0])); return float.NaN;
        }
        /// <summary>On the terrace or north of it, not on the stair and not in the street. The call lines of the street do not count there.</summary>
        public bool OnTerrace(Vector2 p) { float e = EdgeY(p.x); return !float.IsNaN(e) && p.y >= e; }

        // ---------- safety net and reachable floor: 0.1 m grids made by net.py from the built scene ----------
        // net = every place the child can stand, grown by 1.0 m, so its edge lies at least 0.5 m behind every real wall and gate.
        public const float Cell = .1f; public const int N = 620; bool[][] nets; float[][] reach; List<Vector2Int>[] rims; public int State;   // State 0 = roadworks (age 3), 1 = finished street
        static int I(float v) => Mathf.RoundToInt(v / Cell);
        public void BuildRegion()
        {
            nets = new[] { new bool[N * N], new bool[N * N] }; rims = new List<Vector2Int>[2]; reach = Enumerable.Range(0, 4).Select(_ => Enumerable.Repeat(float.NaN, N * N).ToArray()).ToArray();
            for (int s = 0; s < 2; s++)
            {
                var net = nets[s]; foreach (var r in All("net" + s)) { int y = int.Parse(r.id); for (int k = 0; k < r.v.Length; k += 2) for (int x = (int)r.v[k]; x <= (int)r.v[k + 1]; x++) net[y * N + x] = true; }
                for (int q = 1; q <= 2; q++) foreach (var r in All($"reach{s}_{q}")) { int y = int.Parse(r.id), x0 = (int)r.v[0]; for (int k = 1; k < r.v.Length; k++) reach[2 * s + q - 1][y * N + x0 + k - 1] = r.v[k] / 100f; }
                rims[s] = new List<Vector2Int>(); for (int y = 1; y < N - 1; y++) for (int x = 1; x < N - 1; x++) if (net[y * N + x] && !(net[y * N + x - 1] && net[y * N + x + 1] && net[(y - 1) * N + x] && net[(y + 1) * N + x])) rims[s].Add(new Vector2Int(x, y));
            }
        }
        float[] Floor(int preset) => reach[2 * State + (preset == 2 ? 1 : 0)];
        public bool InNet(Vector2 p) { int x = I(p.x), y = I(p.y); return x >= 0 && y >= 0 && x < N && y < N && nets[State][y * N + x]; }
        /// <summary>Distance from p to the floor that preset 1 or 2 can reach (up to 1 m), and the floor height there.</summary>
        public float ReachDistance(Vector2 p, int preset, out float z)
        {
            var r = Floor(preset); int cx = I(p.x), cy = I(p.y); float best = 1f; z = float.NaN;
            for (int y = Mathf.Max(0, cy - 10); y <= Mathf.Min(N - 1, cy + 10); y++) for (int x = Mathf.Max(0, cx - 10); x <= Mathf.Min(N - 1, cx + 10); x++) { float h = r[y * N + x]; if (float.IsNaN(h)) continue; float d = (new Vector2(x * Cell, y * Cell) - p).magnitude; if (d < best) { best = d; z = h; } }
            return best;
        }
        public IEnumerable<Vector3> ReachCells(int preset, int step) { var r = Floor(preset); for (int y = 0; y < N; y += step) for (int x = 0; x < N; x += step) if (!float.IsNaN(r[y * N + x])) yield return new Vector3(x * Cell, y * Cell, r[y * N + x]); }
        public static bool Inside(Vector2 p, Vector2[] q) { bool c = false; for (int i = 0, j = q.Length - 1; i < q.Length; j = i++) if (q[i].y > p.y != q[j].y > p.y && p.x < (q[j].x - q[i].x) * (p.y - q[i].y) / (q[j].y - q[i].y) + q[i].x) c = !c; return c; }
        /// <summary>Nearest place inside the safety net (Blender XY); returns p itself when it is already inside.</summary>
        public Vector2 Clamp(Vector2 p)
        {
            if (nets == null) BuildRegion(); var rim = rims[State]; if (rim.Count == 0 || InNet(p)) return p;
            Vector2 at = p; float best = 1e9f; foreach (var c in rim) { var q = new Vector2(c.x * Cell, c.y * Cell); float d = (q - p).sqrMagnitude; if (d < best) { best = d; at = q; } } return at;
        }
    }
}
