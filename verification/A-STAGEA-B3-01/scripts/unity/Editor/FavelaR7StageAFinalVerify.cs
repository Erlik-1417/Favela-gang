// A-STAGEA-B3-01 task helper (disposable Unity project only). Generated from verification/A-STAGEA-B2-01/scripts/unity/Editor/FavelaR6StageA5BVerify.cs:
// Revision 1 (Owner Play Mode, 2026-12-12): 29 new S5C_* objects (A01-A03 removed); rebuilt S5B_F02_* meshes (floor-1 balcony) are authorized mesh differences.
// reference scene FavelaCompositionV2IntegratedR6_StageA5B (R6 FBX), new scene FavelaCompositionV2IntegratedR7_StageAFinal (R7 FBX), 44 new S5C_* objects;
// the only authorized change to an existing object is the CABLE_S4_Service mesh (D-6a re-route to the A04 facade): its scene properties must stay
// identical, its mesh content is reported separately; Batch 5B (57 S5B_*) presence check added.
// Original header follows.
// A-STAGEA-B2-01 task helper (disposable Unity project only). Generated from verification/A-STAGEA-B1-01/scripts/unity/Editor/FavelaR5StageA5AVerify.cs:
// reference scene FavelaCompositionV2IntegratedR5_StageA5A (R5 FBX), new scene FavelaCompositionV2IntegratedR6_StageA5B (R6 FBX), 57 new S5B_* objects;
// the only authorized change to an existing object is the CABLE_Pole_P_1 mesh (D-6a re-route): its scene properties must stay identical, its
// mesh content is reported separately; Batch 5A (41 S5A_*) and CL08 (41 CL08_*) presence checks added.
// Original header follows.
// A-STAGEA-B1-01 verifier / route-test / probe entry. Installed ONLY in the disposable Unity copy (Assets/StageA5A01/Editor/).
// Generated from verification/A-CL08-PILOT-01/phase4b/scripts/unity/Editor/FavelaR4CL08Verify.cs (fingerprint code unchanged):
//   reference scene/FBX/root = IntegratedR4_CL08 (protected, opened read-only, never saved), new = IntegratedR5_StageA5A, new prefix S5A_,
//   argument -s5aReport, probe entry -s5aProbe (Favela.S5AProbe), plus one check that the 41 CL08_* objects keep their static MeshColliders.
//   The identifiers R3Fbx / R3Root / m3 / g3 are kept from the source and now name the REFERENCE (R4_CL08); R4Fbx / R4Root / m4 / g4 the NEW (R5).
// Original header follows.
// A-CL08-PILOT-01B verifier / route-test / probe entry. Installed ONLY in the disposable Unity copy (Assets/CL08Pilot01/Editor/).
// Derived from verification/A-MKT-INT-01/scripts/unity/Editor/FavelaR3MktV2Verify.cs (fingerprint code unchanged).
//   Verify:    structural parity of FavelaCompositionV2IntegratedR4_CL08.unity against the protected FavelaCompositionV2IntegratedR3_MktV2.unity
//              (both opened read-only here, never saved). The scene-root name and the FBX GUID (R3 vs R4) are normalised, so every R3_MktV2
//              GameObject, component and serialized property must match; the only allowed differences are the 41 new CL08_* objects and the
//              root's child list. Every R3 FBX mesh must be identical in the R4 FBX (vertex/triangle/submesh count, bounds, vertex hash) and every
//              new mesh must be a CL08_* mesh. Re-checks the player rig, the 3 DoorLeafs, HybridCameraV2 and the 9 Mercadinho Interior V2 fixtures.
//   RouteTest: opens the R4 scene and enters Play Mode; with -favelaCompV2R1SelfTest the existing PlayableSelfTestCompV2R1 runs (39 checks).
//   Probe:     opens the R4 scene and enters Play Mode; with -cl08Probe <dir> Favela.CL08Probe runs.
//   Unity.exe -batchmode -projectPath <copy> -executeMethod FavelaR4CL08Verify.Verify -cl08Report <json> -logFile <log>
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

