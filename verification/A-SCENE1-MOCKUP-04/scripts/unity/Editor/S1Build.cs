// A-SCENE1-MOCKUP-04: builds Assets/Scene1Mockup/Scene1_Mockup_R4.unity from R10. Runs only in the disposable Unity copy.
using System; using System.Collections.Generic; using System.IO; using System.Linq; using System.Text;
using Scene1Mockup; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering;
public static class S1Build
{
    const string Dir = "Assets/Scene1Mockup", Src = "Assets/Favela/Scenes/FavelaCompositionV2IntegratedR10_TerrainB3.unity", Dst = Dir + "/Scene1_Mockup_R4.unity";
    static List<Soup> plug; static StringBuilder log = new StringBuilder(); static Transform root; static S1Data D; static int meshNo;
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
    static float Cross(Vector2 a, Vector2 b) => a.x * b.y - a.y * b.x;
    static Vector2[] Ccw(Vector2[] p) { float a = 0; for (int i = 0; i < p.Length; i++) a += Cross(p[i], p[(i + 1) % p.Length]); return a < 0 ? p.Reverse().ToArray() : p; }
    /// <summary>Ear clipping; several plan polygons are not convex.</summary>
    static List<Vector2[]> Triangulate(Vector2[] poly)
    {
        var p = Ccw(poly).ToList(); var o = new List<Vector2[]>();
        while (p.Count > 3)
        {
            int ear = -1; for (int i = 0; i < p.Count && ear < 0; i++)
            {
                Vector2 a = p[(i + p.Count - 1) % p.Count], b = p[i], c = p[(i + 1) % p.Count]; if (Cross(b - a, c - b) <= 1e-7f) continue;
                if (!p.Any(q => q != a && q != b && q != c && Cross(b - a, q - a) >= 0 && Cross(c - b, q - b) >= 0 && Cross(a - c, q - c) >= 0)) ear = i;
            }
            if (ear < 0) { ear = p.FindIndex(q => { int i = p.IndexOf(q); return Mathf.Abs(Cross(q - p[(i + p.Count - 1) % p.Count], p[(i + 1) % p.Count] - q)) <= 1e-6f; }); if (ear < 0) throw new Exception("triangulation failed"); p.RemoveAt(ear); continue; }
            o.Add(new[] { p[(ear + p.Count - 1) % p.Count], p[ear], p[(ear + 1) % p.Count] }); p.RemoveAt(ear);
        }
        o.Add(p.ToArray()); return o;
    }
    /// <summary>Prism from a simple Blender XY polygon.</summary>
    static void Prism(Soup s, Vector2[] poly, float z0, float z1)
    {
        var p = Ccw(poly);
        void Face(Vector3 nn, params Vector3[] f)
        {
            if (Vector3.Dot(Vector3.Cross(f[1] - f[0], f[2] - f[0]), nn) < 0) Array.Reverse(f);
            for (int i = 1; i + 1 < f.Length; i++) s.Tri(f[0], f[i], f[i + 1], nn, nn, nn);
        }
        foreach (var t in Triangulate(p)) { Face(Vector3.up, t.Select(q => U(q.x, q.y, z1)).ToArray()); Face(Vector3.down, t.Select(q => U(q.x, q.y, z0)).ToArray()); }
        for (int i = 0; i < p.Length; i++) { var a = p[i]; var b = p[(i + 1) % p.Length]; var e = (b - a).normalized; Face(U(e.y, -e.x, 0), U(a.x, a.y, z0), U(b.x, b.y, z0), U(b.x, b.y, z1), U(a.x, a.y, z1)); }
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
        float x0 = -poly.Max(q => q.x), x1 = -poly.Min(q => q.x), y0 = -poly.Max(q => q.y), y1 = -poly.Min(q => q.y); cutTris = 0;
        for (int sub = 0; sub < m.subMeshCount; sub++)
        {
            var tr = m.GetTriangles(sub);
            for (int i = 0; i < tr.Length; i += 3)
            {
                var poly3 = new List<(Vector3 p, Vector3 n)>(); for (int k = 0; k < 3; k++) poly3.Add((t.TransformPoint(v[tr[i + k]]), t.TransformDirection(n[tr[i + k]])));
                if (poly3.All(q => q.p.x < x0) || poly3.All(q => q.p.x > x1) || poly3.All(q => q.p.z < y0) || poly3.All(q => q.p.z > y1) || poly3.All(q => q.p.y < z0) || poly3.All(q => q.p.y > z1)) { s.Tri(poly3[0].p, poly3[1].p, poly3[2].p, poly3[0].n, poly3[1].n, poly3[2].n); continue; }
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
                if (poly3.Count >= 3) { cutTris++; if (plug != null) for (int k = 1; k + 1 < poly3.Count; k++) if (Vector3.Cross(poly3[k].p - poly3[0].p, poly3[k + 1].p - poly3[0].p).sqrMagnitude > 1e-12f) plug[plug.Count - 1].Tri(poly3[0].p, poly3[k].p, poly3[k + 1].p, poly3[0].n, poly3[k].n, poly3[k + 1].n); }
            }
        }
        return s;
    }
    static int cutTris; static Transform age3, later; static Vector2[] Rect(float x0, float y0, float x1, float y1) => new[] { new Vector2(x0, y0), new Vector2(x1, y0), new Vector2(x1, y1), new Vector2(x0, y1) };
    /// <summary>Removes from one object everything that stands inside the given new buildings.</summary>
    static void CutInside(GameObject g, string meshName, params string[] only)
    {
        var id = new GameObject("tmp"); Soup s = null; var hit = new List<string>();
        foreach (var b in D.All("building").Where(b => only.Length == 0 || only.Contains(b.id))) { int n = 0; foreach (var t in Triangulate(S1Data.Poly(b.v, 2))) { s = s == null ? CutOut(g.transform, g.GetComponent<MeshFilter>().sharedMesh, t, b.v[0] - 3, b.v[0] + b.v[1]) : CutOut(id.transform, s.Mesh("t"), t, b.v[0] - 3, b.v[0] + b.v[1]); n += cutTris; } if (n > 0) hit.Add(b.id); }
        UnityEngine.Object.DestroyImmediate(id); Replace(g, s, meshName); Say($"{g.name}: pieces inside {string.Join(", ", hit)} removed");
    }
    static void Replace(GameObject g, Soup s, string name)
    {
        var mesh = s.Mesh(name); AssetDatabase.CreateAsset(mesh, $"{Dir}/Meshes/{++meshNo:000}_{name}.asset");
        g.transform.SetPositionAndRotation(Vector3.zero, Quaternion.identity); g.transform.localScale = Vector3.one; if ((g.transform.lossyScale - Vector3.one).magnitude > 1e-4f || g.transform.rotation != Quaternion.identity) throw new Exception("parent transform is not identity for " + g.name);
        g.GetComponent<MeshFilter>().sharedMesh = mesh; var c = g.GetComponent<MeshCollider>(); if (c != null) c.sharedMesh = mesh; g.GetComponent<MeshRenderer>().sharedMaterials = new[] { g.GetComponent<MeshRenderer>().sharedMaterial };
    }
    /// <summary>Cuts convex prisms out of one ground object. Triangles away from them stay as they are; the clipped rest goes into a new object next to it. Returns what was inside.</summary>
    static Soup CutGround(GameObject g, List<Vector2[]> polys, float z0, float z1, string tag)
    {
        var mf = g.GetComponent<MeshFilter>(); var m = UnityEngine.Object.Instantiate(mf.sharedMesh); var near = new Soup(); var v = m.vertices; var nn = m.normals; var t = g.transform; int n0 = 0;
        float x0 = polys.SelectMany(q => q).Min(q => q.x) - .01f, x1 = polys.SelectMany(q => q).Max(q => q.x) + .01f, y0 = polys.SelectMany(q => q).Min(q => q.y) - .01f, y1 = polys.SelectMany(q => q).Max(q => q.y) + .01f;
        for (int s = 0; s < m.subMeshCount; s++)
        {
            var tr = m.GetTriangles(s); var keep = new List<int>(); for (int i = 0; i < tr.Length; i += 3)
            {
                var w = new[] { t.TransformPoint(v[tr[i]]), t.TransformPoint(v[tr[i + 1]]), t.TransformPoint(v[tr[i + 2]]) }; var b = w.Select(q => S1Data.B(q)).ToArray();
                if (b.All(q => q.x < x0) || b.All(q => q.x > x1) || b.All(q => q.y < y0) || b.All(q => q.y > y1) || b.All(q => q.z < z0) || b.All(q => q.z > z1)) { keep.Add(tr[i]); keep.Add(tr[i + 1]); keep.Add(tr[i + 2]); }
                else { near.Tri(w[0], w[1], w[2], t.TransformDirection(nn[tr[i]]), t.TransformDirection(nn[tr[i + 1]]), t.TransformDirection(nn[tr[i + 2]])); n0++; }
            }
            m.SetTriangles(keep, s);
        }
        if (n0 == 0) return null; m.name = g.name + "_" + tag; AssetDatabase.CreateAsset(m, $"{Dir}/Meshes/{++meshNo:000}_{m.name}.asset"); mf.sharedMesh = m; g.GetComponent<MeshCollider>().sharedMesh = m;
        var id = new GameObject("tmp"); var all = new Soup(); foreach (var q in polys) { plug = new List<Soup> { all }; near = CutOut(id.transform, near.Mesh("t"), q, z0, z1); } plug = null; UnityEngine.Object.DestroyImmediate(id);
        if (near.v.Count > 0) Add(g.name + "_" + tag + "Edge", near, g.GetComponent<MeshRenderer>().sharedMaterial, true); Say($"{g.name}: {tag} cut out, {n0} triangles touched"); return all;
    }
    static float SegT(Vector2 p, Vector2 a, Vector2 b) => Mathf.Clamp01(Vector2.Dot(p - a, b - a) / (b - a).sqrMagnitude);
    static float PolyDist(Vector2 p, Vector2[] q) { bool c = false; float d = 1e9f; for (int i = 0, j = q.Length - 1; i < q.Length; j = i++) { if (q[i].y > p.y != q[j].y > p.y && p.x < (q[j].x - q[i].x) * (p.y - q[i].y) / (q[j].y - q[i].y) + q[i].x) c = !c; d = Mathf.Min(d, (p - Vector2.Lerp(q[i], q[j], SegT(p, q[i], q[j]))).magnitude); } return c ? 0 : d; }
    static float Smooth(float d, float flat, float blend) => 1 - Mathf.SmoothStep(0, 1, Mathf.Clamp01((d - flat) / blend));

