// A-STAGEB-MAT-01 task helper. Installed ONLY in the disposable Unity copy (Assets/StageB2Mat01/Editor/), never in the repository project.
//   Build:     imports the Stage B2 textures, creates the versioned M_B2_* material library (Favela/TriplanarLit + URP/Lit glass + backdrop walls),
//              and FavelaCompositionV2IntegratedR9_MatB2.unity = a byte copy of the protected R8 scene (R8 is never opened for writing) whose ONLY
//              edits are Renderer.sharedMaterials slots: CompositionV2R1 NEW_* / BO_* -> StageB2 M_B2_*, StageB1 M_BKD_Wall_* -> M_B2_BKD_Wall_*.
//   Verify:    structural parity of R9 against R8 with the fingerprint from the Stage B1 helper (verification/A-STAGEB-ATMOS-01), allow-listing ONLY
//              renderer m_Materials slots; shader integrity (passes, keywords, compile messages, SRP Batcher), remap completeness, protected hashes.
//   RouteTest: opens R9 and enters Play Mode; with -favelaCompV2R1SelfTest the existing PlayableSelfTestCompV2R1 runs (39 checks).
//   Capture:   edit-mode renders of matched poses C01-C10 for -b2Scene <path> into -b2CaptureDir <dir> with suffix -b2Tag <R8|R9>.
//   Diag:      on R9, renders C03/C04/C10 with SSAO / sun shadows / fog toggled IN MEMORY ONLY (never saved) plus an object-ID mask of
//              Favela/TriplanarLit pixels, and measures the luminance effect of each feature on triplanar surfaces.
//   Unity.exe -batchmode -projectPath <copy> -executeMethod FavelaStageB2Mat.<Build|Verify|RouteTest|Capture|Diag> ... -logFile <log>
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

public static class FavelaStageB2Mat
{
    const string Root = "Assets/Favela";
    const string R8Scene = Root + "/Scenes/FavelaCompositionV2IntegratedR8_AtmosB1.unity";
    const string R9Scene = Root + "/Scenes/FavelaCompositionV2IntegratedR9_MatB2.unity";
    const string ShaderPath = Root + "/Shaders/FavelaTriplanarLit.shader";
    const string ShaderName = "Favela/TriplanarLit";
    const string SrcMatDir = Root + "/Materials/CompositionV2R1";
    const string B1MatDir = Root + "/Materials/StageB1";
    const string MatDir = Root + "/Materials/StageB2";
    const string TexDir = Root + "/Textures";
    const string B2TexDir = Root + "/Textures/StageB2";
    const string BkdJson = Root + "/Models/StageB1Backdrop/favela_stageb1_backdrop_r1.json";
    const string PrefabPath = Root + "/Prefabs/PlayerMannequin_180cm.prefab";
    const string MannMat = Root + "/Materials/M_Mannequin_MatteGray.mat";
    const string Renderer1 = Root + "/Settings/FavelaURP_Renderer_StageB1.asset";
    const string PostFX1 = Root + "/Settings/FavelaPostFX_StageB1.asset";
    const string SkyMat = B1MatDir + "/M_Sky_RioLateAfternoon.mat";
    const string BkdRoot = "StageB1_Backdrop";
    static readonly string[] KeepSource = { "BO_SignText", "NEW_Sign_Board", "NEW_Sign_Text" };   // signage stays readable & intact (brief)

    // ======================================================================================== MATERIAL LIBRARY (single source of truth)
    class TexSet { public string b, n, m; public Vector2 tile; public TexSet(string name, float tu, float tv, string dir = TexDir) { b = $"{dir}/T_{name}_BaseColor.png"; n = $"{dir}/T_{name}_Normal.png"; m = $"{dir}/T_{name}_Mask.png"; tile = new Vector2(tu, tv); } }
    // tile = tiles per meter, identical to Home V10.1's M_* UV-space scales (V10 UVs are in meters): brick 0.81967 x 0.81301 (1.22 x 1.23 m tile), ...
    static readonly TexSet Brick = new TexSet("BrickCeramic", 0.81967f, 0.81301f), Plaster = new TexSet("PlasterPaint", 0.5f, 0.5f),
        Cast = new TexSet("ConcreteCast", 0.5f, 0.5f), GroundTex = new TexSet("ConcreteGround", 0.33333f, 0.33333f), Dirt = new TexSet("DirtGround", 0.5f, 0.5f),
        Galv = new TexSet("MetalGalvanized", 1f, 1f), Painted = new TexSet("MetalPainted", 1f, 1f), Rust = new TexSet("MetalRust", 2f, 2f),
        Wood = new TexSet("WoodWeathered", 1f, 1f), Asphalt = new TexSet("B2_Asphalt", 0.33333f, 0.33333f, B2TexDir),
        Corr = new TexSet("B2_Corrugated", 1f, 1f, B2TexDir), None = null;

    class Spec
    {
        public string name; public string[] src; public TexSet tex; public Color tint; public float smooth = 1f, metal = 0f, bump = 1f, occ = 1f;
        public bool wall = true; public float gain = 1f; public float macro = 0.07f, weather = 0.25f, top = 0.15f, sharp = 8f; public Color? wcol, topCol;
        public int theme;   // Revision 1 weathering theme (0 = none)
    }
    static Spec Th(this Spec s, int theme) { s.theme = theme; return s; }

    // ---------------- Revision 1: 3 reusable weathering themes (values written into the existing M_B2_* materials; no new materials, no decals).
    // Effective plaster smoothness = T_PlasterPaint Mask.A (mean 0.18, max 0.345, data/stageb2_textures.json) x smoothMul, capped at smoothMax.
    // peelThreshold = FBM cut for the target wall coverage (mortar + brick), from scripts/peel_coverage_calibration.js (400k samples, same noise).
    class Theme { public string name; public float smoothMul, smoothMax, bump, sunFade, damp, dampH, peelCoverage, peelThreshold, streak, weather; }
    static readonly Theme[] Themes = {
        null,
        new Theme { name = "Theme 1 - Lightly Worn",    smoothMul = 0.75f, smoothMax = 0.16f, bump = 1.30f, sunFade = 0.08f, damp = 0.40f, dampH = 0.35f, peelCoverage = 0.015f, peelThreshold = 0.752f, streak = 0.18f, weather = 0.18f },
        new Theme { name = "Theme 2 - Lived-In",        smoothMul = 0.62f, smoothMax = 0.14f, bump = 1.35f, sunFade = 0.14f, damp = 0.62f, dampH = 0.55f, peelCoverage = 0.05f,  peelThreshold = 0.697f, streak = 0.38f, weather = 0.22f },
        new Theme { name = "Theme 3 - Aged / Neglected", smoothMul = 0.50f, smoothMax = 0.12f, bump = 1.40f, sunFade = 0.24f, damp = 0.85f, dampH = 0.75f, peelCoverage = 0.10f,  peelThreshold = 0.657f, streak = 0.62f, weather = 0.30f },
    };
    const float PeelScale = 0.8f, PeelMortarWidth = 0.03f;
    static readonly Color DampColor = new Color(0.42f, 0.37f, 0.30f), MoldColor = new Color(0.33f, 0.36f, 0.27f), StreakColor = new Color(0.50f, 0.45f, 0.40f), MortarColor = new Color(0.63f, 0.62f, 0.59f);
    static bool Peels(Spec s) => s.theme > 0 && s.tex == Plaster;   // peeling only on painted plaster, never on brick / concrete / metal / wood / ground

    // ---------------- Revision 1: ground height map (real ground Y per world XZ cell, from R7 terrain / road / stair-platform colliders only)
    const string GroundMapPath = B2TexDir + "/T_B2_GroundHeightMap.png";
    const int GroundRes = 128;
    static readonly string[] GroundPrefixes = { "TERRAIN_", "STAIR_District_Platforms" };
    static Spec S(string name, TexSet t, string hex, params string[] src) { ColorUtility.TryParseHtmlString(hex, out var c); return new Spec { name = name, tex = t, tint = c, src = src }; }
    static Spec W(this Spec s, float macro, float weather, float top) { s.macro = macro; s.weather = weather; s.top = top; return s; }
    static Spec P(this Spec s, float smooth, float metal = 0f) { s.smooth = smooth; s.metal = metal; return s; }
    static Spec Tri(this Spec s) { s.wall = false; return s; }
    static Spec Gn(this Spec s, float g) { s.gain = g; return s; }   // tint gain > 1 (brighter than the Pass A map), sRGB multiplier