public static class FavelaR7StageAFinalVerify
{
    const string RefScene = "Assets/Favela/Scenes/FavelaCompositionV2IntegratedR6_StageA5B.unity";
    const string Scene = "Assets/Favela/Scenes/FavelaCompositionV2IntegratedR7_StageAFinal.unity";
    const string R3Fbx = "Assets/Favela/Models/CompositionV2IntegratedR6StageA5B/favela_composition_v2_integrated_r6_stagea_5b.fbx";
    const string R4Fbx = "Assets/Favela/Models/CompositionV2IntegratedR7StageAFinal/favela_composition_v2_integrated_r7_stagea_final.fbx";
    const string PrefabPath = "Assets/Favela/Prefabs/PlayerMannequin_180cm.prefab";
    const string MatPath = "Assets/Favela/Materials/M_Mannequin_MatteGray.mat";
    static readonly string[] F02Rebuilt = { "S5B_F02_Structure", "S5B_F02_Walls", "S5B_F02_Openings", "S5B_F02_Roof", "S5B_F02_Details" };  // Revision 1 (authorized)
    const string R3Root = "CompositionV2_IntegratedR6StageA5B", R4Root = "CompositionV2_IntegratedR7StageAFinal", NewPrefix = "S5C_", Cable = "CABLE_S4_Service";
    const int NewCount = 29;                                   // Revision 1: A04 + A05 (2 x 5) + 19 street-edge groups

    public static void RouteTest()
    {
        EditorSceneManager.OpenScene(Scene, OpenSceneMode.Single);
        EditorApplication.EnterPlaymode();   // PlayableSelfTestCompV2R1Bootstrap (-favelaCompV2R1SelfTest) runs the 39-check route and exits
    }

    public static void Probe()
    {
        EditorSceneManager.OpenScene(Scene, OpenSceneMode.Single);
        EditorApplication.EnterPlaymode();   // Favela.S5CProbe.S5CProbeBootstrap (-s5cProbe <dir>) runs and exits
    }

    [Serializable] class Check { public string name; public bool pass; public string detail; }
    [Serializable] class Report
    {
        public bool passed; public List<Check> checks = new List<Check>(); public List<string> guids = new List<string>();
        public List<string> expectedDifferences = new List<string>(); public List<string> unexpectedDifferences = new List<string>();
        public List<string> meshDifferences = new List<string>(); public List<string> authorizedMeshDifferences = new List<string>(); public List<string> newObjects = new List<string>();
    }

    static Dictionary<string, string> Normalise(Dictionary<string, string> fp, string root, string fbxGuid)
    {
        var o = new Dictionary<string, string>();
        foreach (var kv in fp)
        {
            string k = kv.Key, v = kv.Value;
            if (k == root || k.StartsWith(root + "|") || k.StartsWith(root + "/")) k = "ROOT" + k.Substring(root.Length);
            v = v.Replace("scene:" + root + "/", "scene:ROOT/").Replace("scene:" + root + "#", "scene:ROOT#").Replace(fbxGuid, "FBX");
            if (v == root) v = "ROOT";
            if (v == "scene:" + root) v = "scene:ROOT";
            o[k] = v;
        }
        return o;
    }

    static string MeshSig(Mesh m)
    {
        var v = m.vertices; long h = 17;
        unchecked { foreach (var p in v) { h = h * 31 + Mathf.RoundToInt(p.x * 10000f); h = h * 31 + Mathf.RoundToInt(p.y * 10000f); h = h * 31 + Mathf.RoundToInt(p.z * 10000f); } }
        return $"v{m.vertexCount} t{m.triangles.Length / 3} s{m.subMeshCount} b{m.bounds.center.ToString("F4")}{m.bounds.size.ToString("F4")} h{h}";
    }

