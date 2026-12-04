// A-TEMP-CAMERA-01C builder / parity checker / route-test entry. Installed ONLY in the disposable Unity copy (Assets/CamDiag/Editor/).
//   Build:     AssetDatabase.CopyAsset(IntegratedR2 -> IntegratedR2_CameraR1), replace Player/PlayerBody + Player/PlayerFacingMarker with the
//              validated PlayerMannequin_180cm prefab, wire its 27 MeshRenderers into PlayableController.bodyRenderers, save the NEW scene only.
//   Verify:    structural parity of the new scene against FavelaCompositionV2IntegratedR2.unity (opened read-only, never saved): every
//              GameObject path, component and serialized property (object references resolved to scene paths / asset GUIDs) must match,
//              except the expected player-body swap.
//   RouteTest: opens the new scene and enters Play Mode; with -favelaCompV2R1SelfTest the existing PlayableSelfTestCompV2R1 runs (39 checks).
//   Unity.exe -batchmode -projectPath <copy> -executeMethod FavelaR2CameraR1Builder.Build -camR2Report <json> -logFile <log>
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

public static class FavelaR2CameraR1Builder
{
    const string SrcScene = "Assets/Favela/Scenes/FavelaCompositionV2IntegratedR2.unity";
    const string Scene = "Assets/Favela/Scenes/FavelaCompositionV2IntegratedR2_CameraR1.unity";
    const string PrefabPath = "Assets/Favela/Prefabs/PlayerMannequin_180cm.prefab";
    const string MatPath = "Assets/Favela/Materials/M_Mannequin_MatteGray.mat";
    const string R2Fbx = "Assets/Favela/Models/CompositionV2IntegratedR2/Favela_CompositionV2_IntegratedR2.fbx";

    public static void Build()
    {
        int code = 0;
        try
        {
            if (AssetDatabase.LoadAssetAtPath<SceneAsset>(Scene) != null) throw new Exception("scene already exists in this copy; run Verify");
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(PrefabPath);
            if (prefab == null) throw new Exception("missing " + PrefabPath);
            if (!AssetDatabase.CopyAsset(SrcScene, Scene)) throw new Exception("CopyAsset failed");
            var scene = EditorSceneManager.OpenScene(Scene, OpenSceneMode.Single);
            var pc = UnityEngine.Object.FindFirstObjectByType<Favela.PlayableController>();
            if (pc == null) throw new Exception("no PlayableController");
            foreach (var n in new[] { "PlayerBody", "PlayerFacingMarker" })
            {
                var t = pc.transform.Find(n);
                if (t == null) throw new Exception("missing " + n);
                UnityEngine.Object.DestroyImmediate(t.gameObject);
            }
            var inst = (GameObject)PrefabUtility.InstantiatePrefab(prefab, scene);
            inst.transform.SetParent(pc.transform, false);
            inst.transform.localPosition = Vector3.zero;
            inst.transform.localRotation = Quaternion.identity;
            inst.transform.localScale = Vector3.one;
            var so = new SerializedObject(pc);
            var prop = so.FindProperty("bodyRenderers");
            var rends = inst.GetComponentsInChildren<MeshRenderer>(true);
            prop.arraySize = rends.Length;
            for (int i = 0; i < rends.Length; i++) prop.GetArrayElementAtIndex(i).objectReferenceValue = rends[i];
            so.ApplyModifiedPropertiesWithoutUndo();
            EditorSceneManager.MarkSceneDirty(scene);
            if (!EditorSceneManager.SaveScene(scene)) throw new Exception("SaveScene failed");
            AssetDatabase.SaveAssets();
            Debug.Log("CAMR2_BUILD_DONE");
        }
        catch (Exception e) { Debug.LogError("CAMR2_BUILD_FAILED " + e); code = 1; }
        if (code == 0) code = VerifyInternal();
        EditorApplication.Exit(code);
    }

    public static void Verify() => EditorApplication.Exit(VerifyInternal());

    public static void RouteTest()
    {
        EditorSceneManager.OpenScene(Scene, OpenSceneMode.Single);
        EditorApplication.EnterPlaymode();   // PlayableSelfTestCompV2R1Bootstrap (-favelaCompV2R1SelfTest) runs the 39-check route and exits
    }

    // ---------------------------------------------------------------- verification
    [Serializable] class Check { public string name; public bool pass; public string detail; }
    [Serializable] class Report
    {
        public bool passed; public List<Check> checks = new List<Check>(); public List<string> guids = new List<string>();
        public List<string> expectedDifferences = new List<string>(); public List<string> unexpectedDifferences = new List<string>();
    }

