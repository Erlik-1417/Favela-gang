// A-STAGEB-TERRAIN-01 task helper. Installed ONLY in the disposable Unity copy (Assets/StageB3Terrain01/Editor/), never in the repository project.
//   Build:     configures Stage B3 texture importers (T_B3_TerrainSplatMap linear uncompressed RGBA32 Clamp Bilinear >=1024, no alpha-from-grayscale;
//              foliage/grass sRGB), imports FavelaTerrainSplatLit.shader and favela_stageb3_foliage_r1.fbx (0 colliders), creates Assets/Favela/Materials/StageB3/,
//              and builds FavelaCompositionV2IntegratedR10_TerrainB3.unity = byte copy of protected R9_MatB2 whose ONLY edits are:
//                (1) the 5 ground slots of TERRAIN_District_Zones -> M_B3_Terrain_Splat (BO_Wall_Concrete stays M_B2_WallConcrete),
//                (2) PROP_Plaza_TreeBench's old low-poly sphere slot (M_B2_TreeLeaf) -> M_B3_PlazaTree_OldCanopyMask (trunk/bench/collider untouched),
//                (3) visual-only StageB3_Foliage root (0 colliders; Capim Cast Shadows Off; larger families Cast Shadows On).
//   Verify:    StageB3Verify — shader compile / 4 passes / keywords / SRP Batcher code 0, splat texture import assertions, URP/Lit foliage material policy,
//              exact R9 vs R10 structural parity fingerprint, 2,000-point Unity CPU splat-orientation proof + 4 named landmarks, full-pitch (0..55 deg)
//              HybridCameraV2 Plaza canopy orbit probe (36 yaws x 5 pitches x standing/running x 6 Plaza/bench spots), renderer/foliage/gameplay parity, hashes.
//   RouteTest: opens R10 and enters Play Mode with -favelaCompV2R1SelfTest (39 checks); [InitializeOnLoad] monitors every frame for camera-in-foliage
//              (exact triangle distance) and scene runtime errors, flushing -b3FoliageProbe JSON cleanly before exit.
//   Capture:   matched R9 vs R10 edit-mode renders for C01/C02/C04/C07/C08/C09/C10 (exact Stage B2 poses) + fixed numeric C12_smooth_road_edge_closeup,
//              matched top-down orthographic C12_ortho_road_edge_roi, and C13_foliage_and_plaza_tree.
//   Diag:      on R10, renders C01/C02/C12 with SSAO / SunShadows / Fog toggled IN MEMORY ONLY (never saved) masked to Favela/TerrainSplatLit pixels.
//   Unity.exe -batchmode -projectPath <copy> -executeMethod FavelaStageB3Terrain.<Build|Verify|RouteTest|Capture|Diag> ... -logFile <log>
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Reflection;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;
using Debug = UnityEngine.Debug;

[InitializeOnLoad]
public static class FavelaStageB3Terrain
{
    const string Root = "Assets/Favela";
    const string R9Scene = Root + "/Scenes/FavelaCompositionV2IntegratedR9_MatB2.unity";
    const string R10Scene = Root + "/Scenes/FavelaCompositionV2IntegratedR10_TerrainB3.unity";
    const string ShaderPath = Root + "/Shaders/FavelaTerrainSplatLit.shader";
    const string ShaderName = "Favela/TerrainSplatLit";
    const string TriShaderPath = Root + "/Shaders/FavelaTriplanarLit.shader";
    const string B2MatDir = Root + "/Materials/StageB2";
    const string B3MatDir = Root + "/Materials/StageB3";
    const string TexDir = Root + "/Textures";
    const string B2TexDir = Root + "/Textures/StageB2";
    const string B3TexDir = Root + "/Textures/StageB3";
    const string SplatTexPath = B3TexDir + "/T_B3_TerrainSplatMap.png";
    const string GrassTexPath = B3TexDir + "/T_B3_GrassGround_BaseColor.png";
    const string BananaTexPath = B3TexDir + "/T_B3_Leaf_Banana.png";
    const string AtlasTexPath = B3TexDir + "/T_B3_Foliage_Atlas.png";
    const string FolDir = Root + "/Models/StageB3Foliage";
    const string FolFbx = FolDir + "/favela_stageb3_foliage_r1.fbx";
    const string FolJson = FolDir + "/favela_stageb3_foliage_r1.json";
    const string FolRoot = "StageB3_Foliage";
    const string BkdRoot = "StageB1_Backdrop";
    const string PrefabPath = Root + "/Prefabs/PlayerMannequin_180cm.prefab";
    const string MannMat = Root + "/Materials/M_Mannequin_MatteGray.mat";
    const string Renderer1 = Root + "/Settings/FavelaURP_Renderer_StageB1.asset";
    const string PostFX1 = Root + "/Settings/FavelaPostFX_StageB1.asset";
    const string SkyMat = Root + "/Materials/StageB1/M_Sky_RioLateAfternoon.mat";
    const string TerrainName = "TERRAIN_District_Zones";
    const string PlazaTreeName = "PROP_Plaza_TreeBench";
    const string SplatMatName = "M_B3_Terrain_Splat";
    const string HideSphereMatName = "M_B3_PlazaTree_OldCanopyMask";

    static readonly string[] TerrainGroundB2Names = { "M_B2_Ground_Dirt", "M_B2_Sidewalk", "M_B2_Road_Asphalt", "M_B2_Path", "M_B2_Largo" };
    const string TerrainWallB2Name = "M_B2_WallConcrete";
    const string PlazaLeafB2Name = "M_B2_TreeLeaf";
    static readonly string[] FolMatNames = {
        "M_B3_Foliage_Banana", "M_B3_Foliage_BananaStem", "M_B3_Foliage_Atlas",
        "M_B3_Foliage_Grass", "M_B3_Foliage_GrassDry", "M_B3_Foliage_Wood"
    };

    // ======================================================================================== PLAY MODE FOLIAGE PROBE (survives domain reload)
    [Serializable] class RouteFoliageProbe
    {
        public bool passed;
        public int framesSampled, cameraInsideFoliageFrames, cameraViewThroughFoliageFrames, sceneRuntimeErrors, ignoredSearchErrors;
        public float minCameraToFoliageDistM = 999f;
        public string firstFoliageViolation = "", firstRuntimeError = "";
        public List<string> runtimeErrorLines = new List<string>();
        public List<string> notes = new List<string>();
    }
    struct FolMeshCache { public string name; public Bounds worldBounds; public Matrix4x4 l2w; public Vector3[] worldVerts; public int[] tris; }
    static bool probeActive, probeFlushed;
    static string probeOutPath;
    static RouteFoliageProbe probeData;
    static List<FolMeshCache> probeMeshes;
    static Transform probeCamT, probePlayerT;
    static float probePivotH = 1.5f;

    static FavelaStageB3Terrain()
    {
        if (Array.IndexOf(Environment.GetCommandLineArgs(), "-b3FoliageProbe") >= 0)
        {
            probeOutPath = Arg("-b3FoliageProbe", Path.Combine(ProjectDir(), "B3RouteFoliageProbe.json"));
            probeData = new RouteFoliageProbe();
            probeActive = true;
            probeFlushed = false;
            EditorApplication.update += ProbeUpdate;
            Application.logMessageReceived += ProbeLog;
            EditorApplication.quitting += FlushProbe;
        }
    }

    static void ProbeLog(string condition, string stackTrace, LogType type)
    {
        if (!probeActive || probeData == null) return;
        if (type == LogType.Error || type == LogType.Exception || type == LogType.Assert)
        {
            bool isSearchStartup = condition.Contains("ArgumentOutOfRangeException") && (stackTrace.Contains("UnityEditor.Search") || condition.Contains("SearchDatabase"));
            if (isSearchStartup) { probeData.ignoredSearchErrors++; }
            else
            {
                probeData.sceneRuntimeErrors++;
                string entry = $"{type}: {condition}";
                if (string.IsNullOrEmpty(probeData.firstRuntimeError)) probeData.firstRuntimeError = entry;
                if (probeData.runtimeErrorLines.Count < 10) probeData.runtimeErrorLines.Add(entry);
            }
        }
        if (condition != null && condition.Contains("FAVELA_COMPV2_R1_PLAY")) FlushProbe();
    }

    static List<FolMeshCache> BuildFolMeshCache(GameObject root)
    {
        var list = new List<FolMeshCache>();
        if (root == null) return list;
        foreach (var mf in root.GetComponentsInChildren<MeshFilter>(true))
        {
            var r = mf.GetComponent<Renderer>();
            if (mf.sharedMesh == null || r == null || !r.enabled) continue;
            var m = mf.sharedMesh;
            var l2w = mf.transform.localToWorldMatrix;
            var vs = m.vertices;
            var wv = new Vector3[vs.Length];
            for (int i = 0; i < vs.Length; i++) wv[i] = l2w.MultiplyPoint3x4(vs[i]);
            list.Add(new FolMeshCache { name = mf.name, worldBounds = r.bounds, l2w = l2w, worldVerts = wv, tris = m.triangles });
        }
        return list;
    }

    static void ProbeUpdate()
    {
        if (!probeActive || !EditorApplication.isPlaying) return;
        if (probeMeshes == null)
        {
            var fol = GameObject.Find(FolRoot);
            var camGo = GameObject.Find("Main Camera");
            var pc = UnityEngine.Object.FindFirstObjectByType<Favela.PlayableController>();
            if (fol == null || camGo == null || pc == null) return;
            probeMeshes = BuildFolMeshCache(fol);
            probeCamT = camGo.transform;
            probePlayerT = pc.transform;
            if (pc.cameraRig != null) probePivotH = pc.cameraRig.pivotHeight;
        }
        if (probeCamT == null || probePlayerT == null) return;
        probeData.framesSampled++;
        Vector3 cp = probeCamT.position;
        Vector3 piv = probePlayerT.position + Vector3.up * probePivotH;
        const float camRad = 0.15f;
        bool inside = false, blocked = false;
        string hitObj = "";
        foreach (var fm in probeMeshes)
        {
            var b = fm.worldBounds; b.Expand(camRad * 2f + 0.25f);
            if (b.Contains(cp))
            {
                float d = PointToMeshDistance(cp, fm.worldVerts, fm.tris);
                if (d < probeData.minCameraToFoliageDistM) probeData.minCameraToFoliageDistM = d;
                if (d < camRad) { inside = true; hitObj = fm.name; }
            }
            if (SegmentIntersectsBounds(piv, cp, fm.worldBounds))
            {
                if (SegmentIntersectsMesh(piv, cp, fm.worldVerts, fm.tris)) blocked = true;
            }
        }
        if (inside)
        {
            if (probeData.cameraInsideFoliageFrames++ == 0)
                probeData.firstFoliageViolation = $"{hitObj} at frame {probeData.framesSampled}, cam B({-cp.x:0.00},{-cp.z:0.00},{cp.y:0.00})";
        }
        if (blocked) probeData.cameraViewThroughFoliageFrames++;
        if (probeData.framesSampled % 200 == 0) WriteProbeFile();
    }

    static void WriteProbeFile()
    {
        if (probeData == null || string.IsNullOrEmpty(probeOutPath)) return;
        probeData.passed = probeData.framesSampled > 100 && probeData.cameraInsideFoliageFrames == 0 && probeData.sceneRuntimeErrors == 0;
        Directory.CreateDirectory(Path.GetDirectoryName(probeOutPath));
        File.WriteAllText(probeOutPath, JsonUtility.ToJson(probeData, true));
    }

