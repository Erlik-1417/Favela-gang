// A-SCENE1-CORNER-03 (from A-SCENE1-CORNER-02 and -01): imports the textured corner, makes its M_S1_* materials and puts it into the scene of the ninth mockup. Runs only in the disposable Unity copy.
// The mockup's grey houses lose their renderers and keep their mesh colliders; the new models have none. Only the lane brings its own smooth walking surface.
using System; using System.Collections.Generic; using System.IO; using System.Linq; using UnityEditor; using UnityEngine; using UnityEngine.Rendering;
public static partial class S1Build
{
    const string S1Mat = "Assets/Favela/Materials/Scene1", S1Tex = "Assets/Favela/Textures/Scene1", S1Fbx = "Assets/Favela/Models/Scene1CornerR1/favela_scene1_corner_r1.fbx", B2 = "Assets/Favela/Materials/StageB2/M_B2_";
    [Serializable] class GMap { public float min_x, min_z, size_x, size_z, min_y, max_y; }
    [Serializable] class CornerJson { public GMap ground_height_map; public float[] lane_uv_rect, wedge_uv_rect; }
    static CornerJson CJ; static GameObject cornerRoot;
    static Texture2D Tex(string n) => AssetDatabase.LoadAssetAtPath<Texture2D>($"{S1Tex}/{n}.png") ?? throw new Exception("texture missing: " + n);
    static void ImportTex(string n, bool srgb, bool normal, bool clamp, bool height = false)
    {
        var im = (TextureImporter)AssetImporter.GetAtPath($"{S1Tex}/{n}.png"); im.textureType = normal ? TextureImporterType.NormalMap : TextureImporterType.Default; im.sRGBTexture = srgb; im.npotScale = TextureImporterNPOTScale.None; im.maxTextureSize = 4096;
        im.wrapMode = clamp ? TextureWrapMode.Clamp : TextureWrapMode.Repeat; im.mipmapEnabled = !height; im.anisoLevel = height ? 1 : 8; im.alphaSource = height || normal ? TextureImporterAlphaSource.None : TextureImporterAlphaSource.FromInput; im.textureCompression = height ? TextureImporterCompression.Uncompressed : TextureImporterCompression.CompressedHQ;
        var ps = im.GetPlatformTextureSettings("Standalone"); ps.overridden = height; if (height) ps.format = TextureImporterFormat.R16; ps.maxTextureSize = 4096; im.SetPlatformTextureSettings(ps); im.SaveAndReimport();
    }
    static readonly Dictionary<string, Color> means = new Dictionary<string, Color>();
    /// <summary>Average linear colour of a base texture, so that tint = wanted colour / average gives the drawing's colour.</summary>
    static Color Mean(Texture t)
    {
        if (t == null) return Color.white; var p = AssetDatabase.GetAssetPath(t); if (means.TryGetValue(p, out var c)) return c; var x = new Texture2D(2, 2); x.LoadImage(File.ReadAllBytes(p)); var px = x.GetPixels32(); double r = 0, g = 0, b = 0; int n = 0;
        for (int i = 0; i < px.Length; i += 7) { var q = ((Color)px[i]).linear; r += q.r; g += q.g; b += q.b; n++; } UnityEngine.Object.DestroyImmediate(x); return means[p] = new Color((float)(r / n), (float)(g / n), (float)(b / n));
    }
    /// <summary>Creates or updates a material in place, so that its GUID stays.</summary>
    static Material Make(string n, Material src)
    {
        var path = $"{S1Mat}/M_S1_{n}.mat"; var m = AssetDatabase.LoadAssetAtPath<Material>(path); if (m == null) { m = new Material(src); AssetDatabase.CreateAsset(m, path); } else { m.shader = src.shader; m.CopyPropertiesFromMaterial(src); } m.name = "M_S1_" + n; return m;
    }
    static Material B2Mat(string n) => AssetDatabase.LoadAssetAtPath<Material>(B2 + n + ".mat") ?? throw new Exception("M_B2 material missing: " + n);
    /// <summary>Copy of an existing material with the drawing's colour (linear) and, for walls, the ground map of this corner. set: property=value pairs.</summary>
    static Material Wall(string n, string src, float r, float g, float b, params (string k, float v)[] set)
    {
        var s = B2Mat(src); var m = Make(n, s); if (r >= 0) { var a = Mean(s.GetTexture("_BaseMap")); m.SetColor("_BaseColor", new Color(r / a.r, g / a.g, b / a.b, 1).gamma); }
        if (m.HasProperty("_GroundHeightMap")) { var h = CJ.ground_height_map; m.SetTexture("_GroundHeightMap", Tex("T_S1_GroundHeightMap")); m.SetVector("_GroundBounds", new Vector4(h.min_x, h.min_z, 1 / h.size_x, 1 / h.size_z)); m.SetVector("_GroundHeightRange", new Vector4(h.min_y, h.max_y, 0, 0)); }
        foreach (var (k, v) in set) { if (!m.HasProperty(k)) throw new Exception($"{n}: no property {k}"); m.SetFloat(k, v); } EditorUtility.SetDirty(m); return m;
    }
    static Texture2D Photo(string n) => AssetDatabase.LoadAssetAtPath<Texture2D>($"{S1Tex}/painted_plaster_wall_{n}_2k.jpg") ?? throw new Exception("photo missing: " + n);
    static readonly Color PhotoMean = new Color(.409f, .368f, .352f);   // average linear colour of the photo, from the brief
    static void ImportPhoto(string n, bool srgb, bool normal)
    {
        var im = (TextureImporter)AssetImporter.GetAtPath($"{S1Tex}/painted_plaster_wall_{n}_2k.jpg"); im.textureType = normal ? TextureImporterType.NormalMap : TextureImporterType.Default; im.sRGBTexture = srgb; im.maxTextureSize = 2048; im.wrapMode = TextureWrapMode.Repeat; im.mipmapEnabled = true; im.filterMode = FilterMode.Trilinear; im.anisoLevel = 8; im.alphaSource = TextureImporterAlphaSource.None; im.textureCompression = TextureImporterCompression.CompressedHQ; im.SaveAndReimport();
    }
    /// <summary>The two small maps of the broken edges: smooth fine noise with mip levels, and one random point per cell without any filter.</summary>
    static void ImportBreak(string n, bool points)
    {
        var im = (TextureImporter)AssetImporter.GetAtPath($"{S1Tex}/{n}.png"); im.textureType = TextureImporterType.Default; im.sRGBTexture = false; im.npotScale = TextureImporterNPOTScale.None; im.maxTextureSize = 2048; im.wrapMode = TextureWrapMode.Repeat; im.filterMode = points ? FilterMode.Point : FilterMode.Trilinear; im.mipmapEnabled = !points; im.anisoLevel = 1; im.alphaSource = TextureImporterAlphaSource.None; im.textureCompression = TextureImporterCompression.Uncompressed;
        var ps = im.GetPlatformTextureSettings("Standalone"); ps.overridden = true; ps.format = points ? TextureImporterFormat.RGB24 : TextureImporterFormat.R8; ps.maxTextureSize = 2048; im.SetPlatformTextureSettings(ps); im.SaveAndReimport();
    }
    /// <summary>Painted plaster of this corner: the wear of an existing plaster material, the photo as surface, and broken edges. band: height of the band's top and the threshold below it; wall and band of one house carry the same values.</summary>
    static Material Plaster(string n, string src, float r, float g, float b, (string k, float v)[] set, float bandY = -1000, float below = .75f)
    {
        var old = Wall(n, src, -1, 0, 0, set.Where(q => q.k != "_PeelMortarWidth").ToArray()); var keep = new Material(old); var sh = AssetDatabase.LoadAssetAtPath<Shader>("Assets/Favela/Shaders/FavelaTriplanarLitBroken.shader") ?? throw new Exception("shader missing"); if (ShaderUtil.ShaderHasError(sh)) throw new Exception("shader has errors");
        old.shader = sh; old.shaderKeywords = keep.shaderKeywords; old.SetTexture("_BaseMap", Photo("diff")); old.SetTexture("_BumpMap", Photo("nor_gl")); old.SetTexture("_RoughMap", Photo("rough")); old.SetFloat("_BumpScale", 1.2f); old.SetFloat("_Smoothness", 1); old.SetFloat("_SmoothnessMax", 1); old.SetVector("_TileScale", new Vector4(.5f, .5f, 0, 0)); old.SetVector("_TopTileScale", new Vector4(.5f, .5f, 0, 0)); old.SetVector("_TileOffset", new Vector4(.37f, .21f, 0, 0));
        old.SetColor("_BaseColor", new Color(r / PhotoMean.r, g / PhotoMean.g, b / PhotoMean.b, 1).gamma); old.SetVector("_PeelBand", new Vector4(bandY, below, .22f, 0)); old.SetVector("_PeelChips", new Vector4(.045f, .016f, 0, 0)); old.SetVector("_PeelDepth", new Vector4(.004f, .009f, 0, 0)); old.SetFloat("_CementTileScale", 1.1f); old.SetTexture("_BreakNoise", Tex("T_S1_BreakNoise")); old.SetTexture("_BreakCells", Tex("T_S1_BreakCells")); old.SetVector("_BreakMaps", new Vector4(1 / 5.76f, 1 / .36f, 512, 1536)); old.SetColor("_PeelMortarColor", new Color(Cement.r / PhotoMean.r, Cement.g / PhotoMean.g, Cement.b / PhotoMean.b, 1).gamma);
        UnityEngine.Object.DestroyImmediate(keep);
        // values of the old shader that the new one does not have would stay in the file
        var so = new SerializedObject(old); foreach (var list in new[] { "m_TexEnvs", "m_Floats", "m_Colors" }) { var a = so.FindProperty("m_SavedProperties." + list); for (int i = a.arraySize - 1; i >= 0; i--) if (!old.HasProperty(a.GetArrayElementAtIndex(i).FindPropertyRelative("first").stringValue)) a.DeleteArrayElementAtIndex(i); } so.ApplyModifiedPropertiesWithoutUndo(); EditorUtility.SetDirty(old); return old;
    }
    static readonly Color C02Tint = new Color(.63f, .55f, .27f);        // slanted house: yellow
    static readonly Color Cement = new Color(.315f, .37f, .385f);       // grey under the warm light of the scene
    /// <summary>Copy whose tint is the source's tint times a linear factor.</summary>
    static Material Times(string n, float r, float g, float b) { var m = Wall(n, n, -1, 0, 0); var c = B2Mat(n).GetColor("_BaseColor").linear; m.SetColor("_BaseColor", new Color(c.r * r, c.g * g, c.b * b, 1).gamma); return m; }
    static Material LitMat(string n, Color linear, float smooth) { var m = Make(n, new Material(Shader.Find("Universal Render Pipeline/Lit"))); m.SetColor("_BaseColor", linear.gamma); m.SetFloat("_Smoothness", smooth); m.SetFloat("_Metallic", 0); EditorUtility.SetDirty(m); return m; }
    static Dictionary<string, Material> CornerMaterials()
    {
        (string, float)[] Set(float scale, float cut, float damp) => new[] { ("_PeelScale", scale), ("_PeelThreshold", cut), ("_PeelMortarWidth", .014f), ("_DampStrength", damp), ("_DampHeight", .5f), ("_SunFade", .06f) }; var none = ("_PeelStrength", 0f); (string, float) Damp(float d) => ("_DampStrength", d);
        var M = new Dictionary<string, Material>
        {
            // the scene light is warmer than the light of the drawings, so the tints lean a little to the cool side; peel scale and threshold were searched so that fallen plaster lands near the approved places
            ["PlasterOld_Turq"] = Plaster("PlasterOld_Turq", "PlasterOld_Turq", .32f, .56f, .605f, Set(1.23f, .645f, .4f), 5.75f, .72f), ["Dado_Turq"] = Plaster("Dado_Turq", "PlasterOld_Turq", .14f, .33f, .37f, Set(1.23f, .645f, .4f), 5.75f, .72f),
            ["PlasterOld_White"] = Plaster("PlasterOld_White", "PlasterOld_White", .68f, .76f, .87f, Set(1.9f, .63f, .4f), 5.62f, .80f), ["Dado_Blue"] = Plaster("Dado_Blue", "PlasterOld_Blue", .15f, .29f, .47f, Set(1.9f, .63f, .4f), 5.62f, .80f),
            ["PlasterOld_Sage"] = Plaster("PlasterOld_Sage", "PlasterOld_Ochre", .48f, .56f, .44f, Set(1.94f, .693f, .45f)), ["PlasterInc_Sage"] = Plaster("PlasterInc_Sage", "PlasterInc_Sage", .47f, .57f, .46f, Set(1.94f, .693f, .4f)),
            ["Render_Grey"] = Wall("Render_Grey", "WallConcrete", .43f, .47f, .53f, Damp(.4f), ("_StreakStrength", .5f)), ["Render_Splash"] = Wall("Render_Splash", "WallConcrete", .34f, .38f, .44f, Damp(.5f), ("_MacroVariationStrength", .16f)),
            ["White_Trim"] = Wall("White_Trim", "PlasterOld_White", .80f, .82f, .80f, none, Damp(0), ("_SunFade", .05f)),
            ["Door_Metal_Grey"] = Wall("DoorMetal_Grey", "DoorMetal_Grey", .36f, .39f, .42f), ["Door_Metal_Maroon"] = Wall("DoorMetal_Maroon", "DoorMetal_Maroon", .36f, .10f, .08f), ["Door_Wood"] = B2Mat("DoorWood"),
            ["Frame_White"] = B2Mat("Frame_White"), ["Frame_Alu"] = B2Mat("Frame_Alu"), ["Frame_Wood"] = Wall("Frame_Wood", "Frame_Wood", .26f, .16f, .09f), ["Shutter_White"] = Wall("Shutter_White", "Frame_White", .70f, .72f, .68f), ["Shutter_Green"] = Wall("Shutter_Green", "DoorMetal_Green", .18f, .34f, .28f),
            ["Brick"] = Times("Brick", 1.08f, 1.5f, 1.85f), ["Concrete"] = Times("Concrete", 1.05f, 1.22f, 1.48f), ["Concrete_Sill"] = Times("ConcreteSill", 1.05f, 1.22f, 1.48f), ["Glass"] = B2Mat("Glass"), ["Grille"] = B2Mat("Grille"), ["Metal_Dark"] = B2Mat("Metal_Dark"), ["Meter"] = Wall("Meter", "PVC", .42f, .45f, .46f), ["PVC"] = Wall("PVC", "PVC", .62f, .65f, .64f), ["Rebar"] = B2Mat("Rebar"), ["Cable"] = B2Mat("Cable"), ["Tank_Blue"] = Wall("Tank_Blue", "Tank_Blue", .06f, .20f, .50f),
            ["Cloth_White"] = B2Mat("Cloth_White"), ["Cloth_Red"] = B2Mat("Cloth_Red"), ["Cloth_Blue"] = B2Mat("Cloth_Blue"), ["Cloth_Yellow"] = B2Mat("Cloth_Yellow"),
            ["C02_PlasterOld_Ochre"] = Plaster("C02_PlasterOld_Ochre", "PlasterOld_Ochre", C02Tint.r, C02Tint.g, C02Tint.b, new (string, float)[0]), ["C02_Plinth"] = Wall("C02_Plinth", "Plinth", -1, 0, 0),
        };
        foreach (var (k, s) in new[] { ("Brick", "Brick"), ("Concrete", "Concrete"), ("Concrete_Sill", "ConcreteSill"), ("Corrugated", "Corrugated"), ("Door_Metal_Blue", "DoorMetal_Blue"), ("Door_Wood", "DoorWood"), ("Frame_Alu", "Frame_Alu"), ("Frame_White", "Frame_White"), ("Glass", "Glass"), ("Grille", "Grille"), ("Metal_Dark", "Metal_Dark"), ("Meter", "Meter"), ("PVC", "PVC"), ("Tank_Blue", "Tank_Blue"), ("Cloth_White", "Cloth_White"), ("Cloth_Red", "Cloth_Red"), ("Cloth_Blue", "Cloth_Blue"), ("Cloth_Yellow", "Cloth_Yellow") }) M["C02_" + k] = B2Mat(s);
        var sheet = M["Corrugated"] = LitMat("SheetRust", new Color(.80f, .92f, 1.08f), 1); sheet.SetTexture("_BaseMap", Tex("T_S1_SheetRust_BaseSmooth")); sheet.SetTextureScale("_BaseMap", Vector2.one / 2.4f); sheet.SetFloat("_SmoothnessTextureChannel", 1); sheet.EnableKeyword("_SMOOTHNESS_TEXTURE_ALBEDO_CHANNEL_A");
        // the lane: one unique colour + smoothness map and one unique normal map for this lane, plus a tiling concrete grain that every lane can share
        var R = CJ.lane_uv_rect; var tile = new Vector2((R[2] - R[0]) / 1.2f, (R[3] - R[1]) / 1.2f); var lane = M["Lane"] = LitMat("Lane_Corner", Color.white, 1); lane.SetTexture("_BaseMap", Tex("T_S1_Lane_BaseSmooth")); lane.SetFloat("_SmoothnessTextureChannel", 1); lane.EnableKeyword("_SMOOTHNESS_TEXTURE_ALBEDO_CHANNEL_A");
        lane.SetTexture("_BumpMap", Tex("T_S1_Lane_Normal")); lane.SetFloat("_BumpScale", 1); lane.EnableKeyword("_NORMALMAP"); lane.SetTexture("_DetailMask", Tex("T_S1_Lane_DetailMask")); lane.SetTexture("_DetailAlbedoMap", Tex("T_S1_ConcreteDetail_Grain")); lane.SetTexture("_DetailNormalMap", Tex("T_S1_ConcreteDetail_Normal")); lane.SetTextureScale("_DetailAlbedoMap", tile); lane.SetFloat("_DetailAlbedoMapScale", 1); lane.SetFloat("_DetailNormalMapScale", 1); lane.EnableKeyword("_DETAIL_MULX2");
        // water: a clear film over wet concrete. No metal, which would hide the ground: the darker concrete is in the colour map, and the strength of the mirror is the colour of the detail mask, used as specular map
        lane.SetFloat("_WorkflowMode", 0); lane.EnableKeyword("_SPECULAR_SETUP"); lane.SetTexture("_SpecGlossMap", Tex("T_S1_Lane_DetailMask")); lane.EnableKeyword("_METALLICSPECGLOSSMAP"); lane.SetFloat("_Smoothness", 1);
        // the wedge beside the slanted house: its own small maps, the same shared grain in the same phase
        var W = CJ.wedge_uv_rect; var wedge = M["Wedge"] = Make("Lane_Wedge", lane); wedge.SetTexture("_BaseMap", Tex("T_S1_Wedge_BaseSmooth")); wedge.SetTexture("_BumpMap", Tex("T_S1_Wedge_Normal")); wedge.SetTexture("_DetailMask", null); wedge.SetTexture("_SpecGlossMap", null); wedge.DisableKeyword("_METALLICSPECGLOSSMAP"); wedge.DisableKeyword("_SPECULAR_SETUP"); wedge.SetFloat("_WorkflowMode", 1); wedge.SetFloat("_Metallic", 0); wedge.SetTextureScale("_DetailAlbedoMap", new Vector2((W[2] - W[0]) / 1.2f, (W[3] - W[1]) / 1.2f)); wedge.SetTextureOffset("_DetailAlbedoMap", new Vector2(Mathf.Repeat((W[0] - R[0]) / 1.2f, 1), Mathf.Repeat((W[1] - R[1]) / 1.2f, 1)));
        // cracks: unlit strips that darken whatever wall is behind them, so light and shade stay right
        var crack = M["Crack"] = Make("PlasterCrack", new Material(Shader.Find("Universal Render Pipeline/Unlit"))); crack.SetTexture("_BaseMap", Tex("T_S1_CrackStrip")); crack.SetColor("_BaseColor", new Color(.30f, .28f, .26f, 1).gamma); crack.SetFloat("_Surface", 1); crack.SetFloat("_Blend", 3); crack.SetFloat("_Cull", 2); crack.SetFloat("_ZWrite", 0); UnityEditor.BaseShaderGUI.SetupMaterialBlendMode(crack); crack.EnableKeyword("_SURFACE_TYPE_TRANSPARENT"); crack.EnableKeyword("_ALPHAMODULATE_ON"); crack.SetShaderPassEnabled("ShadowCaster", false); crack.SetShaderPassEnabled("DepthOnly", false); Say($"crack material: blend {crack.GetFloat("_SrcBlend")}/{crack.GetFloat("_DstBlend")}, z-write {crack.GetFloat("_ZWrite")}, queue {crack.renderQueue}, keywords {string.Join(" ", crack.shaderKeywords)}");
        var weed = M["Weed"] = LitMat("Weed", new Color(.12f, .19f, .05f), .1f); weed.SetFloat("_Cull", 0); weed.doubleSidedGI = true;
        LitMat("GatePaint_Dark", new Color(.045f, .055f, .06f), .38f); M["Collider"] = B2Mat("Concrete"); foreach (var m in M.Values) EditorUtility.SetDirty(m); AssetDatabase.SaveAssets(); return M;
    }
    static void Corner(Func<string, GameObject> F)
    {
        CJ = JsonUtility.FromJson<CornerJson>(File.ReadAllText(S1Fbx.Replace(".fbx", ".json"))); if (!AssetDatabase.IsValidFolder(S1Mat)) AssetDatabase.CreateFolder("Assets/Favela/Materials", "Scene1");
        AssetDatabase.Refresh(); ImportTex("T_S1_Lane_BaseSmooth", true, false, true); ImportTex("T_S1_Lane_Normal", false, true, true); ImportTex("T_S1_Lane_DetailMask", false, false, true); ImportTex("T_S1_ConcreteDetail_Grain", false, false, false); ImportTex("T_S1_ConcreteDetail_Normal", false, true, false); ImportTex("T_S1_SheetRust_BaseSmooth", true, false, false); ImportTex("T_S1_GroundHeightMap", false, false, true, true); ImportTex("T_S1_Wedge_BaseSmooth", true, false, true); ImportTex("T_S1_Wedge_Normal", false, true, true); ImportTex("T_S1_CrackStrip", true, false, true); ImportBreak("T_S1_BreakNoise", false); ImportBreak("T_S1_BreakCells", true); ImportPhoto("diff", true, false); ImportPhoto("nor_gl", false, true); ImportPhoto("rough", false, false);
        var M = CornerMaterials(); var im = (ModelImporter)AssetImporter.GetAtPath(S1Fbx); im.globalScale = 1; im.importNormals = ModelImporterNormals.Import; im.importTangents = ModelImporterTangents.CalculateMikk; im.addCollider = false; im.importCameras = im.importLights = false; im.importAnimation = false; im.animationType = ModelImporterAnimationType.None; im.meshCompression = ModelImporterMeshCompression.Off; im.materialImportMode = ModelImporterMaterialImportMode.ImportViaMaterialDescription;
        foreach (var k in im.GetExternalObjectMap().Keys.ToList()) im.RemoveRemap(k); foreach (var k in M) im.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), "S1_" + k.Key), k.Value); im.SaveAndReimport();
        cornerRoot = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(S1Fbx)); cornerRoot.name = "S1_Corner_R3"; int parts = 0, bad = 0;
        foreach (var r in cornerRoot.GetComponentsInChildren<MeshRenderer>(true))
        {
            parts++; foreach (var m in r.sharedMaterials) if (m == null || !AssetDatabase.GetAssetPath(m).StartsWith("Assets/Favela/Materials/")) { bad++; Say($"MISSING material on {r.name}: {(m == null ? "none" : m.name)}"); } if (r.name.EndsWith("_Cracks")) r.shadowCastingMode = ShadowCastingMode.Off; GameObjectUtility.SetStaticEditorFlags(r.gameObject, StaticEditorFlags.BatchingStatic | StaticEditorFlags.ReflectionProbeStatic);
        }
        if (bad > 0) throw new Exception(bad + " materials of the corner are not mapped"); Say($"corner model: {parts} objects, 0 unmapped materials");
        Transform K(string n) => root.GetComponentsInChildren<Transform>(true).Where(t => t.name == n).Single();
        foreach (var n in new[] { "S1_E1", "S1_E2", "S1_E3", "S1_C3", "S1_Projection_S1_C3", "S1_E1_Openings", "S1_E2_Openings", "S1_E3_Openings", "S1_C3_Openings", "S5B_C02_Details", "S5B_C02_Openings", "S5B_C02_Roof", "S5B_C02_Structure", "S5B_C02_Walls", "S5C_Edge_C02_Structure", "S1_Joint_E3_C02", "S1_Spot_2", "S1_STAIR_2" })
        { var r = K(n).GetComponent<MeshRenderer>(); r.enabled = false; Say($"renderer off, collider {(r.GetComponent<MeshCollider>() != null ? "kept" : "none")}: {n}"); }
        foreach (var n in new[] { "S1_Joint_C3_C03", "S1_Joint_E3_C01", "S1_IronGate_e3_threshold" }) { K(n).GetComponent<MeshRenderer>().sharedMaterial = M["Render_Grey"]; Say("cement: " + n); }
        K("S1_Closure_i").GetComponent<MeshRenderer>().sharedMaterial = AssetDatabase.LoadAssetAtPath<Material>($"{S1Mat}/M_S1_GatePaint_Dark.mat"); Say("dark painted sheet metal: S1_Closure_i");
        // one ground only: the old one is cut out of every ground object inside the lane area, renderer and collider
        var L = CJ.lane_uv_rect; var Q = CJ.wedge_uv_rect; var rect = new List<Vector2[]> { Rect(L[0], L[1], L[2], L[3]), Rect(Q[0], Q[1], Q[2], Q[3]) };
        foreach (var g in UnityEngine.Object.FindObjectsByType<MeshFilter>(FindObjectsInactive.Exclude, FindObjectsSortMode.InstanceID).Select(q => q.gameObject).Where(g => g.name.StartsWith("TERRAIN_")).ToList()) CutGround(g, rect, 0f, 7.5f, "Lane");
        var walk = cornerRoot.GetComponentsInChildren<Transform>().Single(t => t.name == "S1_Lane_Walk"); UnityEngine.Object.DestroyImmediate(walk.GetComponent<MeshRenderer>()); walk.gameObject.AddComponent<MeshCollider>().sharedMesh = walk.GetComponent<MeshFilter>().sharedMesh; Physics.SyncTransforms(); Say("walking surface: S1_Lane_Walk, collider only");
    }
    /// <summary>Takes a part of the colour out of the baked probe: a mirror in the wrong place is calm in grey and looks like a stain in red.</summary>
    static void Greyer(string path, float part)
    {
        var meta = File.ReadAllBytes(path + ".meta"); var im = (TextureImporter)AssetImporter.GetAtPath(path); im.textureShape = TextureImporterShape.Texture2D; im.isReadable = true; im.sRGBTexture = false; im.mipmapEnabled = false; im.npotScale = TextureImporterNPOTScale.None; im.maxTextureSize = 8192; im.textureCompression = TextureImporterCompression.Uncompressed; im.SaveAndReimport();
        var t = AssetDatabase.LoadAssetAtPath<Texture2D>(path); var px = t.GetPixels(); for (int i = 0; i < px.Length; i++) { float l = px[i].r * .2126f + px[i].g * .7152f + px[i].b * .0722f; px[i] = Color.Lerp(px[i], new Color(l, l, l, px[i].a), part); }
        var o = new Texture2D(t.width, t.height, TextureFormat.RGBAFloat, false, true); o.SetPixels(px); var b = o.EncodeToEXR(Texture2D.EXRFlags.CompressZIP); Say($"probe {t.width}x{t.height} {t.format}: {part:P0} of the colour taken out"); UnityEngine.Object.DestroyImmediate(o); File.WriteAllBytes(path, b); File.WriteAllBytes(path + ".meta", meta); AssetDatabase.ImportAsset(path, ImportAssetOptions.ForceUpdate);
    }
    /// <summary>Two baked reflection probes, baked after everything else stands. The first is the one of the second delivery (same place and box) for houses, glass, awnings and wedge. The second is only for the lane:
    /// 0.2 m above the near puddle, because without box projection a probe is right only for a mirror close to it. Its box lies far below the map, and the lane finds it through its probe anchor, so nothing else can pick it.</summary>
    static void CornerProbe()
    {
        Probe("S1_Lane_ReflectionProbe", U(10.6f, 41.2f, 5.9f), 0); var q = Probe("S1_Puddle_ReflectionProbe", U(10.25f, 38.5f, 4.75f), .5f); var away = new Vector3(0, -500, 0); q.center = away - q.transform.position; q.size = Vector3.one * 2;
        var an = new GameObject("S1_Puddle_ProbeAnchor").transform; an.SetParent(cornerRoot.transform, true); an.position = away; var lane = cornerRoot.GetComponentsInChildren<MeshRenderer>(true).Single(r => r.name == "S1_Lane"); lane.probeAnchor = an; Say($"probe anchor of {lane.name}: {an.position}; the lane takes its reflection only from {q.name}");
    }
    static ReflectionProbe Probe(string name, Vector3 at, float grey)
    {
        var L = CJ.lane_uv_rect; var g = new GameObject(name); g.transform.SetParent(cornerRoot.transform, true); g.transform.position = at; var p = g.AddComponent<ReflectionProbe>(); var a = U(L[0] + .6f, L[1], 2f); var b = U(13f, L[3], 11f);
        p.center = (a + b) / 2 - g.transform.position; p.size = new Vector3(Mathf.Abs(b.x - a.x), Mathf.Abs(b.y - a.y), Mathf.Abs(b.z - a.z)); p.resolution = 256; p.hdr = true; p.importance = 10; p.nearClipPlane = .1f; p.farClipPlane = 200; p.shadowDistance = 60; p.clearFlags = ReflectionProbeClearFlags.Skybox; p.mode = ReflectionProbeMode.Custom; p.renderDynamicObjects = true; p.boxProjection = true; /* has an effect only when the pipeline asset allows it */
        var hide = UnityEngine.Object.FindObjectsByType<Renderer>(FindObjectsInactive.Exclude, FindObjectsSortMode.None).Where(r => r.enabled && (r.transform.root.name == "Player" || r.GetComponentInParent<Favela.PlayableController>() != null)).ToList(); foreach (var r in hide) r.enabled = false;
        var path = $"{Dir}/{name}.exr"; bool done = Lightmapping.BakeReflectionProbe(p, path); foreach (var r in hide) r.enabled = true; AssetDatabase.ImportAsset(path); if (grey > 0) Greyer(path, grey); var c = AssetDatabase.LoadAssetAtPath<Cubemap>(path); p.customBakedTexture = c; if (!done || c == null) throw new Exception("reflection probe was not baked"); Say($"reflection probe baked: {path}, {c.width} px, box {p.size}"); return p;
    }
    /// <summary>Criterion 6: on a 5 cm grid over the floor the child can reach, a ray from 1.0 m above the visible ground down. Also visible height minus walking height.</summary>
    static void CornerCheck()
    {
        Physics.SyncTransforms(); var L = CJ.lane_uv_rect; var W = CJ.wedge_uv_rect; int wedgeRays = 0; D.BuildRegion(); var vis = new List<MeshCollider>(); foreach (var n in new[] { "S1_Lane", "S1_Wedge", "S1_Lane_Stair" }) { var t = cornerRoot.GetComponentsInChildren<Transform>().Single(q => q.name == n); var tmp = new GameObject("tmp_" + n); tmp.transform.SetPositionAndRotation(t.position, t.rotation); tmp.transform.localScale = t.lossyScale; var mc = tmp.AddComponent<MeshCollider>(); mc.sharedMesh = t.GetComponent<MeshFilter>().sharedMesh; vis.Add(mc); }
        Physics.SyncTransforms(); int rays = 0, steps = 0, holes = 0, second = 0, wrong = 0, noVis = 0, off = 0, onLane = 0; float lo = 9, hi = -9; var first = new SortedDictionary<string, int>(); var ex = new List<string>(); var dz = new List<float>(); var body = UnityEngine.Object.FindFirstObjectByType<Favela.PlayableController>().transform;
        var seen = new HashSet<Vector2Int>(); foreach (var c in D.ReachCells(1, 1).Concat(D.ReachCells(2, 1))) seen.Add(new Vector2Int(Mathf.RoundToInt(c.x * 10), Mathf.RoundToInt(c.y * 10)));
        foreach (var c in seen) for (int i = 0; i < 2; i++) for (int j = 0; j < 2; j++)
        {
            float x = c.x * .1f + i * .05f, y = c.y * .1f + j * .05f; bool inWedge = x > W[0] + .01f && x <= L[0] + .01f && y > W[1] && y < W[3]; if (!inWedge && (x < L[0] + .01f || x > L[2] - .01f || y < L[1] + .01f || y > L[3] - .01f)) continue; if (inWedge) wedgeRays++; float z = -99; string on = ""; foreach (var m in vis) if (m.Raycast(new Ray(U(x, y, 20), Vector3.down), out var h, 40) && h.point.y > z) { z = h.point.y; on = m.name; }
            var top = Physics.RaycastAll(U(x, y, 20), Vector3.down, 40).Where(h => h.collider.name.StartsWith("S5B_C02")).Select(h => h.point.y).Where(q => q < 5.2f).DefaultIfEmpty(-99).Max(); rays++; if (z < -50) { noVis++; if (ex.Count < 12) ex.Add($"no visible ground ({x:0.00},{y:0.00})"); continue; }
            var hits = Physics.RaycastAll(U(x, y, Mathf.Max(z, top) + 1f), Vector3.down, 12).Where(h => !vis.Contains(h.collider as MeshCollider) && !h.transform.IsChildOf(body)).OrderBy(h => h.distance).ToList(); if (hits.Count == 0) { holes++; if (ex.Count < 12) ex.Add($"hole ({x:0.00},{y:0.00})"); continue; }
            var n = hits[0].collider.name; first.TryGetValue(n, out int k); first[n] = k + 1; bool own = n == "S1_Lane_Walk" || n == "S1_STAIR_2" || n.StartsWith("S5B_C02") || n.StartsWith("S5C_Edge_C02"); if (!own && n.EndsWith("_Structure") && hits[0].point.y - z < .75f) steps++; else if (!own) { wrong++; if (ex.Count < 12) ex.Add($"first hit {n} ({x:0.00},{y:0.00}) z {hits[0].point.y:0.000}, visible {z:0.000}"); }
            if (hits.Any(h => h.collider.name.StartsWith("TERRAIN_") && h.collider.name != "TERRAIN_Stage1_Concrete_Gray")) { second++; if (ex.Count < 12) ex.Add($"old ground ({x:0.00},{y:0.00})"); }
            if (n == "S1_Lane_Walk" && (on == "tmp_S1_Lane" || on == "tmp_S1_Wedge")) { float d = z - hits[0].point.y; onLane++; lo = Mathf.Min(lo, d); hi = Mathf.Max(hi, d); dz.Add(Mathf.Abs(d)); if (Mathf.Abs(d) > .02f) { off++; if (ex.Count < 60) ex.Add($"visible - walking {d * 100:0.0} cm at ({x:0.00},{y:0.00})"); } }
        }
        foreach (var m in vis) UnityEngine.Object.DestroyImmediate(m.gameObject); dz.Sort(); Say($"CRITERION 6: {rays} rays, {wedgeRays} of them in the wedge; first hit {string.Join(", ", first.Select(q => q.Key + " " + q.Value))}; of these on doorsteps of the existing houses C01 and C03 {steps}; anything else {wrong}; holes {holes}; old ground under the lane {second}; no visible ground {noVis}; visible minus walking on the lane {lo * 100:0.00} to {hi * 100:0.00} cm over {onLane} points, 95 % within {(dz.Count > 0 ? dz[(int)(dz.Count * .95f)] * 100 : 0):0.00} cm, beyond 2 cm {off}"); foreach (var e in ex) Say("  " + e);
    }
}