    public static void Run()
    {
        System.Globalization.CultureInfo.CurrentCulture = System.Globalization.CultureInfo.InvariantCulture; try { Build(); } catch (Exception e) { Debug.LogError("S1BUILD_FAIL " + e); File.WriteAllText(Report(), log + "\nFAIL " + e); EditorApplication.Exit(1); }
    }
    static string Report() { var a = Environment.GetCommandLineArgs(); return a[Array.IndexOf(a, "-s1Report") + 1]; }
    static void Build()
    {
        foreach (var d in new[] { "Materials", "Meshes" }) { AssetDatabase.DeleteAsset($"{Dir}/{d}"); AssetDatabase.CreateFolder(Dir, d); }
        AssetDatabase.DeleteAsset(Dst); if (!AssetDatabase.CopyAsset(Src, Dst)) throw new Exception("scene copy failed");
        var layout = AssetDatabase.LoadAssetAtPath<TextAsset>(Dir + "/layout_params.txt"); D = new S1Data(layout.text); var scene = EditorSceneManager.OpenScene(Dst);
        Material mOld = Mat("Existing_MidGrey", .47f, .47f, .47f), mNew = Mat("New_LightGrey", .72f, .72f, .72f), mStair = Mat("Stair_NearWhite", .9f, .9f, .88f), mGround = Mat("Ground_DarkGrey", .33f, .33f, .33f),
            mMkt = Mat("Market_PaleBlue", .60f, .76f, .90f), mShop = Mat("Market_Shopfront_Orange", .95f, .42f, .05f), mWin = Mat("Market_Window_Cyan", .0f, .75f, .85f), mLot = Mat("Lot_BareEarthBrown", .40f, .31f, .22f),
            mSpot = Mat("Spot_Yellow", 1f, .85f, .05f), mMetal = Mat("Gate_DarkMetalGrey", .20f, .21f, .23f), mBrick = Mat("Wall_DullBrownBrick", .42f, .29f, .22f), mBar = Mat("Bars_NearBlack", .05f, .05f, .05f), mDark = Mat("Opening_Dark", .13f, .13f, .14f), mFig = Mat("Figure_Grey", .5f, .5f, .5f);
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
        Replace(pg, CutOut(pg.transform, pg.GetComponent<MeshFilter>().sharedMesh, pb, 2.402f, 9f), "TerraceConcrete_NoWall"); 
        age3 = new GameObject("S1_Age3").transform; age3.SetParent(root, false); later = new GameObject("S1_Later").transform; later.SetParent(root, false);
        var s0 = new Soup(); Prism(s0, new[] { new Vector2(21.99f, 14.765f), new Vector2(37.01f, 14.765f), new Vector2(37.01f, 15.61f), new Vector2(21.99f, 15.61f) }, 2.3f, 2.435f); var strip = Add("S1_TerraceStrip", s0, mNew, true);
        void Curb(string key, int i, Transform par) { var c = D.All(key).ElementAt(i).v; var s = new Soup(); float xw = c[0] - (i == 0 ? .02f : 0); Prism(s, Rect(xw, c[2] - c[3] / 2, c[1], c[2] + c[3] / 2), 1.6f, c[4]); Add("S1_TerraceCurb_" + (i + 1), s, mNew, true, par); Say($"terrace curb {key} {i + 1}: x {c[0]:0.00}-{c[1]:0.00}, y {c[2] - c[3] / 2:0.00}-{c[2] + c[3] / 2:0.00}, top z {c[4]:0.000}, {c[4] - 2.435f:0.000} m above the strip"); }
        Curb("curb_age3", 0, root); Curb("curb_age3", 1, age3); Curb("curb_later", 1, later);
        Say("parapet cut x 22-37, y 14.7-15.62 above z 2.402 (plan 2.45), cover strip at z 2.435 as in the third mockup, now a separate object that also runs through the opening");

        // 2. rail: gap across the route, and pieces standing inside new buildings
        var rail = D.One("rail"); var rg = F(rail.id); float ry = 49.48f, hw = rail.v[4] / 2; var railBox = new[] { new Vector2(14.3f, ry - hw), new Vector2(17.4f, ry - hw), new Vector2(17.4f, ry + hw), new Vector2(14.3f, ry + hw) };
        var rs = CutOut(rg.transform, rg.GetComponent<MeshFilter>().sharedMesh, railBox, 4f, 8f); var tmp = new GameObject("tmp");
        UnityEngine.Object.DestroyImmediate(tmp); Replace(rg, rs, "RetainingRails_Gap"); Say($"rail gap y {ry - hw:0.00}-{ry + hw:0.00}"); CutInside(rg, "RetainingRails_Cut");
        CutInside(F("UTIL_District_Poles"), "Poles_Cut", "S1_D0"); CutInside(F("CABLE_W1_Service"), "CableW1_Cut", "S1_D1"); CutInside(F("CABLE_W2_Service"), "CableW2_Cut", "S1_D1");

        // 3. old flight under stair 2
        var sg = F("STAIR_District_Platforms"); var so = CutOut(sg.transform, sg.GetComponent<MeshFilter>().sharedMesh, new[] { new Vector2(11f, 32.5f), new Vector2(16f, 32.5f), new Vector2(16f, 37.5f), new Vector2(11f, 37.5f) }, -5f, 9f); Replace(sg, so, "DistrictStairs_NoFlight2"); Say("old flight under stair 2 removed (x 11-16, y 32.5-37.5)"); CutInside(sg, "DistrictStairs_Cut");

        // 4. stairs. n risers, n-1 treads: the first riser is at the plan start, the last one at the plan end.
        foreach (var st in stairs)
        {
            Vector2 a = new Vector2(st.v[0], st.v[1]), b = new Vector2(st.v[3], st.v[4]); float za = st.v[2], zb = st.v[5]; int n = (int)st.v[6]; float w = st.v[7] / 2; var s = new Soup();
            if (za < zb) { (a, b) = (b, a); (za, zb) = (zb, za); }               // a = top
            Vector2 d = (b - a).normalized; float L = (b - a).magnitude, tread = L / (n - 1), rise = (za - zb) / n;
            Prism(s, Box(a - d * .48f, a, 1.15f), za - .6f, za + (st.id == "S1_STAIR_1" ? .009f : .004f));
            for (int k = 1; k < n; k++) Prism(s, Box(a + d * tread * (k - 1), a + d * tread * k, w), zb - .5f, za - rise * k);
            Add(st.id, s, mStair, true); Say($"{st.id}: {n} risers of {rise:0.0000} m, {n - 1} treads of {tread:0.000} m, width {w * 2:0.00}");
        }

        // 4b. climbing alley (only seen) and low terraces
        var al = D.One("alley").v; float alW = al[7] / 2, alRise = (al[5] - al[2]) / al[6], alTread = (al[4] - al[1]) / (al[6] - 1); 
        {
            var s = new Soup(); var fill = new Soup(); int n = (int)al[6];
            for (int k = 1; k < n; k++) { float y0 = al[1] + alTread * (k - 1), y1 = al[1] + alTread * k, z = al[2] + alRise * k; Prism(s, Rect(al[0] - alW, y0, al[0] + alW, y1), al[2] - 1.5f, z); Prism(fill, Rect(al[8], y0, al[0] - alW, y1), al[2] - 1.5f, z - .03f); Prism(fill, Rect(al[0] + alW, y0, al[10], y1), al[2] - 1.5f, z - .03f); }
            Prism(s, Rect(al[8], al[9], al[10], al[11]), al[2] - 1.5f, al[12]); Add("S1_ClimbingAlley", s, mStair, true); Add("S1_ClimbingAlley_SideFill", fill, mGround, true); Say($"climbing alley: {n} risers of {alRise:0.0000} m, landing z {al[12]:0.00}; the 0.10 m strips to the house walls are filled");
        }
        // 5. terrain copy: follow the plan heights inside the corridors, level pad at the lot
        var tg = F("TERRAIN_District_Zones"); var src = tg.GetComponent<MeshFilter>().sharedMesh; var tm = UnityEngine.Object.Instantiate(src); tm.name = "Terrain_Scene1"; var tv = tm.vertices; int moved = 0; float up = 0, down = 0;
        float lotZ = 3.2f; var lot = S1Data.Poly(D.One("lot").v); var open = S1Data.Poly(D.One("open").v); float OpenZ(float y) => lotZ + .35f * Mathf.Clamp01((y - 38f) / 5.6f);
        var pads = new List<Vector2[]> { new[] { new Vector2(21.15f, 29.16f), new Vector2(33.12f, 29.16f), new Vector2(33.63f, 35.42f), new Vector2(33.2f, 36.8f), new Vector2(31.4f, 38.4f), new Vector2(21.15f, 38.4f) } };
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
            var b = S1Data.B(toW.MultiplyPoint3x4(tv[i])); if (b.z < -1f || b.x < 6 || b.x > 52 || b.y < 13 || b.y > 53) continue; var p = new Vector2(b.x, b.y);
            float cap = 99; if (b.x > al[8] - .02f && b.x < al[10] + .02f && b.y > al[1] - .05f && b.y < al[11] + .02f) cap = Mathf.Min(cap, al[2] - .06f);
            float best = 1e9f, zr = 0, flat = 1.05f; for (int k = 0; k + 1 < route.Length; k++) { float t = SegT(p, route[k], route[k + 1]); float d = (p - Vector2.Lerp(route[k], route[k + 1], t)).magnitude; if (d < best - 1e-4f) { best = d; flat = k == 9 || k == 16 ? 1.8f : 1.05f; zr = Mathf.Lerp(route[k].z, route[k + 1].z, t); } }
            float dp = 1e9f, zp = 0; for (int k = 0; k + 1 < pass.Length; k++) { float t = SegT(p, pass[k], pass[k + 1]); float d = (p - Vector2.Lerp(pass[k], pass[k + 1], t)).magnitude; if (d < dp) { dp = d; zp = Mathf.Lerp(pass[k].z, pass[k + 1].z, t); } }
            float dl = pads.Min(q => PolyDist(p, q));
            float wr = Smooth(best, flat, .8f), wp = Smooth(dp, .75f, .5f), wl = Smooth(dl, .25f, 1.0f); float wo = Smooth(PolyDist(p, open), .30f, 1.2f); if (wr + wp + wl + wo <= 0) { if (b.z > cap) { moved++; down = Mathf.Min(down, cap - b.z); tv[i] = toL.MultiplyPoint3x4(U(b.x, b.y, cap)); } continue; }
            if (dl <= .25f) { wr = wp = 0; } else if (best < dp && best < flat) { wp *= .0f; } else if (dp < .75f) wr = 0;
            float sum = wr + wp + wl, k2 = Mathf.Max(1, sum), z = b.z * (1 - sum / k2) + (wr * zr + wp * zp + wl * lotZ) / k2;
            z = Mathf.Lerp(z, OpenZ(b.y), wo); if (UnderStair(p, out float zs)) z = zs; z = Mathf.Min(z, cap);
            moved++; up = Mathf.Max(up, z - b.z); down = Mathf.Min(down, z - b.z); tv[i] = toL.MultiplyPoint3x4(U(b.x, b.y, z));
        }
        tm.vertices = tv; tm.RecalculateNormals(); tm.RecalculateBounds(); AssetDatabase.CreateAsset(tm, $"{Dir}/Meshes/{++meshNo:000}_Terrain_Scene1.asset"); tg.GetComponent<MeshFilter>().sharedMesh = tm; tg.GetComponent<MeshCollider>().sharedMesh = tm;
        Say($"terrain copy: {moved} of {tv.Length} vertices moved, max raise {up:0.000} m, max cut {down:0.000} m");

