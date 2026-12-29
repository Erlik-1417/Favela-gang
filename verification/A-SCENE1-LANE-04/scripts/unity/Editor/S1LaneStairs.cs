// A-SCENE1-LANE-03, from A-SCENE1-LANE-02: the two worn stairs from wall to wall, the filled dent beside the first one, and the plain rendered walls of S5A_B02. Called from S1Corner.cs and S1LaneLow.cs. Runs only in the disposable Unity copy.
using System; using System.Collections.Generic; using System.Linq; using Scene1Mockup; using UnityEditor; using UnityEngine; using UnityEngine.Rendering;
public static partial class S1Build
{
    static bool CastsShadow(Material m) { var tag = new ShaderTagId("LightMode"); var want = new ShaderTagId("ShadowCaster"); bool has = false; for (int s = 0; s < m.shader.subshaderCount; s++) for (int p = 0; p < m.shader.GetPassCountInSubshader(s); p++) has |= m.shader.FindPassTagValue(s, p, tag) == want; return has && m.GetShaderPassEnabled("ShadowCaster"); }
    /// <summary>Concrete of one stair (A-SCENE1-LANE-03): URP Lit, which casts its own shadow, with the unique map of the stair and the sand grain that all stairs share. metres: side of the map, from the JSON of the generator.</summary>
    static Material StairMaterial(string name, float metres)
    {
        const float grain = .60f; if (metres < 1) throw new Exception("no stair_map_m for " + name);      // GRAIN_M in worn_lane.py
        ImportTex($"T_S1_{name}_Base", true, false, true, false, 2048); ImportTex($"T_S1_{name}_Normal", false, true, true, false, 2048); ImportTex("T_S1_StairGrain", false, false, false, false, 2048); ImportTex("T_S1_StairGrain_Normal", false, true, false, false, 2048);
        var m = LitMat(name, Color.white, .06f); m.SetTexture("_BaseMap", Tex($"T_S1_{name}_Base")); m.SetTexture("_BumpMap", Tex($"T_S1_{name}_Normal")); m.SetFloat("_BumpScale", 1); m.EnableKeyword("_NORMALMAP");
        m.SetTexture("_DetailAlbedoMap", Tex("T_S1_StairGrain")); m.SetTexture("_DetailNormalMap", Tex("T_S1_StairGrain_Normal")); m.SetTextureScale("_DetailAlbedoMap", Vector2.one * metres / grain); m.SetFloat("_DetailAlbedoMapScale", 1); m.SetFloat("_DetailNormalMapScale", 1); m.EnableKeyword("_DETAIL_MULX2"); EditorUtility.SetDirty(m);
        var t = (Texture2D)m.GetTexture("_BaseMap"); Say($"{m.name}: {m.shader.name}, map {t.width} x {t.height} {t.format} over {metres:0.000} m, {metres / t.width * 1000:0.00} mm a pixel, shadow pass {CastsShadow(m)}"); return m;
    }
    /// <summary>The stair as it is seen casts and receives its own shadow; the walking surface is a collider without renderer.</summary>
    static void PlaceStair(GameObject model, string name, string old)
    {
        Transform In(string n) => model.GetComponentsInChildren<Transform>().Single(t => t.name == n); var walk = In(name + "_Walk"); UnityEngine.Object.DestroyImmediate(walk.GetComponent<MeshRenderer>()); walk.gameObject.AddComponent<MeshCollider>().sharedMesh = walk.GetComponent<MeshFilter>().sharedMesh;
        var see = In(name).GetComponent<MeshRenderer>(); see.shadowCastingMode = ShadowCastingMode.On; see.receiveShadows = true; if (see.sharedMaterials.Any(m => !CastsShadow(m))) throw new Exception(name + " casts no shadow");
        var was = root.GetComponentsInChildren<Transform>(true).Single(t => t.name == old).gameObject; was.SetActive(false); Physics.SyncTransforms(); Say($"{name}: {see.GetComponent<MeshFilter>().sharedMesh.triangles.Length / 3} triangles, {see.sharedMaterials.Length} material {see.sharedMaterial.name}, casts and receives shadow; walking surface {walk.name}, collider only; {old} switched off");
    }
    /// <summary>The old ground and the loose cement patch under the first stair, 1 cm inside its open edges.</summary>
    static void ClearUnderFirstStair()
    {
        var under = new List<Vector2[]> { Rect(19.16f, 16.30f, 20.21f, 19.04f), Rect(20.19f, 15.66f, 21.99f, 19.09f) };
        foreach (var g in UnityEngine.Object.FindObjectsByType<MeshFilter>(FindObjectsInactive.Exclude, FindObjectsSortMode.InstanceID).Select(q => q.gameObject).Where(g => g.name.StartsWith("TERRAIN_")).ToList()) CutGround(g, under, 0f, 7.5f, "Stair1");
        var patch = root.GetComponentsInChildren<Transform>(true).Single(t => t.name == "S1_Patch_1").gameObject; var s = CutOut(patch.transform, patch.GetComponent<MeshFilter>().sharedMesh, under[1], 0f, 7.5f); Replace(patch, s, "Patch_1_Stair1"); Say($"S1_Patch_1: the part on the stair removed, {s.v.Count / 3} triangles stay");
    }
    /// <summary>A-SCENE1-LANE-03: fills the dent south of the first stair. Inside x 20.70 to 21.60, y 15.20 to the cut 8 mm inside the stair the old ground pieces and the cement patch are taken out and made again on a 2 cm grid; on the open edges both keep their old height exactly.
    /// New height: a line from the ground at y = 15.30 to the profile along the stair (2.31 at x = 20.90, 2.43 from x = 21.15 on, landing 2.436); the patch lies 1.5 cm higher, as before.</summary>
    static void FillBesideFirstStair()
    {
        const float x0 = 20.70f, x1 = 21.60f, y0 = 15.20f, y1 = 15.658f, ys = 15.30f, stair = 15.65f, lift = .015f; Physics.SyncTransforms(); var patch = root.GetComponentsInChildren<Transform>(true).Single(t => t.name == "S1_Patch_1").gameObject; var grounds = UnityEngine.Object.FindObjectsByType<MeshFilter>(FindObjectsInactive.Exclude, FindObjectsSortMode.InstanceID).Select(q => q.gameObject).Where(g => g.name.StartsWith("TERRAIN_")).ToList();
        // the top of the old ground and of the patch, read from their triangles, and the grid lines through every old corner on the border
        List<Vector3[]> Tris(IEnumerable<GameObject> gs) { var o = new List<Vector3[]>(); foreach (var g in gs) { var m = g.GetComponent<MeshFilter>().sharedMesh; var v = m.vertices.Select(q => S1Data.B(g.transform.TransformPoint(q))).ToArray(); var t = m.triangles; for (int i = 0; i < t.Length; i += 3) { var a = new[] { v[t[i]], v[t[i + 1]], v[t[i + 2]] }; if (a.Max(q => q.x) > x0 - .1f && a.Min(q => q.x) < x1 + .1f && a.Max(q => q.y) > y0 - .1f && a.Min(q => q.y) < y1 + .1f && a.Max(q => q.z) > 1.5f && a.Min(q => q.z) < 3f) o.Add(a); } } return o; }
        float Top(List<Vector3[]> T, float x, float y)
        {
            y = Mathf.Min(y, 15.655f); double best = -99; foreach (var t in T) { double ax = t[0].x, ay = t[0].y, bx = t[1].x - ax, by = t[1].y - ay, cx = t[2].x - ax, cy = t[2].y - ay, d = bx * cy - by * cx; if (Math.Abs(d) < 1e-9) continue; double u = ((x - ax) * cy - (y - ay) * cx) / d, w = (bx * (y - ay) - by * (x - ax)) / d; if (u > -2e-4 && w > -2e-4 && u + w < 1.0002) best = Math.Max(best, t[0].z + u * (t[1].z - t[0].z) + w * (t[2].z - t[0].z)); }
            if (best < 1.5) throw new Exception($"no old ground at ({x:0.000},{y:0.000})"); return (float)best;
        }
        float[] Lines(float a, float b, IEnumerable<float> old) { var o = new List<float> { a, b }; foreach (var q in old.Where(q => q > a && q < b)) if (o.All(p => Mathf.Abs(p - q) > .0015f)) o.Add(q); int n = Mathf.RoundToInt((b - a) / .02f); for (int i = 1; i < n; i++) { float q = a + (b - a) * i / n; if (o.All(p => Mathf.Abs(p - q) > .006f)) o.Add(q); } o.Sort(); return o.ToArray(); }
        float Ease(float a, float b, float v) { float t = Mathf.Clamp01((v - a) / (b - a)); return t * t * (3 - 2 * t); }
        Func<float, float, float> New(List<Vector3[]> T, float up)
        {
            float west = Top(T, x0, 15.55f), full = 2.43f + up, foot = 2.31f + up; float Along(float x) => x < 20.90f ? Mathf.Lerp(west, foot, (x - x0) / (20.90f - x0)) : Mathf.Lerp(foot, full, (x - 20.90f) / .25f);
            return (x, y) => { float old = Top(T, x, y); if (y <= ys) return old; float z = Mathf.Lerp(Top(T, x, ys), Along(x), Mathf.Clamp01((y - ys) / (stair - ys))); return Mathf.Lerp(old, z, Ease(x0, x0 + .08f, x) * (1 - Ease(x1 - .08f, x1, x))); };
        }
        var tg = Tris(grounds); var tp = Tris(new[] { patch }); var zg = New(tg, 0); var zp = New(tp, lift); float most = 0; int cells = 0;
        Soup Grid(List<Vector3[]> T, Func<float, float, float> Z, Func<float, float> bottom, float until)
        {
            var near = T.SelectMany(t => t).Where(q => q.x > x0 - .002f && q.x < x1 + .002f && q.y > y0 - .002f && q.y < y1 + .002f).ToList(); var X = Lines(x0, x1, near.Where(q => Mathf.Abs(q.y - y0) < .001f).Select(q => q.x)); var Y = Lines(y0, y1, near.Where(q => Mathf.Abs(q.x - x0) < .001f || Mathf.Abs(q.x - x1) < .001f).Select(q => q.y).Append(stair)); var s = new Soup(); var P = new Vector3[X.Length, Y.Length]; var N = new Vector3[X.Length, Y.Length];
            for (int i = 0; i < X.Length; i++) for (int j = 0; j < Y.Length; j++) { float x = X[i], y = Y[j], z = Z(x, y); P[i, j] = U(x, y, z); most = Mathf.Max(most, z - Top(T, x, y)); float xa = Mathf.Max(x - .02f, x0), xb = Mathf.Min(x + .02f, x1), ya = Mathf.Max(y - .02f, y0), yb = Mathf.Min(y + .02f, y1); N[i, j] = U(-(Z(xb, y) - Z(xa, y)) / (xb - xa), -(Z(x, yb) - Z(x, ya)) / (yb - ya), 1).normalized; }
            void T3(int a, int b, int c, int d, int e, int f) { Vector3 p = P[a, b], q = P[c, d], r = P[e, f]; if (Vector3.Cross(q - p, r - p).y < 0) s.Tri(p, r, q, N[a, b], N[e, f], N[c, d]); else s.Tri(p, q, r, N[a, b], N[c, d], N[e, f]); }
            for (int i = 0; i + 1 < X.Length; i++) for (int j = 0; j + 1 < Y.Length; j++) { cells++; if (Mathf.Abs(P[i, j].y - P[i + 1, j + 1].y) <= Mathf.Abs(P[i + 1, j].y - P[i, j + 1].y)) { T3(i, j, i + 1, j, i + 1, j + 1); T3(i, j, i + 1, j + 1, i, j + 1); } else { T3(i, j, i + 1, j, i, j + 1); T3(i + 1, j, i + 1, j + 1, i, j + 1); } }
            // the cut edge, seen from the stair: the ground closed down into the edge strip of the stair, the patch down to the ground
            var n = U(0, 1, 0); int e2 = Y.Length - 1; for (int i = 0; i + 1 < X.Length && X[i + 1] < until; i++) { Vector3 a = P[i, e2], b = P[i + 1, e2], c = U(X[i + 1], y1, Mathf.Min(bottom(X[i + 1]), b.y)), d = U(X[i], y1, Mathf.Min(bottom(X[i]), a.y)); foreach (var t in new[] { new[] { a, b, c }, new[] { a, c, d } }) { var k = Vector3.Cross(t[1] - t[0], t[2] - t[0]); if (k.magnitude < 1e-7f) continue; if (Vector3.Dot(k, n) < 0) s.Tri(t[0], t[2], t[1], n, n, n); else s.Tri(t[0], t[1], t[2], n, n, n); } }
            return s;
        }
        var fill = Grid(tg, zg, x => Top(tg, x, stair) - .02f, 21.10f); var skin = Grid(tp, zp, x => zg(x, y1), 99); Material mat = null; float high = -9; foreach (var g in grounds) { var T = Tris(new[] { g }); float z; try { z = Top(T, 21.0f, 15.62f); } catch (Exception) { continue; } if (z > high) { high = z; mat = g.GetComponent<MeshRenderer>().sharedMaterial; } }
        var cut = new List<Vector2[]> { Rect(x0, y0, x1, y1 + .02f) }; foreach (var g in grounds) CutGround(g, cut, 1.9f, 2.6f, "Dent");
        Replace(patch, CutOut(patch.transform, patch.GetComponent<MeshFilter>().sharedMesh, cut[0], 1.9f, 2.6f), "Patch_1_Dent"); Add("TERRAIN_District_Zones_DentFill", fill, mat, true); Add("S1_Patch_1_DentFill", skin, patch.GetComponent<MeshRenderer>().sharedMaterial, false); Physics.SyncTransforms();
        Say($"dent beside S1_Stair1 filled: ground {fill.v.Count / 3} and patch {skin.v.Count / 3} triangles, raised by up to {most * 100:0.0} cm; material {mat.name}; new objects TERRAIN_District_Zones_DentFill (collider), S1_Patch_1_DentFill");
    }
    /// <summary>Bare grey cement render with rain streaks instead of raw brick on the walls and the roof edge of S5A_B02, only in this scene.</summary>
    static void RenderB02(Func<string, GameObject> F)
    {
        var m = Wall("Render_Rain", "WallConcrete", .56f, .61f, .68f, ("_DampStrength", 0), ("_StreakStrength", .62f), ("_MacroVariationStrength", .07f)); AssetDatabase.SaveAssets(); int n = 0;
        foreach (var name in new[] { "S5A_B02_Walls", "S5A_B02_Roof" }) { var r = F(name).GetComponent<MeshRenderer>(); var list = r.sharedMaterials; for (int i = 0; i < list.Length; i++) if (list[i] != null && list[i].name == "M_B2_Brick") { list[i] = m; n++; Say($"{name} slot {i}: M_B2_Brick -> {m.name}"); } r.sharedMaterials = list; }
        if (n != 2) throw new Exception($"{n} brick slots on S5A_B02 instead of 2");
    }
}
