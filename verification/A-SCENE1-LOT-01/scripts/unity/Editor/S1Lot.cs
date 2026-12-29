// A-SCENE1-LOT-01: the lot with its ten houses and the market, put into the scene after the lanes and the gates. Runs only in the disposable Unity copy.
// The grey houses lose their renderers and keep their mesh colliders; the solid box of S1_mkt loses its collider too, because the shop can be entered. First the three small fixes: straight paint edges, parts in the plane of their neighbour, old ground beside a doorstep (that one is cut in S1LaneLow.cs).
using System; using System.Collections.Generic; using System.IO; using System.Linq; using UnityEditor; using UnityEngine; using UnityEngine.Rendering;
using Scene1Mockup;
public static partial class S1Build
{
    const string LotFbx = "Assets/Favela/Models/Scene1LotR1/favela_scene1_lot_r1.fbx", MarketFbx = "Assets/Favela/Models/Scene1MarketR1/favela_scene1_market_r1.fbx";
    [Serializable] class LotPeel { public string look; public float scale, cut, below, band; }
    [Serializable] class LotJson { public GMap ground_height_map; public LotPeel[] peel; public UpPiece[] ground_pieces; public UpRect[] cut_rects; }
    [Serializable] class MarketJson { public LotPeel[] peel; public float[] lamp; }
    [Serializable] class FixPoint { public float[] p, d; } [Serializable] class FixPart { public string obj, material; public FixPoint[] points; } [Serializable] class FixJson { public FixPart[] parts; }
    static LotJson TJ; static MarketJson KJ; static GameObject lotRoot, marketRoot; static Dictionary<string, Material> upMats;
    static Transform InScene(string n) => root.GetComponentsInChildren<Transform>(true).Single(t => t.name == n);

