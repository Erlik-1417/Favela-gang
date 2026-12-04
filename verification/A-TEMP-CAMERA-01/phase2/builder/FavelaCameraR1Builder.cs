// A-TEMP-CAMERA-01B builder. Installed ONLY in the disposable Unity copy (Assets/CamDiag/Editor/); never in the repository project.
// Authors, in the copy, the three Phase 2 assets that are then copied back to the repository with their .meta files:
//   Assets/Favela/Materials/M_Mannequin_MatteGray.mat        neutral matte gray URP Lit
//   Assets/Favela/Prefabs/PlayerMannequin_180cm.prefab       1.80 m visual-only mannequin (no colliders), soles at y = 0, facing +Z
//   Assets/Favela/Scenes/Sandbox_Gameplay_CameraR1.unity     copy of Sandbox_Gameplay with the mannequin replacing PlayerBody/PlayerFacingMarker
// Sandbox_Gameplay.unity is only copied (AssetDatabase.CopyAsset), never opened for saving.
//   Unity.exe -batchmode -projectPath <copy> -executeMethod FavelaCameraR1Builder.Build  -camR1Report <json> -logFile <log>
//   Unity.exe -batchmode -projectPath <copy> -executeMethod FavelaCameraR1Builder.Verify -camR1Report <json> -logFile <log>
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

public static class FavelaCameraR1Builder
{
    const string SrcScene = "Assets/Favela/Scenes/Sandbox_Gameplay.unity";
    const string Scene = "Assets/Favela/Scenes/Sandbox_Gameplay_CameraR1.unity";
    const string PrefabDir = "Assets/Favela/Prefabs";
    const string PrefabPath = PrefabDir + "/PlayerMannequin_180cm.prefab";
    const string MatPath = "Assets/Favela/Materials/M_Mannequin_MatteGray.mat";

    public static void Build()
    {
        int code = 0;
        try
        {
            if (AssetDatabase.LoadAssetAtPath<SceneAsset>(Scene) != null || AssetDatabase.LoadAssetAtPath<GameObject>(PrefabPath) != null)
                throw new Exception("Phase 2 assets already exist in this copy; run Verify instead");
            if (!AssetDatabase.IsValidFolder(PrefabDir)) AssetDatabase.CreateFolder("Assets/Favela", "Prefabs");

            var mat = new Material(Shader.Find("Universal Render Pipeline/Lit")) { name = "M_Mannequin_MatteGray" };
            var gray = new Color(0.50f, 0.50f, 0.50f, 1f);
            mat.SetColor("_BaseColor", gray);
            mat.SetColor("_Color", gray);
            mat.SetFloat("_Metallic", 0f);
            mat.SetFloat("_Smoothness", 0.15f);
            mat.SetFloat("_Glossiness", 0.15f);
            AssetDatabase.CreateAsset(mat, MatPath);

            var root = BuildMannequin(mat);
            PrefabUtility.SaveAsPrefabAsset(root, PrefabPath);
            UnityEngine.Object.DestroyImmediate(root);
            AssetDatabase.SaveAssets();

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
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(PrefabPath);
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
            Debug.Log("CAMR1_BUILD_DONE");
        }
        catch (Exception e) { Debug.LogError("CAMR1_BUILD_FAILED " + e); code = 1; }
        if (code == 0) code = Verify(false);
        EditorApplication.Exit(code);
    }