    static readonly string[] PlayerBodyPrefixes = { "Player/PlayerBody", "Player/PlayerFacingMarker", "Player/PlayerMannequin_180cm" };

    static int VerifyInternal()
    {
        var rep = new Report();
        void C(string n, bool p, string d) { rep.checks.Add(new Check { name = n, pass = p, detail = d }); }
        try
        {
            // fingerprint of the protected source scene (opened, never saved)
            var src = EditorSceneManager.OpenScene(SrcScene, OpenSceneMode.Single);
            var fpSrc = Fingerprint(src, out var srcStats);
            var dst = EditorSceneManager.OpenScene(Scene, OpenSceneMode.Single);
            var fpDst = Fingerprint(dst, out var dstStats);

            foreach (var k in fpSrc.Keys.Union(fpDst.Keys).OrderBy(x => x))
            {
                fpSrc.TryGetValue(k, out var a); fpDst.TryGetValue(k, out var b);
                if (a == b) continue;
                string line = a == null ? $"ADDED {k} = {Trim(b)}" : b == null ? $"REMOVED {k} = {Trim(a)}" : $"CHANGED {k}: {Trim(a)} -> {Trim(b)}";
                bool expected = PlayerBodyPrefixes.Any(p => k.StartsWith(p)) || k.StartsWith("Player|PlayableController|bodyRenderers") || k == "Player|Transform|m_Children" || k.StartsWith("Player|Transform|m_Children.");
                (expected ? rep.expectedDifferences : rep.unexpectedDifferences).Add(line);
            }
            C("parity: no differences outside the player body swap", rep.unexpectedDifferences.Count == 0, $"{fpSrc.Count} source properties, {fpDst.Count} new; {rep.expectedDifferences.Count} expected and {rep.unexpectedDifferences.Count} unexpected differences");

            int missing = 0;
            foreach (var go in dst.GetRootGameObjects()) foreach (var t in go.GetComponentsInChildren<Transform>(true)) missing += GameObjectUtility.GetMonoBehavioursWithMissingScriptCount(t.gameObject);
            C("missing scripts in new scene", missing == 0, missing.ToString());
            bool sameBuildings = srcStats.buildingList.OrderBy(x => x).SequenceEqual(dstStats.buildingList.OrderBy(x => x));
            C("68 IntegratedR2 building meshes (BLD_*/MKT* MeshFilters from the R2 FBX) identical", srcStats.buildingFilters == 68 && dstStats.buildingFilters == 68 && sameBuildings,
              $"source {srcStats.buildingFilters}, new {dstStats.buildingFilters}, same object->mesh mapping {sameBuildings}; all R2-FBX mesh filters {srcStats.r2MeshRefs}/{dstStats.r2MeshRefs} ({srcStats.r2Meshes}/{dstStats.r2Meshes} distinct meshes); other-FBX mesh filters {srcStats.otherFbxRefs}/{dstStats.otherFbxRefs}");
            string fbxText(string p) => File.ReadAllText(p);
            string fg = AssetDatabase.AssetPathToGUID(R2Fbx);
            int occSrc = System.Text.RegularExpressions.Regex.Matches(fbxText(SrcScene), fg).Count, occDst = System.Text.RegularExpressions.Regex.Matches(fbxText(Scene), fg).Count;
            C("R2 FBX GUID occurrences in scene YAML identical", occSrc == occDst, $"source {occSrc}, new {occDst} (A-R1-INTEGRATE-02 recorded 606)");

            var pc = UnityEngine.Object.FindFirstObjectByType<Favela.PlayableController>();
            var cc = pc.GetComponent<CharacterController>();
            bool ccOk = Mathf.Approximately(cc.height, 1.8f) && Mathf.Approximately(cc.radius, 0.3f) && cc.center == new Vector3(0f, 0.9f, 0f) &&
                        Mathf.Approximately(cc.skinWidth, 0.02f) && Mathf.Approximately(cc.stepOffset, 0.3f) && Mathf.Approximately(cc.slopeLimit, 50f);
            C("CharacterController 1.80/0.30/(0,0.90,0)/0.02/step 0.30/slope 50", ccOk, $"h={cc.height} r={cc.radius} c={cc.center} skin={cc.skinWidth} step={cc.stepOffset} slope={cc.slopeLimit}");
            C("spawn transform", true, $"Player position {pc.transform.position.ToString("F4")} rotation {pc.transform.rotation.eulerAngles.ToString("F2")} (parity check covers equality)");
            int doors = pc.doors.Count(d => d != null);
            C("3 DoorLeaf references intact", pc.doors.Length == 3 && doors == 3 && UnityEngine.Object.FindObjectsByType<Favela.DoorLeaf>(FindObjectsSortMode.None).Length == 3,
              string.Join(", ", pc.doors.Select(d => d == null ? "null" : d.name)));
            C("HybridCameraV2 present and targeting the player", pc.cameraRig is Favela.HybridCameraV2 && pc.cameraRig.target == pc.transform && pc.cameraRig.enabled, pc.cameraRig?.GetType().FullName);
            C("ControlsHud present", UnityEngine.Object.FindFirstObjectByType<Favela.ControlsHud>() != null, "");

            var mann = pc.transform.Find("PlayerMannequin_180cm");
            C("mannequin prefab instance under Player", mann != null && PrefabUtility.IsAnyPrefabInstanceRoot(mann.gameObject) &&
              AssetDatabase.GetAssetPath(PrefabUtility.GetCorrespondingObjectFromSource(mann.gameObject)) == PrefabPath, mann == null ? "missing" : PrefabPath);
            C("prefab instance has no overrides", mann != null && PrefabUtility.GetObjectOverrides(mann.gameObject).Count == 0 && PrefabUtility.GetAddedComponents(mann.gameObject).Count == 0 && PrefabUtility.GetAddedGameObjects(mann.gameObject).Count == 0, "");
            C("old PlayerBody / PlayerFacingMarker removed", pc.transform.Find("PlayerBody") == null && pc.transform.Find("PlayerFacingMarker") == null, "");
            C("zero colliders on mannequin hierarchy", mann.GetComponentsInChildren<Collider>(true).Length == 0, mann.GetComponentsInChildren<Collider>(true).Length.ToString());
            var playerCols = pc.GetComponentsInChildren<Collider>(true);
            C("only collider on Player hierarchy is the CharacterController", playerCols.Length == 1 && playerCols[0] == cc, string.Join(";", playerCols.Select(c => c.GetType().Name)));
            var rends = mann.GetComponentsInChildren<MeshRenderer>(true);
            C("27/27 mannequin renderers wired to bodyRenderers", rends.Length == 27 && pc.bodyRenderers.Length == 27 && rends.All(r => pc.bodyRenderers.Contains(r)), $"{pc.bodyRenderers.Length} entries, {rends.Length} mannequin renderers");
            var mat = AssetDatabase.LoadAssetAtPath<Material>(MatPath);
            C("all mannequin renderers use M_Mannequin_MatteGray", rends.All(r => r.sharedMaterial == mat), "");
            Bounds bb = rends[0].bounds; foreach (var r in rends) bb.Encapsulate(r.bounds);
            C("mannequin height 1.80 m +- 0.01, soles at Player y", Mathf.Abs(bb.size.y - 1.8f) <= 0.01f && Mathf.Abs(bb.min.y - pc.transform.position.y) <= 0.005f,
              $"height {bb.size.y:0.0000}, soles {bb.min.y - pc.transform.position.y:0.0000}");

            foreach (var p in new[] { SrcScene, Scene, PrefabPath, MatPath, R2Fbx }) rep.guids.Add($"{p} {AssetDatabase.AssetPathToGUID(p)}");
            C("new scene GUID differs from source", AssetDatabase.AssetPathToGUID(Scene) != AssetDatabase.AssetPathToGUID(SrcScene), "");
        }
        catch (Exception e) { C("exception", false, e.ToString()); }
        rep.passed = rep.checks.All(c => c.pass);
        var args = Environment.GetCommandLineArgs();
        int i = Array.IndexOf(args, "-camR2Report");
        string path = i >= 0 && i + 1 < args.Length ? args[i + 1] : Path.Combine(Directory.GetParent(Application.dataPath).FullName, "CamR2Report.json");
        File.WriteAllText(path, JsonUtility.ToJson(rep, true));
        Debug.Log($"CAMR2_VERIFY passed={rep.passed} checks={rep.checks.Count(c => c.pass)}/{rep.checks.Count} unexpected={rep.unexpectedDifferences.Count}");
        return rep.passed ? 0 : 2;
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
    static Dictionary<string, string> Fingerprint(Scene scene, out Stats stats)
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