    static void FlushProbe()
    {
        if (!probeActive || probeFlushed) return;
        probeFlushed = true;
        WriteProbeFile();
        Debug.Log($"B3_ROUTE_FOLIAGE_PROBE passed={probeData.passed} frames={probeData.framesSampled} inside={probeData.cameraInsideFoliageFrames} viewThrough={probeData.cameraViewThroughFoliageFrames} minDist={probeData.minCameraToFoliageDistM:0.000}m runtimeErrs={probeData.sceneRuntimeErrors} ignoredSearch={probeData.ignoredSearchErrors}");
    }

    // ======================================================================================== SHARED MODELS & UTILS
    [Serializable] class Check { public string name; public bool pass; public string detail; }
    [Serializable] class Report
    {
        public bool passed;
        public List<Check> checks = new List<Check>();
        public List<string> notes = new List<string>();
        public List<string> remaps = new List<string>();
        public List<string> guids = new List<string>();
        public List<string> expectedDifferences = new List<string>();
        public List<string> unexpectedDifferences = new List<string>();
        public List<string> metrics = new List<string>();
        public List<string> landmarkSamples = new List<string>();
    }
    [Serializable] class FolObjInfo { public string name, family; public bool cast_shadows; public int tris; }
    [Serializable] class FolExportInfo { public string version, fbx, r7_md5; public int triangles_total, triangle_budget, colliders; public FolObjInfo[] objects; }

    static string ProjectDir() => Directory.GetParent(Application.dataPath).FullName;
    static string Arg(string name, string def) { var a = Environment.GetCommandLineArgs(); int i = Array.IndexOf(a, name); return i >= 0 && i + 1 < a.Length ? a[i + 1] : def; }
    static string Md5(string assetPath)
    {
        using (var md5 = System.Security.Cryptography.MD5.Create()) return BitConverter.ToString(md5.ComputeHash(File.ReadAllBytes(assetPath))).Replace("-", "");
    }
    static string DirHash(string dir)
    {
        var files = Directory.GetFiles(dir, "*", SearchOption.AllDirectories).Select(f => f.Replace('\\', '/')).OrderBy(f => f, StringComparer.Ordinal).ToList();
        using (var md5 = System.Security.Cryptography.MD5.Create())
        {
            var all = string.Join("\n", files.Select(f => f.Substring(dir.Length) + ":" + Md5(f)));
            return $"{files.Count} files " + BitConverter.ToString(md5.ComputeHash(System.Text.Encoding.UTF8.GetBytes(all))).Replace("-", "").Substring(0, 16);
        }
    }