    // ---------------------------------------------------------------- mannequin (all sizes in metres, feet soles at y = 0, facing +Z)
    static GameObject BuildMannequin(Material mat)
    {
        var root = new GameObject("PlayerMannequin_180cm");
        Transform R = root.transform;

        // legs
        foreach (var side in new[] { -1f, 1f })
        {
            string s = side < 0 ? "L" : "R";
            float x = 0.10f * side;
            Part(PrimitiveType.Cube, $"Foot_{s}", R, new Vector3(x, 0.035f, 0.045f), new Vector3(0.095f, 0.07f, 0.26f), mat);
            Part(PrimitiveType.Sphere, $"Ankle_{s}", R, new Vector3(x, 0.085f, 0f), new Vector3(0.085f, 0.07f, 0.085f), mat);
            Capsule($"Shin_{s}", R, new Vector3(x, 0.30f, 0f), 0.055f, 0.46f, mat);
            Part(PrimitiveType.Sphere, $"Knee_{s}", R, new Vector3(x, 0.51f, 0.005f), new Vector3(0.12f, 0.12f, 0.12f), mat);
            Capsule($"Thigh_{s}", R, new Vector3(x, 0.72f, 0f), 0.075f, 0.46f, mat);
        }
        // trunk
        Part(PrimitiveType.Sphere, "Pelvis", R, new Vector3(0f, 0.93f, 0f), new Vector3(0.34f, 0.22f, 0.22f), mat);
        Part(PrimitiveType.Sphere, "Abdomen", R, new Vector3(0f, 1.09f, 0f), new Vector3(0.30f, 0.30f, 0.20f), mat);
        Part(PrimitiveType.Sphere, "Chest", R, new Vector3(0f, 1.31f, 0.005f), new Vector3(0.36f, 0.36f, 0.24f), mat);
        Part(PrimitiveType.Cylinder, "Neck", R, new Vector3(0f, 1.53f, 0f), new Vector3(0.10f, 0.05f, 0.10f), mat);
        // head: 0.23 m tall, crown exactly at 1.80 m, eye line ~1.675 m
        var head = Part(PrimitiveType.Sphere, "Head", R, new Vector3(0f, 1.685f, 0.005f), new Vector3(0.165f, 0.23f, 0.20f), mat);
        Part(PrimitiveType.Cube, "Brow", R, new Vector3(0f, 1.705f, 0.090f), new Vector3(0.12f, 0.022f, 0.03f), mat);
        Part(PrimitiveType.Cube, "Nose", R, new Vector3(0f, 1.665f, 0.100f), new Vector3(0.026f, 0.045f, 0.03f), mat);
        // arms in a slight A-pose (8 degrees) so the hands clear the hips; shoulder (deltoid) span 0.45 m
        foreach (var side in new[] { -1f, 1f })
        {
            string s = side < 0 ? "L" : "R";
            var arm = new GameObject($"Arm_{s}").transform;
            arm.SetParent(R, false);
            arm.localPosition = new Vector3(0.175f * side, 1.42f, 0f);
            arm.localRotation = Quaternion.Euler(0f, 0f, 8f * side);
            Part(PrimitiveType.Sphere, $"Shoulder_{s}", arm, Vector3.zero, new Vector3(0.10f, 0.10f, 0.10f), mat);
            Capsule($"UpperArm_{s}", arm, new Vector3(0f, -0.15f, 0f), 0.045f, 0.32f, mat);
            Part(PrimitiveType.Sphere, $"Elbow_{s}", arm, new Vector3(0f, -0.295f, 0f), new Vector3(0.08f, 0.08f, 0.08f), mat);
            Capsule($"Forearm_{s}", arm, new Vector3(0f, -0.43f, 0f), 0.038f, 0.28f, mat);
            Part(PrimitiveType.Sphere, $"Hand_{s}", arm, new Vector3(0f, -0.64f, 0.005f), new Vector3(0.05f, 0.17f, 0.09f), mat);
        }
        return root;
    }

    static Transform Capsule(string name, Transform parent, Vector3 pos, float radius, float length, Material mat) =>
        Part(PrimitiveType.Capsule, name, parent, pos, new Vector3(2f * radius, length / 2f, 2f * radius), mat);

    static Transform Part(PrimitiveType type, string name, Transform parent, Vector3 pos, Vector3 scale, Material mat)
    {
        var go = GameObject.CreatePrimitive(type);
        go.name = name;
        var col = go.GetComponent<Collider>();
        if (col != null) UnityEngine.Object.DestroyImmediate(col);
        go.transform.SetParent(parent, false);
        go.transform.localPosition = pos;
        go.transform.localScale = scale;
        go.GetComponent<MeshRenderer>().sharedMaterial = mat;
        return go.transform;
    }

    // ---------------------------------------------------------------- structural verification
    [Serializable] class Check { public string name; public bool pass; public string detail; }
    [Serializable] class Report { public bool passed; public List<Check> checks = new List<Check>(); public List<string> guids = new List<string>(); }

    public static void Verify() => EditorApplication.Exit(Verify(true) );