        // 5b. roadworks ground: trench and step bed are cut out of the ground copy; the later state puts exactly the removed pieces back
        var trench = D.All("trench").Select(q => S1Data.Poly(q.v)).ToList(); float floorZ = D.One("trenchfloor").v[0]; var st5 = D.One("steps").v; var bed = new List<Vector2[]> { Rect(st5[7], st5[1], st5[8], st5[4]) };
        CutGround(tg, bed, 2f, 4f, "StepBed");
        foreach (var g in root.GetComponentsInChildren<MeshFilter>(true).Select(q => q.gameObject).Concat(all.Select(q => q.gameObject)).Where(g => g.activeInHierarchy && (g.name.StartsWith("TERRAIN_") || g.name == "S1_TerraceStrip")).Distinct().ToList())
        { var inside = CutGround(g, trench, .5f, 2.6f, "Trench"); if (inside != null && inside.v.Count > 0) Add(g.name + "_TrenchFill", inside, g.GetComponent<MeshRenderer>().sharedMaterial, true, later); }
        {   // street surface behind the upper street, seen only
            var u = D.One("upper").v; var q = S1Data.Poly(u, 2); var s = new Soup(); float y0 = q.Min(p => p.y), y1 = q.Max(p => p.y); Vector3 P(Vector2 p, float dz) => U(p.x, p.y, Mathf.Lerp(u[0], u[1], (p.y - y0) / (y1 - y0)) + dz);
            void Quad(Vector3 n, params Vector3[] f) { if (Vector3.Dot(Vector3.Cross(f[1] - f[0], f[2] - f[0]), n) < 0) Array.Reverse(f); n = Vector3.Cross(f[1] - f[0], f[2] - f[0]).normalized; s.Tri(f[0], f[1], f[2], n, n, n); s.Tri(f[0], f[2], f[3], n, n, n); }
            var c = Ccw(q); Quad(Vector3.up, c.Select(p => P(p, 0)).ToArray()); Quad(Vector3.down, c.Select(p => P(p, -1.5f)).ToArray()); for (int i = 0; i < 4; i++) { var a = c[i]; var b = c[(i + 1) % 4]; var e = (b - a).normalized; Quad(U(e.y, -e.x, 0), P(a, -1.5f), P(b, -1.5f), P(b, 0), P(a, 0)); }
            Add("S1_UpperGround", s, mGround, true); Say($"upper ground: y {y0:0.0}-{y1:0.0}, z {u[0]:0.00}-{u[1]:0.00}");
        }
        // 6. buildings, market openings, walls, closures, gate
        foreach (var b in D.All("building")) { var s = new Soup(); Prism(s, S1Data.Poly(b.v, 2), b.v[0] - 3f, b.v[0] + b.v[1]); Add(b.id, s, b.id == "S1_mkt" ? mMkt : mNew, true); }
        foreach (var o in D.All("opening")) { bool shop = o.id == "shopfront"; Vector2 a = new Vector2(o.v[0], o.v[1]), b = new Vector2(o.v[2], o.v[3]), od = (b - a).normalized * .01f; a += od; b -= od; var s = new Soup(); Prism(s, Box(a, b, .015f), lotZ + (shop ? .02f : .8f), lotZ + (shop ? 2.5f : 2.3f)); Add("S1_mkt_" + o.id, s, shop ? mShop : mWin, false); }
        Physics.SyncTransforms();
        float Ground(Vector2 p) { float z = -9; foreach (var h in Physics.RaycastAll(U(p.x, p.y, 30), Vector3.down, 60)) if (h.collider.name.StartsWith("TERRAIN_") || h.collider.name == "S1_ClimbingAlley" || h.collider.name == "S1_TerraceStrip" || h.collider.name == "S1_UpperGround" || h.collider.name == "S1_EarthSlope" || h.collider.name == "S1_LotSteps_Cheeks") z = Mathf.Max(z, h.point.y); return z; }
        // 6-. joints: the plan leaves 5-30 cm between some attached houses. Fillers set back from the faces close what can be seen; the plan polygons stay as they are.
        {
            void Joint(string n, float bottom, float top, params float[] xy) { var s = new Soup(); Prism(s, S1Data.Poly(xy), bottom, top); Add("S1_Joint_" + n, s, mNew, true); Say($"joint filler {n}: x {xy.Where((v, i) => i % 2 == 0).Min():0.00}-{xy.Where((v, i) => i % 2 == 0).Max():0.00}, y {xy.Where((v, i) => i % 2 == 1).Min():0.00}-{xy.Where((v, i) => i % 2 == 1).Max():0.00}, up to z {top:0.0}"); }
            Joint("N2_BLD004", 1, 5.5f, 36.75f, 26.05f, 37.0f, 26.05f, 37.0f, 28.38f, 36.75f, 28.38f);
            Joint("C4_W2", 1, 8.3f, 16.86f, 30.95f, 21.4f, 30.95f, 21.4f, 31.15f, 16.86f, 31.15f);
            Joint("mkt_W2", 1, 6.8f, 21.1f, 29.2f, 21.5f, 29.2f, 21.5f, 30.97f, 21.1f, 30.97f);
            Joint("E4_C03", 3, 8.1f, 16.08f, 45.5f, 16.45f, 45.5f, 16.45f, 47.4f, 16.08f, 47.4f);
            Joint("E5_C04", 3, 8.1f, 17.3f, 52.25f, 20.36f, 52.25f, 20.36f, 52.62f, 17.3f, 52.35f);
            {   // the plan leaves a slot of 0.40-0.47 m between S1_E3 and S5B_C01; the child capsule is 0.36 m wide and could squeeze through to the outside
                float topZ = Mathf.Min(10.6f, F("S5B_C01_Walls").GetComponent<Renderer>().bounds.max.y - .1f); Vector2 c0 = new Vector2(9.2f, 45.9f), ax = (new Vector2(5.6f, 42.4f) - c0).normalized, q = new Vector2(ax.y, -ax.x); if (q.y < 0) q = -q; Vector2 p0 = c0 + ax * .35f - q * .05f, p1 = c0 + ax * .75f - q * .05f, p2 = p1 + q * .55f, p3 = p0 + q * .55f; Joint("E3_C01", 3, topZ, p0.x, p0.y, p1.x, p1.y, p2.x, p2.y, p3.x, p3.y);
            }
            Joint("C3_C03", 3, 10.5f, 11.76f, 41.5f, 12.3f, 41.5f, 12.3f, 41.75f, 11.76f, 41.75f);
        }
        Physics.SyncTransforms();
        // 6a. upper floor projections: flat underside 2.6 m above the highest lane point below them, roof 5 mm under the roof of the house (no coplanar roofs)
        foreach (var pr2 in D.All("projection"))
        {
            var b = D.All("building").First(q => q.id == pr2.id); float x0 = pr2.v[0], y0 = pr2.v[1], x1 = pr2.v[2], y1 = pr2.v[3], hi = -9, lo = 9;
            for (int i = 0; i <= 12; i++) for (int k = 0; k <= 2; k++) { float g = Ground(new Vector2(Mathf.Lerp(x0, x1, k / 2f), Mathf.Lerp(y0, y1, i / 12f))); hi = Mathf.Max(hi, g); lo = Mathf.Min(lo, g); }
            var s = new Soup(); Prism(s, Rect(x0, y0, x1, y1), hi + pr2.v[4], b.v[0] + b.v[1] - .005f); Add("S1_Projection_" + pr2.id, s, mNew, true); Say($"projection on {pr2.id}: underside z {hi + pr2.v[4]:0.00}, {hi + pr2.v[4] - hi:0.00}-{hi + pr2.v[4] - lo:0.00} m above the lane, top z {b.v[0] + b.v[1] - .005f:0.00}");
        }
        Physics.SyncTransforms();
        // 6b. closures: both ends are fitted to the real walls, measured 0.3 m and 1.0 m above the ground
        (Vector2 a, Vector2 b) FitEnds(string id, Vector2 a, Vector2 b)
        {
            Vector2 m = (a + b) / 2, d = (b - a).normalized; float half = (b - a).magnitude / 2, g = Ground(m); var r = new float[2];
            for (int e = 0; e < 2; e++)
            {
                float far = -1; var t = "";
                foreach (float h in new[] { .3f, 1.0f }) { var dir = e == 0 ? -d : d; if (Physics.Raycast(U(m.x, m.y, g + h), S1Data.U(dir.x, dir.y, 0), out var hit, half + .6f)) { far = Mathf.Max(far, hit.distance); t += $" {hit.collider.name} {hit.distance - half:+0.000;-0.000}"; } else t += " none"; }
                r[e] = far < 0 ? half : far; if (id == "k" && e == 1) r[e] = half; Say($"closure {id} end {e + 1}: wall against plan end at 0.3 / 1.0 m:{t}");
            }
            return (m - d * r[0], m + d * r[1]);
        }
        void Brick(Soup s, Vector2 a, Vector2 b, float h) { for (int i = 0; i < 8; i++) { Vector2 p = Vector2.Lerp(a, b, i / 8f), q = Vector2.Lerp(a, b, (i + 1) / 8f); float g = Mathf.Max(Ground(p), Ground(q)); Prism(s, Box(p, q, .07f), g - .6f, g + h); } }
        void Bars(Soup s, Vector2 a, Vector2 b, float from, float h)
        {
            float L = (b - a).magnitude; int n = Mathf.RoundToInt(L / .12f); var d = (b - a) / L;
            for (int i = 0; i <= n; i++) { var c = a + d * Mathf.Clamp(L * i / n, .012f, L - .012f); float g = Ground(c); Prism(s, Box(c - d * .012f, c + d * .012f, .012f), from > 0 ? g + from - .06f : g + .02f, g + h); }
            for (int i = 0; i < 8; i++) { Vector2 p = Vector2.Lerp(a, b, i / 8f), q = Vector2.Lerp(a, b, (i + 1) / 8f); float g = Mathf.Max(Ground(p), Ground(q)); foreach (float z in new[] { g + (from > 0 ? from + .08f : .12f), g + h - .14f }) Prism(s, Box(p, q, .02f), z, z + .04f); }
        }
        foreach (var c in D.All("closure"))
        {
            var (a, b) = FitEnds(c.id, new Vector2(c.v[0], c.v[1]), new Vector2(c.v[2], c.v[3])); float h = c.v[4]; int kind = (int)c.v[5]; float lo = 9, hi = -9; for (int i = 0; i <= 8; i++) { float z = Ground(Vector2.Lerp(a, b, i / 8f)); lo = Mathf.Min(lo, z); hi = Mathf.Max(hi, z); }
            var box = new Soup(); if (kind == 0) Prism(box, Box(a, b, .06f), lo - .4f, hi + h); else for (int i = 0; i < 8; i++) { Vector2 p = Vector2.Lerp(a, b, i / 8f), q = Vector2.Lerp(a, b, (i + 1) / 8f); float g = Mathf.Max(Ground(p), Ground(q)); Prism(box, Box(p, q, .06f), g - .6f, g + h); } string n = "S1_Closure_" + c.id;
            if (kind == 4)
            {   // a = home corner, b = south face of the post
                var d = (b - a).normalized; float L = (b - a).magnitude, pw = .2f; Vector2 q = b - d * pw, mid = (a + q) / 2; float top = hi + h; var col = new Soup(); Prism(col, Box(a, q, .06f), 2.3f, top); var co = Add(n, col, mMetal, true); UnityEngine.Object.DestroyImmediate(co.GetComponent<MeshRenderer>());
                var lv = new Soup(); Prism(lv, Box(a, mid - d * .008f, .03f), hi + .03f, top); Prism(lv, Box(mid + d * .008f, q, .03f), hi + .03f, top); foreach (var (u, w) in new[] { (a, mid - d * .008f), (mid + d * .008f, q) }) foreach (float z in new[] { hi + .25f, top - .3f }) Prism(lv, Box(u + d * .03f, w - d * .03f, .05f), z, z + .06f); Add(n + "_Leaves", lv, mMetal, false);
                var ps = new Soup(); Prism(ps, Box(q, b, .1f), 2.3f, top + .08f); Add(n + "_Post", ps, mBrick, true); Say($"closure k: two leaves of {(q - a).magnitude / 2:0.00} m, masonry post 0.2 x 0.2 m at ({(q.x + b.x) / 2:0.00},{(q.y + b.y) / 2:0.00})");
            }
            else if (kind == 0) Add(n, box, mMetal, true);
            else if (kind == 3) { var s = new Soup(); Brick(s, a, b, h); Add(n, s, mBrick, true); }
            else { var col = Add(n, box, mBar, true); UnityEngine.Object.DestroyImmediate(col.GetComponent<MeshRenderer>()); /* one plain collider */ var s = new Soup(); Bars(s, a, b, kind == 1 ? .70f : 0, h); Add(n + "_Bars", s, mBar, false); if (kind == 1) { var w = new Soup(); Brick(w, a, b, .70f); Add(n + "_Brick", w, mBrick, false); } }
            Say($"closure {c.id}: ({a.x:0.00},{a.y:0.00})-({b.x:0.00},{b.y:0.00}), {(b - a).magnitude:0.00} m wide, ground z {lo:0.00}-{hi:0.00}, height {h:0.0}");
        }
        { var gt = D.One("gate").v; float r = gt[2] * Mathf.Deg2Rad; var d = new Vector2(Mathf.Cos(r), Mathf.Sin(r)); var c = new Vector2(gt[0], gt[1]); var (a, b) = FitEnds("d", c - d * gt[3] / 2, c + d * gt[3] / 2); a += d * .01f; b -= d * .01f; c = (a + b) / 2; float g = Mathf.Max(Ground(a + d * .05f), Mathf.Max(Ground(c), Ground(b - d * .05f)));
            var piv = new GameObject("S1_Gate").transform; piv.SetParent(root); piv.position = U(c.x, c.y, g); var leafP = new GameObject("Hinge").transform; leafP.SetParent(piv); leafP.position = U(a.x, a.y, g);
            var s = new Soup(); Prism(s, Box(a, b, .03f), g - .2f, g + gt[4]); var leaf = Add("S1_GateLeaf", s, mMetal, true); leaf.transform.SetParent(leafP, true); gateHinge = leafP; gateCol = leaf.GetComponent<MeshCollider>(); gateColT = piv; Say($"closure d (passage gate): ({a.x:0.00},{a.y:0.00})-({b.x:0.00},{b.y:0.00}), {(b - a).magnitude:0.00} x {gt[4]:0.0} m, ground z {g:0.00}, hinged on S1_E2"); }

