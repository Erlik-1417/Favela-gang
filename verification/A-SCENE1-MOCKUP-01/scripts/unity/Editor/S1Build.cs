// A-SCENE1-MOCKUP-01: builds Assets/Scene1Mockup/Scene1_Mockup_R1.unity from R10. Runs only in the disposable Unity copy.
using System; using System.Collections.Generic; using System.IO; using System.Linq; using System.Text;
using Scene1Mockup; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering;
public static class S1Build
{
    const string Dir = "Assets/Scene1Mockup", Src = "Assets/Favela/Scenes/FavelaCompositionV2IntegratedR10_TerrainB3.unity", Dst = Dir + "/Scene1_Mockup_R1.unity";
    static StringBuilder log = new StringBuilder(); static Transform root; static S1Data D; static int meshNo;
    static void Say(string s) { log.AppendLine(s); }
    static Vector3 U(float x, float y, float z) => S1Data.U(x, y, z);
    static Material Mat(string n, float r, float g, float b)
    {
        var m = new Material(Shader.Find("Universal Render Pipeline/Lit")); m.SetColor("_BaseColor", new Color(r, g, b)); m.SetFloat("_Smoothness", 0.05f); m.SetFloat("_Metallic", 0); m.SetFloat("_SpecularHighlights", 0);
        AssetDatabase.CreateAsset(m, $"{Dir}/Materials/{n}.mat"); return m;
    }
    // ---- mesh helpers (triangle soup, flat normals) ----
    class Soup { public List<Vector3> v = new List<Vector3>(); public List<Vector3> n = new List<Vector3>();
        public void Tri(Vector3 a, Vector3 b, Vector3 c, Vector3 na, Vector3 nb, Vector3 nc) { v.Add(a); v.Add(b); v.Add(c); n.Add(na); n.Add(nb); n.Add(nc); }
        public Mesh Mesh(string name) { var m = new Mesh { name = name, indexFormat = IndexFormat.UInt32 }; m.SetVertices(v); m.SetNormals(n); m.SetTriangles(Enumerable.Range(0, v.Count).ToArray(), 0); m.RecalculateBounds(); return m; } }
    /// <summary>Convex prism from a Blender XY polygon.</summary>
    static void Prism(Soup s, Vector2[] p, float z0, float z1)
    {
        Vector3 mid = Vector3.zero; foreach (var q in p) mid += U(q.x, q.y, (z0 + z1) / 2) / p.Length;
        void Face(params Vector3[] f)
        {
            Vector3 nn = Vector3.zero; for (int i = 1; i + 1 < f.Length; i++) nn += Vector3.Cross(f[i] - f[0], f[i + 1] - f[0]); nn.Normalize();
            if (Vector3.Dot(nn, f[0] - mid) < 0) { Array.Reverse(f); nn = -nn; }
            for (int i = 1; i + 1 < f.Length; i++) s.Tri(f[0], f[i], f[i + 1], nn, nn, nn);
        }
        Face(p.Select(q => U(q.x, q.y, z1)).ToArray()); Face(p.Select(q => U(q.x, q.y, z0)).ToArray());
        for (int i = 0; i < p.Length; i++) { var a = p[i]; var b = p[(i + 1) % p.Length]; Face(U(a.x, a.y, z0), U(b.x, b.y, z0), U(b.x, b.y, z1), U(a.x, a.y, z1)); }
    }
    static Vector2[] Box(Vector2 a, Vector2 b, float half) { var d = (b - a).normalized; var q = new Vector2(-d.y, d.x) * half; return new[] { a - q, b - q, b + q, a + q }; }
    static Vector2[] Box(Vector2 c, float az, float w, float half) { float r = az * Mathf.Deg2Rad; var d = new Vector2(Mathf.Cos(r), Mathf.Sin(r)) * w / 2; return Box(c - d, c + d, half); }
    static GameObject Add(string name, Soup s, Material m, bool collider, Transform parent = null)
    {
        var mesh = s.Mesh(name); AssetDatabase.CreateAsset(mesh, $"{Dir}/Meshes/{++meshNo:000}_{name}.asset");
        var g = new GameObject(name); g.transform.SetParent(parent != null ? parent : root, false); g.AddComponent<MeshFilter>().sharedMesh = mesh; g.AddComponent<MeshRenderer>().sharedMaterial = m;
        if (collider) g.AddComponent<MeshCollider>().sharedMesh = mesh; return g;
    }
    /// <summary>Copy of a mesh with everything inside the convex Blender-space prism removed.</summary>
    static Soup CutOut(Transform t, Mesh m, Vector2[] poly, float z0, float z1)
    {
        var planes = new List<Plane>(); Vector2 c = Vector2.zero; foreach (var p in poly) c += p / poly.Length;
        for (int i = 0; i < poly.Length; i++) { var a = poly[i]; var b = poly[(i + 1) % poly.Length]; var nn = new Vector2(b.y - a.y, a.x - b.x).normalized; if (Vector2.Dot(nn, c - a) > 0) nn = -nn; planes.Add(new Plane(S1Data.U(nn.x, nn.y, 0), U(a.x, a.y, 0))); }
        planes.Add(new Plane(Vector3.up, new Vector3(0, z1, 0))); planes.Add(new Plane(Vector3.down, new Vector3(0, z0, 0)));
        var v = m.vertices; var n = m.normals; var s = new Soup();
        for (int sub = 0; sub < m.subMeshCount; sub++)
        {
            var tr = m.GetTriangles(sub);
            for (int i = 0; i < tr.Length; i += 3)
            {
                var poly3 = new List<(Vector3 p, Vector3 n)>(); for (int k = 0; k < 3; k++) poly3.Add((t.TransformPoint(v[tr[i + k]]), t.TransformDirection(n[tr[i + k]])));
                foreach (var pl in planes)
                {
                    var o = new List<(Vector3 p, Vector3 n)>(); var inn = new List<(Vector3 p, Vector3 n)>();
                    for (int k = 0; k < poly3.Count; k++)
                    {
                        var a = poly3[k]; var b = poly3[(k + 1) % poly3.Count]; float da = pl.GetDistanceToPoint(a.p), db = pl.GetDistanceToPoint(b.p);
                        if (da >= 0) o.Add(a); if (da <= 0) inn.Add(a);
                        if (da * db < 0) { float f = da / (da - db); var x = (Vector3.Lerp(a.p, b.p, f), Vector3.Lerp(a.n, b.n, f)); o.Add(x); inn.Add(x); }
                    }
                    for (int k = 1; k + 1 < o.Count; k++) if (Vector3.Cross(o[k].p - o[0].p, o[k + 1].p - o[0].p).sqrMagnitude > 1e-12f) s.Tri(o[0].p, o[k].p, o[k + 1].p, o[0].n, o[k].n, o[k + 1].n);
                    poly3 = inn; if (poly3.Count < 3) break;
                }
            }
        }
        return s;
    }
    static void Replace(GameObject g, Soup s, string name)
    {
        var mesh = s.Mesh(name); AssetDatabase.CreateAsset(mesh, $"{Dir}/Meshes/{++meshNo:000}_{name}.asset");
        g.transform.SetPositionAndRotation(Vector3.zero, Quaternion.identity); g.transform.localScale = Vector3.one; if ((g.transform.lossyScale - Vector3.one).magnitude > 1e-4f || g.transform.rotation != Quaternion.identity) throw new Exception("parent transform is not identity for " + g.name);
        g.GetComponent<MeshFilter>().sharedMesh = mesh; var c = g.GetComponent<MeshCollider>(); if (c != null) c.sharedMesh = mesh; g.GetComponent<MeshRenderer>().sharedMaterials = new[] { g.GetComponent<MeshRenderer>().sharedMaterial };
    }
    static float SegT(Vector2 p, Vector2 a, Vector2 b) => Mathf.Clamp01(Vector2.Dot(p - a, b - a) / (b - a).sqrMagnitude);
    static float PolyDist(Vector2 p, Vector2[] q) { bool c = false; float d = 1e9f; for (int i = 0, j = q.Length - 1; i < q.Length; j = i++) { if (q[i].y > p.y != q[j].y > p.y && p.x < (q[j].x - q[i].x) * (p.y - q[i].y) / (q[j].y - q[i].y) + q[i].x) c = !c; d = Mathf.Min(d, (p - Vector2.Lerp(q[i], q[j], SegT(p, q[i], q[j]))).magnitude); } return c ? 0 : d; }
    static float Smooth(float d, float flat, float blend) => 1 - Mathf.SmoothStep(0, 1, Mathf.Clamp01((d - flat) / blend));