    public static void Verify()
    {
        var rep = new Report();
        void C(string n, bool p, string d) { rep.checks.Add(new Check { name = n, pass = p, detail = d }); }
        int code = 2;
        try
        {
            string g3 = AssetDatabase.AssetPathToGUID(R3Fbx), g4 = AssetDatabase.AssetPathToGUID(R4Fbx);
            var src = EditorSceneManager.OpenScene(RefScene, OpenSceneMode.Single);
            var fpSrc = Normalise(Fingerprint(src, R3Fbx, out var srcStats), R3Root, g3);
            var dst = EditorSceneManager.OpenScene(Scene, OpenSceneMode.Single);
            var fpDst = Normalise(Fingerprint(dst, R4Fbx, out var dstStats), R4Root, g4);
            foreach (var k in fpSrc.Keys.Union(fpDst.Keys).OrderBy(x => x))
            {
                fpSrc.TryGetValue(k, out var a); fpDst.TryGetValue(k, out var b);
                if (a == b) continue;
                string line = a == null ? $"ADDED {k} = {Trim(b)}" : b == null ? $"REMOVED {k} = {Trim(a)}" : $"CHANGED {k}: {Trim(a)} -> {Trim(b)}";
                bool expected = (a == null && k.StartsWith("ROOT/" + NewPrefix)) || k == "ROOT|Transform|m_Children.Array.size" ||
                                k.StartsWith("ROOT|Transform|m_Children.Array.data[");   // indices shift; the order itself is checked below
                (expected ? rep.expectedDifferences : rep.unexpectedDifferences).Add(line);
            }
            var newObjs = rep.expectedDifferences.Where(l => l.StartsWith("ADDED ROOT/" + NewPrefix)).Select(l => l.Substring(11).Split('|')[0]).Distinct().OrderBy(x => x).ToList();
            rep.newObjects = newObjs;
            C($"parity vs IntegratedR6_StageA5B: no differences outside the {NewCount} new S5C_* objects", rep.unexpectedDifferences.Count == 0 && newObjs.Count == NewCount,
              $"{fpSrc.Count} reference properties, {fpDst.Count} new; {rep.expectedDifferences.Count} expected ({newObjs.Count} new objects), {rep.unexpectedDifferences.Count} unexpected");
            var refKids = Enumerable.Range(0, int.Parse(fpSrc["ROOT|Transform|m_Children.Array.size"])).Select(n => fpSrc[$"ROOT|Transform|m_Children.Array.data[{n}]"]).ToList();
            var newKids = Enumerable.Range(0, int.Parse(fpDst["ROOT|Transform|m_Children.Array.size"])).Select(n => fpDst[$"ROOT|Transform|m_Children.Array.data[{n}]"]).ToList();
            var keptKids = newKids.Where(x => !x.Contains("/" + NewPrefix)).ToList();
            C($"root children = reference children (same order) + {NewCount} S5C objects", keptKids.SequenceEqual(refKids) && newKids.Count - keptKids.Count == NewCount,
              $"reference {refKids.Count}, new {newKids.Count}, kept in order {keptKids.SequenceEqual(refKids)}");
            int missing = 0;
            foreach (var go in dst.GetRootGameObjects()) foreach (var t in go.GetComponentsInChildren<Transform>(true)) missing += GameObjectUtility.GetMonoBehavioursWithMissingScriptCount(t.gameObject);
            C("missing scripts in new scene", missing == 0, missing.ToString());

            // mesh content: every R6 FBX mesh equals the R7 FBX mesh with the same name except the re-routed cable; every added mesh is an S5C mesh
            var m3 = AssetDatabase.LoadAllAssetsAtPath(R3Fbx).OfType<Mesh>().ToDictionary(m => m.name);
            var m4 = AssetDatabase.LoadAllAssetsAtPath(R4Fbx).OfType<Mesh>().ToDictionary(m => m.name);
            int same = 0;
            foreach (var kv in m3)
            {
                if (!m4.TryGetValue(kv.Key, out var b)) { rep.meshDifferences.Add("missing in R7: " + kv.Key); continue; }
                string sa = MeshSig(kv.Value), sb = MeshSig(b);
                if (sa == sb) same++; else (kv.Key == Cable || F02Rebuilt.Contains(kv.Key) ? rep.authorizedMeshDifferences : rep.meshDifferences).Add($"{kv.Key}: {sa} -> {sb}");
            }
            var addedMeshes = m4.Keys.Except(m3.Keys).OrderBy(x => x).ToList();
            C("all R6 meshes identical in the R7 FBX except the re-routed CABLE_S4_Service (D-6a) and the rebuilt S5B_F02 meshes (Revision 1)", rep.meshDifferences.Count == 0 && rep.authorizedMeshDifferences.Count <= 1 + F02Rebuilt.Length, $"{same}/{m3.Count} identical (vertices, triangles, submeshes, bounds, vertex hash); authorized: {string.Join("; ", rep.authorizedMeshDifferences)}");
            C($"added meshes are exactly the {NewCount} S5C_* meshes", addedMeshes.Count == NewCount && addedMeshes.All(n => n.StartsWith(NewPrefix)), string.Join(", ", addedMeshes));

            var pc = UnityEngine.Object.FindFirstObjectByType<Favela.PlayableController>();
            var cc = pc.GetComponent<CharacterController>();
            bool ccOk = Mathf.Approximately(cc.height, 1.8f) && Mathf.Approximately(cc.radius, 0.3f) && cc.center == new Vector3(0f, 0.9f, 0f) &&
                        Mathf.Approximately(cc.skinWidth, 0.02f) && Mathf.Approximately(cc.stepOffset, 0.3f) && Mathf.Approximately(cc.slopeLimit, 50f);
            C("CharacterController 1.80/0.30/(0,0.90,0)/0.02/step 0.30/slope 50", ccOk, $"h={cc.height} r={cc.radius} c={cc.center} skin={cc.skinWidth} step={cc.stepOffset} slope={cc.slopeLimit}");
            C("3 DoorLeaf references intact", pc.doors.Length == 3 && pc.doors.All(d => d != null) && UnityEngine.Object.FindObjectsByType<Favela.DoorLeaf>(FindObjectsSortMode.None).Length == 3,
              string.Join(", ", pc.doors.Select(d => d == null ? "null" : d.name)));
            C("HybridCameraV2 present and targeting the player", pc.cameraRig is Favela.HybridCameraV2 && pc.cameraRig.target == pc.transform && pc.cameraRig.enabled, pc.cameraRig?.GetType().FullName);
            var mann = pc.transform.Find("PlayerMannequin_180cm");
            C("mannequin prefab instance, no overrides, no colliders", mann != null && PrefabUtility.IsAnyPrefabInstanceRoot(mann.gameObject) &&
              AssetDatabase.GetAssetPath(PrefabUtility.GetCorrespondingObjectFromSource(mann.gameObject)) == PrefabPath &&
              PrefabUtility.GetObjectOverrides(mann.gameObject).Count == 0 && mann.GetComponentsInChildren<Collider>(true).Length == 0, PrefabPath);
            var rends = mann.GetComponentsInChildren<MeshRenderer>(true);
            var mat = AssetDatabase.LoadAssetAtPath<Material>(MatPath);
            C("27/27 mannequin renderers wired, matte gray", rends.Length == 27 && pc.bodyRenderers.Length == 27 && rends.All(r => pc.bodyRenderers.Contains(r)) && rends.All(r => r.sharedMaterial == mat), $"{pc.bodyRenderers.Length}");
            var root = GameObject.Find(R4Root);
            var cl = root.GetComponentsInChildren<Transform>(true).Where(t => t.name.StartsWith(NewPrefix)).ToList();
            bool colOk = cl.Count == NewCount && cl.All(t => { var mc = t.GetComponent<MeshCollider>(); return mc != null && !mc.convex && mc.sharedMesh == t.GetComponent<MeshFilter>().sharedMesh && t.gameObject.isStatic; });
            C($"{NewCount} S5C objects: static non-convex MeshColliders on their own mesh", colOk, $"{cl.Count} objects");
            var mats = cl.SelectMany(t => t.GetComponent<MeshRenderer>().sharedMaterials).Distinct().ToList();
            var matPaths = mats.Select(m => m == null ? "null" : AssetDatabase.GetAssetPath(m)).Distinct().OrderBy(x => x).ToList();
            C("S5C renderers use existing project materials only (no null, none created by this task)", mats.All(m => m != null) && matPaths.All(p => p.StartsWith("Assets/Favela/Materials/")),
              $"{mats.Count} materials: {string.Join(", ", mats.Select(m => m == null ? "null" : m.name).OrderBy(x => x))}");
            var mkt = root.GetComponentsInChildren<Transform>(true).Where(t => t.name.StartsWith("BLD_M1_Mercadinho_Int_")).ToList();
            C("Mercadinho Interior V2: 9 fixture objects + shell present with static MeshColliders", mkt.Count == 9 && mkt.All(t => t.GetComponent<MeshCollider>() != null) &&
              root.transform.Find("BLD_M1_Mercadinho_Shell") != null && root.transform.Find("BLD_M1_Mercadinho_Shell").GetComponent<MeshCollider>() != null, $"{mkt.Count} fixtures");
            var cl08 = root.GetComponentsInChildren<Transform>(true).Where(t => t.name.StartsWith("CL08_")).ToList();
            C("CL08 pilot: 41 CL08_* objects present with static non-convex MeshColliders", cl08.Count == 41 &&
              cl08.All(t => { var mc = t.GetComponent<MeshCollider>(); return mc != null && !mc.convex && t.gameObject.isStatic; }), $"{cl08.Count} objects");
            var s5a = root.GetComponentsInChildren<Transform>(true).Where(t => t.name.StartsWith("S5A_")).ToList();
            C("Batch 5A: 41 S5A_* objects present with static non-convex MeshColliders", s5a.Count == 41 &&
              s5a.All(t => { var mc = t.GetComponent<MeshCollider>(); return mc != null && !mc.convex && t.gameObject.isStatic; }), $"{s5a.Count} objects");
            var s5b = root.GetComponentsInChildren<Transform>(true).Where(t => t.name.StartsWith("S5B_")).ToList();
            C("Batch 5B: 57 S5B_* objects present with static non-convex MeshColliders", s5b.Count == 57 &&
              s5b.All(t => { var mc = t.GetComponent<MeshCollider>(); return mc != null && !mc.convex && t.gameObject.isStatic; }), $"{s5b.Count} objects");
            rep.guids.Add($"project materials (t:Material under Assets) {AssetDatabase.FindAssets("t:Material", new[] { "Assets" }).Length}");
            var cab = root.transform.Find(Cable);
            C("CABLE_S4_Service present, visual only (no collider), same mesh name", cab != null && cab.GetComponent<Collider>() == null && cab.GetComponent<MeshFilter>().sharedMesh.name == Cable, cab == null ? "missing" : cab.GetComponent<MeshFilter>().sharedMesh.bounds.ToString("F3"));
            foreach (var p in new[] { RefScene, Scene, R3Fbx, R4Fbx, PrefabPath, MatPath }) rep.guids.Add($"{p} {AssetDatabase.AssetPathToGUID(p)}");
            C("new scene / FBX GUIDs differ from the references", AssetDatabase.AssetPathToGUID(Scene) != AssetDatabase.AssetPathToGUID(RefScene) && g3 != g4, "");
            rep.passed = rep.checks.All(c => c.pass);
            code = rep.passed ? 0 : 2;
        }
        catch (Exception e) { rep.checks.Add(new Check { name = "exception", pass = false, detail = e.ToString() }); }
        var args = Environment.GetCommandLineArgs();
        int i = Array.IndexOf(args, "-s5cReport");
        string path = i >= 0 && i + 1 < args.Length ? args[i + 1] : Path.Combine(Directory.GetParent(Application.dataPath).FullName, "S5CVerifyReport.json");
        File.WriteAllText(path, JsonUtility.ToJson(rep, true));
        Debug.Log($"S5C_VERIFY passed={rep.passed} checks={rep.checks.Count(c => c.pass)}/{rep.checks.Count} unexpected={rep.unexpectedDifferences.Count}");
        EditorApplication.Exit(code);
    }

