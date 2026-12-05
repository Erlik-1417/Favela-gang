// A-MKT-INT-01 verifier / route-test entry. Installed ONLY in the disposable Unity copy (Assets/MktInt01/Editor/).
//   Verify:    structural parity of FavelaCompositionV2IntegratedR3_MktV2.unity against the protected FavelaCompositionV2IntegratedR2_CameraR1.unity
//              (both opened read-only here, never saved). Fingerprint code copied verbatim from
//              verification/A-TEMP-CAMERA-01/phase3/builder/FavelaR2CameraR1Builder.cs; the scene-root name and the FBX GUID (R2 vs R3) are
//              normalised so every IntegratedR2 GameObject, component and serialized property must match; the only allowed differences are
//              the 9 new BLD_M1_Mercadinho_Int_* objects and the root's child list. Also compares every non-Mercadinho mesh of the R3 FBX with the
//              R2 FBX (vertex/triangle count, bounds, vertex hash) and re-checks the player rig.
//   RouteTest: opens the R3 scene and enters Play Mode; with -favelaCompV2R1SelfTest the existing PlayableSelfTestCompV2R1 runs (39 checks).
//   Unity.exe -batchmode -projectPath <copy> -executeMethod FavelaR3MktV2Verify.Verify -mktReport <json> -logFile <log>
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

public static class FavelaR3MktV2Verify
{
    const string RefScene = "Assets/Favela/Scenes/FavelaCompositionV2IntegratedR2_CameraR1.unity";
    const string Scene = "Assets/Favela/Scenes/FavelaCompositionV2IntegratedR3_MktV2.unity";
    const string R2Fbx = "Assets/Favela/Models/CompositionV2IntegratedR2/Favela_CompositionV2_IntegratedR2.fbx";
    const string R3Fbx = "Assets/Favela/Models/CompositionV2IntegratedR3MktV2/favela_composition_v2_integrated_r3_mkt_v2.fbx";
    const string PrefabPath = "Assets/Favela/Prefabs/PlayerMannequin_180cm.prefab";
    const string MatPath = "Assets/Favela/Materials/M_Mannequin_MatteGray.mat";
    const string R2Root = "CompositionV2_IntegratedR2", R3Root = "CompositionV2_IntegratedR3MktV2", NewPrefix = "BLD_M1_Mercadinho_Int_";

    public static void RouteTest()
    {
        EditorSceneManager.OpenScene(Scene, OpenSceneMode.Single);
        EditorApplication.EnterPlaymode();   // PlayableSelfTestCompV2R1Bootstrap (-favelaCompV2R1SelfTest) runs the 39-check route and exits
    }

    public static void Probe()
    {
        EditorSceneManager.OpenScene(Scene, OpenSceneMode.Single);
        EditorApplication.EnterPlaymode();   // Favela.MktProbe.MktProbeBootstrap (-mktProbe <dir>) runs and exits
    }