    public static void Run()
    {
        try { Build(); } catch (Exception e) { Debug.LogError("S1BUILD_FAIL " + e); File.WriteAllText(Report(), log + "\nFAIL " + e); EditorApplication.Exit(1); }
    }
    static string Report() { var a = Environment.GetCommandLineArgs(); return a[Array.IndexOf(a, "-s1Report") + 1]; }
    static void Build()
    {
        foreach (var d in new[] { "Materials", "Meshes" }) { AssetDatabase.DeleteAsset($"{Dir}/{d}"); AssetDatabase.CreateFolder(Dir, d); }
        AssetDatabase.DeleteAsset(Dst); if (!AssetDatabase.CopyAsset(Src, Dst)) throw new Exception("scene copy failed");
        var layout = AssetDatabase.LoadAssetAtPath<TextAsset>(Dir + "/layout_params.txt"); D = new S1Data(layout.text); var scene = EditorSceneManager.OpenScene(Dst);
        Material mOld = Mat("Existing_MidGrey", .47f, .47f, .47f), mNew = Mat("New_LightGrey", .72f, .72f, .72f), mStair = Mat("Stair_NearWhite", .9f, .9f, .88f), mGround = Mat("Ground_DarkGrey", .33f, .33f, .33f),
            mMkt = Mat("Market_PaleBlue", .60f, .76f, .90f), mShop = Mat("Market_Shopfront_Orange", .95f, .42f, .05f), mWin = Mat("Market_Window_Cyan", .0f, .75f, .85f), mLot = Mat("Lot_PaleGreen", .62f, .82f, .52f),
            mSpot = Mat("Spot_Yellow", 1f, .85f, .05f), mClose = Mat("Closure_DarkRed", .40f, .05f, .05f), mFig = Mat("Figure_Grey", .5f, .5f, .5f);
        var all = scene.GetRootGameObjects().SelectMany(r => r.GetComponentsInChildren<Transform>(true)).ToList(); GameObject F(string n) { var l = all.Where(t => t.name == n).ToList(); if (l.Count != 1) throw new Exception($"{n}: {l.Count} objects"); return l[0].gameObject; }
        foreach (var r in D.All("hide").Concat(D.All("hideroot"))) { F(r.id).SetActive(false); Say("hidden (brief): " + r.id); }
        foreach (var t in all.Where(t => t.name.Contains("Decals"))) { t.gameObject.SetActive(false); Say("hidden (extra, flat decal cards, no collider): " + t.name); }
        // grey look; the backdrop, the hidden foliage and the player keep their materials
        foreach (var t in all)
        {
            var mr = t.GetComponent<MeshRenderer>(); if (mr == null || t.root.name == "StageB1_Backdrop" || t.root.name == "StageB3_Foliage" || t.root.name == "Player") continue;
            var m = t.name.StartsWith("TERRAIN_") && t.name != "TERRAIN_Stage1_Concrete_Gray" ? mGround : t.name.StartsWith("STAIR_") ? mStair : mOld; mr.sharedMaterials = Enumerable.Repeat(m, mr.sharedMaterials.Length).ToArray();
        }
        root = new GameObject("S1_Mockup").transform;
        var route = D.Line("route_out"); var pass = D.Line("passage"); var stairs = D.All("stair").ToList();

        // 1. parapet: cut the wall, keep the floor, low edge instead
        var pr = D.One("parapet"); var pg = F(pr.id); var pb = new[] { new Vector2(pr.v[0] - .05f, pr.v[2] - .1f), new Vector2(pr.v[1] + .05f, pr.v[2] - .1f), new Vector2(pr.v[1] + .05f, pr.v[3] + .02f), new Vector2(pr.v[0] - .05f, pr.v[3] + .02f) };
        Replace(pg, CutOut(pg.transform, pg.GetComponent<MeshFilter>().sharedMesh, pb, pr.v[4], 9f), "TerraceConcrete_NoWall"); 
        var s0 = new Soup(); Prism(s0, new[] { new Vector2(22f, 14.78f), new Vector2(37f, 14.78f), new Vector2(37f, 15.61f), new Vector2(22f, 15.61f) }, 2.3f, 2.455f); Prism(s0, new[] { new Vector2(22f, 14.80f), new Vector2(37f, 14.80f), new Vector2(37f, 15.0f), new Vector2(22f, 15.0f) }, 2.4f, 2.71f);
        Add("S1_TerraceCurb", s0, mNew, true); Say("parapet cut x 22-37, y 14.7-15.62 above z 2.45; curb top z 2.71 (0.28 m)");

        // 2. rail: gap across the route, and pieces standing inside new buildings
        var rail = D.One("rail"); var rg = F(rail.id); float ry = 49.48f, hw = rail.v[4] / 2; var railBox = new[] { new Vector2(14.3f, ry - hw), new Vector2(17.4f, ry - hw), new Vector2(17.4f, ry + hw), new Vector2(14.3f, ry + hw) };
        var rs = CutOut(rg.transform, rg.GetComponent<MeshFilter>().sharedMesh, railBox, 4f, 8f); var tmp = new GameObject("tmp");
        foreach (var b in D.All("building").Where(b => b.id == "S1_C2" || b.id == "S1_C3")) { rs = CutOut(tmp.transform, rs.Mesh("t"), S1Data.Poly(b.v, 2), 3f, 9f); Say("rail pieces inside " + b.id + " removed"); }
        UnityEngine.Object.DestroyImmediate(tmp); Replace(rg, rs, "RetainingRails_Gap"); Say($"rail gap y {ry - hw:0.00}-{ry + hw:0.00}");

        // 3. old flight under stair 2
        var sg = F("STAIR_District_Platforms"); var so = CutOut(sg.transform, sg.GetComponent<MeshFilter>().sharedMesh, new[] { new Vector2(11f, 32.5f), new Vector2(16f, 32.5f), new Vector2(16f, 37.5f), new Vector2(11f, 37.5f) }, -5f, 9f); Replace(sg, so, "DistrictStairs_NoFlight2"); Say("old flight under stair 2 removed (x 11-16, y 32.5-37.5)");

        // 4. stairs. n risers, n-1 treads: the first riser is at the plan start, the last one at the plan end.
        foreach (var st in stairs)
        {
            Vector2 a = new Vector2(st.v[0], st.v[1]), b = new Vector2(st.v[3], st.v[4]); float za = st.v[2], zb = st.v[5]; int n = (int)st.v[6]; float w = st.v[7] / 2; var s = new Soup();
            if (za < zb) { (a, b) = (b, a); (za, zb) = (zb, za); }               // a = top
            Vector2 d = (b - a).normalized; float L = (b - a).magnitude, tread = L / (n - 1), rise = (za - zb) / n;
            Prism(s, Box(a - d * .48f, a, 1.15f), za - .6f, za + .004f);
            for (int k = 1; k < n; k++) Prism(s, Box(a + d * tread * (k - 1), a + d * tread * k, w), zb - .5f, za - rise * k);
            Add(st.id, s, mStair, true); Say($"{st.id}: {n} risers of {rise:0.0000} m, {n - 1} treads of {tread:0.000} m, width {w * 2:0.00}");
        }

        // 5. terrain copy: follow the plan heights inside the corridors, level pad at the lot
        var tg = F("TERRAIN_District_Zones"); var src = tg.GetComponent<MeshFilter>().sharedMesh; var tm = UnityEngine.Object.Instantiate(src); tm.name = "Terrain_Scene1"; var tv = tm.vertices; int moved = 0; float up = 0, down = 0;
        float lotZ = 3.2f; var lot = S1Data.Poly(D.One("lot").v); var pads = new List<Vector2[]> { lot, new[] { new Vector2(21.45f, 29.16f), new Vector2(33.12f, 29.16f), new Vector2(33.63f, 35.42f), new Vector2(33.2f, 36.8f), new Vector2(31.4f, 38.4f), new Vector2(21.45f, 38.4f) }, new[] { lot[0], new Vector2(33.0f, 29.16f), new Vector2(33.0f, 35.5f), lot[3] } };
        // Ground under a stair and its top landing slab stays below the treads; from the last tread on it is level with the foot.
        bool UnderStair(Vector2 p, out float z)
        {
            z = 0; foreach (var st in stairs)
            {
                bool dn = st.v[2] > st.v[5]; Vector2 hi = dn ? new Vector2(st.v[0], st.v[1]) : new Vector2(st.v[3], st.v[4]), lo = dn ? new Vector2(st.v[3], st.v[4]) : new Vector2(st.v[0], st.v[1]); float top = Mathf.Max(st.v[2], st.v[5]), bot = Mathf.Min(st.v[2], st.v[5]), rise = (top - bot) / st.v[6];
                Vector2 d = (lo - hi).normalized, r = p - hi; float L = (lo - hi).magnitude, s = Vector2.Dot(r, d), lat = Mathf.Abs(r.x * d.y - r.y * d.x); if (lat > 1.05f || s < -.26f || s > L) continue;
                z = s > L - .30f ? bot : Mathf.Lerp(top - rise, bot, Mathf.Clamp01(s / L)) - .03f; return true;
            }
            return false;
        }
        var toW = tg.transform.localToWorldMatrix; var toL = tg.transform.worldToLocalMatrix;
        for (int i = 0; i < tv.Length; i++)
        {
            var b = S1Data.B(toW.MultiplyPoint3x4(tv[i])); if (b.z < -1f || b.x < 6 || b.x > 46 || b.y < 13 || b.y > 53) continue; var p = new Vector2(b.x, b.y);
            float best = 1e9f, zr = 0; for (int k = 0; k + 1 < route.Length; k++) { float t = SegT(p, route[k], route[k + 1]); float d = (p - Vector2.Lerp(route[k], route[k + 1], t)).magnitude; if (d < best - 1e-4f) { best = d; zr = Mathf.Lerp(route[k].z, route[k + 1].z, t); } }
            float dp = 1e9f, zp = 0; for (int k = 0; k + 1 < pass.Length; k++) { float t = SegT(p, pass[k], pass[k + 1]); float d = (p - Vector2.Lerp(pass[k], pass[k + 1], t)).magnitude; if (d < dp) { dp = d; zp = Mathf.Lerp(pass[k].z, pass[k + 1].z, t); } }
            float dl = pads.Min(q => PolyDist(p, q));
            float wr = Smooth(best, 1.05f, .8f), wp = Smooth(dp, .75f, .5f), wl = Smooth(dl, .25f, 1.0f); if (wr + wp + wl <= 0) continue;
            if (dl <= .25f) { wr = wp = 0; } else if (best < dp && best < 1.05f) { wp *= .0f; } else if (dp < .75f) wr = 0;
            float sum = wr + wp + wl, k2 = Mathf.Max(1, sum), z = b.z * (1 - sum / k2) + (wr * zr + wp * zp + wl * lotZ) / k2;
            if (UnderStair(p, out float zs)) z = zs;
            moved++; up = Mathf.Max(up, z - b.z); down = Mathf.Min(down, z - b.z); tv[i] = toL.MultiplyPoint3x4(U(b.x, b.y, z));
        }
        tm.vertices = tv; tm.RecalculateNormals(); tm.RecalculateBounds(); AssetDatabase.CreateAsset(tm, $"{Dir}/Meshes/{++meshNo:000}_Terrain_Scene1.asset"); tg.GetComponent<MeshFilter>().sharedMesh = tm; tg.GetComponent<MeshCollider>().sharedMesh = tm;
        Say($"terrain copy: {moved} of {tv.Length} vertices moved, max raise {up:0.000} m, max cut {down:0.000} m");

        // 6. buildings, market openings, walls, closures, gate
        foreach (var b in D.All("building")) { var s = new Soup(); Prism(s, S1Data.Poly(b.v, 2), b.v[0] - 1.2f, b.v[0] + b.v[1]); Add(b.id, s, b.id == "S1_mkt" ? mMkt : mNew, true); }
        foreach (var o in D.All("opening")) { bool shop = o.id == "shopfront"; Vector2 a = new Vector2(o.v[0], o.v[1]), b = new Vector2(o.v[2], o.v[3]); var s = new Soup(); Prism(s, Box(a, b, .015f), lotZ + (shop ? .02f : .8f), lotZ + (shop ? 2.5f : 2.3f)); Add("S1_mkt_" + o.id, s, shop ? mShop : mWin, false); }
        Physics.SyncTransforms();
        float Ground(Vector2 p) { float z = -9; foreach (var h in Physics.RaycastAll(U(p.x, p.y, 30), Vector3.down, 60)) if (h.collider.name.StartsWith("TERRAIN_") || h.collider.name == "S1_TerraceCurb") z = Mathf.Max(z, h.point.y); return z; }
        void Wall(string name, Vector2 a, Vector2 b, float half, float h, Material m) { float lo = 9, hi = -9; for (int i = 0; i <= 8; i++) { float z = Ground(Vector2.Lerp(a, b, i / 8f)); lo = Mathf.Min(lo, z); hi = Mathf.Max(hi, z); }
            // follow the ground in 8 pieces, so the wall is h high everywhere
            var s = new Soup(); for (int i = 0; i < 8; i++) { Vector2 p = Vector2.Lerp(a, b, i / 8f), q = Vector2.Lerp(a, b, (i + 1) / 8f); float g = Mathf.Max(Ground(p), Ground(q)); Prism(s, Box(p, q, half), lo - .4f, g + h); } Add(name, s, m, true); Say($"{name}: ground z {lo:0.00}-{hi:0.00}, height {h:0.0}"); }
        foreach (var w in D.All("wall")) Wall("S1_Wall_" + w.id, new Vector2(w.v[0], w.v[1]), new Vector2(w.v[2], w.v[3]), w.v[5] / 2, w.v[4], mNew);
        foreach (var c in D.All("closure")) { float r = c.v[2] * Mathf.Deg2Rad; var d = new Vector2(Mathf.Cos(r), Mathf.Sin(r)) * c.v[3] / 2; var m = new Vector2(c.v[0], c.v[1]); Wall("S1_Closure_" + c.id, m - d, m + d, .06f, 2.0f, mClose); }
        var gt = D.One("gate").v; { float r = gt[2] * Mathf.Deg2Rad; var d = new Vector2(Mathf.Cos(r), Mathf.Sin(r)); var c = new Vector2(gt[0], gt[1]); var hinge = c - d * gt[3] / 2; float g = Ground(c); // hinge on the wall side
            var piv = new GameObject("S1_Gate").transform; piv.SetParent(root); piv.position = U(c.x, c.y, g); var leafP = new GameObject("Hinge").transform; leafP.SetParent(piv); leafP.position = U(hinge.x, hinge.y, g);
            var s = new Soup(); Prism(s, Box(c - d * (gt[3] / 2), c + d * (gt[3] / 2), .03f), g - .15f, g + gt[4]); var leaf = Add("S1_GateLeaf", s, mClose, true); leaf.transform.SetParent(leafP, true); gateHinge = leafP; gateCol = leaf.GetComponent<MeshCollider>(); gateColT = piv; Say($"gate: centre ground z {g:0.00}, {gt[3]:0.0} x {gt[4]:0.0} m, hinged on the wall side"); }

        // 7. lot colour, spots, figures
        { var s = new Soup(); Prism(s, lot, lotZ - .10f, lotZ + .006f); Add("S1_LotSurface", s, mLot, false); }
        foreach (var sp in D.All("spot")) { var c = new Vector2(sp.v[0], sp.v[1]); var circle = Enumerable.Range(0, 24).Select(i => c + new Vector2(Mathf.Cos(i * Mathf.PI / 12), Mathf.Sin(i * Mathf.PI / 12)) * .4f).ToArray(); float z = circle.Append(c).Max(Ground); var s = new Soup(); Prism(s, circle, z - .1f, z + .012f); Add("S1_Spot_" + sp.id, s, mSpot, false); }
        var pf = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Favela/Prefabs/PlayerMannequin_180cm.prefab"); int fi = 0;
        foreach (var (x, y, az) in new[] { (27.0f, 16.7f, 225f), (11.0f, 36.55f, 300f), (32.2f, 32.0f, 60f) })
        {
            var g = (GameObject)PrefabUtility.InstantiatePrefab(pf, root); g.name = $"S1_Figure180_{++fi}"; float z = Ground(new Vector2(x, y)); g.transform.SetPositionAndRotation(U(x, y, z), Quaternion.Euler(0, S1Data.Yaw(az), 0));
            foreach (var c in g.GetComponentsInChildren<Collider>(true)) UnityEngine.Object.DestroyImmediate(c); foreach (var r in g.GetComponentsInChildren<MeshRenderer>(true)) r.sharedMaterial = mFig; var bb = g.GetComponentsInChildren<Renderer>().Select(r => r.bounds).Aggregate((p, q) => { p.Encapsulate(q); return p; }); Say($"{g.name}: ({x},{y}) height {bb.size.y:0.000} m, feet z {bb.min.y:0.00}");
        }
        // 8. player
        var pc = UnityEngine.Object.FindFirstObjectByType<Favela.PlayableController>(); var rig = UnityEngine.Object.FindFirstObjectByType<Favela.HybridCameraV2>(); var hud = UnityEngine.Object.FindFirstObjectByType<Favela.ControlsHud>(); hud.gameObject.SetActive(false); Say("hidden (brief): ControlsHud");
        var cc = pc.GetComponent<CharacterController>(); Say($"R10 adult values kept: capsule {cc.height}/{cc.radius}, step {cc.stepOffset}, slope {cc.slopeLimit}, walk {pc.walkSpeed}, run {pc.runSpeed}, pivot {rig.pivotHeight}, outdoor distance {rig.outdoorDistance}");
        pc.doors = new Favela.DoorLeaf[0]; Say("door list of the player emptied: E does nothing, house doors stay shut");
        var mk = new GameObject("S1_Controls").AddComponent<S1Mockup>(); mk.player = pc; mk.rig = rig; mk.layout = layout; mk.body = pc.transform.Find("PlayerMannequin_180cm"); mk.gateLeaf = gateHinge; mk.gateCollider = gateCol; mk.gateCentre = gateColT;
        mk.gameObject.AddComponent<S1RouteLimit>().mockup = mk;
        var sv = D.One("spawn").v; pc.transform.SetPositionAndRotation(U(sv[0], sv[1], sv[2] + .03f), Quaternion.Euler(0, S1Data.Yaw(sv[3]), 0)); rig.yaw = S1Data.Yaw(sv[3]);
        EditorSceneManager.MarkSceneDirty(scene); if (!EditorSceneManager.SaveScene(scene)) throw new Exception("save failed"); AssetDatabase.SaveAssets();
        File.WriteAllText(Report(), log.ToString()); Debug.Log("S1BUILD_OK\n" + log); EditorApplication.Exit(0);
    }
    static Transform gateHinge, gateColT; static Collider gateCol;
}