    static string Trim(string s) => s.Length > 160 ? s.Substring(0, 160) + "..." : s;

    class Stats { public int r2Meshes, r2MeshRefs, otherFbxRefs, buildingFilters; public List<string> buildingList = new List<string>(); }

    // hierarchy path; a name shared by several siblings gets its ordinal among them ("Name[1]") so keys stay unique
    static string GoPath(Transform t)
    {
        string name = t.name;
        IEnumerable<Transform> sibs = t.parent != null ? t.parent.Cast<Transform>() : t.gameObject.scene.GetRootGameObjects().Select(g => g.transform);
        var same = sibs.Where(s => s.name == t.name).ToList();
        if (same.Count > 1) name += $"[{same.IndexOf(t)}]";
        return t.parent == null ? name : GoPath(t.parent) + "/" + name;
    }

    static string RefString(UnityEngine.Object o)
    {
        if (o == null) return "null";
        if (AssetDatabase.Contains(o) && AssetDatabase.TryGetGUIDAndLocalFileIdentifier(o, out string g, out long id)) return $"asset:{g}:{id}";
        if (o is Component c) return $"scene:{GoPath(c.transform)}#{c.GetType().Name}";
        if (o is GameObject go) return $"scene:{GoPath(go.transform)}";
        return $"other:{o.GetType().Name}:{o.name}";
    }

