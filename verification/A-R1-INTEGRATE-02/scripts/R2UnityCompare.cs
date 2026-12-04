// A-R1-INTEGRATE-02 read-only Unity-stage checks (disposable copy only). Adapted from A-R1-INTEGRATE-01/scripts/IntUnityCompare.cs.
// 1. Mesh locality: imported IntegratedR2 FBX vs imported IntegratedR1 FBX (same importer settings via the builder), mesh by mesh: positions,
//    normals (<= 1e-4), UV0, submesh triangles, materials, transforms. Required: only Concrete_Gray (+-5 mm Blender X/Y inside the NW/NE column
//    boxes) and Brick_Red (Blender Y -0.220 inside the west/east corner boxes) move; 0 vertices left at the old planes.
// 2. Saved scene: missing scripts, FBX source of every BLD_/MKT mesh, colliders on the two changed objects, script GUIDs.
//   Unity.exe -batchmode -projectPath <copy> -executeMethod R2UnityCompare.Run -cmpScene <scene> -cmpOut <json> -logFile <log>
using System; using System.Collections.Generic; using System.IO; using System.Linq; using System.Text;
using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine;

public static class R2UnityCompare
{
    const string R1 = "Assets/Favela/Models/CompositionV2IntegratedR1/Favela_CompositionV2_IntegratedR1.fbx";
    const string R2 = "Assets/Favela/Models/CompositionV2IntegratedR2/Favela_CompositionV2_IntegratedR2.fbx";
    const string COL = "BLD_Residential_001_Concrete_Gray", BRK = "BLD_Residential_001_Brick_Red";
    static readonly (Vector3 lo, Vector3 hi)[] ColBoxes = { (new Vector3(22.59f, 24.77f, 5.4995f), new Vector3(22.83f, 25.01f, 8.3005f)),   // NW
                                                            (new Vector3(29.77f, 24.77f, 5.4995f), new Vector3(30.01f, 25.01f, 8.3005f)) }; // NE
    static readonly (Vector3 lo, Vector3 hi)[] BrkBoxes = { (new Vector3(22.59f, 17.59f, 2.3995f), new Vector3(22.83f, 25.01f, 5.3005f)),
                                                            (new Vector3(29.77f, 17.59f, 2.3995f), new Vector3(30.01f, 25.01f, 5.3005f)) };
    static string Arg(string k) { var a = Environment.GetCommandLineArgs(); int i = Array.IndexOf(a, k); return i >= 0 && i + 1 < a.Length ? a[i + 1] : null; }
    static Vector3 ToB(Vector3 u) => new Vector3(-u.x, -u.z, u.y);
    static bool In(Vector3 b, Vector3 lo, Vector3 hi) => b.x >= lo.x && b.y >= lo.y && b.z >= lo.z && b.x <= hi.x && b.y <= hi.y && b.z <= hi.z;
    static bool Near(float a, float b, float t = 2e-5f) => Mathf.Abs(a - b) < t;
    static string Q(string s) => "\"" + s.Replace("\\", "/").Replace("\"", "'") + "\"";

    public static void Run()
    {
        int code = 0;
        try { Execute(); } catch (Exception e) { Debug.LogError("[r2cmp] " + e); code = 1; }
        EditorApplication.Exit(code);
    }