    /// <summary>Colours are those of the approved drawings, a little cooler because the light of the scene is warmer. Where plaster breaks off is in the JSON files of the generators, which also cut the letters by it.</summary>
    static Dictionary<string, Material> LotMaterials(Dictionary<string, Material> C)
    {
        ground = TJ.ground_height_map; groundTex = "T_S1_Lot_GroundHeightMap"; var peel = TJ.peel.Concat(KJ.peel).ToDictionary(q => q.look); (string, float) Damp(float d) => ("_DampStrength", d); var none = ("_PeelStrength", 0f);
        Material P(string look, string n, string src, float r, float g, float b, float damp = .4f) { var q = peel[look]; return Plaster(n, src, r, g, b, new[] { ("_PeelScale", q.scale), ("_PeelThreshold", q.cut), ("_PeelMortarWidth", .014f), ("_DampStrength", damp), ("_DampHeight", .5f), ("_SunFade", .06f) }, q.band, q.band < -500 ? .75f : q.below); }
        Material Metal(string n, float r, float g, float b, float smooth, float metal) { var m = LitMat(n, new Color(r, g, b), smooth); m.SetFloat("_Metallic", metal); return m; }
        var M = new Dictionary<string, Material>
        {
            ["PlasterOld_LotBlue"] = P("PlasterOld_LotBlue", "PlasterOld_LotBlue", "PlasterOld_Blue", .28f, .43f, .68f), ["Dado_Navy"] = P("Dado_Navy", "Dado_LotNavy", "PlasterOld_Blue", .096f, .18f, .315f), ["PlasterOld_LotRose"] = P("PlasterOld_LotRose", "PlasterOld_LotRose", "PlasterOld_Coral", .60f, .41f, .43f), ["PlasterOld_LotLime"] = P("PlasterOld_LotLime", "PlasterOld_LotLime", "PlasterOld_White", .54f, .655f, .51f),
            ["PlasterOld_LotMustard"] = P("PlasterOld_LotMustard", "PlasterOld_LotMustard", "PlasterOld_Ochre", .66f, .52f, .225f), ["Dado_LotBrown"] = P("Dado_LotBrown", "Dado_LotBrown", "PlasterOld_Coral", .27f, .17f, .12f), ["PlasterOld_LotMint"] = P("PlasterOld_LotMint", "PlasterOld_LotMint", "PlasterOld_Turq", .35f, .62f, .65f), ["PlasterOld_LotTerra"] = P("PlasterOld_LotTerra", "PlasterOld_LotTerra", "PlasterOld_Coral", .64f, .37f, .225f),
            ["PlasterOld_White"] = P("PlasterOld_White", "PlasterOld_LotWhite", "PlasterOld_White", .68f, .76f, .87f), ["Dado_Turq"] = P("Dado_Turq", "Dado_LotTurq", "PlasterOld_Turq", .16f, .34f, .385f), ["PlasterOld_Turq"] = P("PlasterOld_Turq", "PlasterOld_LotTurq", "PlasterOld_Turq", .32f, .56f, .605f), ["PlasterInc_Pink"] = P("PlasterInc_Pink", "PlasterInc_LotPink", "PlasterInc_Pink", .62f, .51f, .54f), ["Render_Splash"] = P("Render_Splash", "Render_LotSplash", "PlasterOld_White", .36f, .39f, .44f, .5f),
            ["PlasterOld_LotCream"] = P("PlasterOld_LotCream", "PlasterOld_LotCream", "PlasterOld_White", .70f, .73f, .70f), ["Dado_LotRed"] = P("Dado_LotRed", "Dado_LotRed", "PlasterOld_Coral", .43f, .118f, .088f), ["Render_Grey"] = Wall("Render_LotGrey", "WallConcrete", .43f, .47f, .53f, Damp(.4f), ("_StreakStrength", .5f)),
            ["Gate_LotRust"] = Wall("Gate_LotRust", "DoorMetal_Maroon", .17f, .075f, .042f), ["Gate_LotBlue"] = Wall("Gate_LotBlue", "DoorMetal_Blue", .27f, .37f, .48f), ["Gate_LotLock"] = Metal("Lot_Lock", .30f, .22f, .10f, .45f, .5f),
            ["Wall_Shop"] = Wall("Shop_Wall", "PlasterOld_White", .46f, .46f, .40f, none, Damp(0), ("_StreakStrength", 0f)), ["Floor_Shop"] = B2Mat("Floor_Interior"), ["Wood"] = Wall("Shop_Wood", "Wood", .34f, .235f, .145f), ["Shutter_Box"] = Wall("Shutter_Box", "DoorMetal_Grey", .36f, .38f, .39f), ["Shutter_LotRed"] = Wall("Shutter_LotRed", "DoorMetal_Maroon", .39f, .125f, .10f), ["Gas_Blue"] = Wall("Gas_Blue", "Tank_Blue", .09f, .21f, .42f), ["Gas_Grey"] = Wall("Gas_Grey", "Tank_Blue", .38f, .41f, .42f),
            ["Crate_Red"] = LitMat("Crate_Red", new Color(.42f, .050f, .042f), .32f), ["Crate_Yellow"] = LitMat("Crate_Yellow", new Color(.62f, .42f, .055f), .32f), ["Glass_Brown"] = LitMat("Glass_Brown", new Color(.085f, .034f, .012f), .82f), ["Gate_Brass"] = Metal("Shop_Brass", .42f, .30f, .12f, .45f, .6f), ["Gate_Steel"] = Metal("Shop_Steel", .42f, .42f, .41f, .45f, .6f), ["Rubber_Black"] = LitMat("Shop_Black", new Color(.03f, .03f, .03f), .3f),
            ["Lot_Clod"] = LitMat("Lot_Clod", new Color(.30f, .18f, .105f), .05f), ["Lot_Crumb"] = LitMat("Lot_Crumb", new Color(.285f, .27f, .24f), .05f),
        };
        foreach (var k in new[] { "Door_Metal_Green", "Door_Metal_Maroon", "Step" }) M[k] = upMats[k]; M["White_Trim"] = Wall("White_Trim_Lot", "PlasterOld_White", .80f, .82f, .80f, none, Damp(0), ("_SunFade", .05f)); M["Door_Metal_Blue"] = AssetDatabase.LoadAssetAtPath<Material>($"{S1Mat}/M_S1_DoorMetal_Blue.mat"); M["PlasterInc_Sage"] = upMats["CL08_D02 PlasterInc_Sage"];
        foreach (var k in new[] { "Door_Metal_Grey", "Door_Wood", "Frame_White", "Frame_Alu", "Frame_Wood", "Shutter_White", "Brick", "Concrete", "Concrete_Sill", "Glass", "Grille", "Metal_Dark", "Meter", "PVC", "Rebar", "Cable", "Tank_Blue", "Cloth_White", "Cloth_Red", "Cloth_Blue", "Cloth_Yellow", "Corrugated", "Crack", "Collider" }) M[k] = C[k];
        foreach (var q in new[] { "Door_Metal_Green", "Door_Metal_Maroon", "Door_Metal_Blue", "Step", "Brick", "Concrete", "Concrete_Sill", "PVC", "Meter", "Shutter_White", "Frame_Wood", "Tank_Blue", "Door_Metal_Grey" }) if (M[q].HasProperty("_DampStrength") && M[q].GetFloat("_DampStrength") + M[q].GetFloat("_StreakStrength") > 0) throw new Exception(q + " reads the ground map of another area");
        // the ground: five pieces with their own maps, the shared concrete grain in the phase of the corner
        var R = CJ.lane_uv_rect; foreach (var p in TJ.ground_pieces)
        {
            var L = p.uv_rect; var m = M["Lot_" + p.name] = Make("Lot_" + p.name, C["Lane"]); m.SetTexture("_BaseMap", Tex($"T_S1_Lot_{p.name}_BaseSmooth")); m.SetTexture("_BumpMap", Tex($"T_S1_Lot_{p.name}_Normal")); m.SetTextureScale("_DetailAlbedoMap", new Vector2((L[2] - L[0]) / 1.2f, (L[3] - L[1]) / 1.2f)); m.SetTextureOffset("_DetailAlbedoMap", new Vector2(Mathf.Repeat((L[0] - R[0]) / 1.2f, 1), Mathf.Repeat((L[1] - R[1]) / 1.2f, 1)));
        }
        var prop = M["Lot_Props"] = LitMat("Lot_Props", Color.white, .12f); prop.SetTexture("_BaseMap", Tex("T_S1_Lot_Props_Base")); prop.SetTexture("_BumpMap", Tex("T_S1_Lot_Props_Normal")); prop.SetFloat("_BumpScale", 1); prop.EnableKeyword("_NORMALMAP");
        var goods = M["Market_Goods"] = LitMat("Market_Goods", Color.white, 1); goods.SetTexture("_BaseMap", Tex("T_S1_Market_Goods")); goods.SetFloat("_SmoothnessTextureChannel", 1); goods.EnableKeyword("_SMOOTHNESS_TEXTURE_ALBEDO_CHANNEL_A");
        // brush paint: lit, blended over the wall behind it, no shadow of its own
        Material Clear(string n, Color c, float smooth) { var m = LitMat(n, c, smooth); var a = m.GetColor("_BaseColor"); a.a = c.a; m.SetColor("_BaseColor", a); m.SetFloat("_Surface", 1); m.SetFloat("_Blend", 0); m.SetFloat("_ZWrite", 0); UnityEditor.BaseShaderGUI.SetupMaterialBlendMode(m); m.EnableKeyword("_SURFACE_TYPE_TRANSPARENT"); m.SetShaderPassEnabled("ShadowCaster", false); m.SetShaderPassEnabled("DepthOnly", false); return m; }
        foreach (var (k, t) in new[] { ("Lot_Fretes", "T_S1_Lot_Fretes"), ("Market_Paint", "T_S1_Market_Paint") }) { var m = M[k] = Clear(k, Color.white, .10f); m.SetFloat("_BlendModePreserveSpecular", 0); m.SetFloat("_SpecularHighlights", 0); m.SetFloat("_EnvironmentReflections", 0); m.EnableKeyword("_SPECULARHIGHLIGHTS_OFF"); m.EnableKeyword("_ENVIRONMENTREFLECTIONS_OFF"); UnityEditor.BaseShaderGUI.SetupMaterialBlendMode(m); m.SetTexture("_BaseMap", Tex(t)); }
        var glass = M["Shop_Glass"] = Clear("Shop_Glass", new Color(.42f, .47f, .46f, .13f), .86f); glass.SetFloat("_Cull", 0); glass.doubleSidedGI = true;
        var bulb = M["Bulb"] = LitMat("Shop_Bulb", new Color(1, .82f, .55f), .4f); bulb.EnableKeyword("_EMISSION"); bulb.SetColor("_EmissionColor", new Color(1f, .70f, .36f) * 3.2f); bulb.globalIlluminationFlags = MaterialGlobalIlluminationFlags.None;
        foreach (var m in M.Values) EditorUtility.SetDirty(m); AssetDatabase.SaveAssets(); ground = CJ.ground_height_map; groundTex = "T_S1_GroundHeightMap"; return M;
    }

