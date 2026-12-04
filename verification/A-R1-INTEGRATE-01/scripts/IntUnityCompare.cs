// A-R1-INTEGRATE-01 read-only Unity-stage checks (disposable copy only).
// 1. Mesh union: compares the imported combined FBX with the R1, C1 and HF imports (same importer settings: R1/C1/HF .meta files), mesh by
//    mesh: positions, normals, UV0, submesh triangles, materials, transforms. Required: vs C1 only Concrete_Gray, vs HF only the Mercadinho
//    shell, vs R1 exactly those two; Concrete_Gray moves are 5 mm toward Blender -X/-Y inside the two column boxes, Mercadinho moves are
//    Blender X 49.000 -> 49.005 inside the panel box; no normal changes; no imported vertex left at the old planes.
// 2. Saved scene: reopens the scene, counts missing scripts, lists which FBX every BLD_/MKT mesh comes from and the colliders on the two
//    changed objects (mesh asset and the measured planes on the collider mesh).
//   Unity.exe -batchmode -projectPath <copy> -executeMethod IntUnityCompare.Run -cmpScene <scene> -cmpOut <json> -logFile <log>
using System; using System.Collections.Generic; using System.IO; using System.Linq; using System.Text;
using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine;

public static class IntUnityCompare
{
    const string R1 = "Assets/Favela/Models/CompositionV2R1/Favela_CompositionV2_R1.fbx";
    const string C1 = "Assets/CmpRef/C1/Favela_CompositionV2_C1FixR1.fbx";
    const string HF = "Assets/CmpRef/HF/Favela_CompositionV2_HFFixR1.fbx";
    const string INT = "Assets/Favela/Models/CompositionV2IntegratedR1/Favela_CompositionV2_IntegratedR1.fbx";
    const string MKT = "BLD_M1_Mercadinho_Shell", COL = "BLD_Residential_001_Concrete_Gray";
    static readonly (Vector3 lo, Vector3 hi)[] ColBoxes = { (new Vector3(23.99f, 17.59f, 5.4995f), new Vector3(24.23f, 17.83f, 8.3005f)),
                                                            (new Vector3(22.59f, 17.59f, 5.4995f), new Vector3(22.83f, 17.83f, 8.3005f)) };
    static readonly (Vector3 lo, Vector3 hi) PanelBox = (new Vector3(48.99f, 14.19f, 1.04f), new Vector3(49.01f, 15.11f, 3.16f));
    static string Arg(string k) { var a = Environment.GetCommandLineArgs(); int i = Array.IndexOf(a, k); return i >= 0 && i + 1 < a.Length ? a[i + 1] : null; }
    static Vector3 ToB(Vector3 u) => new Vector3(-u.x, -u.z, u.y);
    static bool In(Vector3 b, Vector3 lo, Vector3 hi) => b.x >= lo.x && b.y >= lo.y && b.z >= lo.z && b.x <= hi.x && b.y <= hi.y && b.z <= hi.z;
    static string Q(string s) => "\"" + s.Replace("\\", "/").Replace("\"", "'") + "\"";

    public static void Run()
    {
        int code = 0;
        try { Execute(); } catch (Exception e) { Debug.LogError("[intcmp] " + e); code = 1; }
        EditorApplication.Exit(code);
    }

    static Dictionary<string, MeshFilter> Load(string p) => AssetDatabase.LoadAssetAtPath<GameObject>(p).GetComponentsInChildren<MeshFilter>(true).ToDictionary(f => f.name, f => f);

    class Cmp { public List<string> changed = new List<string>(); public Dictionary<string, int> moved = new Dictionary<string, int>(); public int bad, normals; }