    static int Verify(bool standalone)
    {
        var rep = new Report();
        void C(string n, bool p, string d) { rep.checks.Add(new Check { name = n, pass = p, detail = d }); }
        try
        {
            var scene = EditorSceneManager.OpenScene(Scene, OpenSceneMode.Single);
            int missing = 0;
            foreach (var go in scene.GetRootGameObjects())
                foreach (var t in go.GetComponentsInChildren<Transform>(true))
                    missing += GameObjectUtility.GetMonoBehavioursWithMissingScriptCount(t.gameObject);
            C("missing scripts in CameraR1 scene", missing == 0, missing.ToString());

            var pc = UnityEngine.Object.FindFirstObjectByType<Favela.PlayableController>();
            var cc = pc.GetComponent<CharacterController>();
            bool ccOk = Mathf.Approximately(cc.height, 1.8f) && Mathf.Approximately(cc.radius, 0.3f) && cc.center == new Vector3(0f, 0.9f, 0f) &&
                        Mathf.Approximately(cc.skinWidth, 0.02f) && Mathf.Approximately(cc.stepOffset, 0.3f) && Mathf.Approximately(cc.slopeLimit, 50f);
            C("CharacterController 1.80/0.30/(0,0.90,0)/0.02/step 0.30/slope 50", ccOk, $"h={cc.height} r={cc.radius} c={cc.center} skin={cc.skinWidth} step={cc.stepOffset} slope={cc.slopeLimit}");

            var cam = pc.cameraRig;
            C("camera rig is production Favela.HybridCameraV2", cam != null && cam.GetType() == typeof(Favela.HybridCameraV2) && cam.enabled,
              cam == null ? "null" : cam.GetType().FullName);

            var mann = pc.transform.Find("PlayerMannequin_180cm");
            C("mannequin is a child of Player (prefab instance)", mann != null && PrefabUtility.IsAnyPrefabInstanceRoot(mann.gameObject),
              mann == null ? "missing" : AssetDatabase.GetAssetPath(PrefabUtility.GetCorrespondingObjectFromSource(mann.gameObject)));
            C("old PlayerBody / PlayerFacingMarker removed", pc.transform.Find("PlayerBody") == null && pc.transform.Find("PlayerFacingMarker") == null, "");
            int cols = mann.GetComponentsInChildren<Collider>(true).Length;
            C("zero colliders on mannequin hierarchy", cols == 0, cols.ToString());
            var playerCols = pc.GetComponentsInChildren<Collider>(true);
            C("only collider on Player hierarchy is the CharacterController", playerCols.Length == 1 && playerCols[0] == cc, string.Join(";", playerCols.Select(c => c.GetType().Name)));

            var rends = mann.GetComponentsInChildren<MeshRenderer>(true);
            Bounds b = rends[0].bounds; foreach (var r in rends) b.Encapsulate(r.bounds);
            float soles = b.min.y - pc.transform.position.y, crown = b.max.y - pc.transform.position.y;
            C("mannequin height 1.80 m +- 0.01", Mathf.Abs(b.size.y - 1.8f) <= 0.01f, $"height={b.size.y:0.0000} soles={soles:0.0000} crown={crown:0.0000} (relative to Player transform)");
            C("soles at Player y = 0 (+-0.005)", Mathf.Abs(soles) <= 0.005f, soles.ToString("0.0000"));
            C("bounds width/depth", true, $"x={b.size.x:0.000} z={b.size.z:0.000}");
            var sh = mann.Find("Arm_L/Shoulder_L"); var shR = mann.Find("Arm_R/Shoulder_R");
            float span = (shR.position.x - sh.position.x) + 0.10f;   // joint centres + one sphere diameter (AABB of a rotated sphere mesh overstates it)
            C("shoulder span 0.44-0.46 m", span >= 0.44f && span <= 0.46f, span.ToString("0.000"));
            float eye = mann.Find("Brow").position.y - 0.03f - pc.transform.position.y;
            C("eye line 1.67-1.68 m (just below brow)", eye >= 1.665f && eye <= 1.685f, eye.ToString("0.000"));
            var body = pc.bodyRenderers;
            C("bodyRenderers = all mannequin MeshRenderers", body.Length == rends.Length && rends.All(r => body.Contains(r)), $"{body.Length} entries, {rends.Length} mannequin renderers");
            var mat = AssetDatabase.LoadAssetAtPath<Material>(MatPath);
            C("material URP Lit, mid gray, matte", mat != null && mat.shader.name == "Universal Render Pipeline/Lit" && mat.GetFloat("_Smoothness") <= 0.2f && mat.GetFloat("_Metallic") == 0f,
              mat == null ? "missing" : $"{mat.shader.name} base={mat.GetColor("_BaseColor")} smooth={mat.GetFloat("_Smoothness")} metal={mat.GetFloat("_Metallic")}");
            C("all mannequin renderers use M_Mannequin_MatteGray", rends.All(r => r.sharedMaterial == mat), "");

            foreach (var p in new[] { MatPath, PrefabPath, Scene, PrefabDir })
                rep.guids.Add($"{p} {AssetDatabase.AssetPathToGUID(p)}");
        }
        catch (Exception e) { C("exception", false, e.ToString()); }
        rep.passed = rep.checks.All(c => c.pass);
        var args = Environment.GetCommandLineArgs();
        int i = Array.IndexOf(args, "-camR1Report");
        string path = i >= 0 && i + 1 < args.Length ? args[i + 1] : Path.Combine(Directory.GetParent(Application.dataPath).FullName, "CamR1Report.json");
        File.WriteAllText(path, JsonUtility.ToJson(rep, true));
        Debug.Log($"CAMR1_VERIFY passed={rep.passed} checks={rep.checks.Count(c => c.pass)}/{rep.checks.Count}");
        return rep.passed ? 0 : 2;
    }
}