    // ---------------------------------------------------------------- the small fixes on old houses, in mesh copies of this scene; colliders keep the old mesh
    static string PathOf(Transform t) => t.parent == null ? t.name : PathOf(t.parent) + "/" + t.name;
    static Mesh CopyMesh(MeshFilter mf, string tag) { var m = UnityEngine.Object.Instantiate(mf.sharedMesh); m.name = mf.sharedMesh.name + "_" + tag; AssetDatabase.CreateAsset(m, $"{Dir}/Meshes/{++meshNo:000}_{m.name}.asset"); mf.sharedMesh = m; return m; }
    static string FlickerFile() { var a = Environment.GetCommandLineArgs(); int i = Array.IndexOf(a, "-s1Flicker"); if (i < 0) throw new Exception("-s1Flicker missing"); return File.ReadAllText(a[i + 1]); }
    static void StepForward()
    {
        var J = JsonUtility.FromJson<FixJson>(FlickerFile()); var all = UnityEngine.Object.FindObjectsByType<MeshFilter>(FindObjectsInactive.Exclude, FindObjectsSortMode.InstanceID).ToLookup(q => PathOf(q.transform)); int objects = 0, points = 0;
        foreach (var g in J.parts.GroupBy(q => q.obj))
        {
            var mf = all[g.Key].Where(q => q.GetComponent<MeshRenderer>().enabled).Single(); var mats = mf.GetComponent<MeshRenderer>().sharedMaterials; var m = CopyMesh(mf, "Forward"); var v = m.vertices; var w = v.Select(q => S1Data.B(mf.transform.TransformPoint(q))).ToArray(); var moved = new HashSet<int>();
            foreach (var part in g)
            {
                var idx = Enumerable.Range(0, m.subMeshCount).Where(s => s < mats.Length && mats[s] != null && mats[s].name == part.material).SelectMany(s => m.GetTriangles(s)).Distinct().ToArray(); if (idx.Length == 0) throw new Exception($"{g.Key}: no {part.material}");
                foreach (var q in part.points) { var p = new Vector3(q.p[0], q.p[1], q.p[2]); int n = 0; foreach (int i in idx) if ((w[i] - p).sqrMagnitude < 1e-6f && moved.Add(i)) { v[i] = mf.transform.InverseTransformPoint(U(w[i].x + q.d[0], w[i].y + q.d[1], w[i].z + q.d[2])); n++; } else if ((w[i] - p).sqrMagnitude < 1e-6f) n++; if (n == 0) throw new Exception($"{g.Key} {part.material}: no point at {p}"); points++; }
            }
            m.vertices = v; m.RecalculateBounds(); EditorUtility.SetDirty(m); objects++;
        }
        Say($"parts in the plane of their neighbour: {points} points on {objects} old objects stand 3 cm or 5 mm forward now; mesh copies, colliders unchanged");
    }
    /// <summary>The straight end of the front paint on a side wall gets the material of that wall; the torn edge is a new object of the lot model.</summary>
    static void Unpaint(string name, Vector2 a, Vector2 b, string from, string to)
    {
        var mf = UnityEngine.Object.FindObjectsByType<MeshFilter>(FindObjectsInactive.Exclude, FindObjectsSortMode.InstanceID).Single(q => q.name == name); var mats = mf.GetComponent<MeshRenderer>().sharedMaterials; int sf = Array.FindIndex(mats, q => q.name == from), st = Array.FindIndex(mats, q => q.name == to); if (sf < 0 || st < 0) throw new Exception($"{name}: {from} or {to} missing among {string.Join(", ", mats.Select(q => q.name))}");
        var m = CopyMesh(mf, "Edge"); var w = m.vertices.Select(q => S1Data.B(mf.transform.TransformPoint(q))).ToArray(); var d = b - a; float L = d.magnitude; d /= L; bool On(Vector3 p) { var q = new Vector2(p.x, p.y) - a; float s = Vector2.Dot(q, d); return s > -.01f && s < L + .01f && Mathf.Abs(q.x * d.y - q.y * d.x) < .006f; }
        var keep = new List<int>(); var add = m.GetTriangles(st).ToList(); int n = 0; var t = m.GetTriangles(sf); for (int i = 0; i < t.Length; i += 3) { bool on = On(w[t[i]]) && On(w[t[i + 1]]) && On(w[t[i + 2]]); (on ? add : keep).AddRange(new[] { t[i], t[i + 1], t[i + 2] }); if (on) n++; } if (n == 0) throw new Exception(name + ": strip not found"); m.SetTriangles(keep, sf); m.SetTriangles(add, st); EditorUtility.SetDirty(m); Say($"{name}: {n} triangles of the straight strip {from} -> {to}");
    }

