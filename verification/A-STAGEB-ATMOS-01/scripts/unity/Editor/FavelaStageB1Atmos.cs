// A-STAGEB-ATMOS-01 task helper. Installed ONLY in the disposable Unity copy (Assets/StageB1Atmos01/Editor/), never in the repository project.
//   Build:     creates / updates the Stage B1 assets and FavelaCompositionV2IntegratedR8_AtmosB1.unity (a copy of the protected R7 scene, which is
//              opened read-only and never saved), then applies ONLY: Main Camera renderer index 1 + far clip, SUN_Warm late-afternoon light,
//              RenderSettings (procedural sky, trilight ambient, haze), PostFX_Global profile, and the visual-only StageB1_Backdrop root.
//   Verify:    structural parity of R8 against R7 (fingerprint code from verification/A-STAGEA-B3-01 FavelaR7StageAFinalVerify.cs, unchanged)
//              with an explicit allow-list of the B1 differences, plus backdrop / renderer / sky / PostFX / pipeline checks.
//   RouteTest: opens R8 and enters Play Mode; with -favelaCompV2R1SelfTest the existing PlayableSelfTestCompV2R1 runs (39 checks).
//   Capture:   edit-mode renders of the matched C01-C08 poses for -b1Scene <path> into -b1CaptureDir <dir> with suffix -b1Tag <R7|R8>.
//   Unity.exe -batchmode -projectPath <copy> -executeMethod FavelaStageB1Atmos.<Build|Verify|RouteTest|Capture> ... -logFile <log>
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;
using Debug = UnityEngine.Debug;

public static class FavelaStageB1Atmos
{
    const string Root = "Assets/Favela";
    const string R7Scene = Root + "/Scenes/FavelaCompositionV2IntegratedR7_StageAFinal.unity";
    const string R8Scene = Root + "/Scenes/FavelaCompositionV2IntegratedR8_AtmosB1.unity";
    const string R7Fbx = Root + "/Models/CompositionV2IntegratedR7StageAFinal/favela_composition_v2_integrated_r7_stagea_final.fbx";
    const string BkdDir = Root + "/Models/StageB1Backdrop";
    const string BkdFbx = BkdDir + "/favela_stageb1_backdrop_r1.fbx";
    const string BkdJson = BkdDir + "/favela_stageb1_backdrop_r1.json";
    const string MatDir = Root + "/Materials/StageB1";
    const string SkyMat = MatDir + "/M_Sky_RioLateAfternoon.mat";
    const string TexPath = MatDir + "/T_BKD_FacadeWindows.png";
    const string Pipeline = Root + "/Settings/FavelaURP.asset";
    const string Renderer0 = Root + "/Settings/FavelaURP_Renderer.asset";
    const string Renderer1 = Root + "/Settings/FavelaURP_Renderer_StageB1.asset";
    const string PostFX0 = Root + "/Settings/FavelaPostFX.asset";
    const string PostFX1 = Root + "/Settings/FavelaPostFX_StageB1.asset";
    const string PrefabPath = Root + "/Prefabs/PlayerMannequin_180cm.prefab";
    const string MannMat = Root + "/Materials/M_Mannequin_MatteGray.mat";
    const string BkdRoot = "StageB1_Backdrop", R7Root = "CompositionV2_IntegratedR7StageAFinal";
    const string FillPrefix = "StageB1_Fill_";
    const float FarClip = 1200f;

    // ---- tuned Stage B1 look (single source of truth; mirrored in the README report) ----
    static readonly float SunElevation = 24f, SunAzimuth = 243f;      // degrees; azimuth clockwise from Blender +Y (uphill "north")
    static readonly float SunTempK = 4500f, SunIntensity = 1.75f, SunShadowStrength = 0.82f;
    static readonly Color SunFilter = new Color(1.0f, 0.955f, 0.90f);
    static readonly Color AmbSky = new Color(0.50f, 0.59f, 0.72f), AmbEquator = new Color(0.70f, 0.60f, 0.50f), AmbGround = new Color(0.46f, 0.37f, 0.30f);
    static readonly Color FogColor = new Color(0.78f, 0.74f, 0.68f);
    const float FogDensity = 0.0017f;

    // ======================================================================================== BUILD
    [Serializable] class Check { public string name; public bool pass; public string detail; }
    [Serializable] class BuildReport { public bool passed; public List<Check> checks = new List<Check>(); public List<string> notes = new List<string>(); }