    [Serializable] class Check { public string name; public bool pass; public string detail; }
    [Serializable] class Report
    {
        public bool passed; public List<Check> checks = new List<Check>(); public List<string> guids = new List<string>();
        public List<string> expectedDifferences = new List<string>(); public List<string> unexpectedDifferences = new List<string>();
        public List<string> meshDifferences = new List<string>();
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
            string g2 = AssetDatabase.AssetPathToGUID(R2Fbx), g3 = AssetDatabase.AssetPathToGUID(R3Fbx);
            var src = EditorSceneManager.OpenScene(RefScene, OpenSceneMode.Single);
            var fpSrc = Normalise(Fingerprint(src, R2Fbx, out var srcStats), R2Root, g2);
            var dst = EditorSceneManager.OpenScene(Scene, OpenSceneMode.Single);
            var fpDst = Normalise(Fingerprint(dst, R3Fbx, out var dstStats), R3Root, g3);
            foreach (var k in fpSrc.Keys.Union(fpDst.Keys).OrderBy(x => x))
            {
                fpSrc.TryGetValue(k, out var a); fpDst.TryGetValue(k, out var b);
                if (a == b) continue;
                string line = a == null ? $"ADDED {k} = {Trim(b)}" : b == null ? $"REMOVED {k} = {Trim(a)}" : $"CHANGED {k}: {Trim(a)} -> {Trim(b)}";
                // the shell's renderer loses its unused material slot (BO_Furniture: every fixture face that used it was removed): checked explicitly below
                bool shellMats = k.StartsWith("ROOT/BLD_M1_Mercadinho_Shell|MeshRenderer|m_Materials.Array.");
                bool expected = shellMats || (a == null && k.StartsWith("ROOT/" + NewPrefix)) || k == "ROOT|Transform|m_Children.Array.size" ||
                                k.StartsWith("ROOT|Transform|m_Children.Array.data[");   // indices shift; the order itself is checked below
                (expected ? rep.expectedDifferences : rep.unexpectedDifferences).Add(line);
            }
            int added = rep.expectedDifferences.Count(l => l.StartsWith("ADDED ROOT/" + NewPrefix));
            var newObjs = rep.expectedDifferences.Where(l => l.StartsWith("ADDED ROOT/" + NewPrefix)).Select(l => l.Substring(11).Split('|')[0]).Distinct().ToList();
            C("parity vs IntegratedR2_CameraR1: no differences outside the 9 new Mercadinho fixture objects", rep.unexpectedDifferences.Count == 0 && newObjs.Count == 9,
              $"{fpSrc.Count} reference properties, {fpDst.Count} new; {rep.expectedDifferences.Count} expected ({newObjs.Count} new objects: {string.Join(", ", newObjs)}), {rep.unexpectedDifferences.Count} unexpected");
            var shellR = GameObject.Find(R3Root).transform.Find("BLD_M1_Mercadinho_Shell").GetComponent<MeshRenderer>();
            string shellMatList = string.Join(",", shellR.sharedMaterials.Select(m => m == null ? "null" : m.name));
            C("Mercadinho shell renderer materials = R3 Blender slots (unused BO_Furniture slot dropped)",
              shellMatList == "BO_Foundation,BO_Floor,BO_Wall_ochre,BO_Shutter,BO_Roof_Slab,BO_Door", shellMatList);
            // children order of the root must be the reference order with the new objects inserted
            var refKids = Enumerable.Range(0, int.Parse(fpSrc["ROOT|Transform|m_Children.Array.size"])).Select(n => fpSrc[$"ROOT|Transform|m_Children.Array.data[{n}]"]).ToList();
            var newKids = Enumerable.Range(0, int.Parse(fpDst["ROOT|Transform|m_Children.Array.size"])).Select(n => fpDst[$"ROOT|Transform|m_Children.Array.data[{n}]"]).ToList();
            var keptKids = newKids.Where(x => !x.Contains("/" + NewPrefix)).ToList();
            C("root children = reference children (same order) + 9 new fixtures", keptKids.SequenceEqual(refKids) && newKids.Count - keptKids.Count == 9,
              $"reference {refKids.Count}, new {newKids.Count}, kept in order {keptKids.SequenceEqual(refKids)}");
            int missing = 0;
            foreach (var go in dst.GetRootGameObjects()) foreach (var t in go.GetComponentsInChildren<Transform>(true)) missing += GameObjectUtility.GetMonoBehavioursWithMissingScriptCount(t.gameObject);
            C("missing scripts in new scene", missing == 0, missing.ToString());

            // mesh content: every R2 FBX mesh except the Mercadinho shell equals the R3 FBX mesh with the same name
            var m2 = AssetDatabase.LoadAllAssetsAtPath(R2Fbx).OfType<Mesh>().ToDictionary(m => m.name);
            var m3 = AssetDatabase.LoadAllAssetsAtPath(R3Fbx).OfType<Mesh>().ToDictionary(m => m.name);
            int same = 0;
            foreach (var kv in m2)
            {
                if (kv.Key.StartsWith("BLD_M1_Mercadinho_Shell")) continue;
                if (!m3.TryGetValue(kv.Key, out var b)) { rep.meshDifferences.Add("missing in R3: " + kv.Key); continue; }
                string sa = MeshSig(kv.Value), sb = MeshSig(b);
                if (sa == sb) same++; else rep.meshDifferences.Add($"{kv.Key}: {sa} -> {sb}");
            }
            var addedMeshes = m3.Keys.Except(m2.Keys).OrderBy(x => x).ToList();
            C("non-Mercadinho meshes identical in the R3 FBX", rep.meshDifferences.Count == 0,
              $"{same}/{m2.Count - m2.Keys.Count(k => k.StartsWith("BLD_M1_Mercadinho_Shell"))} identical (vertices, triangles, submeshes, bounds, vertex hash); new meshes: {string.Join(", ", addedMeshes)}");
            Mesh shell2 = m2.Values.First(m => m.name.StartsWith("BLD_M1_Mercadinho_Shell")), shell3 = m3.Values.First(m => m.name.StartsWith("BLD_M1_Mercadinho_Shell"));
            C("Mercadinho shell mesh replaced (expected)", MeshSig(shell2) != MeshSig(shell3), $"{MeshSig(shell2)} -> {MeshSig(shell3)}");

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
            var root = GameObject.Find(R3Root);
            var fixtures = root.GetComponentsInChildren<Transform>(true).Where(t => t.name.StartsWith(NewPrefix)).ToList();
            bool colOk = fixtures.Count == 9 && fixtures.All(t => { var mc = t.GetComponent<MeshCollider>(); return mc != null && !mc.convex && mc.sharedMesh == t.GetComponent<MeshFilter>().sharedMesh && t.gameObject.isStatic; });
            C("9 fixture objects: static non-convex MeshColliders on their own mesh", colOk, string.Join(", ", fixtures.Select(t => t.name)));
            var shell = root.transform.Find("BLD_M1_Mercadinho_Shell");
            C("Mercadinho shell keeps its static MeshCollider", shell != null && shell.GetComponent<MeshCollider>() != null && !shell.GetComponent<MeshCollider>().convex, "");
            foreach (var p in new[] { RefScene, Scene, R2Fbx, R3Fbx, PrefabPath, MatPath }) rep.guids.Add($"{p} {AssetDatabase.AssetPathToGUID(p)}");
            C("new scene / FBX GUIDs differ from the references", AssetDatabase.AssetPathToGUID(Scene) != AssetDatabase.AssetPathToGUID(RefScene) && g2 != g3, "");
            rep.passed = rep.checks.All(c => c.pass);
            code = rep.passed ? 0 : 2;
        }
        catch (Exception e) { rep.checks.Add(new Check { name = "exception", pass = false, detail = e.ToString() }); }
        var args = Environment.GetCommandLineArgs();
        int i = Array.IndexOf(args, "-mktReport");
        string path = i >= 0 && i + 1 < args.Length ? args[i + 1] : Path.Combine(Directory.GetParent(Application.dataPath).FullName, "MktVerifyReport.json");
        File.WriteAllText(path, JsonUtility.ToJson(rep, true));
        Debug.Log($"MKT_VERIFY passed={rep.passed} checks={rep.checks.Count(c => c.pass)}/{rep.checks.Count} unexpected={rep.unexpectedDifferences.Count}");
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