    // Tints are sRGB multipliers on the (near-white plaster / pre-coloured brick, concrete, metal, wood) Pass A maps, calibrated against the Home
    // V10.1 M_* palette under the Stage B1 ACES grade: M_Paint_Ochre #CBAC76, Coral #C99A8C, Turquoise #7DB3AA, BlueFaded #A6B4BF, OffWhite #E6DFCF.
    static readonly Spec[] Specs = {
        // ---- masonry & plaster (wall-aligned projection)
        S("M_B2_Brick", Brick, "#FFFFFF", "NEW_Brick").W(0.07f, 0.30f, 0.12f),                                   // raw tijolo baiano = Home V10 M_Brick_Ceramic
        S("M_B2_PlasterInc_Ochre", Plaster, "#CDAE7C", "NEW_PlasterInc_Ochre").W(0.07f, 0.25f, 0.15f).Th(2),
        S("M_B2_PlasterInc_Coral", Plaster, "#C99B8D", "NEW_PlasterInc_Coral").W(0.07f, 0.25f, 0.15f).Th(2),
        S("M_B2_PlasterInc_Turq", Plaster, "#82B2A9", "NEW_PlasterInc_Turq").W(0.07f, 0.25f, 0.15f).Th(1),
        S("M_B2_PlasterInc_Blue", Plaster, "#A7B5BF", "NEW_PlasterInc_Blue").W(0.07f, 0.25f, 0.15f).Th(2),
        S("M_B2_PlasterInc_Sage", Plaster, "#A9B39A", "NEW_PlasterInc_Sage").W(0.07f, 0.25f, 0.15f).Th(1),
        S("M_B2_PlasterInc_Pink", Plaster, "#C4A29B", "NEW_PlasterInc_Pink").W(0.07f, 0.25f, 0.15f).Th(1),             // muted terracotta-rose, not candy pink
        S("M_B2_PlasterInc_Grey", Plaster, "#BDB8AE", "NEW_PlasterInc_Grey").W(0.07f, 0.25f, 0.15f).Th(2),
        S("M_B2_PlasterOld_Ochre", Plaster, "#C2A57A", "NEW_PlasterOld_Ochre").W(0.11f, 0.42f, 0.20f).Th(3),           // older coats: more faded, more runoff
        S("M_B2_PlasterOld_Coral", Plaster, "#BE9789", "NEW_PlasterOld_Coral").W(0.11f, 0.42f, 0.20f).Th(3),
        S("M_B2_PlasterOld_Turq", Plaster, "#8DB0A8", "NEW_PlasterOld_Turq").W(0.11f, 0.42f, 0.20f).Th(3),
        S("M_B2_PlasterOld_Blue", Plaster, "#A3AFB6", "NEW_PlasterOld_Blue").W(0.11f, 0.42f, 0.20f).Th(3),
        S("M_B2_PlasterOld_White", Plaster, "#DCD5C6", "NEW_PlasterOld_White").W(0.11f, 0.42f, 0.20f).Th(3),           // aged off-white
        S("M_B2_Mercadinho_Ochre", Plaster, "#CBAC76", "BO_Wall_ochre").W(0.07f, 0.30f, 0.15f).Th(1),                  // = Home V10 M_Paint_Ochre, warm & legible
        // ---- concrete (cast, raw)
        S("M_B2_Concrete", Cast, "#F4F1EB", "NEW_Concrete").W(0.08f, 0.25f, 0.22f).Gn(1.14f),
        S("M_B2_ConcreteSill", Cast, "#FFFFFF", "NEW_Concrete_Sill").W(0.05f, 0.25f, 0.30f).Gn(1.10f),
        S("M_B2_Plinth", Cast, "#D4CFC6", "NEW_Plinth").W(0.08f, 0.40f, 0.10f).Gn(1.06f),
        S("M_B2_WallConcrete", Cast, "#F7F4EE", "BO_Wall_Concrete").W(0.07f, 0.25f, 0.15f).Gn(1.10f).Th(2),   // Theme 2 damp/streaks/matte; no peel (cast concrete, not plaster)
        S("M_B2_Foundation", Cast, "#CBC6BC", "BO_Foundation").W(0.08f, 0.50f, 0.10f),
        S("M_B2_Column", Cast, "#FFFFFF", "BO_Column").W(0.05f, 0.25f, 0.20f),
        S("M_B2_RoofSlab", Cast, "#F7F4EE", "BO_Roof_Slab").W(0.08f, 0.20f, 0.35f).Gn(1.08f),                              // laje: dusty, sun-bleached top
        S("M_B2_Stair", Cast, "#FFFFFF", "BO_Stair").W(0.06f, 0.30f, 0.25f).Gn(1.08f),
        S("M_B2_Pole", Cast, "#DDD8CF", "BO_Pole").Tri().W(0.05f, 0.35f, 0.10f),                                 // concrete utility pole
        // ---- ground (top-facing: no top wear, so roads / paths never go uniformly dusty)
        S("M_B2_Road_Asphalt", Asphalt, "#FFFFFF", "BO_Lane_road").W(0.08f, 0.0f, 0.0f),
        S("M_B2_Path", GroundTex, "#F3EFE6", "BO_Lane_path").W(0.08f, 0.20f, 0.0f).Gn(1.12f),
        S("M_B2_Sidewalk", Cast, "#FFFFFF", "BO_Lane_sidewalk").W(0.06f, 0.20f, 0.0f).Gn(1.08f),
        S("M_B2_Largo", GroundTex, "#E8EBD9", "BO_Lane_largo").W(0.08f, 0.20f, 0.0f).Gn(1.10f),
        S("M_B2_Ground_Dirt", Dirt, "#FFFFFF", "BO_Ground_dirt").W(0.10f, 0.0f, 0.0f).Gn(1.28f),
        S("M_B2_Floor_Interior", Plaster, "#C8C1B2", "BO_Floor").W(0.03f, 0.0f, 0.0f).P(1.4f),                   // Mercadinho floor: clean, light
        // ---- metal
        S("M_B2_Corrugated", Corr, "#FFFFFF", "NEW_Corrugated").W(0.06f, 0.20f, 0.10f).P(1f, 1f),
        S("M_B2_DoorMetal_Blue", Painted, "#6F8798", "NEW_Door_Metal_Blue").W(0.05f, 0.30f, 0.05f),
        S("M_B2_DoorMetal_Green", Painted, "#7D9486", "NEW_Door_Metal_Green").W(0.05f, 0.30f, 0.05f),
        S("M_B2_DoorMetal_Grey", Painted, "#A0A19E", "NEW_Door_Metal_Grey").W(0.05f, 0.30f, 0.05f),
        S("M_B2_DoorMetal_Maroon", Painted, "#8E5C55", "NEW_Door_Metal_Maroon").W(0.05f, 0.30f, 0.05f),
        S("M_B2_Frame_Alu", Galv, "#F2F2F0", "NEW_Frame_Alu").W(0.04f, 0.15f, 0.05f).P(1f, 1f),
        S("M_B2_Frame_White", Painted, "#E2DDD2", "NEW_Frame_White").W(0.04f, 0.20f, 0.05f),
        S("M_B2_Grille", Painted, "#44433F", "NEW_Grille").Tri().W(0.04f, 0.10f, 0.0f),
        S("M_B2_Metal_Dark", Painted, "#4D4C48", "NEW_Metal_Dark").Tri().W(0.04f, 0.15f, 0.05f),
        S("M_B2_Shutter_Steel", Galv, "#E6E6E2", "NEW_Shutter_Steel").W(0.05f, 0.25f, 0.05f).P(1f, 0.8f),
        S("M_B2_Shutter_Mercadinho", Galv, "#D9DAD8", "BO_Shutter").W(0.05f, 0.25f, 0.05f).P(1f, 0.8f),
        S("M_B2_Rebar", Rust, "#FFFFFF", "NEW_Rebar").Tri().W(0.04f, 0.0f, 0.0f),
        S("M_B2_Meter", Painted, "#C2C3C0", "NEW_Meter").Tri().W(0.03f, 0.15f, 0.0f),
        // ---- wood
        S("M_B2_Wood", Wood, "#F2E6D6", "NEW_Wood").W(0.06f, 0.15f, 0.10f),
        S("M_B2_DoorWood", Wood, "#F7EADB", "NEW_Door_Wood").W(0.05f, 0.20f, 0.05f),
        S("M_B2_Frame_Wood", Wood, "#E9D8C2", "NEW_Frame_Wood").W(0.05f, 0.15f, 0.05f),
        S("M_B2_Door_Mercadinho", Wood, "#D2AE92", "BO_Door").W(0.05f, 0.20f, 0.05f),
        S("M_B2_Wood_Mercadinho", Wood, "#F2DCC4", "BO_Wood").W(0.05f, 0.15f, 0.05f),
        S("M_B2_Furniture", Wood, "#F0D8BE", "BO_Furniture").W(0.03f, 0.0f, 0.0f),
        S("M_B2_TreeTrunk", Wood, "#A88A70", "BO_TreeTrunk").Tri().W(0.10f, 0.0f, 0.0f),
        // ---- untextured parts (white maps; projection still drives macro variation / weathering)
        S("M_B2_PVC", None, "#D6D3CA", "NEW_PVC").Tri().W(0.03f, 0.20f, 0.10f).P(0.45f),
        S("M_B2_Tank_Blue", None, "#5D84A6", "NEW_Tank_Blue").Tri().W(0.05f, 0.15f, 0.30f).P(0.45f),              // faded polyethylene caixa d'agua
        S("M_B2_Cable", None, "#1A1918", "NEW_Cable").Tri().W(0.0f, 0.0f, 0.0f).P(0.40f),
        S("M_B2_Cloth_Blue", None, "#5D7698", "NEW_Cloth_Blue").Tri().W(0.04f, 0.0f, 0.0f).P(0.08f),
        S("M_B2_Cloth_Red", None, "#A8584F", "NEW_Cloth_Red").Tri().W(0.04f, 0.0f, 0.0f).P(0.08f),
        S("M_B2_Cloth_White", None, "#DCD9CF", "NEW_Cloth_White").Tri().W(0.04f, 0.0f, 0.0f).P(0.08f),
        S("M_B2_Cloth_Yellow", None, "#CCB26A", "NEW_Cloth_Yellow").Tri().W(0.04f, 0.0f, 0.0f).P(0.08f),
        S("M_B2_TreeLeaf", None, "#56733F", "BO_TreeLeaf").Tri().W(0.18f, 0.0f, 0.0f).P(0.25f),
    };
    const string GlassName = "M_B2_Glass";   // URP/Lit: dark blue-grey tinted reflective glass (opaque: no interiors behind NEW_* windows)
    static readonly Color GlassColor = new Color(0.155f, 0.185f, 0.215f);
    const float GlassSmooth = 0.93f;
    static readonly string[] BkdWalls = { "M_BKD_Wall_Brick", "M_BKD_Wall_Ochre", "M_BKD_Wall_OffWhite", "M_BKD_Wall_Concrete", "M_BKD_Wall_Coral", "M_BKD_Wall_Turquoise" };
    const string BkdTex = B2TexDir + "/T_B2_BKD_FacadeWindows.png";
    const float BkdTile = 0.25f;   // 4 x 4 bays per texture: one cell per 3.0 x 2.85 m backdrop bay (UVs = bays)

    static string B2Name(string bkd) => bkd.Replace("M_BKD_", "M_B2_BKD_");

    // ======================================================================================== shared
    [Serializable] class Check { public string name; public bool pass; public string detail; }
    [Serializable] class Report
    {
        public bool passed; public List<Check> checks = new List<Check>(); public List<string> notes = new List<string>();
        public List<string> remaps = new List<string>(); public List<string> inventory = new List<string>(); public List<string> guids = new List<string>();
        public List<string> expectedDifferences = new List<string>(); public List<string> unexpectedDifferences = new List<string>(); public List<string> metrics = new List<string>();
    }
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
    static Dictionary<string, Material> TargetMap()
    {
        var map = new Dictionary<string, Material>();
        foreach (var s in Specs) foreach (var src in s.src) map[$"{SrcMatDir}/{src}.mat"] = AssetDatabase.LoadAssetAtPath<Material>($"{MatDir}/{s.name}.mat");
        map[$"{SrcMatDir}/NEW_Glass.mat"] = AssetDatabase.LoadAssetAtPath<Material>($"{MatDir}/{GlassName}.mat");
        foreach (var b in BkdWalls) map[$"{B1MatDir}/{b}.mat"] = AssetDatabase.LoadAssetAtPath<Material>($"{MatDir}/{B2Name(b)}.mat");
        return map;
    }

