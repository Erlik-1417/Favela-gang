// A-STAGEA-B3-01 task helper (disposable Unity project only; never installed in the repository project). Generated from
// verification/A-STAGEA-B2-01/scripts/unity/Editor/FavelaR6StageA5BBuilder.cs with only these changes (name substitution):
//   * inputs: Models/CompositionV2IntegratedR7StageAFinal/favela_composition_v2_integrated_r7_stagea_final.fbx + .json (next to the FBX);
//     output scene FavelaCompositionV2IntegratedR7_StageAFinal.unity; root object CompositionV2_IntegratedR7StageAFinal; report FavelaR7StageAFinalReport.json.
//   Everything else is the R6 StageA5B build, so the scene is the R6_StageA5B scene plus the new S5C_* objects (and the re-routed
//   CABLE_S4_Service mesh); FavelaR7StageAFinalVerify checks that parity afterwards.
// Original header follows.
// A-STAGEA-B2-01 task helper (disposable Unity project only; never installed in the repository project). Generated from
// verification/A-STAGEA-B1-01/scripts/unity/Editor/FavelaR5StageA5ABuilder.cs with only these changes (name substitution):
//   * inputs: Models/CompositionV2IntegratedR6StageA5B/favela_composition_v2_integrated_r6_stagea_5b.fbx + .json (next to the FBX);
//     output scene FavelaCompositionV2IntegratedR6_StageA5B.unity; root object CompositionV2_IntegratedR6StageA5B; report FavelaR6StageA5BReport.json.
//   Everything else is the R5 StageA5A build, so the scene is the R5_StageA5A scene plus the new S5B_* objects (and the re-routed
//   CABLE_Pole_P_1 mesh); FavelaR6StageA5BVerify checks that parity afterwards.
// Original header follows.
// A-STAGEA-B1-01 task helper (disposable Unity project only; never installed in the repository project). Generated from
// verification/A-CL08-PILOT-01/phase4b/scripts/unity/Editor/FavelaR4CL08Builder.cs with only these changes (name substitution):
//   * inputs: Models/CompositionV2IntegratedR5StageA5A/favela_composition_v2_integrated_r5_stagea_5a.fbx + .json (next to the FBX);
//     output scene FavelaCompositionV2IntegratedR6_StageA5B.unity; root object CompositionV2_IntegratedR5StageA5A; report FavelaR5StageA5AReport.json.
//   Everything else (materials reused read-only and never created, colliders by role, 3 DoorLeafs, lighting, HybridCameraV2, mannequin swap)
//   is the R4 CL08 build, so the scene is the R4_CL08 scene plus the new S5A_* objects; FavelaR5StageA5AVerify checks that parity afterwards.
// Original header follows.
// A-CL08-PILOT-01B task helper (disposable Unity project only; never installed in the repository project). Generated from
// verification/A-MKT-INT-01/scripts/unity/Editor/FavelaR3MktV2Builder.cs with only these changes (name substitution):
//   * inputs: Models/CompositionV2IntegratedR4CL08/favela_composition_v2_integrated_r4_cl08.fbx + .json (next to the FBX);
//     output scene FavelaCompositionV2IntegratedR4_CL08.unity; root object CompositionV2_IntegratedR4CL08; report FavelaR4CL08Report.json.
//   Everything else (materials reused read-only and never created, colliders by role, 3 DoorLeafs, lighting, HybridCameraV2, mannequin swap)
//   is the R3 MktV2 build, so the scene is the R3_MktV2 scene plus the 41 CL08_* objects; FavelaR4CL08Verify checks that parity afterwards.
// Original header follows.
// A-MKT-INT-01 task helper (disposable Unity project only; never installed in the repository project). Generated from
// verification/A-R1-INTEGRATE-02/scripts/FavelaCompositionV2IntegratedR2Builder.cs with only these changes:
//   * inputs: Models/CompositionV2IntegratedR3MktV2/favela_composition_v2_integrated_r3_mkt_v2.fbx + .json (the JSON sits next to the FBX:
//     Assets/Favela/Data/ is outside this task's writable paths); output scene FavelaCompositionV2IntegratedR3_MktV2.unity; root object
//     CompositionV2_IntegratedR3MktV2; report FavelaR3MktV2Report.json;
//   * before saving, the player body swap of verification/A-TEMP-CAMERA-01/phase3/builder/FavelaR2CameraR1Builder.cs (PlayerBody +
//     PlayerFacingMarker -> PlayerMannequin_180cm prefab, 27 renderers wired to bodyRenderers), so the scene matches
//     FavelaCompositionV2IntegratedR2_CameraR1.unity structurally; FavelaR3MktV2Verify checks that parity afterwards.
// Original header follows.
// A-R1-INTEGRATE-02 task helper (disposable Unity project only). Derived from Assets/Editor/FavelaCompositionV2R1Builder.cs, which stays
// unchanged. Redirected to the integrated inputs/scene; it reuses the existing R1 materials in Materials/CompositionV2R1/ read-only (never
// deletes or recreates them), only verifies shared texture importers, does not touch EditorBuildSettings, and writes its report to
// FavelaCompV2IntegratedR2Report.json in the disposable project root.
// Composition V2 Playable Slice R1: builds the NEW scene Assets/Favela/Scenes/FavelaCompositionV2PlayableR1.unity from the Blender export of
// favela_neighborhood_composition_test_v2.blend (src/export_unity_composition_v2_r1.py). Reference: FavelaHomeV10Builder (kept untouched).
// Existing scenes, models, data and project materials are never opened for saving or overwritten.
//
//   Unity.exe -batchmode -projectPath <project> -executeMethod FavelaCompositionV2R1Builder.Build    -logFile <log>
//   Unity.exe -batchmode -projectPath <project> -executeMethod FavelaCompositionV2R1Builder.PlayTest -favelaCompV2R1SelfTest -logFile <log>
//
// Inputs (copied by tools/run_unity_comp_v2_r1.sh): Assets/Favela/Models/CompositionV2R1/Favela_CompositionV2_R1.fbx,
//                                                   Assets/Favela/Data/CompositionV2R1/favela_comp_v2_r1_data.json
// Outputs: the scene, <project>/FavelaCompV2R1Report.json (build); FavelaCompV2R1PlayResult.json + Screenshots/compv2r1_*.png (play test).
// Materials: an existing Assets/Favela/Materials/<name>.mat is REUSED; any other material is created as a temporary URP/Lit material in
// Assets/Favela/Materials/CompositionV2R1/ (this builder's own folder; regenerated on every build).
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using Favela;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