        foreach (var w in D.All("lanewall")) { var (a, b) = FitEnds("lane wall " + w.id, new Vector2(w.v[0], w.v[1]), new Vector2(w.v[2], w.v[3])); var s = new Soup(); Brick(s, a, b, 2.2f); Add("S1_LaneWall_" + w.id, s, mBrick, true); Say($"lane wall {w.id}: ({a.x:0.00},{a.y:0.00})-({b.x:0.00},{b.y:0.00}), {(b - a).magnitude:0.00} m"); }
        // 6d. roadworks
        {
            Material mEarth = Mat("Earth_Brown", .36f, .25f, .16f), mPipe = Mat("Pipe_OrangeBrown", .72f, .36f, .16f), mWood = Mat("Wood", .62f, .47f, .30f), mConc = Mat("Concrete_Grey", .60f, .60f, .58f), mNet = Mat("Fence_Orange", 1f, .40f, .03f);
            // trench: outline of the three pieces, walls up to the ground beside them
            var tr = new Soup(); foreach (var q in trench) foreach (var k in Triangulate(q)) { var f = k.Select(p => U(p.x, p.y, floorZ)).ToArray(); if (Vector3.Cross(f[1] - f[0], f[2] - f[0]).y < 0) Array.Reverse(f); tr.Tri(f[0], f[1], f[2], Vector3.up, Vector3.up, Vector3.up); }
            var ol = new List<Vector2>(); foreach (var q in trench) { ol.Add(q[1]); ol.Add(q[2]); } for (int i = trench.Count - 1; i >= 0; i--) { ol.Add(trench[i][3]); ol.Add(trench[i][0]); }
            float topMin = 9, topMax = -9; for (int i = 0; i < ol.Count; i++)
            {   // counter-clockwise outline: the trench lies on the left
                Vector2 a = ol[i], b = ol[(i + 1) % ol.Count]; float L = (b - a).magnitude; if (L < .005f) continue; var d = (b - a) / L; var inn = new Vector2(-d.y, d.x); var N = U(inn.x, inn.y, 0); int n = Mathf.Max(1, Mathf.CeilToInt(L / .1f));
                float Top(float u) { var p = Vector2.Lerp(a, b, u) - inn * .015f; float z = Ground(p); if (z < floorZ) z = Ground(p + d * .02f); if (z < floorZ) z = Ground(p - d * .02f); if (z > floorZ) { topMin = Mathf.Min(topMin, z); topMax = Mathf.Max(topMax, z); } return Mathf.Max(z, floorZ); }
                for (int k = 0; k < n; k++) { float u0 = k / (float)n, u1 = (k + 1f) / n; Vector2 p = Vector2.Lerp(a, b, u0), q = Vector2.Lerp(a, b, u1); float z = Mathf.Max(Top(u0 + .02f / n), Top(u1 - .02f / n)); float za = Mathf.Abs(z - Top(u0 + .02f / n)) < .02f ? z : Top(u0 + .02f / n), zb = Mathf.Abs(z - Top(u1 - .02f / n)) < .02f ? z : Top(u1 - .02f / n); Vector3 A = U(p.x, p.y, floorZ), B = U(q.x, q.y, floorZ), C = U(q.x, q.y, zb), E = U(p.x, p.y, za); if (Vector3.Dot(Vector3.Cross(B - A, C - A), N) < 0) { tr.Tri(A, C, B, N, N, N); tr.Tri(A, E, C, N, N, N); } else { tr.Tri(A, B, C, N, N, N); tr.Tri(A, C, E, N, N, N); } }
            }
            Add("S1_Trench", tr, mEarth, true, age3); Say($"trench: floor z {floorZ:0.00}, ground beside it z {topMin:0.00}-{topMax:0.00}");
            // steps: five risers; the fifth is the edge slab at the top. Age 3: three cast steps, then an earth slope.
            {
                float x0 = st5[7], x1 = st5[8], y0 = st5[1], y1 = st5[4], z0 = st5[2], z1 = st5[5]; int n = (int)st5[6], cast = (int)st5[9]; float rise = (z1 - z0) / n, tread = (y1 - y0) / (n - 1);
                Soup Steps(int cnt) { var s = new Soup(); for (int k = 1; k <= cnt; k++) Prism(s, Rect(x0, y0 + tread * (k - 1), x1, k == n ? y1 + .25f : y0 + tread * k), 2.39f, z0 + rise * k + (k == n ? .007f : 0)); if (cnt == n) Prism(s, Rect(x0, 26.02f, x1, y0), 2.3f, z0); return s; }
                Add("S1_LotSteps", Steps(n), mConc, true, later); Add("S1_LotSteps_3", Steps(cast), mConc, true, age3); var e = new Soup(); float ye = y0 + tread * cast, ze = z0 + rise * cast;
                {   // earth slope from the third step to the lot level
                    Vector3 A = U(x0, ye, ze - .02f), B = U(x1, ye, ze - .02f), C = U(x1, y1 + .02f, z1 + .007f), E = U(x0, y1 + .02f, z1 + .007f), n1 = Vector3.Cross(B - A, C - A).normalized; if (n1.y < 0) { n1 = -n1; e.Tri(A, C, B, n1, n1, n1); e.Tri(A, E, C, n1, n1, n1); } else { e.Tri(A, B, C, n1, n1, n1); e.Tri(A, C, E, n1, n1, n1); }
                }
                Add("S1_EarthSlope", e, mEarth, true, age3); Say($"lot steps: {n} risers of {rise:0.000} m, treads {tread:0.000} m, x {x0:0.0}-{x1:0.0}; age 3: {cast} steps and an earth slope from y {ye:0.00} z {ze:0.00} to y {y1:0.00} z {z1:0.00}");
                var ck = new Soup(); Prism(ck, Rect(x1 - .02f, y1 - .42f, x1 + .06f, y1 + .23f), 2.21f, z1 + .010f); Prism(ck, Rect(x0 - .06f, y1 - .30f, x0 + .02f, y1 + .05f), 2.21f, z1 + .010f); Add("S1_LotSteps_Cheeks", ck, mConc, true); Say("finished street: a flat strip y 26.02-26.20 at z 2.42 in front of the first step, because the old paving ends 2 cm higher than the ground there"); Physics.SyncTransforms(); Say("cheeks beside the top steps close the cut edge of the ground");
            }
            // fences
            foreach (var f in D.All("fence"))
            {
                Vector2 a = new Vector2(f.v[0], f.v[1]), b = new Vector2(f.v[2], f.v[3]); float h = f.v[4]; if (f.id == "lot_1") (a, b) = FitEnds("fence " + f.id, a, b); var d = (b - a).normalized; float L = (b - a).magnitude; if (f.id == "home_1") { if (Physics.Raycast(U(b.x, b.y, 3.4f), S1Data.U(-d.x, -d.y, 0), out var hw2, L + 1f)) { Say($"fence home_1 north end: {hw2.collider.name} {hw2.distance - L:+0.000;-0.000} m from the plan end"); a = b - d * hw2.distance; L = hw2.distance; } }
                var col = new Soup(); int n = Mathf.CeilToInt(L / .25f); for (int i = 0; i < n; i++) { Vector2 p = Vector2.Lerp(a, b, i / (float)n), q = Vector2.Lerp(a, b, (i + 1f) / n); Prism(col, Box(p, q, .03f), Mathf.Max(Ground(p), Ground(q)) - .6f, Mathf.Max(Ground(p), Ground(q)) + h); }
                var c = Add("S1_Fence_" + f.id, col, mNet, true, age3); UnityEngine.Object.DestroyImmediate(c.GetComponent<MeshRenderer>());
                var posts = new Soup(); var net = new Soup(); int np = Mathf.Max(1, Mathf.RoundToInt(L / 1.4f)); var nrm = new Vector2(-d.y, d.x);
                for (int i = 0; i <= np; i++) { var p = a + d * Mathf.Clamp(L * i / np, .03f, L - .03f); float g = Ground(p); Prism(posts, Box(p - d * .025f, p + d * .025f, .025f), g - .1f, g + h + .08f); }
                float Sag(float s) { float u = s / L * np; u -= Mathf.Floor(u); return .05f * 4 * u * (1 - u); }   // plastic mesh hangs a little between the posts
                Vector3 Pt(float s, float k) { var p = a + d * s; float g = Ground(p) + .04f; return U(p.x + nrm.x * .03f, p.y + nrm.y * .03f, g + (h - .06f - Sag(s)) * k); }
                void Strand(Vector3 p, Vector3 q, Vector3 w) { var fn = U(nrm.x, nrm.y, 0); foreach (float sg in new[] { 1f, -1f }) { Vector3 A = p - w, B = p + w, C = q + w, E = q - w, m = fn * sg; if (Vector3.Dot(Vector3.Cross(B - A, C - A), m) < 0) { net.Tri(A, C, B, m, m, m); net.Tri(A, E, C, m, m, m); } else { net.Tri(A, B, C, m, m, m); net.Tri(A, C, E, m, m, m); } } }
                int nv = Mathf.RoundToInt(L / .09f), nh = 11; var along = S1Data.U(d.x, d.y, 0) * .009f; for (int i = 0; i <= nv; i++) { float s = Mathf.Clamp(L * i / nv, .01f, L - .01f); Strand(Pt(s, 0), Pt(s, 1), along); } for (int k = 0; k <= nh; k++) for (int i = 0; i < nv; i++) Strand(Pt(L * i / nv, k / (float)nh), Pt(L * (i + 1) / nv, k / (float)nh), Vector3.up * (k == nh || k == 0 ? .016f : .009f));
                Add("S1_Fence_" + f.id + "_Posts", posts, mWood, false, age3); Add("S1_Fence_" + f.id + "_Mesh", net, mNet, false, age3); Say($"fence {f.id}: ({a.x:0.00},{a.y:0.00})-({b.x:0.00},{b.y:0.00}), {L:0.00} m, {h:0.0} m high, {np + 1} posts");
            }
            // heaps
            foreach (var hp in D.All("heap"))
            {
                var c = new Vector2(hp.v[0], hp.v[1]); var s = new Soup(); int R = 9, S = 28; Vector3 P(int r, int k) { float u = r / (float)R, a = k % S * Mathf.PI * 2 / S, wob = 1 + .06f * Mathf.Sin(3 * a + 1) + .04f * Mathf.Sin(5 * a); var q = c + new Vector2(Mathf.Cos(a) * hp.v[2], Mathf.Sin(a) * hp.v[3]) * u * wob; float prof = Mathf.Lerp(1 - u, .5f + .5f * Mathf.Cos(Mathf.PI * u), .55f); return U(q.x, q.y, Ground(q) - (r == R ? .05f : 0) + hp.v[4] * prof); }
                for (int r = 0; r < R; r++) for (int k = 0; k < S; k++) { void T(Vector3 x, Vector3 y, Vector3 z) { var nn = Vector3.Cross(y - x, z - x); if (nn.sqrMagnitude < 1e-12f) return; if (nn.y < 0) { (y, z) = (z, y); nn = -nn; } nn.Normalize(); s.Tri(x, y, z, nn, nn, nn); } T(P(r, k), P(r + 1, k), P(r + 1, k + 1)); if (r > 0) T(P(r, k), P(r + 1, k + 1), P(r, k + 1)); }
                Add("S1_EarthHeap_" + hp.id, s, mEarth, true, age3);
            }
            // pipes: hollow, diameter 0.30
            void Pipe(Soup s, Vector3 a, Vector3 b, float r) { var d = (b - a).normalized; var x = Vector3.Cross(d, Vector3.up).normalized; var y = Vector3.Cross(x, d); int S = 16; for (int k = 0; k < S; k++) { Vector3 D2(int i) { float w = i * Mathf.PI * 2 / S; return x * Mathf.Cos(w) + y * Mathf.Sin(w); } Vector3 n0 = D2(k), n1 = D2(k + 1); void Q(Vector3 p, Vector3 q, Vector3 u, Vector3 v, Vector3 na, Vector3 nb) { if (Vector3.Dot(Vector3.Cross(q - p, u - p), na + nb) < 0) { s.Tri(p, u, q, na, nb, na); s.Tri(p, v, u, na, nb, nb); } else { s.Tri(p, q, u, na, na, nb); s.Tri(p, u, v, na, nb, nb); } } float ri = r * .86f; Q(a + n0 * r, b + n0 * r, b + n1 * r, a + n1 * r, n0, n1); Q(a + n0 * ri, b + n0 * ri, b + n1 * ri, a + n1 * ri, -n0, -n1); Q(a + n0 * r, a + n0 * ri, a + n1 * ri, a + n1 * r, -d, -d); Q(b + n0 * r, b + n0 * ri, b + n1 * ri, b + n1 * r, d, d); } }
            { var p = D.All("pipe").First(q => q.id == "1").v; var s = new Soup(); Vector2 a = new Vector2(p[0], p[1]), b = new Vector2(p[2], p[3]), d = (b - a).normalized, n = new Vector2(-d.y, d.x); float g = Mathf.Max(Ground(a), Ground(b)); foreach (var (o, z) in new[] { (-.15f, .15f), (.15f, .15f), (0f, .15f + .26f) }) Pipe(s, U(a.x + n.x * o, a.y + n.y * o, g + z), U(b.x + n.x * o, b.y + n.y * o, g + z), .15f); Add("S1_PipeStack", s, mPipe, true, age3); }
            { var p = D.All("pipe").First(q => q.id == "2").v; var s = new Soup(); Pipe(s, U(p[0], p[1], floorZ + .15f), U(p[2], p[3], floorZ + .15f), .15f); Add("S1_PipeInTrench", s, mPipe, true, age3); }
            { var q = S1Data.Poly(D.One("plank").v); float g = q.Max(p => Ground(p)); var s = new Soup(); Prism(s, q, g, g + .045f); Add("S1_Plank", s, mWood, true, age3); }
            var brick = F("PROP_Street_Brick_Red"); brick.transform.SetParent(later, true); Say("PROP_Street_Brick_Red (three loose bricks) would float over the trench: shown in the later state only");
        }
        Physics.SyncTransforms();

