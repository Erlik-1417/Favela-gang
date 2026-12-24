using System.Collections.Generic; using System.Globalization; using System.Linq; using UnityEngine;
namespace Scene1Mockup
{
    /// <summary>A-SCENE1-MOCKUP-02 plan data (from mockup_layout.json) and the walkable region. Coordinates are Blender metres; Unity = (-X, Z, -Y).</summary>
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
        public Vector3[] Line(string k) { var v = One(k).v; var r = new Vector3[v.Length / 3]; for (int i = 0; i < r.Length; i++) r[i] = new Vector3(v[3 * i], v[3 * i + 1], v[3 * i + 2]); return r; }
        public static Vector2[] Poly(float[] v, int from = 0) { var r = new Vector2[(v.Length - from) / 2]; for (int i = 0; i < r.Length; i++) r[i] = new Vector2(v[from + 2 * i], v[from + 2 * i + 1]); return r; }

        // ---------- walkable region: union of capsules around path segments, discs and convex polygons ----------
        struct Cap { public Vector2 a, b; public float r; }
        List<Cap> caps; List<Vector2[]> polys;
        // Reach to each side of every route_out segment. In the lanes it is larger than the lane, so the real walls stop the player.
        // Only at openings (terrace edge, stair 1, the open ground beside stair 2, the lot) does the limit itself stop the player.
        static readonly float[] Reach = { .95f, .78f, .95f, 1.6f, 1.6f, 1.6f, 1.6f, 1.6f, 2.4f, 1.75f, 1.6f, 1.6f, 1.6f, 1.9f, 2.2f, 2.0f, 1.8f, 1.6f, 2.3f, 2.1f, 2.0f, 2.8f, 2.8f, 1.7f, 1.55f };
        void AddCap(float ax, float ay, float bx, float by, float r) => caps.Add(new Cap { a = new Vector2(ax, ay), b = new Vector2(bx, by), r = r });
        public void BuildRegion()
        {
            caps = new List<Cap>(); polys = new List<Vector2[]>();
            var r = Line("route_out"); for (int i = 0; i + 1 < r.Length; i++) caps.Add(new Cap { a = r[i], b = r[i + 1], r = Reach[i] });
            var p = Line("passage"); for (int i = 0; i + 1 < p.Length; i++) caps.Add(new Cap { a = p[i], b = p[i + 1], r = 1.2f });
            AddCap(18.6f, 17.6f, 16.9f, 17.75f, 1.5f);      // lane between S1_A1 and W1, away from the bank beside stair 1
            AddCap(15.1f, 17.6f, 15.1f, 15.6f, 1.0f);       // up to gate a
            AddCap(15.2f, 24.5f, 13.75f, 24.5f, 1.1f);      // up to closure b, discoverable 1
            AddCap(10.5f, 38.5f, 9.0f, 38.65f, 1.0f);       // discoverable 2
            AddCap(25.3f, 37.9f, 29.5f, 37.7f, 3.2f);       // the wider part in front of CL08_D04
            polys.Add(new[] { new Vector2(20.0f, 48.6f), new Vector2(22.7f, 47.6f), new Vector2(25.5f, 48.5f), new Vector2(26.6f, 53.2f), new Vector2(22.3f, 53.2f), new Vector2(20.4f, 51.6f) }); // up to gate c, discoverable 3
            polys.Add(Poly(One("lot").v));
            var q = One("apron").v; polys.Add(new[] { new Vector2(q[0], q[1]), new Vector2(q[2], q[1]), new Vector2(q[2], q[3]), new Vector2(q[0], q[3]) });
            // the level ground between market corner, apron and lot; the route crosses it
            polys.Add(new[] { new Vector2(31.15f, 29.6f), new Vector2(33.12f, 29.6f), new Vector2(33.63f, 35.42f), new Vector2(33.2f, 36.6f), new Vector2(31.3f, 38.2f), new Vector2(31.15f, 38.2f) });
        }
        static Vector2 OnSeg(Vector2 p, Vector2 a, Vector2 b) { var d = b - a; float l = d.sqrMagnitude; return l < 1e-9f ? a : a + d * Mathf.Clamp01(Vector2.Dot(p - a, d) / l); }
        public static bool Inside(Vector2 p, Vector2[] q) { bool c = false; for (int i = 0, j = q.Length - 1; i < q.Length; j = i++) if (q[i].y > p.y != q[j].y > p.y && p.x < (q[j].x - q[i].x) * (p.y - q[i].y) / (q[j].y - q[i].y) + q[i].x) c = !c; return c; }
        /// <summary>Nearest allowed point (Blender XY); returns p itself when it is already allowed.</summary>
        public Vector2 Clamp(Vector2 p)
        {
            if (caps == null) BuildRegion();
            float best = float.MaxValue; Vector2 at = p;
            foreach (var c in caps) { var n = OnSeg(p, c.a, c.b); float d = (p - n).magnitude; if (d <= c.r) return p; if (d - c.r < best) { best = d - c.r; at = n + (p - n) / d * c.r; } }
            foreach (var q in polys)
            {
                if (Inside(p, q)) return p;
                for (int i = 0; i < q.Length; i++) { var n = OnSeg(p, q[i], q[(i + 1) % q.Length]); float d = (p - n).magnitude; if (d < best) { best = d; at = n; } }
            }
            return at;
        }
    }
}