public static class FavelaR7StageAFinalBuilder
{
    const string Root = "Assets/Favela";
    const string DataPath = Root + "/Models/CompositionV2IntegratedR7StageAFinal/favela_composition_v2_integrated_r7_stagea_final.json";
    const string ModelDir = Root + "/Models/CompositionV2IntegratedR7StageAFinal";
    const string OwnMatDir = Root + "/Materials/CompositionV2R1";
    public const string ScenePath = Root + "/Scenes/FavelaCompositionV2IntegratedR7_StageAFinal.unity";
    const string V10Fbx = Root + "/Models/Favela_PlayerHome_v10.fbx";
    static readonly Vector3 BlockOffsetBlender = new Vector3(22f, 14f, 2.4f);   // L.BLOCK_OFFSET: V10.1 block placement in Stage A v3 / Composition V2
    static string FbxPath;

    [Serializable] class MatSpec { public string name, surface, baseMap, normalMap, maskMap, colorHex, source; public float[] tiling; public float smoothness, metallic, alpha; }
    [Serializable] class DoorSpec { public float[] hinge, swing; }
    [Serializable] class ObjSpec { public string name, role; public DoorSpec door; public float[] dims, center; public int polygons; public string[] materials; }
    [Serializable]
    class Data
    {
        public string version, fbx, source_blend, source_md5;
        public MatSpec[] materials; public ObjSpec[] objects;
        public float[] balconyGateHinge;
        public float[] sunDir; public float sunTempK, sunIntensity, ambientScale, fogDensity;
        public string ambientSky, ambientEquator, ambientGround, fogColor;
        public string[] textures;
    }
    [Serializable] class Check { public string name, expected, actual, note; public bool pass; }
    [Serializable]
    class Report
    {
        public string timestamp, unityVersion, urpVersion, fbx, sourceBlend, sourceMd5, axisMapping, scenePath;
        public int materialsCreated, materialsReused, staticColliders, doorLeaves, visualOnly, triangles;
        public List<string> reusedMaterials = new List<string>(), createdMaterials = new List<string>();
        public List<Check> checks = new List<Check>();
        public List<string> errors = new List<string>(), warnings = new List<string>();
        public bool passed;
    }

    static Report report;
    static Vector3 uOrigin, ux, uy, uz;

    static string ProjectRoot() => Directory.GetParent(Application.dataPath).FullName;
    static void Add(string name, string expected, string actual, bool pass, string note = "") =>
        report.checks.Add(new Check { name = name, expected = expected, actual = actual, pass = pass, note = note });
    static Vector3 U(float[] b) => uOrigin + ux * b[0] + uy * b[1] + uz * b[2];
    static Vector3 D(float[] b) => (ux * b[0] + uy * b[1] + uz * b[2]).normalized;
    static Vector3 B(float x, float y, float z) => U(new[] { x, y, z });
    static string V(Vector3 v) => $"({v.x:0.###}, {v.y:0.###}, {v.z:0.###})";
    static Vector3 Abs(Vector3 v) => new Vector3(Mathf.Abs(v.x), Mathf.Abs(v.y), Mathf.Abs(v.z));
    static Color Hex(string h) { ColorUtility.TryParseHtmlString(h, out var c); return c; }