    // ======================================================================================== Revision 1: GROUND HEIGHT MAP
    static List<Collider> groundCols;
    static bool IsGround(Transform t) { for (; t != null; t = t.parent) if (GroundPrefixes.Any(p => t.name.StartsWith(p))) return true; return false; }
    static void CollectGround()
    {
        Physics.SyncTransforms();
        groundCols = SceneManager.GetActiveScene().GetRootGameObjects().SelectMany(g => g.GetComponentsInChildren<Collider>(true))
            .Where(c => c.enabled && !c.isTrigger && IsGround(c.transform)).OrderBy(c => GoPath(c.transform), StringComparer.Ordinal).ToList();
    }
    // topmost ground surface (terrain / road / stair platform; buildings, roofs, walls and props ignored) under world (x, z)
    static bool GroundAt(float x, float z, out float y)
    {
        y = float.NegativeInfinity; bool hit = false;
        foreach (var c in groundCols)
        {
            var b = c.bounds;
            if (x < b.min.x - 0.01f || x > b.max.x + 0.01f || z < b.min.z - 0.01f || z > b.max.z + 0.01f) continue;
            if (c.Raycast(new Ray(new Vector3(x, b.max.y + 5f, z), Vector3.down), out var h, b.size.y + 10f) && h.point.y > y) { y = h.point.y; hit = true; }
        }
        return hit;
    }
    [Serializable] class GroundMeta { public string encoding, decodedFormat; public int resolution, subsamples, colliders, holesFilled; public float minX, minZ, sizeX, sizeZ, minY, maxY, quantumMm, roundTripMaxErrMm, lookupMeanErrM, lookupP95ErrM; public List<string> colliderPaths = new List<string>(); }
    static GroundMeta groundMeta;

    // Bakes T_B2_GroundHeightMap.png from the (read-only) R8 scene: per cell the MAX over 3 x 3 sub-rays of the topmost ground hit, then a 3 x 3
    // cell max dilation (ground envelope, see below). 16-bit grey PNG (R16), heights normalised to [minY, maxY].
    static void BakeGroundHeightMap(Action<string, bool, string> C)
    {
        EditorSceneManager.OpenScene(R8Scene, OpenSceneMode.Single);   // only read; never saved
        CollectGround();
        var gm = new GroundMeta { resolution = GroundRes, subsamples = 9, colliders = groundCols.Count };
        gm.colliderPaths = groundCols.Select(c => GoPath(c.transform) + "#" + c.GetType().Name).ToList();
        if (groundCols.Count == 0) throw new Exception("no TERRAIN_* / STAIR_District_Platforms colliders found");
        var bb = groundCols[0].bounds; foreach (var c in groundCols) bb.Encapsulate(c.bounds);
        // playable terrain bounds (R7 TERRAIN_District_Zones: 60 x 60 m); clamp to whole meters
        gm.minX = Mathf.Floor(bb.min.x); gm.minZ = Mathf.Floor(bb.min.z); gm.sizeX = Mathf.Ceil(bb.max.x) - gm.minX; gm.sizeZ = Mathf.Ceil(bb.max.z) - gm.minZ;
        int N = GroundRes; float cx = gm.sizeX / N, cz = gm.sizeZ / N;
        var hgt = new float[N * N]; int holes = 0;
        for (int j = 0; j < N; j++)
            for (int i = 0; i < N; i++)
            {
                float best = float.NegativeInfinity;
                for (int sj = -1; sj <= 1; sj++) for (int si = -1; si <= 1; si++)
                        if (GroundAt(gm.minX + (i + 0.5f + si / 3f) * cx, gm.minZ + (j + 0.5f + sj / 3f) * cz, out var y)) best = Mathf.Max(best, y);
                hgt[j * N + i] = best; if (float.IsInfinity(best)) holes++;
            }
        // fill cells without ground (outside the terrain mesh) from their neighbours
        gm.holesFilled = holes;
        for (int pass = 0; pass < 2 * N && hgt.Any(float.IsInfinity); pass++)
        {
            var nxt = (float[])hgt.Clone();
            for (int j = 0; j < N; j++) for (int i = 0; i < N; i++)
                {
                    if (!float.IsInfinity(hgt[j * N + i])) continue;
                    float s = 0; int k = 0;
                    for (int dj = -1; dj <= 1; dj++) for (int di = -1; di <= 1; di++)
                        {
                            int a = i + di, b = j + dj; if (a < 0 || b < 0 || a >= N || b >= N) continue;
                            float v = hgt[b * N + a]; if (!float.IsInfinity(v)) { s += v; k++; }
                        }
                    if (k > 0) nxt[j * N + i] = s / k;
                }
            hgt = nxt;
        }
        if (hgt.Any(float.IsInfinity)) throw new Exception("ground map still has holes");
        // ground ENVELOPE: 3 x 3 cell max dilation (+-0.7 m) so a wall on a slope or on a plinth / foundation measures its damp band from the
        // highest ground it touches (where plaster actually meets the ground), never from the lower terrain a step away
        {
            var dil = (float[])hgt.Clone();
            for (int j = 0; j < N; j++) for (int i = 0; i < N; i++)
                    for (int dj = -1; dj <= 1; dj++) for (int di = -1; di <= 1; di++)
                        {
                            int a = i + di, b = j + dj; if (a < 0 || b < 0 || a >= N || b >= N) continue;
                            dil[j * N + i] = Mathf.Max(dil[j * N + i], hgt[b * N + a]);
                        }
            hgt = dil;
        }
        gm.minY = Mathf.Floor(hgt.Min() * 10f) / 10f - 0.1f; gm.maxY = Mathf.Ceil(hgt.Max() * 10f) / 10f + 0.1f;
        float range = gm.maxY - gm.minY;
        var u16 = hgt.Select(h => (ushort)Mathf.Clamp(Mathf.RoundToInt((h - gm.minY) / range * 65535f), 0, 65535)).ToArray();
        byte[] png = null;
        try { png = ImageConversion.EncodeArrayToPNG(u16, UnityEngine.Experimental.Rendering.GraphicsFormat.R16_UNorm, (uint)N, (uint)N); } catch (Exception e) { Debug.LogWarning("R16 PNG encode failed: " + e.Message); }
        if (png != null && png.Length > 0) { gm.encoding = "16-bit greyscale PNG (R16_UNorm)"; gm.quantumMm = range / 65535f * 1000f; }
        else
        {   // fallback: 8-bit
            var u8 = hgt.Select(h => (byte)Mathf.Clamp(Mathf.RoundToInt((h - gm.minY) / range * 255f), 0, 255)).ToArray();
            png = ImageConversion.EncodeArrayToPNG(u8, UnityEngine.Experimental.Rendering.GraphicsFormat.R8_UNorm, (uint)N, (uint)N);
            gm.encoding = "8-bit greyscale PNG (R8_UNorm fallback)"; gm.quantumMm = range / 255f * 1000f;
        }
        File.WriteAllBytes(GroundMapPath, png);
        // lookup accuracy: shader-equivalent bilinear lookup vs a direct raycast at 400 deterministic points
        var rnd = new System.Random(20261213); var errs = new List<float>();
        float Lookup(float x, float z)
        {
            float u = Mathf.Clamp01((x - gm.minX) / gm.sizeX) * N - 0.5f, v = Mathf.Clamp01((z - gm.minZ) / gm.sizeZ) * N - 0.5f;
            int i0 = Mathf.Clamp(Mathf.FloorToInt(u), 0, N - 1), j0 = Mathf.Clamp(Mathf.FloorToInt(v), 0, N - 1), i1 = Mathf.Min(i0 + 1, N - 1), j1 = Mathf.Min(j0 + 1, N - 1);
            float fu = Mathf.Clamp01(u - i0), fv = Mathf.Clamp01(v - j0);
            return Mathf.Lerp(Mathf.Lerp(hgt[j0 * N + i0], hgt[j0 * N + i1], fu), Mathf.Lerp(hgt[j1 * N + i0], hgt[j1 * N + i1], fu), fv);
        }
        while (errs.Count < 400)
        {
            float x = gm.minX + (float)rnd.NextDouble() * gm.sizeX, z = gm.minZ + (float)rnd.NextDouble() * gm.sizeZ;
            if (GroundAt(x, z, out var y)) errs.Add(Mathf.Abs(Lookup(x, z) - y));
        }
        errs.Sort(); gm.lookupMeanErrM = errs.Average(); gm.lookupP95ErrM = errs[(int)(errs.Count * 0.95f)];
        groundMeta = gm;
        AssetDatabase.ImportAsset(GroundMapPath, ImportAssetOptions.ForceUpdate);
        var ti = (TextureImporter)AssetImporter.GetAtPath(GroundMapPath);
        ti.textureType = TextureImporterType.Default; ti.sRGBTexture = false; ti.alphaSource = TextureImporterAlphaSource.None; ti.mipmapEnabled = false;
        ti.wrapMode = TextureWrapMode.Clamp; ti.filterMode = FilterMode.Bilinear; ti.anisoLevel = 0; ti.npotScale = TextureImporterNPOTScale.None;
        ti.textureCompression = TextureImporterCompression.Uncompressed; ti.isReadable = false;
        var ps = ti.GetDefaultPlatformTextureSettings(); ps.format = gm.encoding.StartsWith("16") ? TextureImporterFormat.R16 : TextureImporterFormat.R8; ti.SetPlatformTextureSettings(ps);
        ti.SaveAndReimport();
        var tex = AssetDatabase.LoadAssetAtPath<Texture2D>(GroundMapPath);
        // round trip on the IMPORTED asset the shader samples: GPU blit R16 -> RFloat render target, read back, compare with the raycast heights
        {
            var rtt = RenderTexture.GetTemporary(N, N, 0, RenderTextureFormat.RFloat, RenderTextureReadWrite.Linear); rtt.filterMode = FilterMode.Point;
            Graphics.Blit(tex, rtt);
            var prev = RenderTexture.active; RenderTexture.active = rtt;
            var rb = new Texture2D(N, N, TextureFormat.RFloat, false, true); rb.ReadPixels(new Rect(0, 0, N, N), 0, 0); rb.Apply(); RenderTexture.active = prev;
            RenderTexture.ReleaseTemporary(rtt);
            var px = rb.GetPixelData<float>(0); float maxErr = 0f;
            for (int k = 0; k < N * N; k++) maxErr = Mathf.Max(maxErr, Mathf.Abs(gm.minY + px[k] * range - hgt[k]));
            UnityEngine.Object.DestroyImmediate(rb);
            gm.roundTripMaxErrMm = maxErr * 1000f; gm.decodedFormat = tex.format + " via GPU readback";
        }
        C("ground_height_map", tex != null && tex.width == N && (tex.format == TextureFormat.R16 || tex.format == TextureFormat.R8) && gm.roundTripMaxErrMm < 2f * gm.quantumMm + 0.01f ,
          $"{GroundMapPath}: {N}x{N} {gm.encoding}, imported {(tex ? tex.format.ToString() : "missing")}; XZ [{gm.minX},{gm.minX + gm.sizeX}] x [{gm.minZ},{gm.minZ + gm.sizeZ}] m, " +
          $"Y [{gm.minY:0.00},{gm.maxY:0.00}] m, quantum {gm.quantumMm:0.000} mm, imported-asset round trip ({gm.decodedFormat}, all {N * N} cells) max err {gm.roundTripMaxErrMm:0.000} mm; {gm.colliders} ground colliders, {gm.subsamples} sub-rays/cell (max) + 3x3 cell max dilation (ground envelope), " +
          $"{holes} empty cells filled; envelope - raycast at 400 pts (>= 0 by design): mean {gm.lookupMeanErrM * 100f:0.0} cm, p95 {gm.lookupP95ErrM * 100f:0.0} cm");
    }