    /// <summary>Every serialized property of every component, keyed "path|Component[#n]|property", object references as asset GUIDs or scene paths.</summary>
    static Dictionary<string, string> Fingerprint(Scene scene, string R2Fbx, out Stats stats)
    {
        stats = new Stats();
        string fbxGuid = AssetDatabase.AssetPathToGUID(R2Fbx);
        var r2 = new HashSet<string>();
        var d = new Dictionary<string, string>();
        foreach (var root in scene.GetRootGameObjects())
            foreach (var t in root.GetComponentsInChildren<Transform>(true))
            {
                string path = GoPath(t);
                var seen = new Dictionary<string, int>();
                foreach (var comp in t.GetComponents<Component>())
                {
                    if (comp == null) { d[$"{path}|MISSING"] = "missing script"; continue; }
                    string cn = comp.GetType().Name;
                    int n = seen.TryGetValue(cn, out var k) ? k + 1 : 0; seen[cn] = n;
                    string key = n == 0 ? $"{path}|{cn}" : $"{path}|{cn}#{n}";
                    if (comp is MeshFilter mf && mf.sharedMesh != null && AssetDatabase.TryGetGUIDAndLocalFileIdentifier(mf.sharedMesh, out string g, out long id))
                    {
                        if (g == fbxGuid)
                        {
                            stats.r2MeshRefs++; r2.Add($"{g}:{id}");
                            // A-R1-INTEGRATE-02 counted building meshes as MeshFilters on BLD_* / MKT* objects sourced from the R2 FBX (68)
                            if (t.name.StartsWith("BLD_") || t.name.StartsWith("MKT")) { stats.buildingFilters++; stats.buildingList.Add($"{path}={id}"); }
                        }
                        else if (AssetDatabase.GUIDToAssetPath(g).EndsWith(".fbx", StringComparison.OrdinalIgnoreCase)) stats.otherFbxRefs++;
                    }
                    var so = new SerializedObject(comp);
                    var it = so.GetIterator();
                    bool enter = true;
                    while (it.Next(enter))
                    {
                        enter = true;
                        string v;
                        switch (it.propertyType)
                        {
                            // resolved to a persistent identity; do not descend into m_FileID / m_PathID (session instance IDs)
                            case SerializedPropertyType.ObjectReference: v = RefString(it.objectReferenceValue); enter = false; break;
                            case SerializedPropertyType.Float: v = it.floatValue.ToString("R", System.Globalization.CultureInfo.InvariantCulture); break;
                            case SerializedPropertyType.Integer: v = it.longValue.ToString(); break;
                            case SerializedPropertyType.Boolean: v = it.boolValue.ToString(); break;
                            case SerializedPropertyType.String: v = it.stringValue; break;
                            case SerializedPropertyType.Enum: v = it.enumValueIndex.ToString(); break;
                            case SerializedPropertyType.Color: v = it.colorValue.ToString("F6"); break;
                            case SerializedPropertyType.Vector2: v = it.vector2Value.ToString("F6"); break;
                            case SerializedPropertyType.Vector3: v = it.vector3Value.ToString("F6"); enter = false; break;
                            case SerializedPropertyType.Vector4: v = it.vector4Value.ToString("F6"); enter = false; break;
                            case SerializedPropertyType.Quaternion: v = it.quaternionValue.ToString("F6"); enter = false; break;
                            case SerializedPropertyType.Rect: v = it.rectValue.ToString("F6"); enter = false; break;
                            case SerializedPropertyType.Bounds: v = it.boundsValue.ToString("F6"); enter = false; break;
                            case SerializedPropertyType.ArraySize: v = it.intValue.ToString(); break;
                            default: if (it.hasChildren) continue; v = it.propertyType.ToString(); break;
                        }
                        d[$"{key}|{it.propertyPath}"] = v;
                    }
                }
            }
        stats.r2Meshes = r2.Count;
        // keys use the full path: the "Player" root is addressed as "Player|..." and its children as "Player/<child>|..."
        return d;
    }
}