    // ======================================================================================== BUILD
    public static void Build()
    {
        var rep = new Report();
        void C(string n, bool p, string d) { rep.checks.Add(new Check { name = n, pass = p, detail = d }); Debug.Log($"B3BUILD {(p ? "PASS" : "FAIL")} {n}: {d}"); }
        int code = 2;
        try
        {
            string r9Hash = Md5(R9Scene);
            if (!AssetDatabase.IsValidFolder(B3MatDir)) AssetDatabase.CreateFolder(Root + "/Materials", "StageB3");

            // 1. Stage B3 texture importers (critical: T_B3_TerrainSplatMap linear uncompressed RGBA32 Clamp Bilinear >=1024, no alpha-from-grayscale)
            {
                AssetDatabase.ImportAsset(SplatTexPath, ImportAssetOptions.ForceUpdate);
                var ti = (TextureImporter)AssetImporter.GetAtPath(SplatTexPath);
                ti.textureType = TextureImporterType.Default;
                ti.sRGBTexture = false;
                ti.alphaSource = TextureImporterAlphaSource.FromInput;
                ti.alphaIsTransparency = false;
                ti.mipmapEnabled = false;
                ti.wrapMode = TextureWrapMode.Clamp;
                ti.filterMode = FilterMode.Bilinear;
                ti.anisoLevel = 0;
                ti.npotScale = TextureImporterNPOTScale.None;
                ti.maxTextureSize = 2048;
                ti.textureCompression = TextureImporterCompression.Uncompressed;
                var ps = ti.GetDefaultPlatformTextureSettings();
                ps.maxTextureSize = 2048;
                ps.textureCompression = TextureImporterCompression.Uncompressed;
                ps.format = TextureImporterFormat.RGBA32;
                ti.SetPlatformTextureSettings(ps);
                ti.SaveAndReimport();

                var spTex = AssetDatabase.LoadAssetAtPath<Texture2D>(SplatTexPath);
                bool spOk = spTex != null && spTex.width == 1024 && spTex.height == 1024 && spTex.format == TextureFormat.RGBA32 && !ti.sRGBTexture
                            && ti.wrapMode == TextureWrapMode.Clamp && ti.filterMode == FilterMode.Bilinear && ti.maxTextureSize >= 1024
                            && ti.alphaSource == TextureImporterAlphaSource.FromInput && !ti.alphaIsTransparency
                            && ti.textureCompression == TextureImporterCompression.Uncompressed;
                C("splat_texture_import", spOk, $"{SplatTexPath}: {(spTex ? $"{spTex.width}x{spTex.height} {spTex.format}" : "null")}, sRGB={ti.sRGBTexture}, wrap={ti.wrapMode}, filter={ti.filterMode}, maxSize={ti.maxTextureSize}, alpha={ti.alphaSource}, alphaIsTrans={ti.alphaIsTransparency}, comp={ti.textureCompression}");

                void ImpColor(string p, bool alphaCutout, TextureWrapMode wrap, int aniso)
                {
                    AssetDatabase.ImportAsset(p, ImportAssetOptions.ForceUpdate);
                    var cti = (TextureImporter)AssetImporter.GetAtPath(p);
                    cti.textureType = TextureImporterType.Default;
                    cti.sRGBTexture = true;
                    cti.alphaSource = alphaCutout ? TextureImporterAlphaSource.FromInput : TextureImporterAlphaSource.None;
                    cti.alphaIsTransparency = alphaCutout;
                    cti.mipmapEnabled = true;
                    cti.mipMapsPreserveCoverage = alphaCutout;
                    if (alphaCutout) cti.alphaTestReferenceValue = 0.45f;
                    cti.wrapMode = wrap;
                    cti.filterMode = FilterMode.Trilinear;
                    cti.anisoLevel = aniso;
                    cti.textureCompression = TextureImporterCompression.CompressedHQ;
                    cti.SaveAndReimport();
                }
                ImpColor(GrassTexPath, false, TextureWrapMode.Repeat, 8);
                ImpColor(BananaTexPath, true, TextureWrapMode.Clamp, 4);
                ImpColor(AtlasTexPath, true, TextureWrapMode.Clamp, 4);
                C("foliage_grass_textures_import",
                  AssetDatabase.LoadAssetAtPath<Texture2D>(GrassTexPath) != null && AssetDatabase.LoadAssetAtPath<Texture2D>(BananaTexPath) != null && AssetDatabase.LoadAssetAtPath<Texture2D>(AtlasTexPath) != null,
                  "T_B3_GrassGround_BaseColor (sRGB repeat), T_B3_Leaf_Banana & T_B3_Foliage_Atlas (sRGB clamp, alpha cutout, mipMapsPreserveCoverage)");
            }

            // 2. Shader import
            AssetDatabase.ImportAsset(ShaderPath, ImportAssetOptions.ForceUpdate);
            var splatShader = AssetDatabase.LoadAssetAtPath<Shader>(ShaderPath);
            var msgs = splatShader != null ? ShaderUtil.GetShaderMessages(splatShader) : new ShaderMessage[0];
            int errs = msgs.Count(m => m.severity == UnityEditor.Rendering.ShaderCompilerMessageSeverity.Error);
            C("shader_import", splatShader != null && splatShader.name == ShaderName && !ShaderUtil.ShaderHasError(splatShader) && errs == 0,
              $"{ShaderPath}: {(splatShader ? splatShader.name : "missing")}, passes {(splatShader ? splatShader.passCount : 0)}, errors {errs}, warnings {msgs.Length - errs}" +
              string.Concat(msgs.Take(6).Select(m => $" | {m.severity} {m.message} (line {m.line})")));
            if (splatShader == null || errs > 0) throw new Exception("FavelaTerrainSplatLit shader failed to compile");

            // 3. Materials under Assets/Favela/Materials/StageB3/
            var lit = Shader.Find("Universal Render Pipeline/Lit");
            Material Make(string name, Shader sh)
            {
                string p = $"{B3MatDir}/{name}.mat";
                var m = AssetDatabase.LoadAssetAtPath<Material>(p);
                if (m == null) { m = new Material(sh); AssetDatabase.CreateAsset(m, p); }
                m.shader = sh; m.shaderKeywords = new string[0]; m.enableInstancing = true;
                return m;
            }
            Texture2D Tex(string p) { var t = AssetDatabase.LoadAssetAtPath<Texture2D>(p); if (t == null) throw new Exception("texture missing: " + p); return t; }

            // 3a. Terrain splat material
            var mTerrain = Make(SplatMatName, splatShader);
            mTerrain.SetTexture("_SplatMap", Tex(SplatTexPath));
            mTerrain.SetVector("_SplatTransform", new Vector4(-1f / 60f, -1f / 60f, 0f, 0f));
            mTerrain.SetFloat("_SplatCodeSpan", 1f);

            mTerrain.SetTexture("_AsphaltMap", Tex(B2TexDir + "/T_B2_Asphalt_BaseColor.png"));
            mTerrain.SetTexture("_AsphaltNormal", Tex(B2TexDir + "/T_B2_Asphalt_Normal.png"));
            mTerrain.SetTexture("_AsphaltMask", Tex(B2TexDir + "/T_B2_Asphalt_Mask.png"));
            mTerrain.SetColor("_AsphaltTint", Color.white);
            mTerrain.SetFloat("_AsphaltTile", 0.33333f);
            mTerrain.SetFloat("_AsphaltSmoothness", 1f);
            mTerrain.SetFloat("_AsphaltBump", 1f);

            mTerrain.SetTexture("_ConcreteMap", Tex(TexDir + "/T_ConcreteGround_BaseColor.png"));
            mTerrain.SetTexture("_ConcreteNormal", Tex(TexDir + "/T_ConcreteGround_Normal.png"));
            mTerrain.SetTexture("_ConcreteMask", Tex(TexDir + "/T_ConcreteGround_Mask.png"));
            mTerrain.SetColor("_ConcreteTint", new Color(0.953f * 1.10f, 0.937f * 1.10f, 0.902f * 1.10f, 1f));
            mTerrain.SetFloat("_ConcreteTile", 0.33333f);
            mTerrain.SetFloat("_ConcreteSmoothness", 1f);
            mTerrain.SetFloat("_ConcreteBump", 1f);

            mTerrain.SetTexture("_DirtMap", Tex(TexDir + "/T_DirtGround_BaseColor.png"));
            mTerrain.SetTexture("_DirtNormal", Tex(TexDir + "/T_DirtGround_Normal.png"));
            mTerrain.SetTexture("_DirtMask", Tex(TexDir + "/T_DirtGround_Mask.png"));
            mTerrain.SetColor("_DirtTint", new Color(1.24f, 1.24f, 1.24f, 1f));
            mTerrain.SetFloat("_DirtTile", 0.5f);
            mTerrain.SetFloat("_DirtSmoothness", 1f);
            mTerrain.SetFloat("_DirtBump", 1f);

            mTerrain.SetTexture("_GrassMap", Tex(GrassTexPath));
            mTerrain.SetColor("_GrassTint", new Color(0.95f, 0.95f, 0.91f, 1f));
            mTerrain.SetFloat("_GrassTile", 0.6f);
            mTerrain.SetFloat("_GrassSmoothness", 0.12f);
            mTerrain.SetFloat("_GrassBreakup", 0.55f);
            mTerrain.SetColor("_GrassDryColor", new Color(0.62f, 0.56f, 0.40f, 1f));
            mTerrain.SetFloat("_GrassDryAmount", 0.25f);

            mTerrain.SetFloat("_EdgeNoiseAmp", 0.085f);
            mTerrain.SetFloat("_EdgeNoiseScale", 3.2f);
            mTerrain.SetFloat("_RoadEdgeNoiseAmp", 0.022f);
            mTerrain.SetFloat("_EdgeSoftness", 0.018f);
            mTerrain.SetFloat("_SoilCrumb", 0.16f);
            mTerrain.SetFloat("_GutterDarken", 0.32f);
            mTerrain.SetFloat("_DustAmount", 0.42f);
            mTerrain.SetColor("_DustColor", new Color(0.72f, 0.64f, 0.52f, 1f));
            mTerrain.SetFloat("_MacroVariationStrength", 0.08f);
            mTerrain.SetFloat("_MacroScale", 0.16f);
            EditorUtility.SetDirty(mTerrain);

            // 3b. Foliage materials (URP/Lit only — no new foliage shader; cutout materials use Alpha Clipping + Render Face = Both)
            var folMats = new Dictionary<string, Material>();
            Material MakeFol(string name, Color col, string mapPath, bool alphaClip, bool doubleSided, float smooth, bool specular, string bumpPath = null)
            {
                var m = Make(name, lit);
                m.SetColor("_BaseColor", col);
                m.SetTexture("_BaseMap", mapPath != null ? Tex(mapPath) : null);
                if (bumpPath != null) { m.SetTexture("_BumpMap", Tex(bumpPath)); m.SetFloat("_BumpScale", 0.9f); m.EnableKeyword("_NORMALMAP"); }
                else { m.SetTexture("_BumpMap", null); }
                m.SetFloat("_Surface", 0f);
                m.SetFloat("_Metallic", 0f);
                m.SetFloat("_Smoothness", smooth);
                m.SetFloat("_Cull", doubleSided ? 0f : 2f);   // 0 = Both (Double-Sided), 2 = Back
                m.SetFloat("_EnvironmentReflections", 0f);
                m.EnableKeyword("_ENVIRONMENTREFLECTIONS_OFF");
                m.SetFloat("_SpecularHighlights", specular ? 1f : 0f);
                if (!specular) m.EnableKeyword("_SPECULARHIGHLIGHTS_OFF");
                if (alphaClip)
                {
                    m.SetFloat("_AlphaClip", 1f);
                    m.SetFloat("_Cutoff", 0.45f);
                    m.EnableKeyword("_ALPHATEST_ON");
                    m.SetOverrideTag("RenderType", "TransparentCutout");
                    m.renderQueue = (int)RenderQueue.AlphaTest;
                }
                else
                {
                    m.SetFloat("_AlphaClip", 0f);
                    m.SetOverrideTag("RenderType", "Opaque");
                    m.renderQueue = (int)RenderQueue.Geometry;
                }
                EditorUtility.SetDirty(m);
                folMats[name] = m;
                return m;
            }
            Color Hex(string h) { ColorUtility.TryParseHtmlString(h, out var c); return c; }
            MakeFol("M_B3_Foliage_Banana", Color.white, BananaTexPath, alphaClip: true, doubleSided: true, smooth: 0.22f, specular: true);
            MakeFol("M_B3_Foliage_Atlas", Color.white, AtlasTexPath, alphaClip: true, doubleSided: true, smooth: 0.14f, specular: false);
            MakeFol("M_B3_Foliage_BananaStem", Hex("#7A7E4E"), null, alphaClip: false, doubleSided: false, smooth: 0.18f, specular: false);
            MakeFol("M_B3_Foliage_Grass", Hex("#5D6E39"), null, alphaClip: false, doubleSided: true, smooth: 0.12f, specular: false);
            MakeFol("M_B3_Foliage_GrassDry", Hex("#857D4D"), null, alphaClip: false, doubleSided: true, smooth: 0.10f, specular: false);
            MakeFol("M_B3_Foliage_Wood", Hex("#9E836B"), TexDir + "/T_WoodWeathered_BaseColor.png", alphaClip: false, doubleSided: false, smooth: 0.15f, specular: false, bumpPath: TexDir + "/T_WoodWeathered_Normal.png");

            // 3c. Plaza tree old-sphere visual hide material (URP/Lit alpha-clipped 0 alpha -> discards 100% of old geometric sphere in all 4 passes)
            var mHide = Make(HideSphereMatName, lit);
            mHide.SetColor("_BaseColor", new Color(0f, 0f, 0f, 0f));
            mHide.SetTexture("_BaseMap", null);
            mHide.SetFloat("_Surface", 0f);
            mHide.SetFloat("_AlphaClip", 1f);
            mHide.SetFloat("_Cutoff", 0.99f);
            mHide.SetFloat("_Cull", 2f);
            mHide.SetFloat("_Metallic", 0f);
            mHide.SetFloat("_Smoothness", 0f);
            mHide.SetFloat("_EnvironmentReflections", 0f);
            mHide.SetFloat("_SpecularHighlights", 0f);
            mHide.EnableKeyword("_ALPHATEST_ON");
            mHide.EnableKeyword("_ENVIRONMENTREFLECTIONS_OFF");
            mHide.EnableKeyword("_SPECULARHIGHLIGHTS_OFF");
            mHide.SetOverrideTag("RenderType", "TransparentCutout");
            mHide.renderQueue = (int)RenderQueue.AlphaTest;
            EditorUtility.SetDirty(mHide);

            AssetDatabase.SaveAssets();
            int matCount = Directory.GetFiles(B3MatDir, "*.mat").Length;
            C("stageb3_materials", matCount == 8, $"{matCount} materials in {B3MatDir}: {SplatMatName} ({ShaderName}), {FolMatNames.Length} URP/Lit foliage mats, {HideSphereMatName} (URP/Lit cutout)");

            // 4. Import foliage FBX (0 colliders, custom normals preserved, materials remapped to StageB3)
            AssetDatabase.ImportAsset(FolFbx, ImportAssetOptions.ForceUpdate);
            var mi = (ModelImporter)AssetImporter.GetAtPath(FolFbx);
            mi.globalScale = 1f; mi.useFileScale = true;
            mi.importCameras = false; mi.importLights = false; mi.importAnimation = false; mi.animationType = ModelImporterAnimationType.None;
            mi.addCollider = false; mi.isReadable = true;
            mi.indexFormat = ModelImporterIndexFormat.Auto;
            mi.importNormals = ModelImporterNormals.Import;
            mi.importTangents = ModelImporterTangents.CalculateMikk;
            mi.materialImportMode = ModelImporterMaterialImportMode.ImportViaMaterialDescription;
            mi.generateSecondaryUV = false;
            foreach (var kv in folMats) mi.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), kv.Key), kv.Value);
            mi.SaveAndReimport();
            C("foliage_fbx_import", mi.useFileScale && !mi.addCollider && mi.isReadable, $"{FolFbx}: addCollider={mi.addCollider}, isReadable={mi.isReadable}, remaps={folMats.Count}");

            // 5. Build R10 scene = byte copy of R9 (R9 never written) + 5 terrain slots + 1 Plaza sphere mask slot + StageB3_Foliage root
            if (!File.Exists(R10Scene)) { if (!AssetDatabase.CopyAsset(R9Scene, R10Scene)) throw new Exception("scene copy failed"); }
            else { File.Copy(R9Scene, R10Scene, true); AssetDatabase.ImportAsset(R10Scene, ImportAssetOptions.ForceUpdate); }   // keeps R10 .meta GUID
            var scene = EditorSceneManager.OpenScene(R10Scene, OpenSceneMode.Single);

            // 5a. Remap ONLY the 5 ground slots of TERRAIN_District_Zones (keep BO_Wall_Concrete -> M_B2_WallConcrete)
            var terrainGo = GameObject.Find(TerrainName);
            if (terrainGo == null) throw new Exception("TERRAIN_District_Zones not found");
            var terrainRend = terrainGo.GetComponent<MeshRenderer>();
            var tMats = terrainRend.sharedMaterials;
            int tRemapped = 0; bool wallKept = false;
            for (int i = 0; i < tMats.Length; i++)
            {
                string mn = tMats[i] ? tMats[i].name : "null";
                if (TerrainGroundB2Names.Contains(mn))
                {
                    rep.remaps.Add($"{TerrainName}[{i}]: {mn} -> {mTerrain.name}");
                    tMats[i] = mTerrain; tRemapped++;
                }
                else if (mn == TerrainWallB2Name) wallKept = true;
            }
            terrainRend.sharedMaterials = tMats;
            PrefabUtility.RecordPrefabInstancePropertyModifications(terrainRend);
            EditorUtility.SetDirty(terrainRend);
            C("terrain_slot_remap", tRemapped == 5 && wallKept && tMats.Length == 6,
              $"{tRemapped}/5 ground slots remapped to {mTerrain.name}; {TerrainWallB2Name} preserved={wallKept}; slots=[{string.Join(", ", tMats.Select(m => m ? m.name : "null"))}]");

            // 5b. Hide ONLY the old geometric sphere slot (M_B2_TreeLeaf) on PROP_Plaza_TreeBench
            var plazaGo = GameObject.Find(PlazaTreeName);
            if (plazaGo == null) throw new Exception("PROP_Plaza_TreeBench not found");
            var plazaRend = plazaGo.GetComponent<MeshRenderer>();
            var pMats = plazaRend.sharedMaterials;
            int pRemapped = 0;
            for (int i = 0; i < pMats.Length; i++)
            {
                if (pMats[i] && pMats[i].name == PlazaLeafB2Name)
                {
                    rep.remaps.Add($"{PlazaTreeName}[{i}]: {pMats[i].name} -> {mHide.name}");
                    pMats[i] = mHide; pRemapped++;
                }
            }
            plazaRend.sharedMaterials = pMats;
            PrefabUtility.RecordPrefabInstancePropertyModifications(plazaRend);
            EditorUtility.SetDirty(plazaRend);
            C("plaza_old_sphere_replaced", pRemapped == 1,
              $"{pRemapped} slot ({PlazaLeafB2Name}) -> {mHide.name}; bench/trunk slots & collider untouched: [{string.Join(", ", pMats.Select(m => m ? m.name : "null"))}]");

            // 5c. Instantiate visual-only StageB3_Foliage root
            var fbxAsset = AssetDatabase.LoadAssetAtPath<GameObject>(FolFbx);
            if (fbxAsset == null) throw new Exception("foliage FBX failed to load");
            var fol = (GameObject)PrefabUtility.InstantiatePrefab(fbxAsset, scene);
            fol.name = FolRoot;
            fol.transform.SetPositionAndRotation(Vector3.zero, fol.transform.rotation);
            foreach (var col in fol.GetComponentsInChildren<Collider>(true)) UnityEngine.Object.DestroyImmediate(col);
            var jsonInfo = JsonUtility.FromJson<FolExportInfo>(File.ReadAllText(FolJson));
            var castMap = jsonInfo.objects.ToDictionary(o => o.name, o => o.cast_shadows);
            int capimOff = 0, castOn = 0;
            foreach (var r in fol.GetComponentsInChildren<MeshRenderer>(true))
            {
                bool cast = castMap.TryGetValue(r.name, out bool cval) ? cval : !r.name.StartsWith("B3_Capim_");
                r.shadowCastingMode = cast ? ShadowCastingMode.On : ShadowCastingMode.Off;
                r.receiveShadows = true;
                r.lightProbeUsage = LightProbeUsage.BlendProbes;
                r.reflectionProbeUsage = ReflectionProbeUsage.Off;
                GameObjectUtility.SetStaticEditorFlags(r.gameObject, StaticEditorFlags.BatchingStatic);
                if (cast) castOn++; else capimOff++;
            }
            GameObjectUtility.SetStaticEditorFlags(fol, StaticEditorFlags.BatchingStatic);

            EditorSceneManager.MarkSceneDirty(scene);
            EditorSceneManager.SaveScene(scene, R10Scene);
            AssetDatabase.SaveAssets();

            int fCols = fol.GetComponentsInChildren<Collider>(true).Length;
            int fTris = fol.GetComponentsInChildren<MeshFilter>(true).Sum(f => f.sharedMesh.triangles.Length / 3);
            C("foliage_instance", fCols == 0 && fTris <= 45000 && fTris == jsonInfo.triangles_total && capimOff > 0 && castOn > 0,
              $"{fol.GetComponentsInChildren<MeshFilter>(true).Length} meshes, {fTris} tris (JSON {jsonInfo.triangles_total}), {fCols} colliders, shadowsOn={castOn}, capimShadowsOff={capimOff}");
            C("r10_scene", File.Exists(R10Scene) && AssetDatabase.AssetPathToGUID(R10Scene) != AssetDatabase.AssetPathToGUID(R9Scene),
              $"{R10Scene} GUID {AssetDatabase.AssetPathToGUID(R10Scene)}");
            C("r9_scene_untouched", Md5(R9Scene) == r9Hash, r9Hash);

            rep.passed = rep.checks.All(c => c.pass);
            code = rep.passed ? 0 : 2;
        }
        catch (Exception e) { rep.checks.Add(new Check { name = "exception", pass = false, detail = e.ToString() }); Debug.LogError(e); }
        File.WriteAllText(Arg("-b3Report", Path.Combine(ProjectDir(), "B3BuildReport.json")), JsonUtility.ToJson(rep, true));
        Debug.Log($"B3_BUILD passed={rep.passed} checks={rep.checks.Count(c => c.pass)}/{rep.checks.Count}");
        EditorApplication.Exit(code);
    }

    // ======================================================================================== VERIFY (StageB3Verify)
    public static void Verify()
    {
        var rep = new Report();
        void C(string n, bool p, string d) { rep.checks.Add(new Check { name = n, pass = p, detail = d }); Debug.Log($"B3VERIFY {(p ? "PASS" : "FAIL")} {n}: {d}"); }
        int code = 2;
        try
        {
            // 1. Shader integrity
            var sh = AssetDatabase.LoadAssetAtPath<Shader>(ShaderPath);
            var msgs = sh != null ? ShaderUtil.GetShaderMessages(sh) : new ShaderMessage[0];
            int errs = msgs.Count(m => m.severity == UnityEditor.Rendering.ShaderCompilerMessageSeverity.Error);
            C("FavelaTerrainSplatLit compiles with 0 errors", sh != null && !ShaderUtil.ShaderHasError(sh) && errs == 0 && sh.isSupported,
              $"errors {errs}, warnings {msgs.Length - errs}, supported {(sh && sh.isSupported)}" + string.Concat(msgs.Take(8).Select(m => $" | {m.severity}: {m.message} @{m.line}")));
            var passTags = new List<string>();
            var sd = ShaderUtil.GetShaderData(sh);
            var sub = sd.GetSubshader(0);
            for (int i = 0; i < sub.PassCount; i++) passTags.Add(sub.GetPass(i).FindTagValue(new ShaderTagId("LightMode")).name);
            C("4 URP 17.3.0 passes (UniversalForward, ShadowCaster, DepthOnly, DepthNormals)",
              new[] { "UniversalForward", "ShadowCaster", "DepthOnly", "DepthNormals" }.All(t => passTags.Any(x => string.Equals(x, t, StringComparison.OrdinalIgnoreCase))),
              string.Join(", ", passTags));
            var kws = sh.keywordSpace.keywordNames;
            string[] needKw = { "_SCREEN_SPACE_OCCLUSION", "_MAIN_LIGHT_SHADOWS_CASCADE", "_SHADOWS_SOFT", "_ADDITIONAL_LIGHTS", "_CASTING_PUNCTUAL_LIGHT_SHADOW" };
            bool fogKw = kws.Contains("FOG_EXP") || kws.Contains("FOG_EXP2") || kws.Contains("FOG_LINEAR");
            C("keyword space includes SSAO / soft shadows / cascades / additional lights / fog", needKw.All(kws.Contains) && fogKw,
              string.Join(", ", needKw.Select(k => $"{k}={kws.Contains(k)}")) + $", FOG_*={fogKw}");

            // 2. Splat texture import assertions (STRICT Point 5)
            {
                var ti = (TextureImporter)AssetImporter.GetAtPath(SplatTexPath);
                var tex = AssetDatabase.LoadAssetAtPath<Texture2D>(SplatTexPath);
                var ps = ti.GetDefaultPlatformTextureSettings();
                bool ok = ti != null && tex != null
                          && !ti.sRGBTexture
                          && ti.textureCompression == TextureImporterCompression.Uncompressed
                          && tex.format == TextureFormat.RGBA32
                          && ti.wrapMode == TextureWrapMode.Clamp
                          && ti.filterMode == FilterMode.Bilinear
                          && ti.maxTextureSize >= 1024 && ps.maxTextureSize >= 1024
                          && tex.width == 1024 && tex.height == 1024
                          && ti.alphaSource == TextureImporterAlphaSource.FromInput
                          && !ti.alphaIsTransparency;
                C("T_B3_TerrainSplatMap import settings (sRGB OFF, uncompressed RGBA32, Clamp, Bilinear, MaxSize>=1024, no alpha-from-grayscale)", ok,
                  $"size={(tex ? $"{tex.width}x{tex.height}" : "null")}, format={(tex ? tex.format.ToString() : "null")}, sRGB={ti?.sRGBTexture}, comp={ti?.textureCompression}, wrap={ti?.wrapMode}, filter={ti?.filterMode}, maxSize={ti?.maxTextureSize}, alphaSource={ti?.alphaSource}, alphaIsTrans={ti?.alphaIsTransparency}");

                bool colOk = new[] { GrassTexPath, BananaTexPath, AtlasTexPath }.All(p => { var cti = (TextureImporter)AssetImporter.GetAtPath(p); return cti != null && cti.sRGBTexture; });
                C("foliage and grass color textures remain sRGB", colOk, "GrassGround, Leaf_Banana, Foliage_Atlas sRGB=true");
            }

            // 3. Foliage materials policy (Point 6: URP/Lit only, Alpha Clipping + Both on cutout mats)
            {
                var lit = Shader.Find("Universal Render Pipeline/Lit");
                var bad = new List<string>();
                foreach (var fn in FolMatNames)
                {
                    var m = AssetDatabase.LoadAssetAtPath<Material>($"{B3MatDir}/{fn}.mat");
                    if (m == null) { bad.Add(fn + ":missing"); continue; }
                    if (m.shader != lit) bad.Add(fn + ":shader=" + m.shader.name);
                    if (fn == "M_B3_Foliage_Banana" || fn == "M_B3_Foliage_Atlas")
                    {
                        if (m.GetFloat("_AlphaClip") < 0.5f || !m.IsKeywordEnabled("_ALPHATEST_ON") || m.GetFloat("_Cull") != 0f)
                            bad.Add($"{fn}:clip={m.GetFloat("_AlphaClip")},kw={m.IsKeywordEnabled("_ALPHATEST_ON")},cull={m.GetFloat("_Cull")}");
                    }
                }
                C("foliage materials use URP/Lit (no custom foliage shader) with AlphaClip + RenderFace=Both on leaf/atlas mats", bad.Count == 0,
                  bad.Count == 0 ? $"{FolMatNames.Length} materials verified" : string.Join("; ", bad));
            }

            // 4. Open R9 (read-only): fingerprint + splat orientation proof (Point 7)
            var src = EditorSceneManager.OpenScene(R9Scene, OpenSceneMode.Single);
            Physics.SyncTransforms();
            var fpSrc = Fingerprint(src);
            string rsSrc = RenderSettingsSig();
            VerifySplatOrientationOnR9(C, rep);

            // 5. Open R10: fingerprint parity + SRP Batcher warmup + Plaza full-pitch camera probe + integrity
            var dst = EditorSceneManager.OpenScene(R10Scene, OpenSceneMode.Single);
            Physics.SyncTransforms();
            var fpDst = Fingerprint(dst);
            string rsDst = RenderSettingsSig();

            // Warmup render so SRP Batcher compatibility code is initialized
            {
                var c = GameObject.Find("Main Camera").GetComponent<Camera>();
                var rt = new RenderTexture(320, 180, 24);
                var req = new RenderPipeline.StandardRequest { destination = rt };
                for (int i = 0; i < 2; i++) { if (RenderPipeline.SupportsRenderRequest(c, req)) RenderPipeline.SubmitRenderRequest(c, req); else { c.targetTexture = rt; c.Render(); c.targetTexture = null; } }
                rt.Release(); UnityEngine.Object.DestroyImmediate(rt);
            }
            var miSrp = typeof(ShaderUtil).GetMethod("GetSRPBatcherCompatibilityCode", BindingFlags.Static | BindingFlags.NonPublic | BindingFlags.Public);
            if (miSrp != null)
            {
                int c0 = (int)miSrp.Invoke(null, new object[] { sh, 0 });
                int cLit = (int)miSrp.Invoke(null, new object[] { Shader.Find("Universal Render Pipeline/Lit"), 0 });
                var reasonMi = typeof(ShaderUtil).GetMethod("GetSRPBatcherCompatibilityIssueReason", BindingFlags.Static | BindingFlags.NonPublic | BindingFlags.Public);
                string why = reasonMi != null ? (string)reasonMi.Invoke(null, new object[] { sh, 0, c0 }) : "";
                C("SRP Batcher compatible (code 0 OK)", c0 == 0, $"Favela/TerrainSplatLit code {c0} {why}; control URP/Lit code {cLit}");
            }
            else C("SRP Batcher compatible (code 0 OK)", false, "GetSRPBatcherCompatibilityCode API not found");

            // Parity diff R9 -> R10
            var mTerrain = AssetDatabase.LoadAssetAtPath<Material>($"{B3MatDir}/{SplatMatName}.mat");
            var mHide = AssetDatabase.LoadAssetAtPath<Material>($"{B3MatDir}/{HideSphereMatName}.mat");
            string refTerrain = RefString(mTerrain), refHide = RefString(mHide);
            var groundRefs = new HashSet<string>(TerrainGroundB2Names.Select(n => RefString(AssetDatabase.LoadAssetAtPath<Material>($"{B2MatDir}/{n}.mat"))));
            string refPlazaLeaf = RefString(AssetDatabase.LoadAssetAtPath<Material>($"{B2MatDir}/{PlazaLeafB2Name}.mat"));
            int terrainSlotsChanged = 0, plazaSlotsChanged = 0, addedFoliage = 0;
            foreach (var k in fpSrc.Keys.Union(fpDst.Keys).OrderBy(x => x))
            {
                fpSrc.TryGetValue(k, out var a); fpDst.TryGetValue(k, out var b);
                if (a == b) continue;
                string line = a == null ? $"ADDED {k} = {Trim(b)}" : b == null ? $"REMOVED {k} = {Trim(a)}" : $"CHANGED {k}: {Trim(a)} -> {Trim(b)}";
                bool isFolAdd = a == null && (k.StartsWith(FolRoot + "|") || k.StartsWith(FolRoot + "/"));
                bool isTerrainGroundSlot = a != null && b != null && k.Contains($"/{TerrainName}|MeshRenderer|m_Materials.Array.data[") && groundRefs.Contains(a) && b == refTerrain;
                bool isPlazaCanopySlot = a != null && b != null && k.Contains($"/{PlazaTreeName}|MeshRenderer|m_Materials.Array.data[") && a == refPlazaLeaf && b == refHide;
                if (isFolAdd) { addedFoliage++; rep.expectedDifferences.Add(line); }
                else if (isTerrainGroundSlot) { terrainSlotsChanged++; rep.expectedDifferences.Add(line); }
                else if (isPlazaCanopySlot) { plazaSlotsChanged++; rep.expectedDifferences.Add(line); }
                else rep.unexpectedDifferences.Add(line);
            }
            C("parity vs R9_MatB2: ONLY 5 ground slots on TERRAIN_District_Zones, 1 Plaza canopy slot, and StageB3_Foliage differ",
              rep.unexpectedDifferences.Count == 0 && terrainSlotsChanged == 5 && plazaSlotsChanged == 1 && addedFoliage > 0,
              $"{fpSrc.Count} R9 props, {fpDst.Count} R10; terrainSlots={terrainSlotsChanged}, plazaCanopySlot={plazaSlotsChanged}, foliageProps={addedFoliage}, unexpected={rep.unexpectedDifferences.Count}");
            rep.expectedDifferences = rep.expectedDifferences.Where(l => !l.StartsWith("ADDED ")).Concat(rep.expectedDifferences.Where(l => l.StartsWith("ADDED ")).Take(25)).ToList();
            C("RenderSettings identical to R9_MatB2", rsSrc == rsDst, rsDst);

            // Confirm BO_Wall_Concrete stayed M_B2_WallConcrete and TERRAIN_District_Zones / PROP_Plaza_TreeBench colliders untouched
            var terrainGo = GameObject.Find(TerrainName);
            var tMats = terrainGo.GetComponent<MeshRenderer>().sharedMaterials;
            bool wallOk = tMats.Length == 6 && tMats.Count(m => m == mTerrain) == 5 && tMats.Count(m => m && m.name == TerrainWallB2Name) == 1;
            C("TERRAIN_District_Zones: 5 ground slots -> M_B3_Terrain_Splat, BO_Wall_Concrete stays M_B2_WallConcrete", wallOk,
              string.Join(", ", tMats.Select(m => m ? m.name : "null")));

            // Renderer integrity (0 pink / error / null)
            int rCount = 0, nullSlots = 0, errShader = 0; var usedShaders = new HashSet<string>();
            foreach (var r in dst.GetRootGameObjects().SelectMany(g => g.GetComponentsInChildren<Renderer>(true)))
            {
                rCount++;
                foreach (var m in r.sharedMaterials)
                {
                    if (m == null) { nullSlots++; continue; }
                    usedShaders.Add(m.shader.name);
                    if (m.shader == null || ShaderUtil.ShaderHasError(m.shader) || m.shader.name.Contains("InternalErrorShader") || m.shader.name.Contains("FallbackError") || !m.shader.isSupported) errShader++;
                }
            }
            C("0 pink / error / unsupported shaders and 0 null slots on all R10 renderers", errShader == 0 && nullSlots == 0,
              $"{rCount} renderers; shaders: {string.Join(", ", usedShaders.OrderBy(x => x))}");

            // StageB3_Foliage audit
            var fol = GameObject.Find(FolRoot);
            var fCols = fol != null ? fol.GetComponentsInChildren<Collider>(true) : new Collider[0];
            var fMfs = fol != null ? fol.GetComponentsInChildren<MeshFilter>(true) : new MeshFilter[0];
            var fMrs = fol != null ? fol.GetComponentsInChildren<MeshRenderer>(true) : new MeshRenderer[0];
            int fTris = fMfs.Sum(f => f.sharedMesh.triangles.Length / 3);
            var jsonInfo = JsonUtility.FromJson<FolExportInfo>(File.ReadAllText(FolJson));
            bool capimOk = fMrs.Where(r => r.name.StartsWith("B3_Capim_")).All(r => r.shadowCastingMode == ShadowCastingMode.Off);
            bool bigOk = fMrs.Where(r => !r.name.StartsWith("B3_Capim_")).All(r => r.shadowCastingMode == ShadowCastingMode.On);
            bool fMatsOk = fMrs.SelectMany(r => r.sharedMaterials).All(m => m != null && AssetDatabase.GetAssetPath(m).StartsWith(B3MatDir + "/"));
            C("StageB3_Foliage: 0 colliders, <= 45,000 tris, shadow policy enforced, StageB3 materials",
              fol != null && fCols.Length == 0 && fTris <= 45000 && fTris == jsonInfo.triangles_total && capimOk && bigOk && fMatsOk,
              $"{fMfs.Length} meshes, {fTris} tris, {fCols.Length} colliders, capimShadowsOff={capimOk}, largeShadowsOn={bigOk}");

            // Plaza canopy FULL-PITCH camera orbit probe (Point 7 STRICT)
            VerifyPlazaCanopyFullPitchOrbit(C, rep);

            // Gameplay parity spot checks
            int missing = 0;
            foreach (var go in dst.GetRootGameObjects()) foreach (var t in go.GetComponentsInChildren<Transform>(true)) missing += GameObjectUtility.GetMonoBehavioursWithMissingScriptCount(t.gameObject);
            C("0 missing scripts in R10", missing == 0, missing.ToString());
            var pc = UnityEngine.Object.FindFirstObjectByType<Favela.PlayableController>();
            var cc = pc.GetComponent<CharacterController>();
            C("CharacterController / 3 DoorLeafs / HybridCameraV2 / PlayerMannequin_180cm intact",
              Mathf.Approximately(cc.height, 1.8f) && Mathf.Approximately(cc.radius, 0.3f) && pc.doors.Length == 3 && pc.doors.All(d => d != null)
              && pc.cameraRig is Favela.HybridCameraV2 && pc.cameraRig.target == pc.transform && pc.cameraRig.enabled,
              $"h={cc.height} r={cc.radius} doors={pc.doors.Length} cam={pc.cameraRig?.GetType().Name}");
            var mann = pc.transform.Find("PlayerMannequin_180cm");
            C("PlayerMannequin_180cm prefab instance, no overrides, 0 colliders, 27 matte gray renderers",
              mann != null && PrefabUtility.IsAnyPrefabInstanceRoot(mann.gameObject) && PrefabUtility.GetObjectOverrides(mann.gameObject).Count == 0
              && mann.GetComponentsInChildren<Collider>(true).Length == 0 && mann.GetComponentsInChildren<MeshRenderer>(true).Length == 27
              && mann.GetComponentsInChildren<MeshRenderer>(true).All(r => r.sharedMaterial == AssetDatabase.LoadAssetAtPath<Material>(MannMat)), PrefabPath);
            var cam = GameObject.Find("Main Camera").GetComponent<Camera>();
            int ri = new SerializedObject(cam.GetComponent<UniversalAdditionalCameraData>()).FindProperty("m_RendererIndex").intValue;
            var active = (QualitySettings.renderPipeline as UniversalRenderPipelineAsset) ?? (UniversalRenderPipelineAsset)GraphicsSettings.defaultRenderPipeline;
            var rd = active.rendererDataList.ToArray();
            var ssao = rd.Length > 1 ? rd[1].rendererFeatures.OfType<ScreenSpaceAmbientOcclusion>().FirstOrDefault() : null;
            string ssaoSrc = ssao != null ? new SerializedObject(ssao).FindProperty("m_Settings.Source").enumNames[new SerializedObject(ssao).FindProperty("m_Settings.Source").enumValueIndex] : "none";
            var bkd = GameObject.Find(BkdRoot);
            C("Stage B1/B2 atmosphere, SSAO (DepthNormals), PostFX, sky, and StageB1_Backdrop (0 colliders) unchanged",
              ri == 1 && AssetDatabase.GetAssetPath(rd[1]) == Renderer1 && ssao != null && ssao.isActive && ssaoSrc.Contains("Normal")
              && AssetDatabase.GetAssetPath(GameObject.Find("PostFX_Global").GetComponent<Volume>().sharedProfile) == PostFX1
              && AssetDatabase.GetAssetPath(RenderSettings.skybox) == SkyMat
              && bkd != null && bkd.GetComponentsInChildren<Collider>(true).Length == 0,
              $"index={ri} SSAO={ssaoSrc} softShadows={active.supportsSoftShadows} backdropCols={(bkd ? bkd.GetComponentsInChildren<Collider>(true).Length : -1)}");

            foreach (var p in new[] { R9Scene, R10Scene, ShaderPath, SplatTexPath, $"{B3MatDir}/{SplatMatName}.mat", FolFbx })
                rep.guids.Add($"{p} {AssetDatabase.AssetPathToGUID(p)}");
            rep.metrics.Add($"protected hashes: R9 {Md5(R9Scene)}; TriplanarShader {Md5(TriShaderPath)}; StageB2Mats {DirHash(B2MatDir)}");

            rep.passed = rep.checks.All(c => c.pass);
            code = rep.passed ? 0 : 2;
        }
        catch (Exception e) { rep.checks.Add(new Check { name = "exception", pass = false, detail = e.ToString() }); Debug.LogError(e); }
        File.WriteAllText(Arg("-b3Report", Path.Combine(ProjectDir(), "B3VerifyReport.json")), JsonUtility.ToJson(rep, true));
        Debug.Log($"B3_VERIFY passed={rep.passed} checks={rep.checks.Count(c => c.pass)}/{rep.checks.Count} unexpected={rep.unexpectedDifferences.Count}");
        EditorApplication.Exit(code);
    }

    // ------------------------------------------------------------------ Splat orientation proof in Unity (Point 7)
    static void VerifySplatOrientationOnR9(Action<string, bool, string> C, Report rep)
    {
        var terrainGo = GameObject.Find(TerrainName);
        var mc = terrainGo.GetComponent<MeshCollider>();
        var mr = terrainGo.GetComponent<MeshRenderer>();
        var mesh = mc.sharedMesh;
        var mats = mr.sharedMaterials;

        // Build triangleIndex -> submesh lookup
        int subCount = mesh.subMeshCount;
        var subStart = new int[subCount];
        var subEnd = new int[subCount];
        for (int s = 0; s < subCount; s++)
        {
            var desc = mesh.GetSubMesh(s);
            subStart[s] = desc.indexStart / 3;
            subEnd[s] = (desc.indexStart + desc.indexCount) / 3;
        }
        int SubmeshOf(int triIdx)
        {
            for (int s = 0; s < subCount; s++) if (triIdx >= subStart[s] && triIdx < subEnd[s]) return s;
            return -1;
        }
        string R9Cat(string matName)
        {
            if (matName == "M_B2_Road_Asphalt") return "road";
            if (matName == "M_B2_Sidewalk" || matName == "M_B2_Path" || matName == "M_B2_Largo") return "concrete";
            if (matName == "M_B2_Ground_Dirt") return "dirt";
            return "wall";
        }

        // Read back the IMPORTED T_B3_TerrainSplatMap via GPU blit (linear) so we test the exact GPU texture the shader samples
        var spTex = AssetDatabase.LoadAssetAtPath<Texture2D>(SplatTexPath);
        int W = spTex.width, H = spTex.height;
        var rtt = RenderTexture.GetTemporary(W, H, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.Linear);
        rtt.filterMode = FilterMode.Point;
        Graphics.Blit(spTex, rtt);
        var prev = RenderTexture.active; RenderTexture.active = rtt;
        var rb = new Texture2D(W, H, TextureFormat.RGBA32, false, true);
        rb.ReadPixels(new Rect(0, 0, W, H), 0, 0); rb.Apply();
        RenderTexture.active = prev; RenderTexture.ReleaseTemporary(rtt);
        var px = rb.GetPixels32();
        UnityEngine.Object.DestroyImmediate(rb);

        var mTerrain = AssetDatabase.LoadAssetAtPath<Material>($"{B3MatDir}/{SplatMatName}.mat");
        Vector4 st = mTerrain.GetVector("_SplatTransform");
        float span = mTerrain.GetFloat("_SplatCodeSpan");

        Vector4 SampleBilinear(float wx, float wz)
        {
            float u = Mathf.Clamp01(wx * st.x + st.z);
            float v = Mathf.Clamp01(wz * st.y + st.w);
            float fx = u * W - 0.5f, fy = v * H - 0.5f;
            int x0 = Mathf.Clamp(Mathf.FloorToInt(fx), 0, W - 1), y0 = Mathf.Clamp(Mathf.FloorToInt(fy), 0, H - 1);
            int x1 = Mathf.Min(x0 + 1, W - 1), y1 = Mathf.Min(y0 + 1, H - 1);
            float tx = Mathf.Clamp01(fx - x0), ty = Mathf.Clamp01(fy - y0);
            Vector4 P(int x, int y) { var c = px[y * W + x]; return new Vector4(c.r / 255f, c.g / 255f, c.b / 255f, c.a / 255f); }
            return Vector4.Lerp(Vector4.Lerp(P(x0, y0), P(x1, y0), tx), Vector4.Lerp(P(x0, y1), P(x1, y1), tx), ty);
        }
        (string cat, float dRoad, float dPaved, Vector4 rgba) DecodeAt(float wx, float wz)
        {
            var sp = SampleBilinear(wx, wz);
            float dPaved = (0.5f - sp.y) * span;
            float dRoad = (0.5f - sp.x) * span;
            bool paved = dPaved < 0f;
            bool road = paved && dRoad < 0f;
            return (road ? "road" : paved ? "concrete" : "dirt", dRoad, dPaved, sp);
        }

        // 2,000 deterministic XZ points across 60 x 60 m TERRAIN_District_Zones
        var rnd = new System.Random(20261213);
        int tested = 0, mismatched = 0;
        float maxMismatchBd = 0f;
        var worstSample = "";
        int tries = 0;
        while (tested < 2000 && tries < 6000)
        {
            tries++;
            float bx = 0.25f + (float)rnd.NextDouble() * 59.5f;
            float by = 0.25f + (float)rnd.NextDouble() * 59.5f;
            float wx = -bx, wz = -by;
            if (!mc.Raycast(new Ray(new Vector3(wx, 100f, wz), Vector3.down), out var hit, 200f)) continue;
            int sm = SubmeshOf(hit.triangleIndex);
            if (sm < 0 || sm >= mats.Length || mats[sm] == null) continue;
            string r9c = R9Cat(mats[sm].name);
            if (r9c == "wall") continue;
            tested++;
            var dec = DecodeAt(hit.point.x, hit.point.z);
            if (dec.cat != r9c)
            {
                mismatched++;
                float bd = Mathf.Min(Mathf.Abs(dec.dPaved), Mathf.Abs(dec.dRoad));
                if (bd > maxMismatchBd)
                {
                    maxMismatchBd = bd;
                    worstSample = $"B({bx:0.00},{by:0.00}) R9={mats[sm].name}({r9c}) splat={dec.cat} dPaved={dec.dPaved:0.000} dRoad={dec.dRoad:0.000}";
                }
            }
        }
        float pct = 100f * mismatched / Math.Max(tested, 1);

        // 4 named landmark samples
        var landmarks = new (string label, float bx, float by, string expectR9, string expectCat)[] {
            ("Rua Principal centerline", 30.0f, 10.6f, "M_B2_Road_Asphalt", "road"),
            ("Rua Principal sidewalk",   30.0f,  9.35f, "M_B2_Sidewalk",    "concrete"),
            ("Plaza largo",              30.5f, 31.8f, "M_B2_Largo",        "concrete"),
            ("Hillside dirt embankment", 18.0f, 42.0f, "M_B2_Ground_Dirt",  "dirt"),
        };
        bool landmarksOk = true;
        foreach (var lm in landmarks)
        {
            float wx = -lm.bx, wz = -lm.by;
            bool hitOk = mc.Raycast(new Ray(new Vector3(wx, 100f, wz), Vector3.down), out var hit, 200f);
            string r9m = hitOk ? mats[SubmeshOf(hit.triangleIndex)].name : "MISS";
            var dec = DecodeAt(wx, wz);
            bool ok = hitOk && r9m == lm.expectR9 && dec.cat == lm.expectCat;
            if (!ok) landmarksOk = false;
            rep.landmarkSamples.Add($"{lm.label}: B({lm.bx:0.00},{lm.by:0.00}) U({wx:0.00},{wz:0.00}) R9={r9m} splatRGBA=({dec.rgba.x:0.000},{dec.rgba.y:0.000},{dec.rgba.z:0.000},{dec.rgba.w:0.000}) dRoad={dec.dRoad:+0.000}m dPaved={dec.dPaved:+0.000}m decoded={dec.cat} ok={ok}");
        }

        C("Unity splat orientation proof (>=1,000 raycasts vs R9 submesh slots, mismatches <= 0.15 m boundary band, 4 landmarks exact)",
          tested >= 1000 && maxMismatchBd <= 0.15f && landmarksOk,
          $"{tested} raycasts, {mismatched} mismatches ({pct:0.00}%), max boundary dist {maxMismatchBd:0.000} m (limit 0.150 m), landmarksOk={landmarksOk}" + (worstSample.Length > 0 ? $"; worst: {worstSample}" : ""));
    }

    // ------------------------------------------------------------------ Plaza canopy FULL-PITCH HybridCameraV2 orbit probe (Point 7)
    static void VerifyPlazaCanopyFullPitchOrbit(Action<string, bool, string> C, Report rep)
    {
        var fol = GameObject.Find(FolRoot);
        var pc = UnityEngine.Object.FindFirstObjectByType<Favela.PlayableController>();
        var cam2 = pc.cameraRig as Favela.HybridCameraV2;
        var canTransform = fol.GetComponentsInChildren<Transform>(true).FirstOrDefault(t => t.name == "B3_Mangueira_Plaza_Canopy");
        if (canTransform == null || cam2 == null) { C("Plaza canopy full-pitch camera orbit probe", false, "B3_Mangueira_Plaza_Canopy or HybridCameraV2 missing"); return; }

        var allFol = BuildFolMeshCache(fol);
        var canCache = allFol.First(f => f.name == "B3_Mangueira_Plaza_Canopy");

        // Player spots across the Plaza largo and bench approach (Blender XY)
        var spots = new (string name, float bx, float by)[] {
            ("largo_center",      30.5f, 31.8f),
            ("largo_south_tree",  28.0f, 29.8f),
            ("largo_east_tree",   30.2f, 32.0f),
            ("bench_approach_S",  32.0f, 32.0f),
            ("bench_approach_SW", 30.5f, 32.8f),
            ("largo_north",       28.5f, 34.2f),
        };
        float[] pitches = { cam2.minPitch, 0f, 14f, (cam2.minPitch + cam2.maxPitch) * 0.5f, 38f, cam2.maxPitch };
        float[] dists = { cam2.outdoorDistance, cam2.outdoorDistance + cam2.runDistanceBonus };
        int totalSamples = 0, canopyHits = 0, anyFolHits = 0;
        float minCanopyClear = 999f;
        string worst = "";
        const float camRad = 0.15f;

        var playerOrig = pc.transform.position;
        var cc = pc.GetComponent<CharacterController>();
        bool ccWas = cc.enabled;
        cc.enabled = false;   // ignore player capsule in physics spherecasts (matches HybridCameraV2.CastNoSelf)
        Physics.SyncTransforms();

        try
        {
            foreach (var sp in spots)
            {
                float gy = Ground(sp.bx, sp.by);
                Vector3 pivot = new Vector3(-sp.bx, gy + cam2.pivotHeight, -sp.by);
                for (int yi = 0; yi < 36; yi++)
                {
                    float yaw = yi * 10f;
                    foreach (float rawPitch in pitches)
                    {
                        float pClamped = Mathf.Clamp(rawPitch, 0f, cam2.maxPitchHard);   // exact HybridCameraV2 line 115
                        foreach (float desired in dists)
                        {
                            totalSamples++;
                            // Exact HybridCameraV2 Fit + extraPitch + shoulder + safety SphereCast
                            float comfort = Mathf.Min(cam2.comfortDistance, desired);
                            float bestExtra = 0f, bestFit = -1f;
                            bool found = false;
                            int maxK = 2 * Mathf.CeilToInt(cam2.maxExtraPitch / cam2.extraPitchStep);
                            for (int k = 0; k <= maxK && !found; k++)
                            {
                                float extra = k == 0 ? 0f : (k % 2 == 1 ? 1f : -1f) * ((k + 1) / 2) * cam2.extraPitchStep;
                                if (extra > cam2.maxExtraPitch || extra < -cam2.maxLowerPitch) continue;
                                float pTry = Mathf.Clamp(rawPitch + extra, 0f, cam2.maxPitchHard);
                                Vector3 dir = Quaternion.Euler(pTry, yaw, 0f) * Vector3.back;
                                float fit = desired;
                                if (Physics.SphereCast(pivot, cam2.collisionRadius + cam2.feelerExtraRadius, dir, out var fh, desired + cam2.collisionPadding, ~0, QueryTriggerInteraction.Ignore))
                                    fit = Mathf.Clamp(fh.distance - cam2.collisionPadding, 0f, desired);
                                if (fit > bestFit + 0.01f) { bestFit = fit; bestExtra = extra; }
                                if (fit >= desired - 0.02f || fit >= comfort) { bestFit = fit; bestExtra = extra; found = true; }
                            }
                            float pitchNow = Mathf.Clamp(rawPitch + bestExtra, 0f, cam2.maxPitchHard);
                            Quaternion rot = Quaternion.Euler(pitchNow, yaw, 0f);
                            Vector3 back = rot * Vector3.back, right = rot * Vector3.right;
                            float dist = Mathf.Min(desired, bestFit);

                            float shoulder = 0f;
                            foreach (float sk in new[] { 1f, 0.6f, 0.3f })
                            {
                                Vector3 off = back * Mathf.Max(dist, 0.3f) + right * (cam2.shoulderOutdoor * sk);
                                if (!Physics.SphereCast(pivot, cam2.collisionRadius, off.normalized, out _, off.magnitude + cam2.collisionPadding, ~0, QueryTriggerInteraction.Ignore))
                                { shoulder = cam2.shoulderOutdoor * sk; break; }
                            }
                            Vector3 offset = back * dist + right * shoulder;
                            if (Physics.SphereCast(pivot, cam2.collisionRadius, offset.normalized, out var shHit, offset.magnitude + cam2.collisionPadding, ~0, QueryTriggerInteraction.Ignore))
                            {
                                float safe = Mathf.Max(cam2.minDistance, shHit.distance - cam2.collisionPadding);
                                offset *= Mathf.Clamp01(safe / offset.magnitude);
                            }
                            Vector3 cpos = pivot + offset;

                            float cd = PointToMeshDistance(cpos, canCache.worldVerts, canCache.tris);
                            if (cd < minCanopyClear)
                            {
                                minCanopyClear = cd;
                                worst = $"{sp.name} yaw={yaw:0} rawPitch={rawPitch:0.#} pitchNow={pitchNow:0.#} d={desired:0.00} cam B({-cpos.x:0.00},{-cpos.z:0.00},{cpos.y:0.00}) clear={cd:0.000}m";
                            }
                            if (cd < camRad) canopyHits++;

                            foreach (var fm in allFol)
                            {
                                if (fm.name == canCache.name) continue;
                                var b = fm.worldBounds; b.Expand(camRad * 2f + 0.1f);
                                if (b.Contains(cpos) && PointToMeshDistance(cpos, fm.worldVerts, fm.tris) < camRad) { anyFolHits++; break; }
                            }
                        }
                    }
                }
            }
        }
        finally { pc.transform.position = playerOrig; cc.enabled = ccWas; Physics.SyncTransforms(); }

        rep.metrics.Add($"Plaza orbit probe: {totalSamples} poses (6 spots x 36 yaws x {pitches.Length} pitches [{cam2.minPitch}..{cam2.maxPitch}] x 2 dists); worst={worst}");
        C("Plaza canopy FULL-PITCH HybridCameraV2 orbit probe (0 camera-inside-canopy samples)", canopyHits == 0 && anyFolHits == 0,
          $"{totalSamples} samples across 6 Plaza/bench spots x 36 yaws x full pitch [{cam2.minPitch}..{cam2.maxPitch} deg] (standing & running): canopyHits={canopyHits}, otherFolHits={anyFolHits}, minCanopyClear={minCanopyClear:0.000} m ({worst})");
    }

    // Exact point-to-triangle & segment-to-triangle geometry helpers
    static float PointToTriDistSq(Vector3 p, Vector3 a, Vector3 b, Vector3 c)
    {
        Vector3 ab = b - a, ac = c - a, ap = p - a;
        float d1 = Vector3.Dot(ab, ap), d2 = Vector3.Dot(ac, ap);
        if (d1 <= 0f && d2 <= 0f) return (p - a).sqrMagnitude;
        Vector3 bp = p - b; float d3 = Vector3.Dot(ab, bp), d4 = Vector3.Dot(ac, bp);
        if (d3 >= 0f && d4 <= d3) return (p - b).sqrMagnitude;
        float vc = d1 * d4 - d3 * d2;
        if (vc <= 0f && d1 >= 0f && d3 <= 0f) { float v = d1 / (d1 - d3); return (p - (a + v * ab)).sqrMagnitude; }
        Vector3 cp = p - c; float d5 = Vector3.Dot(ab, cp), d6 = Vector3.Dot(ac, cp);
        if (d6 >= 0f && d5 <= d6) return (p - c).sqrMagnitude;
        float vb = d5 * d2 - d1 * d6;
        if (vb <= 0f && d2 >= 0f && d6 <= 0f) { float w = d2 / (d2 - d6); return (p - (a + w * ac)).sqrMagnitude; }
        float va = d3 * d6 - d5 * d4;
        if (va <= 0f && (d4 - d3) >= 0f && (d5 - d6) >= 0f) { float w = (d4 - d3) / ((d4 - d3) + (d5 - d6)); return (p - (b + w * (c - b))).sqrMagnitude; }
        float denom = 1f / (va + vb + vc);
        Vector3 q = a + ab * (vb * denom) + ac * (vc * denom);
        return (p - q).sqrMagnitude;
    }
    static float PointToMeshDistance(Vector3 p, Vector3[] wv, int[] tris)
    {
        float best = float.MaxValue;
        for (int i = 0; i < tris.Length; i += 3)
        {
            float d2 = PointToTriDistSq(p, wv[tris[i]], wv[tris[i + 1]], wv[tris[i + 2]]);
            if (d2 < best) best = d2;
        }
        return Mathf.Sqrt(best);
    }
    static bool SegmentIntersectsBounds(Vector3 a, Vector3 b, Bounds bnd)
    {
        var dir = b - a; float len = dir.magnitude; if (len < 1e-5f) return bnd.Contains(a);
        return bnd.IntersectRay(new Ray(a, dir / len), out float dist) && dist <= len;
    }
    static bool SegmentIntersectsMesh(Vector3 p0, Vector3 p1, Vector3[] wv, int[] tris)
    {
        Vector3 dir = p1 - p0; float maxT = dir.magnitude; if (maxT < 1e-5f) return false;
        dir /= maxT;
        for (int i = 0; i < tris.Length; i += 3)
        {
            Vector3 v0 = wv[tris[i]], e1 = wv[tris[i + 1]] - v0, e2 = wv[tris[i + 2]] - v0;
            Vector3 h = Vector3.Cross(dir, e2); float a = Vector3.Dot(e1, h);
            if (Mathf.Abs(a) < 1e-6f) continue;
            float f = 1f / a; Vector3 s = p0 - v0; float u = f * Vector3.Dot(s, h);
            if (u < 0f || u > 1f) continue;
            Vector3 q = Vector3.Cross(s, e1); float v = f * Vector3.Dot(dir, q);
            if (v < 0f || u + v > 1f) continue;
            float t = f * Vector3.Dot(e2, q);
            if (t > 0.02f && t < maxT - 0.02f) return true;
        }
        return false;
    }

    // ------------------------------------------------------------------ Fingerprint (unchanged from Stage B1 / B2)
    static string RenderSettingsSig() =>
        $"skybox={(RenderSettings.skybox ? RenderSettings.skybox.name : "none")} ambient={RenderSettings.ambientMode} sky={RenderSettings.ambientSkyColor} eq={RenderSettings.ambientEquatorColor} " +
        $"ground={RenderSettings.ambientGroundColor} fog={RenderSettings.fog}/{RenderSettings.fogMode}/{RenderSettings.fogDensity}/{RenderSettings.fogColor} sun={(RenderSettings.sun ? RenderSettings.sun.name : "none")}";
    static string Trim(string s) => s.Length > 160 ? s.Substring(0, 160) + "..." : s;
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
        EditorSceneManager.OpenScene(R10Scene, OpenSceneMode.Single);
        EditorApplication.EnterPlaymode();   // PlayableSelfTestCompV2R1Bootstrap (-favelaCompV2R1SelfTest) + [InitializeOnLoad] foliage probe run
    }

    // ======================================================================================== CAPTURE (C01..C10 exact B2 poses + C12 / C12_ortho / C13)
    struct Pose { public string n; public Vector3 eye, tgt, player; public Vector2 face; public float fov; public bool ortho; public float orthoSize; }
    static Pose P(string n, float ex, float ey, float ez, float tx, float ty, float tz, float px = float.NaN, float py = 0, float fx = 0, float fy = 0, float fov = 60f)
        => new Pose { n = n, eye = new Vector3(ex, ey, ez), tgt = new Vector3(tx, ty, tz), player = new Vector3(px, py, 0), face = new Vector2(fx, fy), fov = fov, ortho = false };
    static Pose POrtho(string n, float cx, float cy, float hAbove, float orthoSize)
        => new Pose { n = n, eye = new Vector3(cx, cy, G + hAbove), tgt = new Vector3(cx, cy, G), player = new Vector3(float.NaN, 0, 0), fov = 60f, ortho = true, orthoSize = orthoSize };
    const float G = -1000f;
    const float GP = -3000f;
    static float playerGround;

    // C12 selection from R7 face-ID boundary analysis: (14, 34) is the highest-scoring open-sky (9/9) sunlit (8/9) diagonal paved-to-dirt
    // boundary window (20 L-corners in 4 x 4 m on the NW diagonal curving lane). Matched perspective close-up + top-down orthographic ROI.
    static readonly Pose[] Poses = {
        P("C01_rua_principal_wide",          6.0f, 10.9f, G + 1.75f,  44.0f, 13.0f, G + 3.2f, 10.5f, 11.2f, 1f, 0.1f),
        P("C02_plaza_uphill_vista",         35.5f, 27.0f, G + 1.75f,  30.0f, 62.0f, 20.0f,    34.3f, 29.0f, -0.2f, 1f),
        P("C04_f02_rua_s6_balcony",         61.6f, 28.1f, GP + 0.75f, 49.0f, 29.6f, GP + 4.6f, 58.70f, 28.53f, -2.85f, 0.36f),
        P("C07_south_downhill_vista",       27.0f, 12.0f, G + 2.1f,   27.0f, -150.0f, -32.0f, 27.0f, 9.6f, 0f, -1f),
        P("C08_aerial_360_context",        -45.0f, -55.0f, 85.0f,     32.0f, 35.0f, 6.0f,     float.NaN),
        P("C09_home_v10_vs_neighbors",      33.0f, 11.6f, G + 2.6f,   22.0f, 22.5f, G + 4.6f, float.NaN),
        P("C10_rotated_house_brick_closeup", 9.26f, 52.2f, 7.63f,      8.17f, 47.4f, 6.6f,    float.NaN),
        // Stage B3 hero close-ups (fixed numeric poses, identical for R9 and R10):
        P("C12_smooth_road_edge_closeup",   17.4f, 31.8f, G + 1.85f,  12.6f, 35.2f, G + 0.05f, float.NaN, 0, 0, 0, 52f),
        POrtho("C12_ortho_road_edge_roi",   13.6f, 34.4f, 22.0f, 3.2f),
        P("C13_foliage_and_plaza_tree",     37.5f, 32.5f, 4.40f,      28.5f, 33.8f, 6.20f,     32.0f, 31.4f, -0.7f, 0.7f, 62f),
    };

    static Vector3 U(Vector3 b) => new Vector3(-b.x, b.z, -b.y);
    static float Ground(float bx, float by)
    {
        var hits = Physics.RaycastAll(new Vector3(-bx, 200f, -by), Vector3.down, 400f, ~0, QueryTriggerInteraction.Ignore)
            .Where(h => h.collider.GetComponentInParent<Favela.PlayableController>() == null).OrderBy(h => h.distance).ToList();
        return hits.Count > 0 ? hits[0].point.y : 0f;
    }
    static Vector3 Resolve(Vector3 b) => b.z < -2500f ? new Vector3(b.x, b.y, playerGround + (b.z - GP)) : b.z < -100f ? new Vector3(b.x, b.y, Ground(b.x, b.y) + (b.z - G)) : b;

    static Transform player; static Vector3 spawn; static Quaternion spawnRot; static Camera capCam;
    static void PlacePose(Pose p)
    {
        if (!float.IsNaN(p.player.x))
        {
            float gy = Ground(p.player.x, p.player.y); playerGround = gy;
            player.position = new Vector3(-p.player.x, gy + 0.001f, -p.player.y);
            player.rotation = Quaternion.LookRotation(new Vector3(-p.face.x, 0f, -p.face.y), Vector3.up);
        }
        else { player.position = spawn; player.rotation = spawnRot; }
        Vector3 eye = U(Resolve(p.eye)), tgt = U(Resolve(p.tgt));
        capCam.orthographic = p.ortho;
        if (p.ortho)
        {
            capCam.orthographicSize = p.orthoSize;
            capCam.transform.SetPositionAndRotation(eye, Quaternion.LookRotation(Vector3.down, Vector3.back));   // top of image = Blender +Y (north)
        }
        else
        {
            capCam.fieldOfView = p.fov;
            capCam.transform.SetPositionAndRotation(eye, Quaternion.LookRotation(tgt - eye, Vector3.up));
        }
    }

    static Texture2D Render(int w, int h, out double ms)
    {
        var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 };
        rt.Create();
        var sw = new Stopwatch();
        for (int pass = 0; pass < 6; pass++)
        {
            if (pass == 2) sw.Start();
            var req = new RenderPipeline.StandardRequest { destination = rt };
            if (RenderPipeline.SupportsRenderRequest(capCam, req)) RenderPipeline.SubmitRenderRequest(capCam, req);
            else { capCam.targetTexture = rt; capCam.Render(); capCam.targetTexture = null; }
        }
        GL.Flush();
        var prev = RenderTexture.active; RenderTexture.active = rt;
        var tex = new Texture2D(w, h, TextureFormat.RGB24, false);
        tex.ReadPixels(new Rect(0, 0, w, h), 0, 0); tex.Apply(); RenderTexture.active = prev;
        sw.Stop(); ms = sw.Elapsed.TotalMilliseconds / 4.0;
        rt.Release(); UnityEngine.Object.DestroyImmediate(rt);
        return tex;
    }

    static void SetupCapture(string scenePath)
    {
        EditorSceneManager.OpenScene(scenePath, OpenSceneMode.Single);
        Physics.SyncTransforms();
        capCam = GameObject.Find("Main Camera").GetComponent<Camera>();
        foreach (var mb in capCam.GetComponents<MonoBehaviour>()) if (!(mb is UniversalAdditionalCameraData)) mb.enabled = false;
        var pc = UnityEngine.Object.FindFirstObjectByType<Favela.PlayableController>();
        player = pc.transform; spawn = player.position; spawnRot = player.rotation;
    }

    public static void Capture()
    {
        string scenePath = Arg("-b3Scene", R10Scene), outDir = Arg("-b3CaptureDir", Path.Combine(ProjectDir(), "B3Captures")), tag = Arg("-b3Tag", "R10");
        string only = Arg("-b3Only", "");
        Directory.CreateDirectory(outDir);
        var log = new List<string>();
        int code = 0;
        try
        {
            SetupCapture(scenePath);
            const int w = 1280, h = 720;
            foreach (var p in Poses)
            {
                if (only.Length > 0 && !only.Split(',').Any(k => p.n.StartsWith(k))) continue;
                PlacePose(p);
                var tex = Render(w, h, out double ms);
                File.WriteAllBytes(Path.Combine(outDir, $"{p.n}__{tag}.jpg"), tex.EncodeToJPG(82));
                var px = tex.GetPixels32(); int clip = 0, black = 0; double sum = 0;
                foreach (var c in px) { float l = (0.2126f * c.r + 0.7152f * c.g + 0.0722f * c.b); sum += l; if (l >= 254f) clip++; if (l <= 6f) black++; }
                var re = Resolve(p.eye); var rt = Resolve(p.tgt);
                log.Add($"{p.n} {tag}: eye B({re.x:0.00},{re.y:0.00},{re.z:0.00}) target B({rt.x:0.00},{rt.y:0.00},{rt.z:0.00}) {(p.ortho ? $"orthoSize {p.orthoSize}" : $"fov {p.fov}")}; " +
                        $"mean luma {sum / px.Length:0.0}, clipped {100.0 * clip / px.Length:0.00}%, crushed {100.0 * black / px.Length:0.00}%, editor render {ms:0.0} ms/frame (batchmode CPU wall)");
                UnityEngine.Object.DestroyImmediate(tex);
            }
            var sh = Shader.Find(ShaderName);
            if (sh != null)
            {
                var em = ShaderUtil.GetShaderMessages(sh).Count(m => m.severity == UnityEditor.Rendering.ShaderCompilerMessageSeverity.Error);
                log.Add($"shader messages after rendering: {em} errors");
                if (em > 0) code = 3;
            }
        }
        catch (Exception e) { log.Add("EXCEPTION " + e); code = 2; }
        File.WriteAllLines(Path.Combine(outDir, $"capture_log_{tag}.txt"), log);
        Debug.Log($"B3_CAPTURE_DONE tag={tag} shots={log.Count} code={code}");
        EditorApplication.Exit(code);
    }

    // ======================================================================================== DIAG: SSAO / shadows / fog on Favela/TerrainSplatLit
    [Serializable] class DiagRow { public string pose, feature; public int splatPixels; public float meanLumaOn, meanLumaOff, meanAbsDelta, pctChanged; }
    [Serializable] class DiagReport { public bool passed; public List<DiagRow> rows = new List<DiagRow>(); public List<string> notes = new List<string>(); }

    public static void Diag()
    {
        string outDir = Arg("-b3CaptureDir", Path.Combine(ProjectDir(), "B3Diag"));
        Directory.CreateDirectory(outDir);
        var rep = new DiagReport(); int code = 2;
        try
        {
            SetupCapture(R10Scene);
            var sh = Shader.Find(ShaderName);
            var active = (QualitySettings.renderPipeline as UniversalRenderPipelineAsset) ?? (UniversalRenderPipelineAsset)GraphicsSettings.defaultRenderPipeline;
            var ssao = active.rendererDataList[1].rendererFeatures.OfType<ScreenSpaceAmbientOcclusion>().First();
            var sun = RenderSettings.sun;
            var renderers = UnityEngine.Object.FindObjectsByType<Renderer>(FindObjectsInactive.Include, FindObjectsSortMode.None);
            var unlit = Shader.Find("Universal Render Pipeline/Unlit");
            var white = new Material(unlit); white.SetColor("_BaseColor", Color.white);
            var black = new Material(unlit); black.SetColor("_BaseColor", Color.black);
            const int w = 960, h = 540;
            foreach (var pn in new[] { "C01_rua", "C02_plaza", "C12_smooth" })
            {
                var p = Poses.First(x => x.n.StartsWith(pn));
                PlacePose(p);
                var saved = renderers.ToDictionary(r => r, r => r.sharedMaterials);
                foreach (var r in renderers) r.sharedMaterials = r.sharedMaterials.Select(m => m != null && m.shader == sh ? white : black).ToArray();
                var clear = capCam.clearFlags; var bg = capCam.backgroundColor; bool fog = RenderSettings.fog; var acd = capCam.GetComponent<UniversalAdditionalCameraData>(); bool post = acd.renderPostProcessing;
                capCam.clearFlags = CameraClearFlags.SolidColor; capCam.backgroundColor = Color.black; RenderSettings.fog = false; acd.renderPostProcessing = false;
                var maskTex = Render(w, h, out _);
                foreach (var kv in saved) kv.Key.sharedMaterials = kv.Value;
                capCam.clearFlags = clear; capCam.backgroundColor = bg; RenderSettings.fog = fog; acd.renderPostProcessing = post;
                var mask = maskTex.GetPixels32().Select(c => c.r > 127).ToArray();
                File.WriteAllBytes(Path.Combine(outDir, $"{pn}_mask.png"), maskTex.EncodeToPNG());

                var baseTex = Render(w, h, out _); var basePx = baseTex.GetPixels32();
                File.WriteAllBytes(Path.Combine(outDir, $"{pn}_on.jpg"), baseTex.EncodeToJPG(85));
                foreach (var feat in new[] { "SSAO", "SunShadows", "Fog" })
                {
                    if (feat == "SSAO") ssao.SetActive(false); else if (feat == "SunShadows") sun.shadows = LightShadows.None; else RenderSettings.fog = false;
                    var offTex = Render(w, h, out _); var offPx = offTex.GetPixels32();
                    if (feat == "SSAO") ssao.SetActive(true); else if (feat == "SunShadows") sun.shadows = LightShadows.Soft; else RenderSettings.fog = true;
                    File.WriteAllBytes(Path.Combine(outDir, $"{pn}_{feat}_off.jpg"), offTex.EncodeToJPG(85));
                    int n = 0, changed = 0; double on = 0, off = 0, ad = 0;
                    for (int i = 0; i < mask.Length; i++)
                    {
                        if (!mask[i]) continue;
                        float a = 0.2126f * basePx[i].r + 0.7152f * basePx[i].g + 0.0722f * basePx[i].b;
                        float b = 0.2126f * offPx[i].r + 0.7152f * offPx[i].g + 0.0722f * offPx[i].b;
                        n++; on += a; off += b; ad += Mathf.Abs(a - b); if (Mathf.Abs(a - b) > 2f) changed++;
                    }
                    rep.rows.Add(new DiagRow {
                        pose = p.n, feature = feat, splatPixels = n,
                        meanLumaOn = (float)(on / Math.Max(n, 1)), meanLumaOff = (float)(off / Math.Max(n, 1)),
                        meanAbsDelta = (float)(ad / Math.Max(n, 1)), pctChanged = 100f * changed / Math.Max(n, 1)
                    });
                    UnityEngine.Object.DestroyImmediate(offTex);
                }
                UnityEngine.Object.DestroyImmediate(baseTex); UnityEngine.Object.DestroyImmediate(maskTex);
            }
            rep.notes.Add("feature toggles were applied in memory only (SSAO SetActive, SUN_Warm shadows, RenderSettings.fog) and restored; R10 and renderer asset were never saved by Diag");
            rep.passed = rep.rows.All(r => r.splatPixels > 1000) && new[] { "SSAO", "SunShadows", "Fog" }.All(f => rep.rows.Where(r => r.feature == f).Max(r => r.pctChanged) > 2f);
            code = rep.passed ? 0 : 2;
        }
        catch (Exception e) { rep.notes.Add("EXCEPTION " + e); }
        File.WriteAllText(Arg("-b3Report", Path.Combine(ProjectDir(), "B3DiagReport.json")), JsonUtility.ToJson(rep, true));
        Debug.Log($"B3_DIAG passed={rep.passed} rows={rep.rows.Count}");
        EditorApplication.Exit(code);
    }
}