    static Cmp Compare(Dictionary<string, MeshFilter> A, Dictionary<string, MeshFilter> B)
    {
        var c = new Cmp();
        foreach (var n in A.Keys.Union(B.Keys).OrderBy(x => x))
        {
            if (!A.ContainsKey(n) || !B.ContainsKey(n)) { c.changed.Add(n + ":missing"); continue; }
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
                    if ((na[i] - nb[i]).magnitude > 1e-4f) c.normals++;
                    if (va[i] == vb[i]) continue;
                    mv++;
                    Vector3 pa = ToB(wa.MultiplyPoint3x4(va[i])), pb = ToB(wb.MultiplyPoint3x4(vb[i])), d = pb - pa;
                    bool ok;
                    if (n == COL) ok = ColBoxes.Any(bx => In(pa, bx.lo, bx.hi) || In(pb, bx.lo, bx.hi)) && Mathf.Abs(d.z) < 1e-6f && Mathf.Abs(Mathf.Abs(d.x) - 0.005f) < 2e-6f | Mathf.Abs(d.x) < 1e-6f
                                       && (Mathf.Abs(Mathf.Abs(d.y) - 0.005f) < 2e-6f || Mathf.Abs(d.y) < 1e-6f) && d.magnitude > 1e-4f;
                    else if (n == MKT) ok = (In(pa, PanelBox.lo, PanelBox.hi) || In(pb, PanelBox.lo, PanelBox.hi)) && Mathf.Abs(Mathf.Abs(d.x) - 0.005f) < 2e-6f && Mathf.Abs(d.y) < 1e-6f && Mathf.Abs(d.z) < 1e-6f;
                    else ok = false;
                    if (!ok) c.bad++;
                }
                if (mv > 0) { f.Add("positions"); c.moved[n] = mv; }
            }
            if (f.Count > 0) c.changed.Add(n + ":" + string.Join("+", f));
        }
        return c;
    }

    static string J(Cmp c) => $"{{\"changed\": [{string.Join(", ", c.changed.Select(Q))}], \"moved\": {{{string.Join(", ", c.moved.Select(kv => Q(kv.Key) + ": " + kv.Value))}}}, \"invalid_moves\": {c.bad}, \"normals_changed\": {c.normals}}}";

    static void Execute()
    {
        System.Threading.Thread.CurrentThread.CurrentCulture = System.Globalization.CultureInfo.InvariantCulture;
        var I = Load(INT); var r1 = Compare(Load(R1), I); var c1 = Compare(Load(C1), I); var hf = Compare(Load(HF), I);
        // stale vertices at the old planes in the combined import
        int stale = 0; var planes = new SortedSet<string>();
        { var mf = I[COL]; var v = mf.sharedMesh.vertices; var w = mf.transform.localToWorldMatrix;
          foreach (var u in v) { var p = ToB(w.MultiplyPoint3x4(u)); for (int b = 0; b < 2; b++) if (In(p, ColBoxes[b].lo, ColBoxes[b].hi)) {
              if (Mathf.Abs(p.y - 17.6f) < 1e-4f || (b == 1 && Mathf.Abs(p.x - 22.6f) < 1e-4f)) stale++;
              if (Mathf.Abs(p.y - 17.595f) < 2e-5f) planes.Add((b == 0 ? "MID" : "SW") + $" Y={p.y:F5}");
              if (b == 1 && Mathf.Abs(p.x - 22.595f) < 2e-5f) planes.Add($"SW X={p.x:F5}"); } } }
        { var mf = I[MKT]; var v = mf.sharedMesh.vertices; var w = mf.transform.localToWorldMatrix;
          foreach (var u in v) { var p = ToB(w.MultiplyPoint3x4(u)); if (p.y > 14.19f && p.y < 15.11f && p.z > 1.04f && p.z < 3.16f && p.x > 48.9f && p.x < 49.02f) planes.Add($"MKT panel X={p.x:F5}"); } }
        bool meshPass = r1.changed.OrderBy(x => x).SequenceEqual(new[] { MKT + ":positions", COL + ":positions" }.OrderBy(x => x)) && c1.changed.SequenceEqual(new[] { COL + ":positions" })
                        && hf.changed.SequenceEqual(new[] { MKT + ":positions" }) && r1.bad + c1.bad + hf.bad == 0 && r1.normals + c1.normals + hf.normals == 0 && stale == 0;

        // saved scene
        string scene = Arg("-cmpScene"); EditorSceneManager.OpenScene(scene, OpenSceneMode.Single);
        int missing = 0; foreach (var go in UnityEngine.Object.FindObjectsByType<GameObject>(FindObjectsInactive.Include, FindObjectsSortMode.None)) missing += GameObjectUtility.GetMonoBehavioursWithMissingScriptCount(go);
        var src = UnityEngine.Object.FindObjectsByType<MeshFilter>(FindObjectsInactive.Include, FindObjectsSortMode.None).Where(f => f.sharedMesh != null && (f.name.StartsWith("BLD_") || f.name.StartsWith("MKT")))
                  .GroupBy(f => AssetDatabase.GetAssetPath(f.sharedMesh)).ToDictionary(g => g.Key, g => g.Count());
        var cols = new List<string>();
        foreach (var n in new[] { MKT, COL })
        {
            var go = UnityEngine.Object.FindObjectsByType<MeshFilter>(FindObjectsInactive.Include, FindObjectsSortMode.None).First(f => f.name == n).gameObject;
            var mc = go.GetComponent<MeshCollider>(); var rm = go.GetComponent<MeshFilter>().sharedMesh;
            cols.Add($"{{\"object\": {Q(n)}, \"render_mesh\": {Q(AssetDatabase.GetAssetPath(rm))}, \"collider\": {Q(mc != null ? mc.GetType().Name : "none")}, \"collider_mesh\": {Q(mc != null && mc.sharedMesh != null ? AssetDatabase.GetAssetPath(mc.sharedMesh) + "#" + mc.sharedMesh.name : "-")}, \"collider_verts\": {(mc != null && mc.sharedMesh != null ? mc.sharedMesh.vertexCount : 0)}}}");
        }
        var scripts = UnityEngine.Object.FindObjectsByType<MonoBehaviour>(FindObjectsInactive.Include, FindObjectsSortMode.None).Where(m => m != null)
                      .Select(m => m.GetType().FullName + "@" + AssetDatabase.AssetPathToGUID(AssetDatabase.GetAssetPath(MonoScript.FromMonoBehaviour(m)))).Distinct().OrderBy(x => x).ToList();
        bool scenePass = missing == 0 && src.Keys.All(k => k == INT) && src.Count == 1;
        var sb = new StringBuilder("{\n");
        sb.AppendLine($" \"int_vs_r1\": {J(r1)},\n \"int_vs_c1\": {J(c1)},\n \"int_vs_hf\": {J(hf)},");
        sb.AppendLine($" \"stale_vertices_at_old_column_planes\": {stale}, \"planes_found\": [{string.Join(", ", planes.Select(Q))}], \"mesh_pass\": {meshPass.ToString().ToLower()},");
        sb.AppendLine($" \"scene\": {Q(scene)}, \"missing_scripts\": {missing}, \"mesh_sources\": {{{string.Join(", ", src.Select(kv => Q(kv.Key) + ": " + kv.Value))}}},");
        sb.AppendLine($" \"changed_object_colliders\": [{string.Join(", ", cols)}],");
        sb.AppendLine($" \"scripts\": [{string.Join(", ", scripts.Select(Q))}], \"scene_pass\": {scenePass.ToString().ToLower()}");
        sb.AppendLine("}");
        File.WriteAllText(Arg("-cmpOut"), sb.ToString());
        Debug.Log($"[intcmp] mesh_pass={meshPass} scene_pass={scenePass}");
    }
}