    // distance of a unit normal from the nearest exact box/chamfer direction: axis, (+-1,+-1,0)/sqrt2 or (+-1,+-1,+-1)/sqrt3 (any permutation)
    static float Canon(Vector3 n)
    {
        float best = 9;
        for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) for (int z = -1; z <= 1; z++)
            { if (x == 0 && y == 0 && z == 0) continue; best = Mathf.Min(best, (n - new Vector3(x, y, z).normalized).magnitude); }
        return best;
    }

    static Dictionary<string, MeshFilter> Load(string p) => AssetDatabase.LoadAssetAtPath<GameObject>(p).GetComponentsInChildren<MeshFilter>(true).ToDictionary(f => f.name, f => f);

    static void Execute()
    {
        System.Threading.Thread.CurrentThread.CurrentCulture = System.Globalization.CultureInfo.InvariantCulture;
        var A = Load(R1); var B = Load(R2);
        var changed = new List<string>(); var moved = new Dictionary<string, int>(); int bad = 0, normals = 0, explained = 0; float maxN = 0, maxDevCanon = 0;
        foreach (var n in A.Keys.Union(B.Keys).OrderBy(x => x))
        {
            if (!A.ContainsKey(n) || !B.ContainsKey(n)) { changed.Add(n + ":missing"); continue; }
            Mesh ma = A[n].sharedMesh, mb = B[n].sharedMesh; var f = new List<string>();
            if (ma.vertexCount != mb.vertexCount) f.Add("vertexCount");
            if (ma.subMeshCount != mb.subMeshCount) f.Add("subMeshCount"); else for (int s = 0; s < ma.subMeshCount; s++) if (!ma.GetTriangles(s).SequenceEqual(mb.GetTriangles(s))) { f.Add("triangles"); break; }
            if (!A[n].GetComponent<MeshRenderer>().sharedMaterials.Select(m => m.name).SequenceEqual(B[n].GetComponent<MeshRenderer>().sharedMaterials.Select(m => m.name))) f.Add("materials");
            if (A[n].transform.localToWorldMatrix != B[n].transform.localToWorldMatrix) f.Add("transform");
            var ua = new List<Vector2>(); var ub = new List<Vector2>(); ma.GetUVs(0, ua); mb.GetUVs(0, ub); if (!ua.SequenceEqual(ub)) f.Add("uv0");
            if (ma.vertexCount == mb.vertexCount)
            {
                var va = ma.vertices; var vb = mb.vertices; var na = ma.normals; var nb = mb.normals; int mv = 0;
                var wa = A[n].transform.localToWorldMatrix; var wb = B[n].transform.localToWorldMatrix;
                for (int i = 0; i < va.Length; i++)
                {
                    float dn = (na[i] - nb[i]).magnitude; maxN = Mathf.Max(maxN, dn);
                    if (dn > 1e-4f)
                    {   // explained only if: moved vertex, both normals within 2e-4 of an exact box/chamfer direction, angle < 0.02 deg (float32 noise)
                        normals++; float ca = Canon(na[i]), cb = Canon(nb[i]); maxDevCanon = Mathf.Max(maxDevCanon, Mathf.Max(ca, cb));
                        if (va[i] != vb[i] && ca < 2e-4f && cb < 2e-4f && Vector3.Angle(na[i], nb[i]) < 0.02f) explained++;
                    }
                    if (va[i] == vb[i]) continue;
                    mv++;
                    Vector3 pa = ToB(wa.MultiplyPoint3x4(va[i])), pb = ToB(wb.MultiplyPoint3x4(vb[i])), d = pb - pa;
                    bool ok;
                    if (n == COL) ok = ColBoxes.Any(bx => In(pa, bx.lo, bx.hi)) && Near(d.z, 0, 1e-6f) && (Near(Mathf.Abs(d.x), 0.005f) || Near(d.x, 0, 1e-6f))
                                       && (Near(Mathf.Abs(d.y), 0.005f) || Near(d.y, 0, 1e-6f)) && d.magnitude > 1e-4f;
                    else if (n == BRK) ok = BrkBoxes.Any(bx => In(pa, bx.lo, bx.hi)) && pa.y > 24.99f && Near(d.x, 0, 1e-6f) && Near(d.z, 0, 1e-6f) && Near(d.y, -0.22f);
                    else ok = false;
                    if (!ok) bad++;
                }
                if (mv > 0) { f.Add("positions"); moved[n] = mv; }
            }
            if (f.Count > 0) changed.Add(n + ":" + string.Join("+", f));
        }
        // stale vertices at the old planes / planes found in the R2 import
        int stale = 0; var planes = new SortedSet<string>();
        { var mf = B[COL]; var w = mf.transform.localToWorldMatrix;
          foreach (var u in mf.sharedMesh.vertices) { var p = ToB(w.MultiplyPoint3x4(u)); for (int b = 0; b < 2; b++) if (In(p, ColBoxes[b].lo, ColBoxes[b].hi) && p.z > 5.501f && p.z < 8.299f) {
              string nm = b == 0 ? "NW" : "NE"; float xo = b == 0 ? 22.6f : 30.0f, xn = b == 0 ? 22.595f : 30.005f;
              if (Near(p.y, 25.0f, 1e-4f) || Near(p.x, xo, 1e-4f)) stale++;
              if (Near(p.y, 25.005f)) planes.Add($"{nm} Y={p.y:F5}");
              if (Near(p.x, xn)) planes.Add($"{nm} X={p.x:F5}"); } } }
        { var mf = B[BRK]; var w = mf.transform.localToWorldMatrix;
          foreach (var u in mf.sharedMesh.vertices) { var p = ToB(w.MultiplyPoint3x4(u)); for (int b = 0; b < 2; b++) if (In(p, BrkBoxes[b].lo, BrkBoxes[b].hi)) {
              if (p.y > 24.781f) stale++;
              if (Near(p.y, 24.78f)) planes.Add((b == 0 ? "Brick W" : "Brick E") + $" Y={p.y:F5}"); } } }
        bool meshPass = changed.OrderBy(x => x).SequenceEqual(new[] { BRK + ":positions", COL + ":positions" }.OrderBy(x => x)) && bad == 0 && normals == explained && stale == 0;

        // saved scene
        string scene = Arg("-cmpScene"); EditorSceneManager.OpenScene(scene, OpenSceneMode.Single);
        int missing = 0; foreach (var go in UnityEngine.Object.FindObjectsByType<GameObject>(FindObjectsInactive.Include, FindObjectsSortMode.None)) missing += GameObjectUtility.GetMonoBehavioursWithMissingScriptCount(go);
        var mfs = UnityEngine.Object.FindObjectsByType<MeshFilter>(FindObjectsInactive.Include, FindObjectsSortMode.None);
        var src = mfs.Where(f => f.sharedMesh != null && (f.name.StartsWith("BLD_") || f.name.StartsWith("MKT"))).GroupBy(f => AssetDatabase.GetAssetPath(f.sharedMesh)).ToDictionary(g => g.Key, g => g.Count());
        var cols = new List<string>(); bool colOk = true;
        foreach (var n in new[] { COL, BRK })
        {
            var go = mfs.First(f => f.name == n).gameObject; var mc = go.GetComponent<MeshCollider>(); var rm = go.GetComponent<MeshFilter>().sharedMesh;
            bool ok = mc != null && mc.sharedMesh == rm && AssetDatabase.GetAssetPath(rm) == R2; colOk &= ok;
            cols.Add($"{{\"object\": {Q(n)}, \"render_mesh\": {Q(AssetDatabase.GetAssetPath(rm))}, \"collider\": {Q(mc != null ? mc.GetType().Name : "none")}, \"collider_mesh\": {Q(mc != null && mc.sharedMesh != null ? AssetDatabase.GetAssetPath(mc.sharedMesh) + "#" + mc.sharedMesh.name : "-")}, \"collider_verts\": {(mc != null && mc.sharedMesh != null ? mc.sharedMesh.vertexCount : 0)}, \"collider_is_render_mesh\": {ok.ToString().ToLower()}}}");
        }
        var scripts = UnityEngine.Object.FindObjectsByType<MonoBehaviour>(FindObjectsInactive.Include, FindObjectsSortMode.None).Where(m => m != null)
                      .Select(m => m.GetType().FullName + "@" + AssetDatabase.AssetPathToGUID(AssetDatabase.GetAssetPath(MonoScript.FromMonoBehaviour(m)))).Distinct().OrderBy(x => x).ToList();
        bool scenePass = missing == 0 && src.Count == 1 && src.Keys.All(k => k == R2) && colOk;
        var sb = new StringBuilder("{\n");
        sb.AppendLine($" \"r2_vs_r1\": {{\"changed\": [{string.Join(", ", changed.Select(Q))}], \"moved\": {{{string.Join(", ", moved.Select(kv => Q(kv.Key) + ": " + kv.Value))}}}, \"invalid_moves\": {bad}, \"normals_changed_gt_1e-4\": {normals}, \"normal_changes_explained_float32_chamfer\": {explained}, \"max_normal_delta\": {maxN.ToString("G6")}, \"max_changed_normal_dev_from_exact_direction\": {maxDevCanon.ToString("G6")}}},");
        sb.AppendLine($" \"stale_vertices_at_old_planes\": {stale}, \"planes_found\": [{string.Join(", ", planes.Select(Q))}], \"mesh_pass\": {meshPass.ToString().ToLower()},");
        sb.AppendLine($" \"scene\": {Q(scene)}, \"missing_scripts\": {missing}, \"mesh_sources\": {{{string.Join(", ", src.Select(kv => Q(kv.Key) + ": " + kv.Value))}}},");
        sb.AppendLine($" \"changed_object_colliders\": [{string.Join(", ", cols)}],");
        sb.AppendLine($" \"scripts\": [{string.Join(", ", scripts.Select(Q))}], \"scene_pass\": {scenePass.ToString().ToLower()}");
        sb.AppendLine("}");
        File.WriteAllText(Arg("-cmpOut"), sb.ToString());
        Debug.Log($"[r2cmp] mesh_pass={meshPass} scene_pass={scenePass}");
    }
}