    static void Lot()
    {
        TJ = JsonUtility.FromJson<LotJson>(File.ReadAllText(LotFbx.Replace(".fbx", ".json"))); KJ = JsonUtility.FromJson<MarketJson>(File.ReadAllText(MarketFbx.Replace(".fbx", ".json")));
        foreach (var p in TJ.ground_pieces) { ImportTex($"T_S1_Lot_{p.name}_BaseSmooth", true, false, true, false, 2048); ImportTex($"T_S1_Lot_{p.name}_Normal", false, true, true, false, 2048); var tx = Tex($"T_S1_Lot_{p.name}_BaseSmooth"); Say($"lot map {p.name} in Unity: {tx.width} x {tx.height}, {tx.format}"); }
        ImportTex("T_S1_Lot_GroundHeightMap", false, false, true, true); ImportTex("T_S1_Lot_Props_Base", true, false, false, false, 2048); ImportTex("T_S1_Lot_Props_Normal", false, true, false, false, 2048); ImportTex("T_S1_Market_Goods", true, false, true, false, 2048);
        foreach (var n in new[] { "T_S1_Lot_Fretes", "T_S1_Market_Paint" }) { ImportTex(n, true, false, true, false, 2048); }
        StepForward(); Unpaint("CL08_D02_Walls", new Vector2(24.357f, 48.423f), new Vector2(24.500f, 48.377f), "M_S1_PlasterInc_Sage_D02", "M_B2_Brick"); Unpaint("CL08_D04_Walls", new Vector2(24.884f, 45.179f), new Vector2(25.021f, 45.239f), "M_S1_PlasterOld_White_D04", "M_S1_Render_Splash_D04"); Unpaint("CL08_D04_Walls", new Vector2(27.505f, 39.122f), new Vector2(27.642f, 39.182f), "M_S1_PlasterOld_White_D04", "M_S1_PlasterInc_Grey_D04");
        var M = LotMaterials(cornerMats); lotRoot = ImportModel(LotFbx, "S1_Lot_R1", M); marketRoot = ImportModel(MarketFbx, "S1_Market_R1", M); PrefabUtility.UnpackPrefabInstance(lotRoot, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction); PrefabUtility.UnpackPrefabInstance(marketRoot, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
        Transform In(GameObject of, string n) => of.GetComponentsInChildren<Transform>().Single(t => t.name == n);
        void Slots(string n, Func<string, Material> f) { var r = In(lotRoot, n).GetComponent<MeshRenderer>(); r.sharedMaterials = r.sharedMaterials.Select(q => f(q.name) ?? q).ToArray(); Say($"{n}: {string.Join(", ", r.sharedMaterials.Select(q => q.name))}"); }
        Slots("CL08_D02_PaintEdge", n => n == M["Render_Grey"].name ? upMats["Render_Grey"] : null); Slots("CL08_D04_PaintEdge", n => n == M["Render_Grey"].name ? upMats["Render_Grey"] : n == M["PlasterOld_White"].name ? upMats["CL08_D04 PlasterOld_White"] : null);
        // grey boxes
        var houses = new[] { "S1_F1", "S1_F23", "S1_F4", "S1_F5", "S1_F6", "S1_F7", "S1_A4", "S1_N2", "S1_G1", "S1_G2" }; var names = root.GetComponentsInChildren<Transform>(true).Select(t => t.name).ToHashSet();
        foreach (var n in houses.Concat(houses.Select(h => h + "_Openings").Where(names.Contains)).Concat(new[] { "S1_mkt", "S1_mkt_shopfront", "S1_mkt_window_to_lot", "S1_Joint_N2_BLD004", "S1_Closure_h_Bars", "S1_LotSurface" }))
        { var r = InScene(n).GetComponent<MeshRenderer>(); r.enabled = false; Say($"renderer off, collider {(r.GetComponent<MeshCollider>() != null ? "kept" : "none")}: {n}"); }
        UnityEngine.Object.DestroyImmediate(InScene("S1_mkt").GetComponent<MeshCollider>()); Say("collider of the solid box S1_mkt removed: the shop can be entered");
        if (InScene("S1_Closure_h").GetComponent<Collider>() == null) throw new Exception("S1_Closure_h has no collider");
        foreach (var (n, m) in new[] { ("S1_Closure_e", "Render_Splash"), ("S1_YardWall", "Render_Splash"), ("S1_ClimbingAlley", "Step"), ("S1_ClimbingAlley_SideFill", "Render_Grey") }) { var r = InScene(n).GetComponent<MeshRenderer>(); Say($"{n}: {string.Join(", ", r.sharedMaterials.Select(q => q == null ? "-" : q.name))} -> {M[m].name}"); r.sharedMaterials = r.sharedMaterials.Select(_ => M[m]).ToArray(); }
        foreach (var (n, m) in new[] { ("BLD_Residential_004_Brick_Red", "Brick"), ("BLD_Residential_004_Concrete_Gray", "Concrete") }) { var r = UnityEngine.Object.FindObjectsByType<MeshRenderer>(FindObjectsInactive.Exclude, FindObjectsSortMode.InstanceID).Single(q => q.name == n); Say($"{n}: {string.Join(", ", r.sharedMaterials.Select(q => q.name))} -> {M[m].name}"); r.sharedMaterials = r.sharedMaterials.Select(_ => M[m]).ToArray(); }
        // one ground only
        var rect = TJ.cut_rects.Select(q => Rect(q.rect[0], q.rect[1], q.rect[2], q.rect[3])).ToList(); foreach (var g in UnityEngine.Object.FindObjectsByType<MeshFilter>(FindObjectsInactive.Exclude, FindObjectsSortMode.InstanceID).Select(q => q.gameObject).Where(g => g.name.StartsWith("TERRAIN_")).ToList()) CutGround(g, rect, 0f, 7.5f, "Lot");
        // colliders without a renderer
        foreach (var t in lotRoot.GetComponentsInChildren<Transform>().Concat(marketRoot.GetComponentsInChildren<Transform>()).Where(t => t.name.EndsWith("_Walk") || t.name.EndsWith("_Col")).ToList()) { UnityEngine.Object.DestroyImmediate(t.GetComponent<MeshRenderer>()); t.gameObject.AddComponent<MeshCollider>().sharedMesh = t.GetComponent<MeshFilter>().sharedMesh; Say($"collider only: {t.name}, {t.GetComponent<MeshFilter>().sharedMesh.triangles.Length / 3} triangles"); }
        // goal and ball: objects of their own, not static, two boxes for each pile, no physics
        foreach (var n in new[] { "S1_Goal_Pile_A", "S1_Goal_Pile_B", "S1_Goal_Ball" })
        {
            var t = In(lotRoot, n); GameObjectUtility.SetStaticEditorFlags(t.gameObject, 0); var v = t.GetComponent<MeshFilter>().sharedMesh.vertices; if (n.EndsWith("Ball")) { Say($"{n}: pivot {S1Data.B(t.position)}, no collider"); continue; }
            foreach (var part in new[] { v.Where(q => new Vector2(q.x, q.z).magnitude < .145f), v.Where(q => new Vector2(q.x, q.z).magnitude >= .145f) }) { var b = new Bounds(part.First(), Vector3.zero); foreach (var q in part) b.Encapsulate(q); var c = t.gameObject.AddComponent<BoxCollider>(); c.center = b.center; c.size = b.size; } Say($"{n}: pivot {S1Data.B(t.position)}, 2 box colliders");
        }
        // the approved interior of the old market, turned by 180 degrees: x = 70.4 - x0, y = 49.2 - y0, z = z0 + 2.18
        var turn = Quaternion.AngleAxis(180, Vector3.up); var move = new Vector3(-70.4f, 2.18f, -49.2f);
        foreach (var k in new[] { "Coolers", "Counter", "CounterShelf", "EastShelf", "Gondola_A", "Gondola_B" })
        {
            var old = UnityEngine.Object.FindObjectsByType<MeshFilter>(FindObjectsInactive.Exclude, FindObjectsSortMode.InstanceID).Single(q => q.name == "BLD_M1_Mercadinho_Int_" + k); var g = new GameObject("S1_mkt_Int_" + k); g.transform.SetParent(marketRoot.transform, true); g.transform.SetPositionAndRotation(turn * old.transform.position + move, turn * old.transform.rotation); g.transform.localScale = old.transform.lossyScale; g.AddComponent<MeshFilter>().sharedMesh = old.sharedMesh; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterials = old.GetComponent<MeshRenderer>().sharedMaterials; GameObjectUtility.SetStaticEditorFlags(g, StaticEditorFlags.BatchingStatic | StaticEditorFlags.ReflectionProbeStatic); var c = S1Data.B(r.bounds.center); Say($"turned copy {g.name}: centre {c}");
        }
        // one warm lamp without shadows. It would shine through the walls, so what hangs or stands outside goes to another layer that it leaves out; people and everything else stay lit
        var lamp = new GameObject("S1_mkt_Light"); lamp.transform.SetParent(marketRoot.transform, true); lamp.transform.position = U(KJ.lamp[0], KJ.lamp[1], KJ.lamp[2] - .10f); var li = lamp.AddComponent<Light>(); li.type = LightType.Point; li.color = new Color(1f, .77f, .50f); li.intensity = 7f; li.range = 3.9f; li.shadows = LightShadows.None; li.lightmapBakeType = LightmapBakeType.Realtime; li.renderMode = LightRenderMode.ForcePixel; const int outside = 1; li.cullingMask = ~(1 << outside); var left = new List<string>(); foreach (var r in marketRoot.GetComponentsInChildren<MeshRenderer>()) if (new[] { "Walls", "Roof", "ShutterBox", "Board", "Stand", "Fruit", "Cracks", "Paint", "GasCage", "DrinkCrates" }.Contains(r.name.Replace("S1_mkt_", ""))) { r.gameObject.layer = outside; left.Add(r.name); } if (left.Count != 10) throw new Exception("lamp: outer parts of the market not all found: " + string.Join(" ", left)); Say($"lamp: point light at {S1Data.B(lamp.transform.position)}, range {li.range}, intensity {li.intensity}, no shadows");
        foreach (var r in marketRoot.GetComponentsInChildren<MeshRenderer>().Where(r => r.name == "S1_mkt_Paint").Concat(lotRoot.GetComponentsInChildren<MeshRenderer>().Where(r => r.name == "S1_Fretes_Paint" || r.name == "S1_LotGround_Crumbs"))) r.shadowCastingMode = ShadowCastingMode.Off;
        Physics.SyncTransforms();
    }
    /// <summary>One probe over the lot and one in the shop. Compare a capture with -s1NoLotProbe 1.</summary>
    static void LotProbe() { Probe("S1_Lot_ReflectionProbe", U(39.0f, 35.0f, 5.2f), U(30.7f, 28.2f, 2.9f), U(54.6f, 44f, 12f), lotRoot); Probe("S1_Shop_ReflectionProbe", U(26.2f, 34.6f, 4.9f), U(21.2f, 31.7f, 3.2f), U(30.7f, 36.8f, 6.6f), marketRoot).importance = 12; }
}