    public static void Build()
    {
        var rep = new BuildReport();
        void C(string n, bool p, string d) { rep.checks.Add(new Check { name = n, pass = p, detail = d }); Debug.Log($"B1BUILD {(p ? "PASS" : "FAIL")} {n}: {d}"); }
        int code = 2;
        try
        {
            string r7Hash = Hash128.Compute(File.ReadAllBytes(R7Scene)).ToString();
            if (!AssetDatabase.IsValidFolder(MatDir)) AssetDatabase.CreateFolder(Root + "/Materials", "StageB1");

            // 1. facade texture + backdrop materials + sky
            var ti = (TextureImporter)AssetImporter.GetAtPath(TexPath);
            ti.textureType = TextureImporterType.Default; ti.sRGBTexture = true; ti.mipmapEnabled = true; ti.wrapMode = TextureWrapMode.Repeat;
            ti.filterMode = FilterMode.Trilinear; ti.anisoLevel = 4; ti.textureCompression = TextureImporterCompression.Compressed; ti.SaveAndReimport();
            var tex = AssetDatabase.LoadAssetAtPath<Texture2D>(TexPath);
            var data = JsonUtility.FromJson<BkdData>(File.ReadAllText(BkdJson));
            var lit = Shader.Find("Universal Render Pipeline/Lit");
            var mats = new Dictionary<string, Material>();
            foreach (var s in data.materials)
            {
                string p = $"{MatDir}/{s.name}.mat";
                var m = AssetDatabase.LoadAssetAtPath<Material>(p);
                if (m == null) { m = new Material(lit); AssetDatabase.CreateAsset(m, p); }
                m.shader = lit;
                ColorUtility.TryParseHtmlString(s.colorHex, out var col);
                m.SetColor("_BaseColor", col);
                m.SetTexture("_BaseMap", s.texture == "T_BKD_FacadeWindows.png" ? tex : null);
                m.SetFloat("_Smoothness", s.smoothness); m.SetFloat("_Metallic", 0f);
                m.SetFloat("_EnvironmentReflections", s.name == "M_BKD_Water" ? 1f : 0f);
                m.SetFloat("_SpecularHighlights", s.name == "M_BKD_Water" ? 1f : 0f);
                if (s.name == "M_BKD_Water") m.DisableKeyword("_ENVIRONMENTREFLECTIONS_OFF"); else m.EnableKeyword("_ENVIRONMENTREFLECTIONS_OFF");
                if (s.name == "M_BKD_Water") m.DisableKeyword("_SPECULARHIGHLIGHTS_OFF"); else m.EnableKeyword("_SPECULARHIGHLIGHTS_OFF");
                m.enableInstancing = true;
                EditorUtility.SetDirty(m);
                mats[s.name] = m;
            }
            var sky = AssetDatabase.LoadAssetAtPath<Material>(SkyMat);
            var skyShader = Shader.Find("Skybox/Procedural");
            if (sky == null) { sky = new Material(skyShader); AssetDatabase.CreateAsset(sky, SkyMat); }
            sky.shader = skyShader;
            sky.SetFloat("_SunDisk", 2f);                 // high quality
            sky.SetFloat("_SunSize", 0.045f);
            sky.SetFloat("_SunSizeConvergence", 4.5f);
            sky.SetFloat("_AtmosphereThickness", 1.6f);   // warmer, denser late-afternoon scattering toward the horizon
            sky.SetColor("_SkyTint", new Color(0.40f, 0.55f, 0.72f));
            sky.SetColor("_GroundColor", new Color(0.52f, 0.44f, 0.37f));
            sky.SetFloat("_Exposure", 1.12f);
            sky.EnableKeyword("_SUNDISK_HIGH_QUALITY"); sky.DisableKeyword("_SUNDISK_SIMPLE"); sky.DisableKeyword("_SUNDISK_NONE");
            EditorUtility.SetDirty(sky);
            AssetDatabase.SaveAssets();
            C("materials", data.materials.Length == mats.Count && mats.Values.All(m => m.shader == lit) && sky.shader == skyShader,
              $"{mats.Count} M_BKD_* URP/Lit + M_Sky_RioLateAfternoon (Skybox/Procedural) in {MatDir}");

            // 2. backdrop FBX import (visual only: no colliders, materials remapped to StageB1)
            var mi = (ModelImporter)AssetImporter.GetAtPath(BkdFbx);
            mi.globalScale = 1f; mi.useFileScale = true; mi.importCameras = false; mi.importLights = false; mi.importAnimation = false;
            mi.animationType = ModelImporterAnimationType.None; mi.addCollider = false; mi.isReadable = true;   // readable: verifier walks the vertices
            mi.indexFormat = ModelImporterIndexFormat.Auto; mi.importNormals = ModelImporterNormals.Import; mi.importTangents = ModelImporterTangents.None;
            mi.materialImportMode = ModelImporterMaterialImportMode.ImportViaMaterialDescription; mi.generateSecondaryUV = false;
            foreach (var kv in mats) mi.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), kv.Key), kv.Value);
            mi.SaveAndReimport();
            C("backdrop_import", mi.useFileScale && !mi.addCollider, $"{BkdFbx}: addCollider={mi.addCollider}, remaps {mats.Count}");

            // 3. renderer asset (clone of FavelaURP_Renderer + SSAO) and pipeline registration at index 1
            var r1 = AssetDatabase.LoadAssetAtPath<UniversalRendererData>(Renderer1);
            if (r1 == null)
            {
                if (!AssetDatabase.CopyAsset(Renderer0, Renderer1)) throw new Exception("renderer copy failed");
                r1 = AssetDatabase.LoadAssetAtPath<UniversalRendererData>(Renderer1);
                r1.name = "FavelaURP_Renderer_StageB1";
            }
            var ssao = r1.rendererFeatures.OfType<ScreenSpaceAmbientOcclusion>().FirstOrDefault();
            if (ssao == null)
            {
                ssao = ScriptableObject.CreateInstance<ScreenSpaceAmbientOcclusion>();
                ssao.name = "ScreenSpaceAmbientOcclusion";
                AssetDatabase.AddObjectToAsset(ssao, r1);
                AssetDatabase.TryGetGUIDAndLocalFileIdentifier(ssao, out string _, out long lid);
                var so = new SerializedObject(r1);
                var feats = so.FindProperty("m_RendererFeatures"); var map = so.FindProperty("m_RendererFeatureMap");
                feats.arraySize++; feats.GetArrayElementAtIndex(feats.arraySize - 1).objectReferenceValue = ssao;
                map.arraySize++; map.GetArrayElementAtIndex(map.arraySize - 1).longValue = lid;
                so.ApplyModifiedPropertiesWithoutUndo();
            }
            ssao.SetActive(true);
            var ss = new SerializedObject(ssao);
            void SetS(string p, Action<SerializedProperty> f) { var sp = ss.FindProperty("m_Settings." + p); if (sp == null) throw new Exception("SSAO setting not found: " + p); f(sp); }
            SetS("AOMethod", sp => sp.enumValueIndex = 0);          // Blue Noise
            SetS("Downsample", sp => sp.boolValue = false);
            SetS("AfterOpaque", sp => sp.boolValue = false);
            SetS("Source", sp => sp.enumValueIndex = 1);            // Depth Normals
            SetS("NormalSamples", sp => sp.enumValueIndex = 1);     // Medium
            SetS("Intensity", sp => sp.floatValue = 0.8f);
            SetS("DirectLightingStrength", sp => sp.floatValue = 0.12f);
            SetS("Radius", sp => sp.floatValue = 0.22f);
            SetS("Samples", sp => sp.enumValueIndex = 1);           // Medium
            SetS("BlurQuality", sp => sp.enumValueIndex = 0);       // High
            SetS("Falloff", sp => sp.floatValue = 70f);             // no AO on the distant backdrop
            ss.ApplyModifiedPropertiesWithoutUndo();
            EditorUtility.SetDirty(ssao); EditorUtility.SetDirty(r1);
            AssetDatabase.SaveAssets();

            var pa = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>(Pipeline);
            var ps = new SerializedObject(pa);
            var list = ps.FindProperty("m_RendererDataList");
            var r0 = AssetDatabase.LoadAssetAtPath<ScriptableRendererData>(Renderer0);
            if (list.arraySize < 1 || list.GetArrayElementAtIndex(0).objectReferenceValue != r0) throw new Exception("pipeline index 0 is not FavelaURP_Renderer");
            if (list.arraySize < 2) list.arraySize = 2;
            list.GetArrayElementAtIndex(1).objectReferenceValue = r1;
            ps.FindProperty("m_SoftShadowsSupported").boolValue = true;
            ps.FindProperty("m_SoftShadowQuality").intValue = 2;
            ps.FindProperty("m_ShadowDistance").floatValue = 110f;
            ps.FindProperty("m_RequireDepthTexture").boolValue = true;
            ps.ApplyModifiedPropertiesWithoutUndo();
            EditorUtility.SetDirty(pa); AssetDatabase.SaveAssets();
            C("pipeline", pa.rendererDataList.ToArray().Length == 2 && pa.rendererDataList[0] == r0 && pa.rendererDataList[1] == r1 && pa.supportsSoftShadows && Mathf.Approximately(pa.shadowDistance, 110f) && pa.supportsCameraDepthTexture,
              $"renderers [{string.Join(", ", pa.rendererDataList.ToArray().Select(r => r.name))}], default {ps.FindProperty("m_DefaultRendererIndex").intValue}, soft shadows, distance {pa.shadowDistance}, depth texture {pa.supportsCameraDepthTexture}");
            C("ssao_feature", r1.rendererFeatures.Count == 1 && ssao.isActive, $"{r1.name}: {string.Join(", ", r1.rendererFeatures.Select(f => f.GetType().Name + (f.isActive ? "(active)" : "")))}");

            // 4. PostFX profile
            var prof = AssetDatabase.LoadAssetAtPath<VolumeProfile>(PostFX1);
            if (prof == null) { prof = ScriptableObject.CreateInstance<VolumeProfile>(); AssetDatabase.CreateAsset(prof, PostFX1); }
            foreach (var c in prof.components.ToList()) { prof.components.Remove(c); UnityEngine.Object.DestroyImmediate(c, true); }
            var tm = prof.Add<Tonemapping>(true); tm.mode.Override(TonemappingMode.ACES);
            var ca = prof.Add<ColorAdjustments>(true);
            ca.postExposure.Override(0.22f); ca.contrast.Override(8f); ca.saturation.Override(4f); ca.colorFilter.Override(new Color(1.0f, 0.975f, 0.94f)); ca.hueShift.Override(0f);
            var st = prof.Add<SplitToning>(true);
            st.shadows.Override(new Color(0.42f, 0.48f, 0.58f)); st.highlights.Override(new Color(0.60f, 0.53f, 0.42f)); st.balance.Override(-12f);
            var wb = prof.Add<WhiteBalance>(true); wb.temperature.Override(4f); wb.tint.Override(0f);
            var bl = prof.Add<Bloom>(true); bl.threshold.Override(1.1f); bl.intensity.Override(0.12f); bl.scatter.Override(0.6f); bl.tint.Override(new Color(1f, 0.92f, 0.82f)); bl.highQualityFiltering.Override(true);
            var vg = prof.Add<Vignette>(true); vg.intensity.Override(0.16f); vg.smoothness.Override(0.45f); vg.color.Override(new Color(0.12f, 0.10f, 0.09f));
            foreach (var c in prof.components) { c.name = c.GetType().Name; c.hideFlags = HideFlags.HideInInspector | HideFlags.HideInHierarchy; AssetDatabase.AddObjectToAsset(c, prof); }
            EditorUtility.SetDirty(prof); AssetDatabase.SaveAssets();
            C("postfx_profile", prof.components.Count == 6, string.Join(", ", prof.components.Select(c => c.GetType().Name)));

            // 5. R8 scene = R7 copy (R7 opened read-only, never saved) + B1 changes
            if (!File.Exists(R8Scene)) { if (!AssetDatabase.CopyAsset(R7Scene, R8Scene)) throw new Exception("scene copy failed"); }
            else { File.Copy(R7Scene, R8Scene, true); AssetDatabase.ImportAsset(R8Scene, ImportAssetOptions.ForceUpdate); }   // keeps the R8 .meta GUID
            var scene = EditorSceneManager.OpenScene(R8Scene, OpenSceneMode.Single);

            var cam = GameObject.Find("Main Camera").GetComponent<Camera>();
            var acd = cam.GetComponent<UniversalAdditionalCameraData>();
            var aso = new SerializedObject(acd); aso.FindProperty("m_RendererIndex").intValue = 1; aso.ApplyModifiedPropertiesWithoutUndo();
            cam.farClipPlane = FarClip;

            var sun = GameObject.Find("SUN_Warm").GetComponent<Light>();
            sun.transform.rotation = SunRotation();
            sun.useColorTemperature = true; sun.colorTemperature = SunTempK; sun.color = SunFilter; sun.intensity = SunIntensity;
            sun.shadows = LightShadows.Soft; sun.shadowStrength = SunShadowStrength;

            RenderSettings.skybox = sky;
            RenderSettings.ambientMode = AmbientMode.Trilight;
            RenderSettings.ambientSkyColor = AmbSky; RenderSettings.ambientEquatorColor = AmbEquator; RenderSettings.ambientGroundColor = AmbGround;
            RenderSettings.ambientIntensity = 1f;
            RenderSettings.fog = true; RenderSettings.fogMode = FogMode.Exponential; RenderSettings.fogDensity = FogDensity; RenderSettings.fogColor = FogColor;
            RenderSettings.sun = sun;
            RenderSettings.defaultReflectionMode = DefaultReflectionMode.Skybox;

            var vol = GameObject.Find("PostFX_Global").GetComponent<Volume>();
            vol.sharedProfile = prof;

            var bkd = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(BkdFbx), scene);
            bkd.name = BkdRoot;
            bkd.transform.SetPositionAndRotation(Vector3.zero, bkd.transform.rotation);
            foreach (var col in bkd.GetComponentsInChildren<Collider>(true)) UnityEngine.Object.DestroyImmediate(col);
            foreach (var r in bkd.GetComponentsInChildren<MeshRenderer>(true))
            {
                r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = true;
                r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; r.allowOcclusionWhenDynamic = true;
                GameObjectUtility.SetStaticEditorFlags(r.gameObject, StaticEditorFlags.BatchingStatic);
            }
            GameObjectUtility.SetStaticEditorFlags(bkd, StaticEditorFlags.BatchingStatic);

            EditorSceneManager.MarkSceneDirty(scene);
            EditorSceneManager.SaveScene(scene, R8Scene);
            AssetDatabase.SaveAssets();
            C("r8_scene", File.Exists(R8Scene) && AssetDatabase.AssetPathToGUID(R8Scene) != AssetDatabase.AssetPathToGUID(R7Scene), $"{R8Scene} GUID {AssetDatabase.AssetPathToGUID(R8Scene)}");
            C("r7_scene_untouched", Hash128.Compute(File.ReadAllBytes(R7Scene)).ToString() == r7Hash, r7Hash);
            int cols = bkd.GetComponentsInChildren<Collider>(true).Length;
            int tris = bkd.GetComponentsInChildren<MeshFilter>(true).Sum(f => f.sharedMesh.triangles.Length / 3);
            C("backdrop_instance", cols == 0 && tris <= 25000, $"{bkd.transform.childCount} objects, {tris} triangles, {cols} colliders, shadows off");
            rep.notes.Add($"sun: elevation {SunElevation} azimuth {SunAzimuth} temp {SunTempK} K intensity {SunIntensity} shadow strength {SunShadowStrength}; fog exp {FogDensity}");
            rep.passed = rep.checks.All(c => c.pass);
            code = rep.passed ? 0 : 2;
        }
        catch (Exception e) { rep.checks.Add(new Check { name = "exception", pass = false, detail = e.ToString() }); Debug.LogError(e); }
        File.WriteAllText(Arg("-b1Report", Path.Combine(ProjectDir(), "B1BuildReport.json")), JsonUtility.ToJson(rep, true));
        Debug.Log($"B1_BUILD passed={rep.passed} checks={rep.checks.Count(c => c.pass)}/{rep.checks.Count}");
        EditorApplication.Exit(code);
    }

    static Quaternion SunRotation()
    {
        // direction TO the sun in Blender plan coords, then light travel direction, then Blender -> Unity (x -> -x, y -> -z, z -> y)
        float el = SunElevation * Mathf.Deg2Rad, az = SunAzimuth * Mathf.Deg2Rad;
        var toSunB = new Vector3(Mathf.Sin(az) * Mathf.Cos(el), Mathf.Cos(az) * Mathf.Cos(el), Mathf.Sin(el));
        var travelB = -toSunB;
        var travelU = new Vector3(-travelB.x, travelB.z, -travelB.y);
        return Quaternion.LookRotation(travelU, Vector3.up);
    }

    [Serializable] class BkdMat { public string name, colorHex, texture; public float smoothness; }
    [Serializable] class BkdData { public string version, fbx; public BkdMat[] materials; }

    static string ProjectDir() => Directory.GetParent(Application.dataPath).FullName;
    static string Arg(string name, string def)
    {
        var a = Environment.GetCommandLineArgs(); int i = Array.IndexOf(a, name);
        return i >= 0 && i + 1 < a.Length ? a[i + 1] : def;
    }

    // ======================================================================================== VERIFY
    [Serializable] class VReport
    {
        public bool passed; public List<Check> checks = new List<Check>(); public List<string> guids = new List<string>();
        public List<string> expectedDifferences = new List<string>(); public List<string> unexpectedDifferences = new List<string>(); public List<string> metrics = new List<string>();
    }

    static readonly string[] AllowedChanged = {
        "Main Camera|UniversalAdditionalCameraData|m_RendererIndex", "Main Camera|Camera|far clip plane",
        "SUN_Warm|Transform|m_LocalRotation", "SUN_Warm|Light|m_Color", "SUN_Warm|Light|m_Intensity", "SUN_Warm|Light|m_ColorTemperature",
        "SUN_Warm|Light|m_Shadows.m_Strength", "PostFX_Global|Volume|sharedProfile",
    };

    public static void Verify()
    {
        var rep = new VReport();
        void C(string n, bool p, string d) { rep.checks.Add(new Check { name = n, pass = p, detail = d }); }
        int code = 2;
        try
        {
            var src = EditorSceneManager.OpenScene(R7Scene, OpenSceneMode.Single);
            var fpSrc = Fingerprint(src);
            var srcRS = RenderSettingsSig();
            var dst = EditorSceneManager.OpenScene(R8Scene, OpenSceneMode.Single);
            var fpDst = Fingerprint(dst);
            foreach (var k in fpSrc.Keys.Union(fpDst.Keys).OrderBy(x => x))
            {
                fpSrc.TryGetValue(k, out var a); fpDst.TryGetValue(k, out var b);
                if (a == b) continue;
                string line = a == null ? $"ADDED {k} = {Trim(b)}" : b == null ? $"REMOVED {k} = {Trim(a)}" : $"CHANGED {k}: {Trim(a)} -> {Trim(b)}";
                bool expected = (a == null && (k.StartsWith(BkdRoot + "|") || k.StartsWith(BkdRoot + "/") || k.StartsWith(FillPrefix))) ||
                                (a != null && b != null && (AllowedChanged.Contains(k) || AllowedChanged.Any(p => k.StartsWith(p + "."))));   // m_Color.r/g/b, m_LocalRotation.x/...
                (expected ? rep.expectedDifferences : rep.unexpectedDifferences).Add(line);
            }
            int addedBkd = rep.expectedDifferences.Count(l => l.StartsWith("ADDED " + BkdRoot));
            int changed = rep.expectedDifferences.Count(l => l.StartsWith("CHANGED"));
            C("parity vs R7_StageAFinal: no differences outside StageB1_Backdrop + the allow-listed camera / sun / PostFX properties",
              rep.unexpectedDifferences.Count == 0 && addedBkd > 0, $"{fpSrc.Count} R7 properties, {fpDst.Count} R8; {rep.expectedDifferences.Count} expected ({addedBkd} backdrop, {changed} allow-listed changes), {rep.unexpectedDifferences.Count} unexpected");
            var r7Root = GameObject.Find(R7Root);
            int r7Objs = r7Root.GetComponentsInChildren<Transform>(true).Length;
            C("R7 environment root preserved (every transform, mesh, material, collider identical by fingerprint)", r7Root != null && !rep.unexpectedDifferences.Any(l => l.Contains(R7Root)), $"{r7Objs} transforms under {R7Root}");
            int missing = 0;
            foreach (var go in dst.GetRootGameObjects()) foreach (var t in go.GetComponentsInChildren<Transform>(true)) missing += GameObjectUtility.GetMonoBehavioursWithMissingScriptCount(t.gameObject);
            C("missing scripts in R8", missing == 0, missing.ToString());

            var pc = UnityEngine.Object.FindFirstObjectByType<Favela.PlayableController>();
            var cc = pc.GetComponent<CharacterController>();
            bool ccOk = Mathf.Approximately(cc.height, 1.8f) && Mathf.Approximately(cc.radius, 0.3f) && cc.center == new Vector3(0f, 0.9f, 0f) &&
                        Mathf.Approximately(cc.skinWidth, 0.02f) && Mathf.Approximately(cc.stepOffset, 0.3f) && Mathf.Approximately(cc.slopeLimit, 50f);
            C("CharacterController 1.80/0.30/(0,0.90,0)/0.02/step 0.30/slope 50", ccOk, $"h={cc.height} r={cc.radius} c={cc.center} skin={cc.skinWidth} step={cc.stepOffset} slope={cc.slopeLimit}");
            C("3 DoorLeaf references intact", pc.doors.Length == 3 && pc.doors.All(d => d != null) && UnityEngine.Object.FindObjectsByType<Favela.DoorLeaf>(FindObjectsSortMode.None).Length == 3,
              string.Join(", ", pc.doors.Select(d => d == null ? "null" : d.name)));
            C("HybridCameraV2 present and targeting the player", pc.cameraRig is Favela.HybridCameraV2 && pc.cameraRig.target == pc.transform && pc.cameraRig.enabled, pc.cameraRig?.GetType().FullName);
            var mann = pc.transform.Find("PlayerMannequin_180cm");
            C("PlayerMannequin_180cm prefab instance, no overrides, no colliders, 27 matte gray renderers", mann != null && PrefabUtility.IsAnyPrefabInstanceRoot(mann.gameObject) &&
              AssetDatabase.GetAssetPath(PrefabUtility.GetCorrespondingObjectFromSource(mann.gameObject)) == PrefabPath && PrefabUtility.GetObjectOverrides(mann.gameObject).Count == 0 &&
              mann.GetComponentsInChildren<Collider>(true).Length == 0 && mann.GetComponentsInChildren<MeshRenderer>(true).Length == 27 &&
              mann.GetComponentsInChildren<MeshRenderer>(true).All(r => r.sharedMaterial == AssetDatabase.LoadAssetAtPath<Material>(MannMat)), PrefabPath);
            var spawnSrc = fpSrc.Where(kv => kv.Key.StartsWith("Player|Transform|")).OrderBy(kv => kv.Key).Select(kv => kv.Value);
            var spawnDst = fpDst.Where(kv => kv.Key.StartsWith("Player|Transform|")).OrderBy(kv => kv.Key).Select(kv => kv.Value);
            C("spawn (Player transform) identical to R7", spawnSrc.SequenceEqual(spawnDst), pc.transform.position.ToString("F3"));

            // backdrop
            var bkd = GameObject.Find(BkdRoot);
            var bcols = bkd.GetComponentsInChildren<Collider>(true);
            C("StageB1_Backdrop has 0 colliders (any type, active or not)", bkd != null && bcols.Length == 0, $"{bcols.Length} colliders");
            var brs = bkd.GetComponentsInChildren<MeshRenderer>(true);
            var bmfs = bkd.GetComponentsInChildren<MeshFilter>(true);
            int tris = bmfs.Sum(f => f.sharedMesh.triangles.Length / 3);
            C("backdrop triangles <= 25000", tris <= 25000, $"{tris} triangles, {bmfs.Length} meshes: {string.Join(", ", bmfs.Select(f => $"{f.name} {f.sharedMesh.triangles.Length / 3}"))}");
            C("backdrop renderers cast no shadows", brs.All(r => r.shadowCastingMode == ShadowCastingMode.Off), $"{brs.Length} renderers");
            var bmats = brs.SelectMany(r => r.sharedMaterials).Distinct().ToList();
            C("backdrop materials are the dedicated StageB1 materials", bmats.All(m => m != null && AssetDatabase.GetAssetPath(m).StartsWith(MatDir + "/M_BKD_")), string.Join(", ", bmats.Select(m => m == null ? "null" : m.name).OrderBy(x => x)));
            // keep-out in Unity space: Blender XY bbox [-0.496, 60.245] x [0, 60.234] -> Unity x in [-60.245, 0.496], z in [-60.234, 0]
            int inside = 0; float minGap = 1e9f;
            foreach (var f in bmfs)
            {
                var m = f.transform.localToWorldMatrix;
                foreach (var v in f.sharedMesh.vertices)
                {
                    var w = m.MultiplyPoint3x4(v);
                    float bx = -w.x, by = -w.z;
                    float dx = Mathf.Max(-0.496f - bx, 0f, bx - 60.245f), dy = Mathf.Max(0f - by, 0f, by - 60.234f);
                    float g = Mathf.Sqrt(dx * dx + dy * dy); minGap = Mathf.Min(minGap, g); if (g <= 0f) inside++;
                }
            }
            C("0 backdrop vertices inside the playable 60 x 60 m footprint (R7 XY bounds incl. retaining rails)", inside == 0, $"{inside} inside; minimum horizontal gap {minGap:0.000} m");
            rep.metrics.Add($"backdrop triangles {tris}; renderers {brs.Length}; materials {bmats.Count}");

            // camera / renderer / SSAO
            var cam = GameObject.Find("Main Camera").GetComponent<Camera>();
            var acd = cam.GetComponent<UniversalAdditionalCameraData>();
            int ri = new SerializedObject(acd).FindProperty("m_RendererIndex").intValue;
            var pa = (UniversalRenderPipelineAsset)GraphicsSettings.defaultRenderPipeline;
            var qpa = QualitySettings.renderPipeline as UniversalRenderPipelineAsset;
            var active = qpa != null ? qpa : pa;
            var rd = active.rendererDataList.ToArray();
            var ssao = rd.Length > 1 ? rd[1].rendererFeatures.OfType<ScreenSpaceAmbientOcclusion>().FirstOrDefault() : null;
            C("Main Camera m_RendererIndex == 1 -> FavelaURP_Renderer_StageB1 with active ScreenSpaceAmbientOcclusion", ri == 1 && rd.Length > 1 && AssetDatabase.GetAssetPath(rd[1]) == Renderer1 && ssao != null && ssao.isActive,
              $"index {ri}; active pipeline {AssetDatabase.GetAssetPath(active)}; renderers [{string.Join(", ", rd.Select(AssetDatabase.GetAssetPath))}]; SSAO {(ssao != null && ssao.isActive ? "active" : "missing")}");
            C("pipeline index 0 still FavelaURP_Renderer (R1-R7 unchanged default)", rd.Length > 0 && AssetDatabase.GetAssetPath(rd[0]) == Renderer0 && new SerializedObject(active).FindProperty("m_DefaultRendererIndex").intValue == 0, AssetDatabase.GetAssetPath(rd[0]));
            C("pipeline soft shadows, shadow distance 110, depth texture", active.supportsSoftShadows && Mathf.Approximately(active.shadowDistance, 110f) && active.supportsCameraDepthTexture,
              $"soft {active.supportsSoftShadows} quality {new SerializedObject(active).FindProperty("m_SoftShadowQuality").intValue} distance {active.shadowDistance} depth {active.supportsCameraDepthTexture}");
            if (ssao != null)
            {
                var so = new SerializedObject(ssao);
                rep.metrics.Add("SSAO: " + string.Join(", ", new[] { "AOMethod", "Source", "NormalSamples", "Intensity", "DirectLightingStrength", "Radius", "Samples", "BlurQuality", "Falloff", "Downsample", "AfterOpaque" }
                    .Select(p => { var sp = so.FindProperty("m_Settings." + p); return $"{p}={(sp.propertyType == SerializedPropertyType.Enum ? sp.enumNames[sp.enumValueIndex] : sp.propertyType == SerializedPropertyType.Boolean ? sp.boolValue.ToString() : sp.floatValue.ToString("0.###"))}"; })));
            }
            C("Main Camera far clip extended for the backdrop", Mathf.Approximately(cam.farClipPlane, FarClip), $"near {cam.nearClipPlane} far {cam.farClipPlane}");

            // sky / lighting / postfx
            var rs = RenderSettingsSig();
            C("RenderSettings: M_Sky_RioLateAfternoon (Skybox/Procedural), Trilight ambient, exponential haze, sun = SUN_Warm",
              RenderSettings.skybox != null && AssetDatabase.GetAssetPath(RenderSettings.skybox) == SkyMat && RenderSettings.skybox.shader.name == "Skybox/Procedural" &&
              RenderSettings.ambientMode == AmbientMode.Trilight && RenderSettings.fog && RenderSettings.sun != null && RenderSettings.sun.name == "SUN_Warm", rs);
            rep.metrics.Add("R7 RenderSettings: " + srcRS);
            var sun = RenderSettings.sun;
            var fwdU = sun.transform.forward; var toSunB = new Vector3(fwdU.x, fwdU.z, -fwdU.y);   // travel U->B (-x,-z,y), negated = direction to the sun
            float el = Mathf.Asin(toSunB.z) * Mathf.Rad2Deg, az = (Mathf.Atan2(toSunB.x, toSunB.y) * Mathf.Rad2Deg + 360f) % 360f;
            C("SUN_Warm 16:00-16:30 late afternoon: elevation 22-26 deg, 4300-4800 K, soft shadows", el >= 22f && el <= 26f && sun.colorTemperature >= 4300f && sun.colorTemperature <= 4800f && sun.shadows == LightShadows.Soft,
              $"elevation {el:0.0} azimuth {az:0.0} (clockwise from Blender +Y uphill), {sun.colorTemperature} K, intensity {sun.intensity}, shadow strength {sun.shadowStrength}");
            var vol = GameObject.Find("PostFX_Global").GetComponent<Volume>();
            var prof = vol.sharedProfile;
            bool tmOk = prof.TryGet<Tonemapping>(out var tm) && tm.active && tm.mode.overrideState && tm.mode.value == TonemappingMode.ACES;
            bool blOk = prof.TryGet<Bloom>(out var bl) && bl.threshold.value >= 1.05f && bl.intensity.value <= 0.15f;
            bool vgOk = prof.TryGet<Vignette>(out var vg) && vg.intensity.value <= 0.18f;
            bool stOk = prof.TryGet<SplitToning>(out var st) && st.active; bool caOk = prof.TryGet<ColorAdjustments>(out var ca) && ca.active;
            C("PostFX_Global -> FavelaPostFX_StageB1: ACES, ColorAdjustments, SplitToning, Bloom (thr >= 1.05, int <= 0.15), Vignette <= 0.18",
              AssetDatabase.GetAssetPath(prof) == PostFX1 && tmOk && blOk && vgOk && stOk && caOk,
              $"{AssetDatabase.GetAssetPath(prof)}: {string.Join(", ", prof.components.Select(c => c.GetType().Name))}; bloom {bl?.threshold.value}/{bl?.intensity.value}; vignette {vg?.intensity.value}; " +
              $"CA exposure {ca?.postExposure.value} contrast {ca?.contrast.value} sat {ca?.saturation.value}");
            var p0 = AssetDatabase.LoadAssetAtPath<VolumeProfile>(PostFX0);
            C("FavelaPostFX.asset untouched (Tonemapping only)", p0 != null && p0.components.Count == 1 && p0.components[0] is Tonemapping, string.Join(", ", p0.components.Select(c => c.GetType().Name)));
            var fills = dst.GetRootGameObjects().Where(g => g.name.StartsWith(FillPrefix)).ToList();
            C("interior fill lights (if any) are non-shadow-casting", fills.All(g => g.GetComponent<Light>().shadows == LightShadows.None), $"{fills.Count} fill lights");
            foreach (var p in new[] { R7Scene, R8Scene, R7Fbx, BkdFbx, Renderer0, Renderer1, PostFX0, PostFX1, SkyMat, Pipeline }) rep.guids.Add($"{p} {AssetDatabase.AssetPathToGUID(p)}");
            rep.passed = rep.checks.All(c => c.pass);
            code = rep.passed ? 0 : 2;
        }
        catch (Exception e) { rep.checks.Add(new Check { name = "exception", pass = false, detail = e.ToString() }); }
        File.WriteAllText(Arg("-b1Report", Path.Combine(ProjectDir(), "B1VerifyReport.json")), JsonUtility.ToJson(rep, true));
        Debug.Log($"B1_VERIFY passed={rep.passed} checks={rep.checks.Count(c => c.pass)}/{rep.checks.Count} unexpected={rep.unexpectedDifferences.Count}");
        EditorApplication.Exit(code);
    }

    static string RenderSettingsSig() =>
        $"skybox={(RenderSettings.skybox ? RenderSettings.skybox.name : "none")} ambient={RenderSettings.ambientMode} sky={RenderSettings.ambientSkyColor} eq={RenderSettings.ambientEquatorColor} " +
        $"ground={RenderSettings.ambientGroundColor} fog={RenderSettings.fog}/{RenderSettings.fogMode}/{RenderSettings.fogDensity}/{RenderSettings.fogColor} sun={(RenderSettings.sun ? RenderSettings.sun.name : "none")}";

    static string Trim(string s) => s.Length > 160 ? s.Substring(0, 160) + "..." : s;

    // ---------------- fingerprint (unchanged from FavelaR7StageAFinalVerify.cs, FBX statistics removed)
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

    static Dictionary<string, string> Fingerprint(Scene scene)
    {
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
                    var so = new SerializedObject(comp);
                    var it = so.GetIterator();
                    bool enter = true;
                    while (it.Next(enter))
                    {
                        enter = true;
                        string v;
                        switch (it.propertyType)
                        {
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
        return d;
    }

    // ======================================================================================== ROUTE TEST
    public static void RouteTest()
    {
        EditorSceneManager.OpenScene(R8Scene, OpenSceneMode.Single);
        EditorApplication.EnterPlaymode();   // PlayableSelfTestCompV2R1Bootstrap (-favelaCompV2R1SelfTest) runs the 39-check route and exits
    }

    // ======================================================================================== CAPTURE
    // pose: eye / target in Blender plan coords; z < -100 means "ground + |z + 1000|" (ground = physics ray cast on the R7 colliders, identical in R7 and R8)
    struct Pose { public string n; public Vector3 eye, tgt; public Vector3 player; public Vector2 face; public float fov; }
    static Pose P(string n, float ex, float ey, float ez, float tx, float ty, float tz, float px = float.NaN, float py = 0, float fx = 0, float fy = 0, float fov = 60f)
        => new Pose { n = n, eye = new Vector3(ex, ey, ez), tgt = new Vector3(tx, ty, tz), player = new Vector3(px, py, 0), face = new Vector2(fx, fy), fov = fov };
    const float G = -1000f;   // ground-relative marker: G + h (ground under that point)
    const float GP = -3000f;  // player-ground-relative marker: GP + h (ground under the pose's player)
    static float playerGround;

    static readonly Pose[] Poses = {
        P("C01_rua_principal_wide", 6.0f, 10.9f, G + 1.75f, 44.0f, 13.0f, G + 3.2f, 10.5f, 11.2f, 1f, 0.1f),
        P("C02_plaza_uphill_vista", 35.5f, 27.0f, G + 1.75f, 30.0f, 62.0f, 20.0f, 34.3f, 29.0f, -0.2f, 1f),
        P("C03_alley_ssao_detail", 31.3f, 17.9f, G + 1.65f, 31.0f, 27.0f, G + 0.6f, float.NaN),
        P("C04_f02_rua_s6_balcony", 61.6f, 28.1f, GP + 0.75f, 49.0f, 29.6f, GP + 4.6f, 58.70f, 28.53f, -2.85f, 0.36f),   // P09 player pose; camera ~3 m behind, looking up ~14 deg
        P("C05_mercadinho_interior", 47.5f, 17.1f, 2.6f, 40.5f, 15.0f, 1.7f, 44.4f, 17.05f, -1f, -0.2f, 68f),
        P("C06_home_v10_interior", 23.25f, 18.25f, 4.05f, 29.3f, 24.3f, 3.0f, 26.2f, 21.4f, -1f, -1f, 68f),
        P("C07_south_downhill_vista", 27.0f, 12.0f, G + 2.1f, 27.0f, -150.0f, -32.0f, 27.0f, 9.6f, 0f, -1f),
        P("C08_aerial_360_context", -45.0f, -55.0f, 85.0f, 32.0f, 35.0f, 6.0f, float.NaN),
    };

    static Vector3 U(Vector3 b) => new Vector3(-b.x, b.z, -b.y);
    static float Ground(float bx, float by)
    {
        var hits = Physics.RaycastAll(new Vector3(-bx, 200f, -by), Vector3.down, 400f, ~0, QueryTriggerInteraction.Ignore)
            .Where(h => h.collider.GetComponentInParent<Favela.PlayableController>() == null).OrderBy(h => h.distance).ToList();
        return hits.Count > 0 ? hits[0].point.y : 0f;
    }
    static Vector3 Resolve(Vector3 b) => b.z < -2500f ? new Vector3(b.x, b.y, playerGround + (b.z - GP)) : b.z < -100f ? new Vector3(b.x, b.y, Ground(b.x, b.y) + (b.z - G)) : b;

    public static void Capture()
    {
        string scenePath = Arg("-b1Scene", R8Scene), outDir = Arg("-b1CaptureDir", Path.Combine(ProjectDir(), "B1Captures")), tag = Arg("-b1Tag", "R8");
        string only = Arg("-b1Only", "");
        Directory.CreateDirectory(outDir);
        var log = new List<string>();
        int code = 0;
        try
        {
            EditorSceneManager.OpenScene(scenePath, OpenSceneMode.Single);
            Physics.SyncTransforms();
            var cam = GameObject.Find("Main Camera").GetComponent<Camera>();
            foreach (var mb in cam.GetComponents<MonoBehaviour>()) if (!(mb is UniversalAdditionalCameraData)) mb.enabled = false;   // scene not saved
            var pc = UnityEngine.Object.FindFirstObjectByType<Favela.PlayableController>();
            var player = pc.transform;
            var spawn = player.position; var spawnRot = player.rotation;
            const int w = 1280, h = 720;
            foreach (var p in Poses)
            {
                if (only.Length > 0 && !only.Split(',').Contains(p.n.Substring(0, 3))) continue;
                if (!float.IsNaN(p.player.x))
                {
                    float gy = Ground(p.player.x, p.player.y); playerGround = gy;
                    player.position = new Vector3(-p.player.x, gy + 0.001f, -p.player.y);
                    player.rotation = Quaternion.LookRotation(new Vector3(-p.face.x, 0f, -p.face.y), Vector3.up);
                }
                else { player.position = spawn; player.rotation = spawnRot; }
                Vector3 eye = U(Resolve(p.eye)), tgt = U(Resolve(p.tgt));
                cam.transform.SetPositionAndRotation(eye, Quaternion.LookRotation(tgt - eye, Vector3.up));
                cam.fieldOfView = p.fov;
                var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 };
                rt.Create();
                var sw = new Stopwatch();
                int passes = 6;
                for (int pass = 0; pass < passes; pass++)
                {
                    if (pass == 2) sw.Start();
                    var req = new RenderPipeline.StandardRequest { destination = rt };
                    if (RenderPipeline.SupportsRenderRequest(cam, req)) RenderPipeline.SubmitRenderRequest(cam, req);
                    else { cam.targetTexture = rt; cam.Render(); cam.targetTexture = null; }
                }
                GL.Flush();
                var prev = RenderTexture.active; RenderTexture.active = rt;
                var tex = new Texture2D(w, h, TextureFormat.RGB24, false);
                tex.ReadPixels(new Rect(0, 0, w, h), 0, 0); tex.Apply(); RenderTexture.active = prev;
                sw.Stop();
                File.WriteAllBytes(Path.Combine(outDir, $"{p.n}__{tag}.jpg"), tex.EncodeToJPG(82));
                // luminance stats (clipping / crushed blacks)
                var px = tex.GetPixels32(); int clip = 0, black = 0; double sum = 0;
                foreach (var c in px) { float l = (0.2126f * c.r + 0.7152f * c.g + 0.0722f * c.b); sum += l; if (l >= 254f) clip++; if (l <= 6f) black++; }
                log.Add($"{p.n} {tag}: eye B({Resolve(p.eye).x:0.00},{Resolve(p.eye).y:0.00},{Resolve(p.eye).z:0.00}) target B({Resolve(p.tgt).x:0.00},{Resolve(p.tgt).y:0.00},{Resolve(p.tgt).z:0.00}) fov {p.fov} far {cam.farClipPlane}; " +
                        $"mean luma {sum / px.Length:0.0}, clipped {100.0 * clip / px.Length:0.00}%, crushed {100.0 * black / px.Length:0.00}%, editor render {sw.Elapsed.TotalMilliseconds / (passes - 2):0.0} ms/frame (batchmode, CPU wall, incl. readback)");
                rt.Release(); UnityEngine.Object.DestroyImmediate(rt); UnityEngine.Object.DestroyImmediate(tex);
            }
        }
        catch (Exception e) { log.Add("EXCEPTION " + e); code = 2; }
        File.WriteAllLines(Path.Combine(outDir, $"capture_log_{tag}.txt"), log);
        Debug.Log($"B1_CAPTURE_DONE tag={tag} shots={log.Count} code={code}");
        EditorApplication.Exit(code);
    }
}