    // ------------------------------------------------------------------ build
    public static void Build()
    {
        report = new Report { timestamp = DateTime.Now.ToString("s"), unityVersion = Application.unityVersion };
        int code = 1;
        try
        {
            var data = JsonUtility.FromJson<Data>(File.ReadAllText(DataPath));
            FbxPath = $"{ModelDir}/{data.fbx}";
            report.fbx = data.fbx; report.sourceBlend = data.source_blend; report.sourceMd5 = data.source_md5;
            if (!AssetDatabase.IsValidFolder(OwnMatDir)) AssetDatabase.CreateFolder(Root + "/Materials", "CompositionV2R1");
            Directory.CreateDirectory(Path.Combine(ProjectRoot(), "Screenshots"));

            CheckPipeline();
            ConfigureTextures(data);
            var mats = EnsureMaterials(data);
            ImportModel(mats);

            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var root = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(FbxPath));
            root.name = "CompositionV2_IntegratedR7StageAFinal";
            var byName = root.GetComponentsInChildren<Transform>(true).GroupBy(t => t.name).ToDictionary(g => g.Key, g => g.First());
            MapAxes(byName);
            VerifyObjects(root, byName, data);
            CompareHomeWithV10(byName);
            var leaves = AddCollidersAndDoors(byName, data);
            leaves.Add(MakeBalconyDoor(leaves, data));
            foreach (var n in new[] { "TEST_Origin", "TEST_Axis_X", "TEST_Axis_Y", "TEST_Axis_Z" })
                UnityEngine.Object.DestroyImmediate(byName[n].gameObject);
            Physics.SyncTransforms();
            report.triangles = root.GetComponentsInChildren<MeshFilter>().Sum(f => f.sharedMesh != null ? (int)(f.sharedMesh.triangles.Length / 3) : 0);

            SetupLighting(data);
            int twoSided = 0;
            foreach (var r in root.GetComponentsInChildren<MeshRenderer>()) { if (r.shadowCastingMode == ShadowCastingMode.On) { r.shadowCastingMode = ShadowCastingMode.TwoSided; twoSided++; } }
            Add("shadows_two_sided", "shadow-casting meshes cast two-sided shadows (thin walls/slabs do not leak light)", $"{twoSided} renderers", twoSided > 0);
            SetupPlayable(leaves);
            SwapMannequin(scene);
            if (File.Exists(ScenePath)) throw new Exception("scene already exists: " + ScenePath);
            EditorSceneManager.SaveScene(scene, ScenePath);   // NEW path only
            report.scenePath = ScenePath;
            var bs = EditorBuildSettings.scenes.ToList();
            /* integration helper: EditorBuildSettings (ProjectSettings) left untouched */
            AssetDatabase.SaveAssets();
            Add("scene_saved", ScenePath, File.Exists(ScenePath) ? "exists" : "missing", File.Exists(ScenePath));

            // reopen the saved file and verify what is actually in it
            var re = EditorSceneManager.OpenScene(ScenePath, OpenSceneMode.Single);
            var all = re.GetRootGameObjects().SelectMany(g => g.GetComponentsInChildren<Component>(true)).Where(c => c != null).ToList();
            int Count<T>() where T : Component => all.Count(c => c is T);
            var p2 = UnityEngine.Object.FindFirstObjectByType<PlayableController>();
            Add("playable_components", "1 PlayableController, 1 HybridCameraV2, 1 ControlsHud, 3 DoorLeaf, 1 CharacterController",
                $"{Count<PlayableController>()}, {Count<HybridCameraV2>()}, {Count<ControlsHud>()}, {Count<DoorLeaf>()}, {Count<CharacterController>()}",
                Count<PlayableController>() == 1 && Count<HybridCameraV2>() == 1 && Count<ControlsHud>() == 1 && Count<DoorLeaf>() == 3 && Count<CharacterController>() == 1);
            bool wired = p2 != null && p2.cameraRig != null && p2.cameraRig.target == p2.transform && p2.cameraRig.controller == p2 && p2.doors.Length == 3
                         && p2.bodyRenderers.All(b => b != null) && UnityEngine.Object.FindFirstObjectByType<ControlsHud>().controller == p2;
            Add("references_wired", "camera <-> controller <-> HUD <-> doors", wired ? "wired" : "broken", wired);
            int meshColliders = all.Count(c => c is MeshCollider);
            Add("colliders_in_saved_scene", $"{report.staticColliders} static MeshColliders (gate swaps its static collider for a convex one) + 2 door leaves",
                $"{meshColliders} MeshColliders", meshColliders == report.staticColliders + 2);
            report.passed = report.errors.Count == 0 && report.checks.All(c => c.pass);
            code = report.passed ? 0 : 2;
        }
        catch (Exception e) { report.errors.Add(e.ToString()); report.passed = false; }
        finally
        {
            File.WriteAllText(Path.Combine(ProjectRoot(), "FavelaR7StageAFinalReport.json"), JsonUtility.ToJson(report, true));
            Debug.Log($"FAVELA_R7_STAGEAFINAL_REPORT passed={report.passed} checks={report.checks.Count(c => c.pass)}/{report.checks.Count} errors={report.errors.Count}");
        }
        EditorApplication.Exit(code);
    }

    public static void PlayTest()
    {
        EditorSceneManager.OpenScene(ScenePath, OpenSceneMode.Single);
        EditorApplication.EnterPlaymode();   // PlayableSelfTestCompV2R1Bootstrap takes over (-favelaCompV2R1SelfTest) and exits the editor
    }

    // ------------------------------------------------------------------ pipeline, textures, materials, model
    static void CheckPipeline()
    {
        var urp = GraphicsSettings.defaultRenderPipeline as UniversalRenderPipelineAsset;
        var pkg = UnityEditor.PackageManager.PackageInfo.FindForAssembly(typeof(UniversalRenderPipelineAsset).Assembly);
        report.urpVersion = pkg != null ? pkg.version : "unknown";
        Add("urp_assigned", "UniversalRenderPipelineAsset", urp != null ? urp.name : "none", urp != null);
        Add("color_space_linear", "Linear", PlayerSettings.colorSpace.ToString(), PlayerSettings.colorSpace == ColorSpace.Linear);
    }

    static void ConfigureTextures(Data data)
    {
        int fixedCount = 0;
        var bad = new List<string>();
        foreach (var file in data.textures)
        {
            var ti = AssetImporter.GetAtPath($"{Root}/Textures/{file}") as TextureImporter;
            if (ti == null) { bad.Add(file); continue; }
            bool atlas = file.Contains("Atlas");
            bool normal = file.EndsWith("_Normal.png"), mask = file.EndsWith("_Mask.png");
            bool ok = normal ? ti.textureType == TextureImporterType.NormalMap : mask ? !ti.sRGBTexture : ti.sRGBTexture;
            if (ok) continue; bad.Add(file + " (wrong importer type; integration helper does not modify shared textures)"); continue;
            ti.maxTextureSize = 2048; ti.mipmapEnabled = true;
            ti.wrapMode = atlas ? TextureWrapMode.Clamp : TextureWrapMode.Repeat;
            ti.textureCompression = TextureImporterCompression.CompressedHQ;
            if (normal) { ti.textureType = TextureImporterType.NormalMap; ti.sRGBTexture = false; }
            else if (mask) { ti.textureType = TextureImporterType.Default; ti.sRGBTexture = false; ti.alphaSource = TextureImporterAlphaSource.FromInput; ti.alphaIsTransparency = false; }
            else { ti.textureType = TextureImporterType.Default; ti.sRGBTexture = true; ti.alphaSource = TextureImporterAlphaSource.FromInput; ti.alphaIsTransparency = atlas; }
            ti.SaveAndReimport();
            fixedCount++;
        }
        Add("texture_import_settings", $"{data.textures.Length} textures with correct types", $"{bad.Count} missing, {fixedCount} corrected", bad.Count == 0, string.Join(",", bad));
    }

    static Texture2D Tex(string f) => string.IsNullOrEmpty(f) ? null : AssetDatabase.LoadAssetAtPath<Texture2D>($"{Root}/Textures/{f}");

    static Dictionary<string, Material> EnsureMaterials(Data data)
    {
        var lit = Shader.Find("Universal Render Pipeline/Lit");
        if (lit == null) throw new Exception("URP/Lit shader not found");
        var sync = KeywordSync();
        var result = new Dictionary<string, Material>();
        foreach (var s in data.materials)
        {
            var shared = AssetDatabase.LoadAssetAtPath<Material>($"{Root}/Materials/{s.name}.mat");
            if (shared != null) { report.materialsReused++; report.reusedMaterials.Add(s.name); result[s.name] = shared; continue; }  // project material: never overwritten
            var path = $"{OwnMatDir}/{s.name}.mat";
            { var r1m = AssetDatabase.LoadAssetAtPath<Material>(path); if (r1m == null) throw new Exception("R1 material missing (integration helper never creates materials): " + path); report.materialsReused++; report.reusedMaterials.Add("R1:" + s.name); result[s.name] = r1m; continue; }
            var m = new Material(lit);
            AssetDatabase.CreateAsset(m, path);
            var col = Hex(s.colorHex); col.a = s.alpha;
            m.SetColor("_BaseColor", col);
            m.SetTexture("_BaseMap", Tex(s.baseMap));
            if (s.tiling != null && s.tiling.Length == 2) m.SetTextureScale("_BaseMap", new Vector2(s.tiling[0], s.tiling[1]));
            var nrm = Tex(s.normalMap); var mask = Tex(s.maskMap);
            m.SetTexture("_BumpMap", nrm); m.SetFloat("_BumpScale", 1f);
            m.SetTexture("_MetallicGlossMap", mask); m.SetTexture("_OcclusionMap", mask);
            m.SetFloat("_OcclusionStrength", 1f); m.SetFloat("_SmoothnessTextureChannel", 0f);
            m.SetFloat("_Smoothness", mask != null ? 1f : Mathf.Min(s.smoothness, 0.6f)); m.SetFloat("_Metallic", mask != null ? 1f : s.metallic);
            Kw(m, "_NORMALMAP", nrm != null); Kw(m, "_METALLICSPECGLOSSMAP", mask != null); Kw(m, "_OCCLUSIONMAP", mask != null);
            bool transparent = s.surface == "transparent", cutout = s.surface == "cutout";
            m.SetFloat("_Surface", transparent ? 1f : 0f); m.SetFloat("_Blend", 0f);
            m.SetFloat("_AlphaClip", cutout ? 1f : 0f); m.SetFloat("_Cutoff", 0.5f);
            m.SetFloat("_ZWrite", transparent ? 0f : 1f);
            m.SetFloat("_SrcBlend", transparent ? (float)UnityEngine.Rendering.BlendMode.SrcAlpha : 1f);
            m.SetFloat("_DstBlend", transparent ? (float)UnityEngine.Rendering.BlendMode.OneMinusSrcAlpha : 0f);
            m.SetFloat("_SrcBlendAlpha", 1f);
            m.SetFloat("_DstBlendAlpha", transparent ? (float)UnityEngine.Rendering.BlendMode.OneMinusSrcAlpha : 0f);
            m.SetFloat("_ReceiveShadows", 1f);
            if (transparent) m.SetFloat("_BlendModePreserveSpecular", 1f);
            Kw(m, "_SURFACE_TYPE_TRANSPARENT", transparent); Kw(m, "_ALPHATEST_ON", cutout);
            m.SetOverrideTag("RenderType", transparent ? "Transparent" : cutout ? "TransparentCutout" : "Opaque");
            m.SetShaderPassEnabled("ShadowCaster", !transparent);
            sync?.Invoke(m);
            m.renderQueue = transparent ? (int)RenderQueue.Transparent : cutout ? (int)RenderQueue.AlphaTest : (int)RenderQueue.Geometry;
            EditorUtility.SetDirty(m);
            result[s.name] = m;
            report.materialsCreated++; report.createdMaterials.Add($"{s.name} ({s.source})");
        }
        AssetDatabase.SaveAssets();
        var missingTex = data.materials.Where(s => !string.IsNullOrEmpty(s.baseMap) && result[s.name].GetTexture("_BaseMap") == null).Select(s => s.name).ToList();
        Add("materials", $"{data.materials.Length} URP/Lit materials (project materials reused, others temporary in {OwnMatDir})",
            $"{report.materialsReused} reused, {report.materialsCreated} created, {missingTex.Count} without base map",
            result.Count == data.materials.Length && missingTex.Count == 0, string.Join(",", missingTex));
        return result;
    }

    static void Kw(Material m, string kw, bool on) { if (on) m.EnableKeyword(kw); else m.DisableKeyword(kw); }

    static Action<Material> KeywordSync()
    {
        var asms = AppDomain.CurrentDomain.GetAssemblies();
        var baseGui = asms.Select(a => a.GetType("UnityEditor.BaseShaderGUI")).FirstOrDefault(t => t != null);
        var litGui = asms.Select(a => a.GetType("UnityEditor.Rendering.Universal.ShaderGUI.LitGUI")).FirstOrDefault(t => t != null);
        if (baseGui == null || litGui == null) return null;
        var setKw = baseGui.GetMethod("SetMaterialKeywords", BindingFlags.Public | BindingFlags.Static, null, new[] { typeof(Material), typeof(Action<Material>), typeof(Action<Material>) }, null);
        var litKw = litGui.GetMethod("SetMaterialKeywords", BindingFlags.Public | BindingFlags.Static, null, new[] { typeof(Material) }, null);
        if (setKw == null || litKw == null) return null;
        var litAction = (Action<Material>)Delegate.CreateDelegate(typeof(Action<Material>), litKw);
        return m => setKw.Invoke(null, new object[] { m, litAction, null });
    }

    static void ImportModel(Dictionary<string, Material> mats)
    {
        var mi = AssetImporter.GetAtPath(FbxPath) as ModelImporter;
        if (mi == null) throw new Exception($"FBX not imported: {FbxPath}");
        mi.globalScale = 1f; mi.useFileScale = true;
        mi.importCameras = false; mi.importLights = false; mi.importAnimation = false;
        mi.animationType = ModelImporterAnimationType.None;
        mi.addCollider = false;
        mi.isReadable = true;   // mesh colliders on terrain / shells
        mi.indexFormat = ModelImporterIndexFormat.Auto;
        mi.importNormals = ModelImporterNormals.Import; mi.importTangents = ModelImporterTangents.CalculateMikk;
        mi.materialImportMode = ModelImporterMaterialImportMode.ImportViaMaterialDescription;
        foreach (var kv in mats) mi.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), kv.Key), kv.Value);
        mi.SaveAndReimport();
        Add("fbx_import_settings", "useFileScale=true, globalScale=1, readable meshes, auto index format",
            $"useFileScale={mi.useFileScale}, globalScale={mi.globalScale}, fileScale={mi.fileScale}, readable={mi.isReadable}, bakeAxisConversion={mi.bakeAxisConversion}",
            mi.useFileScale && Mathf.Approximately(mi.globalScale, 1f) && mi.isReadable);
    }

    // ------------------------------------------------------------------ axes, sizes, materials, V10 identity
    static void MapAxes(Dictionary<string, Transform> byName)
    {
        Vector3 C(string n) => byName[n].GetComponent<Renderer>().bounds.center;
        uOrigin = C("TEST_Origin"); ux = C("TEST_Axis_X") - uOrigin; uy = C("TEST_Axis_Y") - uOrigin; uz = C("TEST_Axis_Z") - uOrigin;
        report.axisMapping = $"Blender +X -> Unity {V(ux)}, +Y -> {V(uy)}, +Z -> {V(uz)}, origin -> {V(uOrigin)}";
        bool unit = Mathf.Abs(ux.magnitude - 1) < 1e-3f && Mathf.Abs(uy.magnitude - 1) < 1e-3f && Mathf.Abs(uz.magnitude - 1) < 1e-3f;
        bool ortho = Mathf.Abs(Vector3.Dot(ux, uy)) < 1e-3f && Mathf.Abs(Vector3.Dot(uy, uz)) < 1e-3f && Mathf.Abs(Vector3.Dot(ux, uz)) < 1e-3f;
        bool same = Vector3.Distance(ux, Vector3.left) < 1e-3f && Vector3.Distance(uy, Vector3.back) < 1e-3f;   // same mapping as the V10 scene: x -> -x, y -> -z
        Add("axis_mapping", "1 m per axis, orthogonal, Blender +Z -> Unity +Y, +X -> -X, +Y -> -Z, origin at (0,0,0) (same as V10)", report.axisMapping,
            unit && ortho && same && Vector3.Distance(uz, Vector3.up) < 1e-3f && uOrigin.magnitude < 1e-3f);
    }

    static void VerifyObjects(GameObject root, Dictionary<string, Transform> byName, Data data)
    {
        var renderers = root.GetComponentsInChildren<MeshRenderer>(true);
        var expected = data.objects.ToDictionary(o => o.name, o => o.materials ?? new string[0]);
        var matProblems = new List<string>();
        foreach (var r in renderers)
        {
            var names = r.sharedMaterials.Select(m => m == null ? "null" : m.name).ToArray();
            if (!expected.TryGetValue(r.name, out var exp) || !exp.OrderBy(x => x).SequenceEqual(names.OrderBy(x => x)))
                matProblems.Add($"{r.name}: expected [{(exp == null ? "?" : string.Join(",", exp))}] got [{string.Join(",", names)}]");
        }
        Add("renderers_use_expected_materials", $"{data.objects.Length} renderers, same material names as Blender",
            $"{renderers.Length} renderers, {matProblems.Count} problems", matProblems.Count == 0 && renderers.Length == data.objects.Length, string.Join(" | ", matProblems.Take(8)));
        var fails = new List<string>();
        float worst = 0f;
        foreach (var o in data.objects)
        {
            if (!byName.TryGetValue(o.name, out var t) || t.GetComponent<Renderer>() == null) { fails.Add($"{o.name}: missing"); continue; }
            var b = t.GetComponent<Renderer>().bounds;
            var exp = Abs(ux) * o.dims[0] + Abs(uy) * o.dims[1] + Abs(uz) * o.dims[2];
            float err = Vector3.Distance(b.size, exp) + Vector3.Distance(b.center, U(o.center));
            worst = Mathf.Max(worst, err);
            if (err > 0.01f) fails.Add($"{o.name}: size {V(b.size)} vs {V(exp)}, centre {V(b.center)} vs {V(U(o.center))}");
        }
        Add("object_sizes_and_positions_match_blender", $"{data.objects.Length} objects within 0.01 m", $"{data.objects.Length - fails.Count} ok, worst error {worst:0.00000} m",
            fails.Count == 0, string.Join(" | ", fails.Take(6)));
    }

    /// <summary>Every V10.1 home mesh in this slice must equal the mesh in the approved V10 Unity import (same vertex/triangle count,
    /// same size, centre shifted by exactly the block offset). The V10 FBX itself is only read.</summary>
    static void CompareHomeWithV10(Dictionary<string, Transform> byName)
    {
        var v10 = AssetDatabase.LoadAssetAtPath<GameObject>(V10Fbx);
        if (v10 == null) { Add("home_matches_v10_import", V10Fbx, "missing", false); return; }
        var shift = ux * BlockOffsetBlender.x + uy * BlockOffsetBlender.y + uz * BlockOffsetBlender.z;
        var refs = v10.GetComponentsInChildren<MeshFilter>(true).Where(f => f.name.StartsWith("BLD_Residential_001_")).ToList();
        var bad = new List<string>();
        float worst = 0f;
        foreach (var f in refs)
        {
            if (!byName.TryGetValue(f.name, out var t)) { bad.Add($"{f.name}: missing"); continue; }
            var a = f.sharedMesh; var b = t.GetComponent<MeshFilter>().sharedMesh;
            var ra = f.GetComponent<Renderer>().bounds; var rb = t.GetComponent<Renderer>().bounds;
            float err = Vector3.Distance(ra.size, rb.size) + Vector3.Distance(ra.center + shift, rb.center);
            worst = Mathf.Max(worst, err);
            if (a.vertexCount != b.vertexCount || a.triangles.Length != b.triangles.Length || err > 0.002f)
                bad.Add($"{f.name}: verts {a.vertexCount}/{b.vertexCount}, tris {a.triangles.Length / 3}/{b.triangles.Length / 3}, err {err:0.0000}");
        }
        Add("home_matches_v10_import", $"{refs.Count} V10.1 home meshes: same vertex/triangle count and bounds as Favela_PlayerHome_v10.fbx, shifted by the block offset (< 2 mm)",
            $"{refs.Count - bad.Count}/{refs.Count} identical, worst bounds error {worst:0.00000} m", bad.Count == 0 && refs.Count >= 20, string.Join(" | ", bad.Take(6)));
    }

    // ------------------------------------------------------------------ colliders and doors
    static List<DoorLeaf> AddCollidersAndDoors(Dictionary<string, Transform> byName, Data data)
    {
        var leaves = new List<DoorLeaf>();
        foreach (var o in data.objects)
        {
            if (o.name.StartsWith("TEST_")) continue;
            var t = byName[o.name];
            if (o.role == "static")
            {
                var mc = t.gameObject.AddComponent<MeshCollider>();
                mc.sharedMesh = t.GetComponent<MeshFilter>().sharedMesh;
                mc.convex = false;
                t.gameObject.isStatic = true;
                report.staticColliders++;
            }
            else if (o.role == "door")
            {
                if (o.door == null || o.door.hinge == null || o.door.hinge.Length != 3) throw new Exception($"{o.name}: door data missing");
                var mc = t.gameObject.AddComponent<MeshCollider>();
                mc.sharedMesh = t.GetComponent<MeshFilter>().sharedMesh;
                mc.convex = true;
                var rb = t.gameObject.AddComponent<Rigidbody>();
                rb.isKinematic = true; rb.useGravity = false;
                var leaf = t.gameObject.AddComponent<DoorLeaf>();
                float hingeErr = Vector3.Distance(t.position, U(o.door.hinge));
                Vector3 hinge = t.position, centre = t.GetComponent<Renderer>().bounds.center, swing = D(o.door.swing);
                float plus = Vector3.Dot(hinge + Quaternion.AngleAxis(90f, Vector3.up) * (centre - hinge) - centre, swing);
                float minus = Vector3.Dot(hinge + Quaternion.AngleAxis(-90f, Vector3.up) * (centre - hinge) - centre, swing);
                leaf.openAngle = plus > minus ? 90f : -90f;
                bool good = hingeErr < 0.01f && Mathf.Max(plus, minus) > 0.2f;
                Add($"door_{o.name}", "pivot at hinge (<1 cm), swings inward, separate convex collider + kinematic rigidbody",
                    $"pivot error {hingeErr:0.0000} m, openAngle {leaf.openAngle}", good);
                leaves.Add(leaf);
                report.doorLeaves++;
            }
            else report.visualOnly++;
        }
        int expStatic = data.objects.Count(o => o.role == "static");
        int expDoors = data.objects.Count(o => o.role == "door");
        int expVisual = data.objects.Count(o => o.role == "visual" && !o.name.StartsWith("TEST_"));
        Add("collider_roles", $"{expStatic} static MeshColliders (terrain, stairs, retaining walls, shells, props), {expDoors} moving door leaves, {expVisual} visual-only (decals, glass, sashes, signs, cables, laundry)",
            $"{report.staticColliders} static, {report.doorLeaves} doors, {report.visualOnly} visual", report.staticColliders == expStatic && report.doorLeaves == expDoors && expDoors == 2 && report.visualOnly == expVisual);
        var mustCollide = new[] { "TERRAIN_District_Zones", "STAIR_District_Platforms", "WALL_District_Retaining_Rails", "BLD_M1_Mercadinho_Shell", "TERRAIN_Stage1_Concrete_Gray" };
        var noCol = mustCollide.Where(n => !byName.ContainsKey(n) || byName[n].GetComponent<MeshCollider>() == null).ToList();
        Add("key_surfaces_collide", string.Join(", ", mustCollide), noCol.Count == 0 ? "all have MeshColliders" : "missing: " + string.Join(",", noCol), noCol.Count == 0);
        return leaves;
    }

    static DoorLeaf MakeBalconyDoor(List<DoorLeaf> doors, Data data)
    {
        var gate = GameObject.Find("BLD_Residential_001_Gate_Balcony");
        if (gate == null) throw new Exception("BLD_Residential_001_Gate_Balcony not found");
        var front = doors.First(d => d.name.EndsWith("Door_Front"));
        var oldCollider = gate.GetComponent<MeshCollider>();
        if (oldCollider != null) UnityEngine.Object.DestroyImmediate(oldCollider);
        gate.isStatic = false;
        var mc = gate.AddComponent<MeshCollider>();
        mc.sharedMesh = gate.GetComponent<MeshFilter>().sharedMesh;
        mc.convex = true;
        var rb = gate.AddComponent<Rigidbody>();
        rb.isKinematic = true; rb.useGravity = false;
        var leaf = gate.AddComponent<DoorLeaf>();
        Vector3 fh = front.transform.position, fc = front.Center();
        Vector3 inward = fh + Quaternion.AngleAxis(front.openAngle, Vector3.up) * (fc - fh) - fc;
        inward.y = 0f; inward.Normalize();
        const float angle = 70f;   // same as V10: the balcony is only 0.9 m deep
        Vector3 gh = gate.transform.position, gc = leaf.Center();
        float plus = Vector3.Dot(gh + Quaternion.AngleAxis(angle, Vector3.up) * (gc - gh) - gc, inward);
        float minus = Vector3.Dot(gh + Quaternion.AngleAxis(-angle, Vector3.up) * (gc - gh) - gc, inward);
        leaf.openAngle = plus > minus ? angle : -angle;
        float err = Vector3.Distance(gh, U(data.balconyGateHinge));
        Add("balcony_gate_is_a_door", "pivot at the hinge (<2 cm), convex collider + kinematic rigidbody, swings into the house", $"pivot error {err:0.0000} m, openAngle {leaf.openAngle}", err < 0.02f && Mathf.Max(plus, minus) > 0.2f);
        return leaf;
    }

    // ------------------------------------------------------------------ lighting, player, camera
    static void SetupLighting(Data data)
    {
        var sunGo = new GameObject("SUN_Warm");
        var sun = sunGo.AddComponent<Light>();
        sun.type = LightType.Directional; sun.useColorTemperature = true; sun.colorTemperature = data.sunTempK;
        sun.color = Color.white; sun.intensity = data.sunIntensity; sun.shadows = LightShadows.Soft;
        sunGo.transform.rotation = Quaternion.LookRotation(D(data.sunDir), Vector3.up);
        RenderSettings.sun = sun; RenderSettings.skybox = null;
        RenderSettings.ambientMode = AmbientMode.Trilight;
        Color S(string h) => (Hex(h).linear * data.ambientScale).gamma;
        RenderSettings.ambientSkyColor = S(data.ambientSky); RenderSettings.ambientEquatorColor = S(data.ambientEquator); RenderSettings.ambientGroundColor = S(data.ambientGround);
        RenderSettings.fog = data.fogDensity > 0f; RenderSettings.fogMode = FogMode.Exponential;
        RenderSettings.fogDensity = data.fogDensity; RenderSettings.fogColor = Hex(data.fogColor);
        var profile = AssetDatabase.LoadAssetAtPath<VolumeProfile>(Root + "/Settings/FavelaPostFX.asset");
        if (profile != null) { var vol = new GameObject("PostFX_Global").AddComponent<Volume>(); vol.isGlobal = true; vol.sharedProfile = profile; }
        else report.warnings.Add("FavelaPostFX.asset not found: no tonemapping volume in the scene");
    }

    // ------------------------------------------------------------------ A-TEMP-CAMERA-01 player body swap (same steps as FavelaR2CameraR1Builder.Build)
    static void SwapMannequin(UnityEngine.SceneManagement.Scene scene)
    {
        const string PrefabPath = "Assets/Favela/Prefabs/PlayerMannequin_180cm.prefab";
        var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(PrefabPath);
        if (prefab == null) throw new Exception("missing " + PrefabPath);
        var pc = UnityEngine.Object.FindFirstObjectByType<PlayableController>();
        foreach (var n in new[] { "PlayerBody", "PlayerFacingMarker" })
        {
            var t = pc.transform.Find(n);
            if (t == null) throw new Exception("missing " + n);
            UnityEngine.Object.DestroyImmediate(t.gameObject);
        }
        var inst = (GameObject)PrefabUtility.InstantiatePrefab(prefab, scene);
        inst.transform.SetParent(pc.transform, false);
        inst.transform.localPosition = Vector3.zero; inst.transform.localRotation = Quaternion.identity; inst.transform.localScale = Vector3.one;
        var so = new SerializedObject(pc);
        var prop = so.FindProperty("bodyRenderers");
        var rends = inst.GetComponentsInChildren<MeshRenderer>(true);
        prop.arraySize = rends.Length;
        for (int i = 0; i < rends.Length; i++) prop.GetArrayElementAtIndex(i).objectReferenceValue = rends[i];
        so.ApplyModifiedPropertiesWithoutUndo();
        Add("mannequin_swap", "PlayerBody/PlayerFacingMarker replaced by PlayerMannequin_180cm, 27 renderers wired", $"{rends.Length} renderers", rends.Length == 27);
    }

    static void SetupPlayable(List<DoorLeaf> leaves)
    {
        var go = new GameObject("Player");
        go.transform.position = B(25.45f, 19.2f, 2.46f);   // inside the V10.1 living room, 1.5 m behind the front door
        var cc = go.AddComponent<CharacterController>();
        cc.height = 1.8f; cc.radius = 0.3f; cc.center = new Vector3(0f, 0.9f, 0f);
        cc.stepOffset = 0.3f; cc.slopeLimit = 50f; cc.skinWidth = 0.02f; cc.minMoveDistance = 0f;
        var body = GameObject.CreatePrimitive(PrimitiveType.Capsule);   // placeholder character, 1.8 m
        UnityEngine.Object.DestroyImmediate(body.GetComponent<Collider>());
        body.name = "PlayerBody"; body.transform.SetParent(go.transform, false);
        body.transform.localPosition = new Vector3(0f, 0.9f, 0f); body.transform.localScale = new Vector3(0.6f, 0.9f, 0.6f);
        var red = AssetDatabase.LoadAssetAtPath<Material>(Root + "/Materials/M_Plastic_Red.mat");
        if (red != null) body.GetComponent<MeshRenderer>().sharedMaterial = red; else report.warnings.Add("M_Plastic_Red not found");
        var marker = GameObject.CreatePrimitive(PrimitiveType.Cube);
        UnityEngine.Object.DestroyImmediate(marker.GetComponent<Collider>());
        marker.name = "PlayerFacingMarker"; marker.transform.SetParent(go.transform, false);
        marker.transform.localPosition = new Vector3(0f, 1.55f, 0.27f); marker.transform.localScale = new Vector3(0.2f, 0.14f, 0.12f);
        var offWhite = AssetDatabase.LoadAssetAtPath<Material>(Root + "/Materials/M_Plastic_OffWhite.mat");
        if (offWhite != null) marker.GetComponent<MeshRenderer>().sharedMaterial = offWhite;

        var pc = go.AddComponent<PlayableController>();
        pc.doors = leaves.ToArray();
        pc.bodyRenderers = new Renderer[] { body.GetComponent<MeshRenderer>(), marker.GetComponent<MeshRenderer>() };

        var camGo = new GameObject("Main Camera") { tag = "MainCamera" };
        var camera = camGo.AddComponent<Camera>();
        camera.fieldOfView = 62f; camera.nearClipPlane = 0.05f; camera.farClipPlane = 200f;
        camera.clearFlags = CameraClearFlags.SolidColor; camera.backgroundColor = new Color(0.43f, 0.56f, 0.72f);
        camera.GetUniversalAdditionalCameraData().renderPostProcessing = true;
        var rig = camGo.AddComponent<HybridCameraV2>();
        rig.target = go.transform; rig.controller = pc;
        Vector3 fwd = D(new[] { 0f, -1f, 0f });   // toward the front door (Blender -y)
        rig.yaw = Mathf.Atan2(fwd.x, fwd.z) * Mathf.Rad2Deg;
        pc.cameraRig = rig;
        var hud = new GameObject("ControlsHud").AddComponent<ControlsHud>();
        hud.controller = pc;
    }
}