        // 6c. doors and windows: dark cards on the walls that face the lane or the lot, for scale only
        {
            var lines = new[] { "route_out", "passage" }.Select(k => D.Line(k)).ToList(); Vector2 lotC = lot.Aggregate(Vector2.zero, (p, q) => p + q) / lot.Length; int doors = 0, wins = 0;
            bool Buried(Vector2 p, float z) => D.All("building").Any(q => z > q.v[0] - 3 && z < q.v[0] + q.v[1] && S1Data.Inside(p, S1Data.Poly(q.v, 2)));
            foreach (var b in D.All("building").Where(b => b.id != "S1_mkt"))
            {
                var poly = Ccw(S1Data.Poly(b.v, 2)); int storeys = (int)D.All("storeys").First(q => q.id == b.id).v[0]; float roof = b.v[0] + b.v[1]; bool door = false; int nd = 0, nw = 0; var cards = new Soup();
                var runs = new List<(Vector2 a, Vector2 b, Vector2 n, bool lane)>();
                for (int i = 0; i < poly.Length; i++)
                {
                    Vector2 A = poly[i], B2 = poly[(i + 1) % poly.Length], d = (B2 - A).normalized, n = new Vector2(d.y, -d.x); float L = (B2 - A).magnitude; int st = -1; int N = Mathf.FloorToInt(L / .1f); bool laneRun = false; bool back = D.All("backdrop").Any(q => q.id == b.id);
                    for (int k = 0; k <= N + 1; k++)
                    {
                        bool ok = false, lane = false, onOpen = false; if (back && k > N && st >= 0 && (N - st) * .1f >= 1f) runs.Add((A + d * st * .1f, A + d * N * .1f, n, false)); if (back && k > N) break; if (k <= N)
                        {
                            var p = A + d * Mathf.Min(L, k * .1f); float z = Mathf.Max(Ground(p + n * .3f), b.v[0] - .5f) + 1.45f; Vector2 near = lotC; float bd = 1e9f; foreach (var l in lines) for (int q = 0; q + 1 < l.Length; q++) { var c = Vector2.Lerp(l[q], l[q + 1], SegT(p, l[q], l[q + 1])); if ((c - p).magnitude < bd) { bd = (c - p).magnitude; near = c; } }
                            onOpen = PolyDist(p + n * .3f, open) <= 0; if (back) { var eyes = new[] { U(24.3f, 52.5f, 5.2f), U(24.4f, 55.8f, 5.5f), U(22.8f, 55.8f, 5.5f), U(26.2f, 55.8f, 5.5f), U(47.5f, 40.5f, 4.35f), U(51.3f, 40.5f, 4.3f), U(51.3f, 37f, 4.2f) }; var w3 = U(p.x + n.x * .05f, p.y + n.y * .05f, b.v[0] + 4.2f < roof ? b.v[0] + 4.2f : roof - .4f); ok = !Buried(p + n * .05f, w3.y) && eyes.Any(e => Vector3.Dot(e - w3, S1Data.U(n.x, n.y, 0)) > .1f && !Physics.Linecast(w3, e)); if (ok && st < 0) st = k; else if (!ok && st >= 0) { if ((k - 1 - st) * .1f >= 1f) runs.Add((A + d * st * .1f, A + d * (k - 1) * .1f, n, false)); st = -1; } continue; } lane = onOpen || bd < 3.2f && Vector2.Dot(n, near - p) > .5f * bd; bool toLot = !lane && Vector2.Dot(n, (lotC - p).normalized) > .35f && (lotC - p).magnitude < 24 && !Physics.Raycast(U(p.x + n.x * .2f, p.y + n.y * .2f, Mathf.Min(z, roof - .3f)), (U(lotC.x, lotC.y, 5.2f) - U(p.x, p.y, z)).normalized, (lotC - p).magnitude);
                            ok = (lane || toLot) && !Physics.CheckSphere(U(p.x + n.x * .2f, p.y + n.y * .2f, z), .12f);
                        }
                        if (ok && st < 0) { st = k; laneRun = lane; } else if (!ok && st >= 0) { if ((k - 1 - st) * .1f >= 1.0f) runs.Add((A + d * st * .1f, A + d * (k - 1) * .1f, n, laneRun)); st = -1; }
                    }
                }
                foreach (var r in runs.OrderByDescending(r => (r.b - r.a).magnitude))
                {
                    float L = (r.b - r.a).magnitude; var d = (r.b - r.a) / L; int cnt = Mathf.Max(1, Mathf.FloorToInt(L / 1.7f));
                    for (int f = 0; f < storeys; f++) for (int i = 0; i < cnt; i++)
                    {
                        var c = r.a + d * L * (i + .5f) / cnt; float gl = Ground(c + r.n * .3f - d * .35f), gr = Ground(c + r.n * .3f + d * .35f), g = Mathf.Max(gl, gr); if (!r.lane) g = Mathf.Max(g, b.v[0]);
                        bool isDoor = f == 0 && !door && Mathf.Abs(gl - gr) < .12f; float w = isDoor ? .8f : .9f, z0 = g + (isDoor ? .02f : 1f) + 2.7f * f, z1 = z0 + (isDoor ? 1.98f : .9f); if (z1 > roof - .1f || Buried(c + r.n * .05f, z0 + .1f) || Buried(c + r.n * .05f, z1 - .1f)) continue;
                        float D0(float off, float z) { var o = c + d * off + r.n * .62f; return Physics.Raycast(U(o.x, o.y, z), S1Data.U(-r.n.x, -r.n.y, 0), out var h, .8f) && (h.collider.name == b.id || h.collider.name == "S1_Projection_" + b.id) ? h.distance : -1; }
                        var hits = new[] { D0(-w / 2 - .05f, z0 + .05f), D0(w / 2 + .05f, z0 + .05f), D0(-w / 2 - .05f, z1), D0(w / 2 + .05f, z1) }; if (hits.Any(h => h < 0) || hits.Max() - hits.Min() > .01f) continue;
                        var at = c + r.n * (.62f - hits[0]); Prism(cards, Box(at - d * w / 2, at + d * w / 2, .015f), z0, z1); if (isDoor) { door = true; nd++; } else nw++;
                    }
                }
                if (cards.v.Count > 0) Add(b.id + "_Openings", cards, mDark, false); doors += nd; wins += nw; Say($"cards {b.id}: {nd} door, {nw} windows on {runs.Count} wall runs");
            }
            Say($"cards in total: {doors} doors, {wins} windows, no colliders");
        }