    static void ApplyGround(Material m)
    {
        m.SetTexture("_GroundHeightMap", AssetDatabase.LoadAssetAtPath<Texture2D>(GroundMapPath));
        m.SetVector("_GroundBounds", new Vector4(groundMeta.minX, groundMeta.minZ, 1f / groundMeta.sizeX, 1f / groundMeta.sizeZ));
        m.SetVector("_GroundHeightRange", new Vector4(groundMeta.minY, groundMeta.maxY, 0, 0));
    }

    // ======================================================================================== BUILD
    public static void Build()
    {
        var rep = new Report();
        void C(string n, bool p, string d) { rep.checks.Add(new Check { name = n, pass = p, detail = d }); Debug.Log($"B2BUILD {(p ? "PASS" : "FAIL")} {n}: {d}"); }
        int code = 2;
        try
        {
            string r8Hash = Md5(R8Scene);
            if (!AssetDatabase.IsValidFolder(MatDir)) AssetDatabase.CreateFolder(Root + "/Materials", "StageB2");

            // 0. Revision 1 ground height map (R8 opened read-only; its MD5 is re-checked at the end)
            BakeGroundHeightMap(C);

            // 1. texture importers (only the task's own StageB2 textures)
            int texCount = 0;
            foreach (var p in Directory.GetFiles(B2TexDir, "*.png").Select(f => f.Replace('\\', '/')).Where(f => f != GroundMapPath))
            {
                var ti = (TextureImporter)AssetImporter.GetAtPath(p);
                bool isN = p.EndsWith("_Normal.png"), isM = p.EndsWith("_Mask.png"), isBkd = p.Contains("BKD");
                ti.textureType = isN ? TextureImporterType.NormalMap : TextureImporterType.Default;
                ti.sRGBTexture = !(isN || isM);
                ti.alphaSource = isM ? TextureImporterAlphaSource.FromInput : TextureImporterAlphaSource.None;
                ti.mipmapEnabled = true; ti.wrapMode = TextureWrapMode.Repeat; ti.filterMode = FilterMode.Trilinear; ti.anisoLevel = isBkd ? 4 : 8;
                ti.textureCompression = TextureImporterCompression.CompressedHQ;
                ti.SaveAndReimport(); texCount++;
            }
            C("stageb2_textures", texCount == 7, $"{texCount} PBR/backdrop textures + T_B2_GroundHeightMap in {B2TexDir} (normal maps as NormalMap, masks linear RGBA, base colours sRGB, repeat, trilinear)");

            // 2. shader
            AssetDatabase.ImportAsset(ShaderPath, ImportAssetOptions.ForceUpdate);
            var tri = AssetDatabase.LoadAssetAtPath<Shader>(ShaderPath);
            var msgs = tri != null ? ShaderUtil.GetShaderMessages(tri) : new ShaderMessage[0];
            int errs = msgs.Count(m => m.severity == UnityEditor.Rendering.ShaderCompilerMessageSeverity.Error);
            C("shader_import", tri != null && tri.name == ShaderName && !ShaderUtil.ShaderHasError(tri) && errs == 0,
              $"{ShaderPath}: {(tri ? tri.name : "missing")}, passes {(tri ? tri.passCount : 0)}, errors {errs}, warnings {msgs.Length - errs}" +
              string.Concat(msgs.Take(6).Select(m => $" | {m.severity} {m.message} (line {m.line})")));
            if (tri == null || errs > 0) throw new Exception("shader failed to import");

            // 3. materials
            var lit = Shader.Find("Universal Render Pipeline/Lit");
            Material Make(string name, Shader sh)
            {
                string p = $"{MatDir}/{name}.mat";
                var m = AssetDatabase.LoadAssetAtPath<Material>(p);
                if (m == null) { m = new Material(sh); AssetDatabase.CreateAsset(m, p); }
                m.shader = sh; m.shaderKeywords = new string[0]; m.enableInstancing = true; return m;
            }
            foreach (var s in Specs)
            {
                var m = Make(s.name, tri);
                m.SetTexture("_BaseMap", s.tex != null ? AssetDatabase.LoadAssetAtPath<Texture2D>(s.tex.b) : null);
                m.SetTexture("_BumpMap", s.tex != null ? AssetDatabase.LoadAssetAtPath<Texture2D>(s.tex.n) : null);
                m.SetTexture("_MaskMap", s.tex != null ? AssetDatabase.LoadAssetAtPath<Texture2D>(s.tex.m) : null);
                if (s.tex != null && (m.GetTexture("_BaseMap") == null || m.GetTexture("_BumpMap") == null || m.GetTexture("_MaskMap") == null)) throw new Exception("texture missing for " + s.name);
                var tile = s.tex != null ? s.tex.tile : Vector2.one;
                m.SetColor("_BaseColor", new Color(s.tint.r * s.gain, s.tint.g * s.gain, s.tint.b * s.gain, 1f));
                m.SetFloat("_BumpScale", s.bump); m.SetFloat("_Metallic", s.metal); m.SetFloat("_Smoothness", s.smooth); m.SetFloat("_OcclusionStrength", s.occ);
                m.SetVector("_TileScale", new Vector4(tile.x, tile.y, 0, 0)); m.SetVector("_TopTileScale", new Vector4(tile.x, tile.y, 0, 0));
                m.SetFloat("_TriplanarSharpness", s.sharp);
                m.SetFloat("_WallAligned", s.wall ? 1f : 0f);
                if (s.wall) m.EnableKeyword("_WALL_ALIGNED"); else m.DisableKeyword("_WALL_ALIGNED");
                m.SetFloat("_MacroVariationStrength", s.macro); m.SetFloat("_MacroScale", 0.18f); m.SetFloat("_MacroRoughnessVariation", 0.08f);
                m.SetFloat("_WeatheringStrength", s.weather); m.SetColor("_WeatheringColor", s.wcol ?? new Color(0.70f, 0.62f, 0.52f));
                m.SetVector("_StreakScale", new Vector4(1.6f, 0.22f, 0, 0));
                m.SetFloat("_TopWearStrength", s.top); m.SetColor("_TopWearColor", s.topCol ?? new Color(0.80f, 0.76f, 0.68f));
                // Revision 1: weathering themes (defaults = off, so every non-themed material renders exactly as before)
                var th = s.theme > 0 ? Themes[s.theme] : null;
                ApplyGround(m);
                m.SetFloat("_SmoothnessMax", th != null ? th.smoothMax : 1f);
                m.SetFloat("_SunFade", th != null ? th.sunFade : 0f);
                m.SetFloat("_DampStrength", th != null ? th.damp : 0f); m.SetFloat("_DampHeight", th != null ? th.dampH : 0.5f);
                m.SetColor("_DampColor", DampColor); m.SetColor("_MoldColor", MoldColor);
                m.SetFloat("_PeelStrength", Peels(s) ? 1f : 0f); m.SetFloat("_PeelThreshold", th != null ? th.peelThreshold : 0.75f);
                m.SetFloat("_PeelScale", PeelScale); m.SetFloat("_PeelMortarWidth", PeelMortarWidth); m.SetColor("_PeelMortarColor", MortarColor);
                m.SetTexture("_PeelBrickMap", Peels(s) ? AssetDatabase.LoadAssetAtPath<Texture2D>(Brick.b) : null);
                m.SetTexture("_PeelBrickNormal", Peels(s) ? AssetDatabase.LoadAssetAtPath<Texture2D>(Brick.n) : null);
                m.SetVector("_PeelBrickTile", new Vector4(Brick.tile.x, Brick.tile.y, 0, 0));
                m.SetFloat("_StreakStrength", th != null ? th.streak : 0f); m.SetColor("_StreakColor", StreakColor);
                if (th != null)
                {
                    m.SetFloat("_Smoothness", s.smooth * th.smoothMul); m.SetFloat("_BumpScale", s.bump * th.bump);
                    m.SetFloat("_WeatheringStrength", th.weather);
                }
                m.SetFloat("_Cull", 2f);
                EditorUtility.SetDirty(m);
            }
            var glass = Make(GlassName, lit);
            glass.SetColor("_BaseColor", GlassColor); glass.SetTexture("_BaseMap", null);
            glass.SetFloat("_Smoothness", GlassSmooth); glass.SetFloat("_Metallic", 0f); glass.SetFloat("_Surface", 0f);
            glass.SetFloat("_EnvironmentReflections", 1f); glass.SetFloat("_SpecularHighlights", 1f);
            EditorUtility.SetDirty(glass);

            var bdata = JsonUtility.FromJson<BkdData>(File.ReadAllText(BkdJson));
            var btex = AssetDatabase.LoadAssetAtPath<Texture2D>(BkdTex);
            foreach (var b in BkdWalls)
            {
                var s = bdata.materials.First(x => x.name == b);
                var m = Make(B2Name(b), lit);
                ColorUtility.TryParseHtmlString(s.colorHex, out var col);
                m.SetColor("_BaseColor", col);
                m.SetTexture("_BaseMap", btex); m.SetTextureScale("_BaseMap", new Vector2(BkdTile, BkdTile));
                m.SetFloat("_Smoothness", s.smoothness); m.SetFloat("_Metallic", 0f);
                m.SetFloat("_EnvironmentReflections", 0f); m.SetFloat("_SpecularHighlights", 0f);
                m.EnableKeyword("_ENVIRONMENTREFLECTIONS_OFF"); m.EnableKeyword("_SPECULARHIGHLIGHTS_OFF");
                EditorUtility.SetDirty(m);
            }
            AssetDatabase.SaveAssets();
            int nB2 = Directory.GetFiles(MatDir, "*.mat").Length;
            C("material_library", nB2 == Specs.Length + 1 + BkdWalls.Length,
              $"{nB2} materials in {MatDir}: {Specs.Length} {ShaderName} + {GlassName} (URP/Lit) + {BkdWalls.Length} M_B2_BKD_Wall_* (URP/Lit, {BkdTex} x {BkdTile})");

            // 3b. Revision 1 theme audit: read every material back from disk
            {
                var bad = new List<string>(); var lines = new List<string>();
                foreach (var s in Specs)
                {
                    var m = AssetDatabase.LoadAssetAtPath<Material>($"{MatDir}/{s.name}.mat");
                    float peel = m.GetFloat("_PeelStrength"), damp = m.GetFloat("_DampStrength"), streak = m.GetFloat("_StreakStrength");
                    bool brickBound = m.GetTexture("_PeelBrickMap") == AssetDatabase.LoadAssetAtPath<Texture2D>(Brick.b) && m.GetTexture("_PeelBrickNormal") == AssetDatabase.LoadAssetAtPath<Texture2D>(Brick.n);
                    if (m.GetTexture("_GroundHeightMap") == null) bad.Add(s.name + ": no ground map");
                    if (s.theme == 0 && (peel > 0 || damp > 0 || streak > 0 || m.GetFloat("_SunFade") > 0 || m.GetFloat("_SmoothnessMax") < 1f)) bad.Add(s.name + ": weathering on a non-themed material");
                    if (peel > 0 && (!Peels(s) || !brickBound)) bad.Add(s.name + ": peel on non-plaster or brick maps missing");
                    if (s.theme > 0)
                    {
                        var th = Themes[s.theme];
                        if (Peels(s) != (peel > 0) || Mathf.Abs(damp - th.damp) > 1e-4f || Mathf.Abs(m.GetFloat("_DampHeight") - th.dampH) > 1e-4f || Mathf.Abs(streak - th.streak) > 1e-4f) bad.Add(s.name + ": theme values off");
                        lines.Add($"{s.name}=T{s.theme}(smooth {m.GetFloat("_Smoothness"):0.00} cap {m.GetFloat("_SmoothnessMax"):0.00}, damp {damp:0.00}@{m.GetFloat("_DampHeight"):0.00} m, peel {(peel > 0 ? $"{th.peelCoverage * 100f:0.#}% thr {m.GetFloat("_PeelThreshold"):0.000}" : "off")}, streak {streak:0.00}, fade {m.GetFloat("_SunFade"):0.00})");
                    }
                }
                rep.notes.Add("Revision 1 themes: " + string.Join("; ", lines));
                C("weathering_themes", bad.Count == 0 && Specs.Count(s => s.theme == 1) == 4 && Specs.Count(s => s.theme == 2) == 5 && Specs.Count(s => s.theme == 3) == 5,
                  $"T1 {string.Join(",", Specs.Where(s => s.theme == 1).Select(s => s.name))}; T2 {string.Join(",", Specs.Where(s => s.theme == 2).Select(s => s.name))}; " +
                  $"T3 {string.Join(",", Specs.Where(s => s.theme == 3).Select(s => s.name))}; peel on {Specs.Count(Peels)} plaster materials only; {Specs.Count(s => s.theme == 0)} other triplanar materials unchanged (all weathering off); " +
                  $"issues: {(bad.Count == 0 ? "none" : string.Join(" | ", bad))}");
            }

            // 4. R9 = byte copy of R8 (R8 is only read) + material slot remaps
            if (!File.Exists(R9Scene)) { if (!AssetDatabase.CopyAsset(R8Scene, R9Scene)) throw new Exception("scene copy failed"); }
            else { File.Copy(R8Scene, R9Scene, true); AssetDatabase.ImportAsset(R9Scene, ImportAssetOptions.ForceUpdate); }   // keeps the R9 .meta GUID
            var scene = EditorSceneManager.OpenScene(R9Scene, OpenSceneMode.Single);
            var map = TargetMap();
            if (map.Values.Any(v => v == null)) throw new Exception("target material missing: " + string.Join(", ", map.Where(kv => kv.Value == null).Select(kv => kv.Key)));
            var perSrc = new Dictionary<string, int>(); var kept = new Dictionary<string, int>(); var inv = new Dictionary<string, int>();
            int renderersTouched = 0, slots = 0;
            foreach (var r in scene.GetRootGameObjects().SelectMany(g => g.GetComponentsInChildren<Renderer>(true)))
            {
                var mats = r.sharedMaterials; bool changed = false;
                for (int i = 0; i < mats.Length; i++)
                {
                    var p = mats[i] ? AssetDatabase.GetAssetPath(mats[i]) : "null";
                    inv[p] = (inv.TryGetValue(p, out var k0) ? k0 : 0) + 1;
                    if (map.TryGetValue(p, out var t)) { mats[i] = t; changed = true; slots++; perSrc[p] = (perSrc.TryGetValue(p, out var k) ? k : 0) + 1; }
                    else if (mats[i] && (mats[i].name.StartsWith("NEW_") || mats[i].name.StartsWith("BO_"))) kept[mats[i].name] = (kept.TryGetValue(mats[i].name, out var k2) ? k2 : 0) + 1;
                }
                if (changed) { Undo.RecordObject(r, "remap"); r.sharedMaterials = mats; PrefabUtility.RecordPrefabInstancePropertyModifications(r); EditorUtility.SetDirty(r); renderersTouched++; }
            }
            foreach (var kv in perSrc.OrderBy(k => k.Key)) rep.remaps.Add($"{Path.GetFileNameWithoutExtension(kv.Key)} -> {map[kv.Key].name} ({kv.Value} slots)");
            foreach (var kv in inv.OrderByDescending(k => k.Value)) rep.inventory.Add($"{kv.Key}: {kv.Value} slots in R8");
            EditorSceneManager.MarkSceneDirty(scene);
            EditorSceneManager.SaveScene(scene, R9Scene);
            AssetDatabase.SaveAssets();
            C("r9_scene", File.Exists(R9Scene) && AssetDatabase.AssetPathToGUID(R9Scene) != AssetDatabase.AssetPathToGUID(R8Scene), $"{R9Scene} GUID {AssetDatabase.AssetPathToGUID(R9Scene)}");
            C("remap", slots > 0 && kept.Keys.All(k => KeepSource.Contains(k)),
              $"{slots} slots on {renderersTouched} renderers remapped from {perSrc.Count} source materials; kept intentionally: {string.Join(", ", kept.Select(kv => $"{kv.Key} x{kv.Value}"))}");
            var unusedSpecs = map.Where(kv => !perSrc.ContainsKey(kv.Key)).Select(kv => Path.GetFileNameWithoutExtension(kv.Key)).ToList();
            rep.notes.Add("library sources not present in R8 (material created, no slots): " + (unusedSpecs.Count == 0 ? "none" : string.Join(", ", unusedSpecs)));
            C("r8_scene_untouched", Md5(R8Scene) == r8Hash, r8Hash);
            rep.passed = rep.checks.All(c => c.pass);
            code = rep.passed ? 0 : 2;
        }
        catch (Exception e) { rep.checks.Add(new Check { name = "exception", pass = false, detail = e.ToString() }); Debug.LogError(e); }
        File.WriteAllText(Arg("-b2Report", Path.Combine(ProjectDir(), "B2BuildReport.json")), JsonUtility.ToJson(rep, true));
        Debug.Log($"B2_BUILD passed={rep.passed} checks={rep.checks.Count(c => c.pass)}/{rep.checks.Count}");
        EditorApplication.Exit(code);
    }

    [Serializable] class BkdMat { public string name, colorHex, texture; public float smoothness; }
    [Serializable] class BkdData { public string version, fbx; public BkdMat[] materials; }

    // ======================================================================================== VERIFY
    public static void Verify()
    {
        var rep = new Report();
        void C(string n, bool p, string d) { rep.checks.Add(new Check { name = n, pass = p, detail = d }); }
        int code = 2;
        try
        {
            // --- shader integrity
            var tri = AssetDatabase.LoadAssetAtPath<Shader>(ShaderPath);
            var msgs = ShaderUtil.GetShaderMessages(tri);
            int errs = msgs.Count(m => m.severity == UnityEditor.Rendering.ShaderCompilerMessageSeverity.Error);
            C("FavelaTriplanarLit imports with 0 errors", tri != null && !ShaderUtil.ShaderHasError(tri) && errs == 0 && tri.isSupported,
              $"errors {errs}, warnings {msgs.Length - errs}, supported {tri.isSupported}" + string.Concat(msgs.Take(8).Select(m => $" | {m.severity}: {m.message} @{m.line}")));
            var passTags = new List<string>();
            var sd = ShaderUtil.GetShaderData(tri);
            var sub = sd.GetSubshader(0);
            for (int i = 0; i < sub.PassCount; i++) passTags.Add(sub.GetPass(i).FindTagValue(new ShaderTagId("LightMode")).name);
            C("passes UniversalForward + ShadowCaster + DepthOnly + DepthNormals", new[] { "UniversalForward", "ShadowCaster", "DepthOnly", "DepthNormals" }.All(t => passTags.Any(x => string.Equals(x, t, StringComparison.OrdinalIgnoreCase))), string.Join(", ", passTags));
            var kws = tri.keywordSpace.keywordNames;
            string[] need = { "_SCREEN_SPACE_OCCLUSION", "_MAIN_LIGHT_SHADOWS_CASCADE", "_SHADOWS_SOFT", "_ADDITIONAL_LIGHTS", "_WALL_ALIGNED", "_CASTING_PUNCTUAL_LIGHT_SHADOW" };
            bool fogKw = kws.Contains("FOG_EXP") || kws.Contains("FOG_EXP2") || kws.Contains("FOG_LINEAR");
            C("keyword space includes SSAO / soft shadows / cascades / additional lights / fog", need.All(kws.Contains) && fogKw,
              string.Join(", ", need.Select(k => $"{k}={kws.Contains(k)}")) + $", FOG_*={fogKw}");
            rep.metrics.Add("shader keyword space: " + string.Join(" ", kws.OrderBy(x => x)));
            // --- library
            var b2 = Directory.GetFiles(MatDir, "*.mat").Select(f => AssetDatabase.LoadAssetAtPath<Material>(f.Replace('\\', '/'))).ToList();
            C("M_B2_* library: every material on Favela/TriplanarLit or URP/Lit, textures bound", b2.All(m => m.shader == tri || m.shader.name == "Universal Render Pipeline/Lit") &&
              Specs.Where(s => s.tex != null).All(s => { var m = b2.First(x => x.name == s.name); return m.GetTexture("_BaseMap") && m.GetTexture("_BumpMap") && m.GetTexture("_MaskMap"); }),
              $"{b2.Count} materials: {b2.Count(m => m.shader == tri)} triplanar ({Specs.Count(s => s.wall)} wall-aligned), {b2.Count(m => m.shader != tri)} URP/Lit");

            // --- R8 vs R9 parity: only Renderer m_Materials slots may differ
            var src = EditorSceneManager.OpenScene(R8Scene, OpenSceneMode.Single);
            var fpSrc = Fingerprint(src);
            string rsSrc = RenderSettingsSig();
            var dst = EditorSceneManager.OpenScene(R9Scene, OpenSceneMode.Single);
            var fpDst = Fingerprint(dst);
            string rsDst = RenderSettingsSig();
            // render one frame first: the SRP Batcher compatibility query reports "Not initialized" until the shader has been used
            {
                var c = GameObject.Find("Main Camera").GetComponent<Camera>();
                var rt = new RenderTexture(320, 180, 24); var req = new RenderPipeline.StandardRequest { destination = rt };
                for (int i = 0; i < 2; i++) { if (RenderPipeline.SupportsRenderRequest(c, req)) RenderPipeline.SubmitRenderRequest(c, req); else { c.targetTexture = rt; c.Render(); c.targetTexture = null; } }
                rt.Release(); UnityEngine.Object.DestroyImmediate(rt);
            }
            // SRP Batcher compatibility (internal editor API; reported, and checked when the API is present)
            var mi = typeof(ShaderUtil).GetMethod("GetSRPBatcherCompatibilityCode", BindingFlags.Static | BindingFlags.NonPublic | BindingFlags.Public);
            if (mi != null)
            {
                int c0 = (int)mi.Invoke(null, new object[] { tri, 0 }); int cLit = (int)mi.Invoke(null, new object[] { Shader.Find("Universal Render Pipeline/Lit"), 0 });
                var reason = typeof(ShaderUtil).GetMethod("GetSRPBatcherCompatibilityIssueReason", BindingFlags.Static | BindingFlags.NonPublic | BindingFlags.Public);
                string why = reason != null ? (string)reason.Invoke(null, new object[] { tri, 0, c0 }) : "";
                C("SRP Batcher compatible (ShaderUtil.GetSRPBatcherCompatibilityCode == 0)", c0 == 0, $"code {c0} {why}; control URP/Lit code {cLit}");
            }
            else rep.notes.Add("ShaderUtil.GetSRPBatcherCompatibilityCode not found by reflection; SRP Batcher compatibility not machine-checked");

            var map = TargetMap();
            var mapRef = map.ToDictionary(kv => RefString(AssetDatabase.LoadAssetAtPath<Material>(kv.Key)), kv => RefString(kv.Value));
            int matDiff = 0, badMap = 0;
            foreach (var k in fpSrc.Keys.Union(fpDst.Keys).OrderBy(x => x))
            {
                fpSrc.TryGetValue(k, out var a); fpDst.TryGetValue(k, out var b);
                if (a == b) continue;
                string line = a == null ? $"ADDED {k} = {Trim(b)}" : b == null ? $"REMOVED {k} = {Trim(a)}" : $"CHANGED {k}: {Trim(a)} -> {Trim(b)}";
                bool slot = a != null && b != null && k.Contains("Renderer|m_Materials.Array.data[");
                if (slot) { matDiff++; if (!mapRef.TryGetValue(a, out var want) || want != b) badMap++; }
                (slot ? rep.expectedDifferences : rep.unexpectedDifferences).Add(line);
            }
            C("parity vs R8_AtmosB1: no differences except Renderer.sharedMaterials slots", rep.unexpectedDifferences.Count == 0 && matDiff > 0,
              $"{fpSrc.Count} R8 properties, {fpDst.Count} R9; {matDiff} material-slot differences, {rep.unexpectedDifferences.Count} unexpected");
            C("every changed slot follows the NEW_*/BO_*/M_BKD_Wall_* -> M_B2_* table", badMap == 0, $"{badMap} slots off-table");
            rep.expectedDifferences = rep.expectedDifferences.Take(40).ToList();   // keep the report lean: counts above are exact
            C("RenderSettings identical (sky, Trilight ambient, fog, sun)", rsSrc == rsDst, rsDst);

            // --- renderer integrity in R9
            int rCount = 0, nullSlots = 0, errShader = 0, residualTarget = 0; var residual = new Dictionary<string, int>(); var usedShaders = new HashSet<string>();
            foreach (var r in dst.GetRootGameObjects().SelectMany(g => g.GetComponentsInChildren<Renderer>(true)))
            {
                rCount++;
                foreach (var m in r.sharedMaterials)
                {
                    if (m == null) { nullSlots++; continue; }
                    usedShaders.Add(m.shader.name);
                    if (m.shader == null || ShaderUtil.ShaderHasError(m.shader) || m.shader.name.Contains("InternalErrorShader") || m.shader.name.Contains("FallbackError") || !m.shader.isSupported) errShader++;
                    string p = AssetDatabase.GetAssetPath(m);
                    if (p.StartsWith(SrcMatDir + "/")) { residual[m.name] = (residual.TryGetValue(m.name, out var k) ? k : 0) + 1; if (!KeepSource.Contains(m.name)) residualTarget++; }
                    if (p.StartsWith(B1MatDir + "/M_BKD_Wall_")) residualTarget++;
                }
            }
            C("0 pink / error / unsupported shaders and 0 null slots on all R9 renderers", errShader == 0 && nullSlots == 0, $"{rCount} renderers; shaders in use: {string.Join(", ", usedShaders.OrderBy(x => x))}");
            C("0 NEW_* / BO_* / M_BKD_Wall_* left unmapped (except signage kept by design)", residualTarget == 0,
              $"residual CompositionV2R1 slots: {(residual.Count == 0 ? "none" : string.Join(", ", residual.Select(kv => $"{kv.Key} x{kv.Value}")))}");

            // --- gameplay parity spot checks (same as Stage B1)
            int missing = 0;
            foreach (var go in dst.GetRootGameObjects()) foreach (var t in go.GetComponentsInChildren<Transform>(true)) missing += GameObjectUtility.GetMonoBehavioursWithMissingScriptCount(t.gameObject);
            C("missing scripts in R9", missing == 0, missing.ToString());
            var pc = UnityEngine.Object.FindFirstObjectByType<Favela.PlayableController>();
            var cc = pc.GetComponent<CharacterController>();
            C("CharacterController 1.80/0.30/(0,0.90,0)/0.02/step 0.30/slope 50", Mathf.Approximately(cc.height, 1.8f) && Mathf.Approximately(cc.radius, 0.3f) && cc.center == new Vector3(0f, 0.9f, 0f) &&
              Mathf.Approximately(cc.skinWidth, 0.02f) && Mathf.Approximately(cc.stepOffset, 0.3f) && Mathf.Approximately(cc.slopeLimit, 50f), $"h={cc.height} r={cc.radius} c={cc.center}");
            C("3 DoorLeaf references intact", pc.doors.Length == 3 && pc.doors.All(d => d != null) && UnityEngine.Object.FindObjectsByType<Favela.DoorLeaf>(FindObjectsSortMode.None).Length == 3, string.Join(", ", pc.doors.Select(d => d ? d.name : "null")));
            C("HybridCameraV2 present and targeting the player", pc.cameraRig is Favela.HybridCameraV2 && pc.cameraRig.target == pc.transform && pc.cameraRig.enabled, pc.cameraRig?.GetType().FullName);
            var mann = pc.transform.Find("PlayerMannequin_180cm");
            C("PlayerMannequin_180cm prefab instance, no overrides, no colliders, 27 matte gray renderers", mann != null && PrefabUtility.IsAnyPrefabInstanceRoot(mann.gameObject) &&
              AssetDatabase.GetAssetPath(PrefabUtility.GetCorrespondingObjectFromSource(mann.gameObject)) == PrefabPath && PrefabUtility.GetObjectOverrides(mann.gameObject).Count == 0 &&
              mann.GetComponentsInChildren<Collider>(true).Length == 0 && mann.GetComponentsInChildren<MeshRenderer>(true).Length == 27 &&
              mann.GetComponentsInChildren<MeshRenderer>(true).All(r => r.sharedMaterial == AssetDatabase.LoadAssetAtPath<Material>(MannMat)), PrefabPath);
            var cam = GameObject.Find("Main Camera").GetComponent<Camera>();
            int ri = new SerializedObject(cam.GetComponent<UniversalAdditionalCameraData>()).FindProperty("m_RendererIndex").intValue;
            var active = (QualitySettings.renderPipeline as UniversalRenderPipelineAsset) ?? (UniversalRenderPipelineAsset)GraphicsSettings.defaultRenderPipeline;
            var rd = active.rendererDataList.ToArray();
            var ssao = rd.Length > 1 ? rd[1].rendererFeatures.OfType<ScreenSpaceAmbientOcclusion>().FirstOrDefault() : null;
            string ssaoSrc = ssao != null ? new SerializedObject(ssao).FindProperty("m_Settings.Source").enumNames[new SerializedObject(ssao).FindProperty("m_Settings.Source").enumValueIndex] : "none";
            C("Main Camera renderer index 1 -> FavelaURP_Renderer_StageB1 with active SSAO (Source DepthNormals)", ri == 1 && AssetDatabase.GetAssetPath(rd[1]) == Renderer1 && ssao != null && ssao.isActive && ssaoSrc.Contains("Normal"),
              $"index {ri}, SSAO source {ssaoSrc}, soft shadows {active.supportsSoftShadows}, shadow distance {active.shadowDistance}");
            C("PostFX_Global -> FavelaPostFX_StageB1; sky M_Sky_RioLateAfternoon", AssetDatabase.GetAssetPath(GameObject.Find("PostFX_Global").GetComponent<Volume>().sharedProfile) == PostFX1 &&
              AssetDatabase.GetAssetPath(RenderSettings.skybox) == SkyMat, "");
            var bkd = GameObject.Find(BkdRoot);
            C("StageB1_Backdrop has 0 colliders; walls on M_B2_BKD_Wall_*", bkd != null && bkd.GetComponentsInChildren<Collider>(true).Length == 0 &&
              bkd.GetComponentsInChildren<Renderer>(true).SelectMany(r => r.sharedMaterials).All(m => !m.name.StartsWith("M_BKD_Wall_")),
              string.Join(", ", bkd.GetComponentsInChildren<Renderer>(true).SelectMany(r => r.sharedMaterials).Select(m => m.name).Distinct().OrderBy(x => x)));

            // --- tile scale parity with Home V10.1 brick
            var v10 = AssetDatabase.LoadAssetAtPath<Material>(Root + "/Materials/M_Brick_Ceramic.mat");
            var b2b = AssetDatabase.LoadAssetAtPath<Material>(MatDir + "/M_B2_Brick.mat");
            var ts = b2b.GetVector("_TileScale"); var v10s = v10.GetTextureScale("_BaseMap");
            C("M_B2_Brick tiles/m == Home V10.1 M_Brick_Ceramic UV scale (V10 UVs in meters)", Mathf.Abs(ts.x - v10s.x) < 1e-4f && Mathf.Abs(ts.y - v10s.y) < 1e-4f && b2b.GetTexture("_BaseMap") == v10.GetTexture("_BaseMap"),
              $"M_B2_Brick {ts.x:0.#####} x {ts.y:0.#####}; M_Brick_Ceramic {v10s.x:0.#####} x {v10s.y:0.#####}; same T_BrickCeramic_BaseColor");

            foreach (var p in new[] { R8Scene, R9Scene, ShaderPath, MatDir + "/M_B2_Brick.mat", BkdTex }) rep.guids.Add($"{p} {AssetDatabase.AssetPathToGUID(p)}");
            rep.metrics.Add($"protected dir hashes: CompositionV2R1 {DirHash(SrcMatDir)}; StageB1 {DirHash(B1MatDir)}; R8 {Md5(R8Scene)}");
            rep.passed = rep.checks.All(c => c.pass);
            code = rep.passed ? 0 : 2;
        }
        catch (Exception e) { rep.checks.Add(new Check { name = "exception", pass = false, detail = e.ToString() }); }
        File.WriteAllText(Arg("-b2Report", Path.Combine(ProjectDir(), "B2VerifyReport.json")), JsonUtility.ToJson(rep, true));
        Debug.Log($"B2_VERIFY passed={rep.passed} checks={rep.checks.Count(c => c.pass)}/{rep.checks.Count} unexpected={rep.unexpectedDifferences.Count}");
        EditorApplication.Exit(code);
    }

    static string RenderSettingsSig() =>
        $"skybox={(RenderSettings.skybox ? RenderSettings.skybox.name : "none")} ambient={RenderSettings.ambientMode} sky={RenderSettings.ambientSkyColor} eq={RenderSettings.ambientEquatorColor} " +
        $"ground={RenderSettings.ambientGroundColor} fog={RenderSettings.fog}/{RenderSettings.fogMode}/{RenderSettings.fogDensity}/{RenderSettings.fogColor} sun={(RenderSettings.sun ? RenderSettings.sun.name : "none")}";
    static string Trim(string s) => s.Length > 160 ? s.Substring(0, 160) + "..." : s;

    // ---------------- fingerprint (unchanged from verification/A-STAGEB-ATMOS-01 FavelaStageB1Atmos.cs)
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
        EditorSceneManager.OpenScene(R9Scene, OpenSceneMode.Single);
        EditorApplication.EnterPlaymode();   // PlayableSelfTestCompV2R1Bootstrap (-favelaCompV2R1SelfTest) runs the 39-check route and exits
    }

    // ======================================================================================== CAPTURE (C01-C08 identical to Stage B1, + C09 / C10)
    struct Pose { public string n; public Vector3 eye, tgt; public Vector3 player; public Vector2 face; public float fov; }
    static Pose P(string n, float ex, float ey, float ez, float tx, float ty, float tz, float px = float.NaN, float py = 0, float fx = 0, float fy = 0, float fov = 60f)
        => new Pose { n = n, eye = new Vector3(ex, ey, ez), tgt = new Vector3(tx, ty, tz), player = new Vector3(px, py, 0), face = new Vector2(fx, fy), fov = fov };
    const float G = -1000f;   // ground-relative marker: G + h (ground under that point)
    const float GP = -3000f;  // player-ground-relative marker
    static float playerGround;

    static readonly Pose[] Poses = {
        P("C01_rua_principal_wide", 6.0f, 10.9f, G + 1.75f, 44.0f, 13.0f, G + 3.2f, 10.5f, 11.2f, 1f, 0.1f),
        P("C02_plaza_uphill_vista", 35.5f, 27.0f, G + 1.75f, 30.0f, 62.0f, 20.0f, 34.3f, 29.0f, -0.2f, 1f),
        P("C03_alley_ssao_detail", 31.3f, 17.9f, G + 1.65f, 31.0f, 27.0f, G + 0.6f, float.NaN),
        P("C04_f02_rua_s6_balcony", 61.6f, 28.1f, GP + 0.75f, 49.0f, 29.6f, GP + 4.6f, 58.70f, 28.53f, -2.85f, 0.36f),
        P("C05_mercadinho_interior", 47.5f, 17.1f, 2.6f, 40.5f, 15.0f, 1.7f, 44.4f, 17.05f, -1f, -0.2f, 68f),
        P("C06_home_v10_interior", 23.25f, 18.25f, 4.05f, 29.3f, 24.3f, 3.0f, 26.2f, 21.4f, -1f, -1f, 68f),
        P("C07_south_downhill_vista", 27.0f, 12.0f, G + 2.1f, 27.0f, -150.0f, -32.0f, 27.0f, 9.6f, 0f, -1f),
        P("C08_aerial_360_context", -45.0f, -55.0f, 85.0f, 32.0f, 35.0f, 6.0f, float.NaN),
        P("C09_home_v10_vs_neighbors", 33.0f, 11.6f, G + 2.6f, 22.0f, 22.5f, G + 4.6f, float.NaN),     // Home V10.1 (turquoise) between V2 / Stage A brick neighbours
        P("C10_rotated_house_brick_closeup", 9.26f, 52.2f, 7.63f, 8.17f, 47.4f, 6.6f, float.NaN),            // S5B_C01 brick facade, yaw 44.6 deg (worst case for world-axis triplanar)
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
        capCam.transform.SetPositionAndRotation(eye, Quaternion.LookRotation(tgt - eye, Vector3.up));
        capCam.fieldOfView = p.fov;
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
        foreach (var mb in capCam.GetComponents<MonoBehaviour>()) if (!(mb is UniversalAdditionalCameraData)) mb.enabled = false;   // scene never saved
        var pc = UnityEngine.Object.FindFirstObjectByType<Favela.PlayableController>();
        player = pc.transform; spawn = player.position; spawnRot = player.rotation;
    }

    public static void Capture()
    {
        string scenePath = Arg("-b2Scene", R9Scene), outDir = Arg("-b2CaptureDir", Path.Combine(ProjectDir(), "B2Captures")), tag = Arg("-b2Tag", "R9");
        string only = Arg("-b2Only", "");
        Directory.CreateDirectory(outDir);
        var log = new List<string>();
        int code = 0;
        try
        {
            SetupCapture(scenePath);
            const int w = 1280, h = 720;
            foreach (var p in Poses)
            {
                if (only.Length > 0 && !only.Split(',').Contains(p.n.Substring(0, 3))) continue;
                PlacePose(p);
                var tex = Render(w, h, out double ms);
                File.WriteAllBytes(Path.Combine(outDir, $"{p.n}__{tag}.jpg"), tex.EncodeToJPG(80));
                var px = tex.GetPixels32(); int clip = 0, black = 0; double sum = 0;
                foreach (var c in px) { float l = (0.2126f * c.r + 0.7152f * c.g + 0.0722f * c.b); sum += l; if (l >= 254f) clip++; if (l <= 6f) black++; }
                log.Add($"{p.n} {tag}: eye B({Resolve(p.eye).x:0.00},{Resolve(p.eye).y:0.00},{Resolve(p.eye).z:0.00}) target B({Resolve(p.tgt).x:0.00},{Resolve(p.tgt).y:0.00},{Resolve(p.tgt).z:0.00}) fov {p.fov}; " +
                        $"mean luma {sum / px.Length:0.0}, clipped {100.0 * clip / px.Length:0.00}%, crushed {100.0 * black / px.Length:0.00}%, editor render {ms:0.0} ms/frame (batchmode, CPU wall, incl. readback)");
                UnityEngine.Object.DestroyImmediate(tex);
            }
            if (tag == "R9" && (only.Length == 0 || only.Split(',').Contains("C11"))) CaptureThemes(outDir, log);
            var tri = Shader.Find(ShaderName);
            if (tri != null) { var em = ShaderUtil.GetShaderMessages(tri).Count(m => m.severity == UnityEditor.Rendering.ShaderCompilerMessageSeverity.Error); log.Add($"shader messages after rendering: {em} errors"); if (em > 0) code = 3; }
        }
        catch (Exception e) { log.Add("EXCEPTION " + e); code = 2; }
        File.WriteAllLines(Path.Combine(outDir, $"capture_log_{tag}.txt"), log);
        Debug.Log($"B2_CAPTURE_DONE tag={tag} shots={log.Count} code={code}");
        EditorApplication.Exit(code);
    }

    // ======================================================================================== C11 (Revision 1): Theme 1 | Theme 2 | Theme 3 close-ups
    // For each theme, deterministically picks the best exterior painted-plaster wall that reaches the real ground: a large vertical triangle of a
    // themed plaster submesh, camera 3.2 m out on walkable ground at eye height, open sky above the camera, clear line of sight, sunlit preferred.
    // CPU twin of the shader's FavelaPeelField (used only to frame C11 on a wall where that theme's peeling is actually in view)
    static float Frac(float x) => x - Mathf.Floor(x);
    static float Hash13(Vector3 p) { p = new Vector3(Frac(p.x * 0.1031f), Frac(p.y * 0.1031f), Frac(p.z * 0.1031f)); float d = Vector3.Dot(p, new Vector3(p.z, p.y, p.x) + Vector3.one * 31.32f); p += Vector3.one * d; return Frac((p.x + p.y) * p.z); }
    static float VNoise(Vector3 x)
    {
        var i = new Vector3(Mathf.Floor(x.x), Mathf.Floor(x.y), Mathf.Floor(x.z)); var f = x - i; f = new Vector3(f.x * f.x * (3 - 2 * f.x), f.y * f.y * (3 - 2 * f.y), f.z * f.z * (3 - 2 * f.z));
        float H(float a, float b, float c) => Hash13(i + new Vector3(a, b, c));
        return Mathf.Lerp(Mathf.Lerp(Mathf.Lerp(H(0, 0, 0), H(1, 0, 0), f.x), Mathf.Lerp(H(0, 1, 0), H(1, 1, 0), f.x), f.y), Mathf.Lerp(Mathf.Lerp(H(0, 0, 1), H(1, 0, 1), f.x), Mathf.Lerp(H(0, 1, 1), H(1, 1, 1), f.x), f.y), f.z);
    }
    static float Fbm(Vector3 x) => (0.5f * VNoise(x) + 0.25f * VNoise(x * 2.03f + Vector3.one * 5.1f) + 0.125f * VNoise(x * 4.01f + Vector3.one * 11.7f) + 0.0625f * VNoise(x * 8.07f + Vector3.one * 23.3f)) / 0.9375f;
    static float PeelField(Vector3 p)
    {
        var x = p * PeelScale;
        var w = new Vector3(VNoise(x * 0.5f + Vector3.one * 40.2f), VNoise(x * 0.5f + Vector3.one * 71.9f), VNoise(x * 0.5f + Vector3.one * 13.4f)) - Vector3.one * 0.5f;
        return Fbm(x + w * 1.2f) + (VNoise(p * 0.07f + Vector3.one * 91.7f) - 0.5f) * 0.18f;
    }

    static bool FindThemePose(int theme, out Vector3 eye, out Vector3 tgt, out string desc)
    {
        eye = tgt = Vector3.zero; desc = "none";
        var want = new HashSet<string>(Specs.Where(s => s.theme == theme && Peels(s)).Select(s => $"{MatDir}/{s.name}.mat"));
        var toSun = RenderSettings.sun ? -RenderSettings.sun.transform.forward : Vector3.up;
        float bestScore = 0f;
        var rends = UnityEngine.Object.FindObjectsByType<MeshRenderer>(FindObjectsInactive.Exclude, FindObjectsSortMode.None).OrderBy(r => GoPath(r.transform), StringComparer.Ordinal);
        foreach (var r in rends)
        {
            var mf = r.GetComponent<MeshFilter>(); if (mf == null || mf.sharedMesh == null) continue;
            var mats = r.sharedMaterials; var mesh = mf.sharedMesh;
            Vector3[] v = null, nn = null;
            var l2w = r.transform.localToWorldMatrix; var nrmM = l2w.inverse.transpose;
            for (int sub = 0; sub < Mathf.Min(mesh.subMeshCount, mats.Length); sub++)
            {
                if (mats[sub] == null || !want.Contains(AssetDatabase.GetAssetPath(mats[sub]))) continue;
                if (v == null) { v = mesh.vertices; nn = mesh.normals; }
                var tris = mesh.GetTriangles(sub);
                for (int t = 0; t < tris.Length; t += 3)
                {
                    Vector3 a = l2w.MultiplyPoint3x4(v[tris[t]]), b = l2w.MultiplyPoint3x4(v[tris[t + 1]]), c = l2w.MultiplyPoint3x4(v[tris[t + 2]]);
                    float area = Vector3.Cross(b - a, c - a).magnitude * 0.5f; if (area < 0.8f) continue;
                    var n = nrmM.MultiplyVector(nn[tris[t]] + nn[tris[t + 1]] + nn[tris[t + 2]]).normalized; if (Mathf.Abs(n.y) > 0.1f) continue;
                    n = new Vector3(n.x, 0f, n.z).normalized;
                    var ctr = (a + b + c) / 3f;
                    if (!GroundAt(ctr.x + n.x * 0.3f, ctr.z + n.z * 0.3f, out var gWall)) continue;
                    float lo = Mathf.Min(a.y, Mathf.Min(b.y, c.y)), hi = Mathf.Max(a.y, Mathf.Max(b.y, c.y));
                    if (lo - gWall > 0.35f || lo - gWall < -1.2f || hi - gWall < 2.0f) continue;   // the wall must reach the ground and rise above eye height
                    var e = ctr + n * 3.2f;
                    if (!GroundAt(e.x, e.z, out var gEye) || Mathf.Abs(gEye - gWall) > 0.9f) continue;
                    e.y = gEye + 1.35f;
                    var tg = new Vector3(ctr.x, gWall + 0.85f, ctr.z);
                    if (Physics.CheckSphere(e, 0.3f, ~0, QueryTriggerInteraction.Ignore)) continue;
                    if (Physics.Raycast(e, Vector3.up, 25f, ~0, QueryTriggerInteraction.Ignore)) continue;   // exterior only: open sky above the camera
                    var d = tg - e;
                    if (Physics.Raycast(e, d.normalized, out var hit, d.magnitude + 0.5f, ~0, QueryTriggerInteraction.Ignore) && hit.distance < d.magnitude - 0.35f) continue;
                    bool lit = !Physics.Raycast(tg + n * 0.05f, toSun, 60f, ~0, QueryTriggerInteraction.Ignore);
                    // fraction of a 2.4 x 2.2 m window of this wall (around the target) where the theme's peeling triggers
                    var tan = new Vector3(-n.z, 0f, n.x); int pk = 0;
                    for (int py = 0; py < 8; py++) for (int px = 0; px < 8; px++) if (PeelField(new Vector3(ctr.x, gWall + 0.15f, ctr.z) + tan * ((px - 3.5f) * 0.3f) + Vector3.up * (py * 0.28f)) > Themes[theme].peelThreshold) pk++;
                    float score = Mathf.Min(area, 6f) * (0.4f + Mathf.Max(0f, Vector3.Dot(n, toSun))) * (lit ? 1f : 0.35f) * (0.25f + Mathf.Min(pk / 64f, 0.2f) * 5f);
                    if (score > bestScore) { bestScore = score; eye = e; tgt = tg; desc = $"{GoPath(r.transform)} [{mats[sub].name}] wall n=({n.x:0.00},{n.z:0.00}) area {area:0.0} m2, ground {gWall:0.00}, lit {lit}, peel in window {pk}/64"; }
                }
            }
        }
        return bestScore > 0f;
    }

    static void CaptureThemes(string outDir, List<string> log)
    {
        CollectGround();
        const int pw = 640, ph = 720, gap = 6;
        var sheet = new Texture2D(pw * 3 + gap * 2, ph, TextureFormat.RGB24, false);
        var white = Enumerable.Repeat(new Color32(255, 255, 255, 255), sheet.width * ph).ToArray(); sheet.SetPixels32(white);
        player.position = spawn; player.rotation = spawnRot;
        for (int th = 1; th <= 3; th++)
        {
            if (!FindThemePose(th, out var eye, out var tgt, out var desc)) { log.Add($"C11 {Themes[th].name}: NO POSE FOUND"); continue; }
            capCam.transform.SetPositionAndRotation(eye, Quaternion.LookRotation(tgt - eye, Vector3.up)); capCam.fieldOfView = 62f;
            var tex = Render(pw, ph, out _);
            sheet.SetPixels32((th - 1) * (pw + gap), 0, pw, ph, tex.GetPixels32());
            log.Add($"C11 {Themes[th].name}: {desc}; eye U({eye.x:0.00},{eye.y:0.00},{eye.z:0.00}) target U({tgt.x:0.00},{tgt.y:0.00},{tgt.z:0.00}) fov 62");
            UnityEngine.Object.DestroyImmediate(tex);
        }
        sheet.Apply();
        File.WriteAllBytes(Path.Combine(outDir, "C11_plaster_weathering_themes__R9.jpg"), sheet.EncodeToJPG(84));
        UnityEngine.Object.DestroyImmediate(sheet);
    }

    // ======================================================================================== DIAG: does SSAO / shadow / fog visibly act on Favela/TriplanarLit?
    [Serializable] class DiagRow { public string pose, feature; public int triplanarPixels; public float meanLumaOn, meanLumaOff, meanAbsDelta, pctChanged; }
    [Serializable] class DiagReport { public bool passed; public List<DiagRow> rows = new List<DiagRow>(); public List<string> notes = new List<string>(); }

    public static void Diag()
    {
        string outDir = Arg("-b2CaptureDir", Path.Combine(ProjectDir(), "B2Diag"));
        Directory.CreateDirectory(outDir);
        var rep = new DiagReport(); int code = 2;
        try
        {
            SetupCapture(R9Scene);
            var tri = Shader.Find(ShaderName);
            var active = (QualitySettings.renderPipeline as UniversalRenderPipelineAsset) ?? (UniversalRenderPipelineAsset)GraphicsSettings.defaultRenderPipeline;
            var ssao = active.rendererDataList[1].rendererFeatures.OfType<ScreenSpaceAmbientOcclusion>().First();
            var sun = RenderSettings.sun;
            var renderers = UnityEngine.Object.FindObjectsByType<Renderer>(FindObjectsInactive.Include, FindObjectsSortMode.None);
            var unlit = Shader.Find("Universal Render Pipeline/Unlit");
            var white = new Material(unlit); white.SetColor("_BaseColor", Color.white);
            var black = new Material(unlit); black.SetColor("_BaseColor", Color.black);
            const int w = 960, h = 540;
            foreach (var pn in new[] { "C03", "C04", "C10" })
            {
                var p = Poses.First(x => x.n.StartsWith(pn));
                PlacePose(p);
                // object-ID mask (in memory only): white = Favela/TriplanarLit slot, black = everything else, no sky / fog / post
                var saved = renderers.ToDictionary(r => r, r => r.sharedMaterials);
                foreach (var r in renderers) r.sharedMaterials = r.sharedMaterials.Select(m => m != null && m.shader == tri ? white : black).ToArray();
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
                        float a = 0.2126f * basePx[i].r + 0.7152f * basePx[i].g + 0.0722f * basePx[i].b, b = 0.2126f * offPx[i].r + 0.7152f * offPx[i].g + 0.0722f * offPx[i].b;
                        n++; on += a; off += b; ad += Mathf.Abs(a - b); if (Mathf.Abs(a - b) > 2f) changed++;
                    }
                    rep.rows.Add(new DiagRow { pose = p.n, feature = feat, triplanarPixels = n, meanLumaOn = (float)(on / Math.Max(n, 1)), meanLumaOff = (float)(off / Math.Max(n, 1)),
                                               meanAbsDelta = (float)(ad / Math.Max(n, 1)), pctChanged = 100f * changed / Math.Max(n, 1) });
                    UnityEngine.Object.DestroyImmediate(offTex);
                }
                UnityEngine.Object.DestroyImmediate(baseTex); UnityEngine.Object.DestroyImmediate(maskTex);
            }
            rep.notes.Add("feature toggles were applied in memory only (SSAO feature SetActive, SUN_Warm shadows, RenderSettings.fog) and restored; R9 and the renderer asset were never saved by Diag");
            rep.passed = rep.rows.All(r => r.triplanarPixels > 1000) && new[] { "SSAO", "SunShadows", "Fog" }.All(f => rep.rows.Where(r => r.feature == f).Max(r => r.pctChanged) > 5f);
            code = rep.passed ? 0 : 2;
        }
        catch (Exception e) { rep.notes.Add("EXCEPTION " + e); }
        File.WriteAllText(Arg("-b2Report", Path.Combine(ProjectDir(), "B2DiagReport.json")), JsonUtility.ToJson(rep, true));
        Debug.Log($"B2_DIAG passed={rep.passed} rows={rep.rows.Count}");
        EditorApplication.Exit(code);
    }
}