        // 7. lot colour, spots, figures
        { var s = new Soup(); Prism(s, lot, lotZ - .10f, lotZ + .006f); Add("S1_LotSurface", s, mLot, false); }
        foreach (var sp in D.All("spot")) { var c = new Vector2(sp.v[0], sp.v[1]); var circle = Enumerable.Range(0, 24).Select(i => c + new Vector2(Mathf.Cos(i * Mathf.PI / 12), Mathf.Sin(i * Mathf.PI / 12)) * .4f).ToArray(); var s = new Soup(); Vector3 P(Vector2 q) => U(q.x, q.y, Ground(q) + .02f); for (int ring = 0; ring < 4; ring++) for (int k = 0; k < 24; k++) { Vector2 q0 = circle[k], q1 = circle[(k + 1) % 24], a0 = Vector2.Lerp(c, q0, ring / 4f), a1 = Vector2.Lerp(c, q1, ring / 4f), b0 = Vector2.Lerp(c, q0, (ring + 1) / 4f), b1 = Vector2.Lerp(c, q1, (ring + 1) / 4f); void T(Vector2 x, Vector2 y, Vector2 z) { Vector3 X = P(x), Y = P(y), Z = P(z); var nn = Vector3.Cross(Y - X, Z - X); if (nn.y < 0) { (Y, Z) = (Z, Y); nn = -nn; } nn.Normalize(); s.Tri(X, Y, Z, nn, nn, nn); } T(b0, b1, a0); if (ring > 0) T(a0, a1, b1); } Add("S1_Spot_" + sp.id, s, mSpot, false); }
        var pf = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Favela/Prefabs/PlayerMannequin_180cm.prefab"); int fi = 0;
        foreach (var (x, y, az) in new[] { (27.0f, 16.7f, 225f), (11.0f, 36.55f, 300f), (32.2f, 32.0f, 60f) })
        {
            var g = (GameObject)PrefabUtility.InstantiatePrefab(pf, root); g.name = $"S1_Figure180_{++fi}"; float z = Ground(new Vector2(x, y)); g.transform.SetPositionAndRotation(U(x, y, z), Quaternion.Euler(0, S1Data.Yaw(az), 0));
            foreach (var c in g.GetComponentsInChildren<Collider>(true)) UnityEngine.Object.DestroyImmediate(c); foreach (var r in g.GetComponentsInChildren<MeshRenderer>(true)) r.sharedMaterial = mFig; var bb = g.GetComponentsInChildren<Renderer>().Select(r => r.bounds).Aggregate((p, q) => { p.Encapsulate(q); return p; }); Say($"{g.name}: ({x},{y}) height {bb.size.y:0.000} m, feet z {bb.min.y:0.00}");
        }
        foreach (var g in root.GetComponentsInChildren<MeshRenderer>(true).SelectMany(q => q.sharedMaterials).Distinct()) { var c = g.HasProperty("_BaseColor") ? g.GetColor("_BaseColor") : Color.magenta; Say($"material on S1 objects: {g.name} ({c.r:0.00},{c.g:0.00},{c.b:0.00}) {(c.g > c.r + .02f && c.g > c.b + .02f ? "GREEN" : "not green")}"); }
        // 8. player
        var pc = UnityEngine.Object.FindFirstObjectByType<Favela.PlayableController>(); var rig = UnityEngine.Object.FindFirstObjectByType<Favela.HybridCameraV2>(); var hud = UnityEngine.Object.FindFirstObjectByType<Favela.ControlsHud>(); hud.gameObject.SetActive(false); Say("hidden (brief): ControlsHud");
        var cc = pc.GetComponent<CharacterController>(); Say($"R10 adult values kept: capsule {cc.height}/{cc.radius}, step {cc.stepOffset}, slope {cc.slopeLimit}, walk {pc.walkSpeed}, run {pc.runSpeed}, pivot {rig.pivotHeight}, outdoor distance {rig.outdoorDistance}");
        pc.doors = new Favela.DoorLeaf[0]; Say("door list of the player emptied: E does nothing, house doors stay shut");
        var mk = new GameObject("S1_Controls").AddComponent<S1Mockup>(); mk.player = pc; mk.rig = rig; mk.layout = layout; mk.body = pc.transform.Find("PlayerMannequin_180cm"); mk.gateLeaf = gateHinge; mk.gateCollider = gateCol; mk.gateCentre = gateColT; mk.age3 = age3.gameObject; mk.later = later.gameObject; later.gameObject.SetActive(false);
        mk.gameObject.AddComponent<S1FatherCall>().mockup = mk;
        mk.gameObject.AddComponent<S1RouteLimit>().mockup = mk;
        var sv = D.One("spawn").v; pc.transform.SetPositionAndRotation(U(sv[0], sv[1], sv[2] + .03f), Quaternion.Euler(0, S1Data.Yaw(sv[3]), 0)); rig.yaw = S1Data.Yaw(sv[3]);
        EditorSceneManager.MarkSceneDirty(scene); if (!EditorSceneManager.SaveScene(scene)) throw new Exception("save failed"); AssetDatabase.SaveAssets();
        File.WriteAllText(Report(), log.ToString()); Debug.Log("S1BUILD_OK\n" + log); EditorApplication.Exit(0);
    }
    static Transform gateHinge, gateColT; static Collider gateCol;
}
