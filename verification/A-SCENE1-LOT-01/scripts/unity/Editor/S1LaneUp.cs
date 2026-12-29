// A-SCENE1-LANE-04: the upper part of the narrow lane, put into the scene after the test corner (S1Corner.cs) and the lower lane (S1LaneLow.cs). Runs only in the disposable Unity copy.
// The grey houses S1_C1, S1_C2, S1_E4, S1_E5 lose their renderers and keep their mesh colliders; the new models have none. Only the lane and the third stair bring their own walking surfaces.
using System; using System.Collections.Generic; using System.IO; using System.Linq; using UnityEditor; using UnityEngine; using UnityEngine.Rendering;
using Scene1Mockup;
public static partial class S1Build
{
    const string UpFbx = "Assets/Favela/Models/Scene1LaneUpR1/favela_scene1_lane_up_r1.fbx";
    [Serializable] class UpPiece { public string name; public float[] uv_rect; } [Serializable] class UpRect { public float[] rect; }
    [Serializable] class UpJson { public GMap ground_height_map; public float stair_map_m; public UpPiece[] lane_pieces; public UpRect[] cut_rects, lane_rects; }
    static UpJson UJ; static GameObject upRoot;
    static Shader S1Shader(string n) { var s = AssetDatabase.LoadAssetAtPath<Shader>($"Assets/Favela/Shaders/{n}.shader") ?? throw new Exception("shader missing: " + n); if (ShaderUtil.ShaderHasError(s)) throw new Exception("shader has errors: " + n); return s; }
    /// <summary>Broken plaster that also shows another coat of paint, or that ends at arm's reach. Every value of the plaster stays, only the shader is the one with coats.</summary>
    static Material Coats(Material m, params (string k, object v)[] set)
    {
        m.shader = S1Shader("FavelaTriplanarLitCoats"); foreach (var (k, v) in set) { if (!m.HasProperty(k)) throw new Exception($"{m.name}: no property {k}"); if (v is Color c) m.SetColor(k, new Color(c.r / PhotoMean.r, c.g / PhotoMean.g, c.b / PhotoMean.b, 1).gamma); else m.SetFloat(k, Convert.ToSingle(v)); } EditorUtility.SetDirty(m); return m;
    }
    /// <summary>Old wall tiles, 0.20 m. Colours are linear.</summary>
    static Material Tiles(string n)
    {
        var m = Make(n, new Material(S1Shader("FavelaTriplanarLitTiles"))); m.SetTexture("_BaseMap", Photo("diff")); m.SetTexture("_BumpMap", Photo("nor_gl")); m.SetColor("_BaseColor", new Color(.66f, .69f, .67f, 1).gamma); m.SetColor("_OtherColor", new Color(.18f, .34f, .42f, 1).gamma); m.SetColor("_LineColor", new Color(.36f, .32f, .26f, 1).gamma); m.SetFloat("_OtherShare", .06f); m.SetFloat("_GoneThreshold", .78f); m.SetColor("_JointColor", new Color(.27f, .28f, .28f, 1).gamma); m.SetColor("_CementColor", new Color(.30f / PhotoMean.r, .32f / PhotoMean.g, .33f / PhotoMean.b, 1).gamma);
        var h = ground; m.SetTexture("_GroundHeightMap", Tex(groundTex)); m.SetVector("_GroundBounds", new Vector4(h.min_x, h.min_z, 1 / h.size_x, 1 / h.size_z)); m.SetVector("_GroundHeightRange", new Vector4(h.min_y, h.max_y, 0, 0)); EditorUtility.SetDirty(m); return m;
    }
    static Dictionary<string, Material> UpMaterials(Dictionary<string, Material> C)
    {
        ground = UJ.ground_height_map; groundTex = "T_S1_LaneUp_GroundHeightMap";      // rising damp needs the ground of this area
        (string, float)[] Set(float scale, float cut, float damp) => new[] { ("_PeelScale", scale), ("_PeelThreshold", cut), ("_PeelMortarWidth", .014f), ("_DampStrength", damp), ("_DampHeight", .5f), ("_SunFade", .06f) }; var none = ("_PeelStrength", 0f); (string, float) Damp(float d) => ("_DampStrength", d);
        // tints a little cooler than the drawings, as in the test corner; peel values are the same numbers as PLASTER in build_scene1_lane_up_r1.py
        var M = new Dictionary<string, Material>
        {
            ["TileFacade"] = Tiles("TileFacade"), ["PlasterOld_Lime"] = Plaster("PlasterOld_Lime", "PlasterOld_White", .66f, .71f, .77f, Set(1.88f, .683f, .4f)),
            ["PlasterOld_BlueLayer"] = Coats(Plaster("PlasterOld_BlueLayer", "PlasterOld_Blue", .30f, .50f, .72f, Set(1.16f, .770f, .4f)), ("_CoatStrength", 1f), ("_CoatColor", new Color(.60f, .47f, .47f)), ("_CoatScale", 1.62f), ("_CoatThreshold", .692f)),
            ["PlasterInc_RoseReach"] = Coats(Plaster("PlasterInc_RoseReach", "PlasterInc_Pink", .60f, .40f, .43f, Set(2.18f, .639f, .4f)), ("_ReachStrength", 1f), ("_ReachY", 7.30f), ("_ReachColor", new Color(.36f, .39f, .42f))),
            ["PlasterOld_Yellow"] = Plaster("PlasterOld_Yellow", "PlasterOld_Ochre", .67f, .57f, .34f, Set(1.51f, .740f, .4f)), ["Render_Splash"] = Plaster("Render_Splash_Up", "PlasterOld_White", .36f, .39f, .44f, Set(1.29f, .713f, .5f)), ["Render_Grey"] = Wall("Render_Grey_Up", "WallConcrete", .43f, .47f, .53f, Damp(.4f), ("_StreakStrength", .5f)),
            ["Step"] = Wall("DoorStep", "ConcreteSill", .36f, .385f, .39f), ["White_Trim"] = Wall("White_Trim_Up", "PlasterOld_White", .80f, .82f, .80f, none, Damp(0), ("_SunFade", .05f)), ["Dado_Turq"] = Wall("Trim_Turq", "PlasterOld_Turq", .15f, .345f, .38f, none, Damp(0), ("_SunFade", .05f)), ["Door_Metal_Green"] = Wall("DoorMetal_Green_Up", "DoorMetal_Green", .15f, .31f, .24f), ["Door_Metal_Maroon"] = Wall("DoorMetal_Maroon_Up", "DoorMetal_Maroon", .36f, .10f, .08f),
            // the plaster of the existing houses; the keys are "house look"
            ["S5B_C01 Brick"] = B2Mat("Brick"), ["S5B_C03 PlasterOld_Coral"] = Plaster("PlasterOld_Coral_C03", "PlasterOld_Coral", .61f, .39f, .32f, Set(1.25f, .687f, .4f)), ["S5B_C04 PlasterInc_Grey"] = Plaster("PlasterInc_Grey_C04", "PlasterInc_Grey", .47f, .53f, .58f, Set(1.36f, .670f, .4f)), ["CL08_D02 PlasterInc_Sage"] = Plaster("PlasterInc_Sage_D02", "PlasterInc_Sage", .43f, .56f, .49f, Set(1.03f, .668f, .4f)),
            ["CL08_D04 PlasterOld_White"] = Plaster("PlasterOld_White_D04", "PlasterOld_White", .69f, .75f, .81f, Set(1.19f, .694f, .4f)), ["CL08_D04 PlasterInc_Grey"] = Plaster("PlasterInc_Grey_D04", "PlasterInc_Grey", .47f, .53f, .58f, Set(1.15f, .699f, .4f)), ["CL08_D04 Render_Splash"] = Plaster("Render_Splash_D04", "PlasterOld_White", .36f, .39f, .44f, Set(1.59f, .733f, 0f)),
        };
        M["CL08_Wedge_D02_D04_LeanTo PlasterOld_White"] = M["CL08_D04 PlasterOld_White"];
        // everything without rising damp is the material of the corner, as it is
        foreach (var k in new[] { "Door_Wood", "Frame_White", "Frame_Alu", "Frame_Wood", "Shutter_White", "Shutter_Green", "Brick", "Concrete", "Concrete_Sill", "Glass", "Grille", "Metal_Dark", "Meter", "PVC", "Rebar", "Cable", "Tank_Blue", "Cloth_White", "Cloth_Red", "Cloth_Blue", "Cloth_Yellow", "Corrugated", "Crack", "Weed", "Collider" }) M[k] = C[k];
        foreach (var q in new[] { "Brick", "Concrete", "Concrete_Sill", "PVC", "Meter", "Shutter_Green", "Shutter_White", "Frame_Wood", "Tank_Blue" }) if (M[q].HasProperty("_DampStrength") && M[q].GetFloat("_DampStrength") + M[q].GetFloat("_StreakStrength") > 0) throw new Exception(q + " reads the ground map of the corner");
        // the lane: every piece has its own maps; the shared concrete grain keeps the phase of the corner, so that it runs on over every joint
        var R = CJ.lane_uv_rect; foreach (var p in UJ.lane_pieces)
        {
            var L = p.uv_rect; var lane = M["LaneUp_" + p.name] = Make("LaneUp_" + p.name, C["Lane"]); lane.SetTexture("_BaseMap", Tex($"T_S1_LaneUp_{p.name}_BaseSmooth")); lane.SetTexture("_BumpMap", Tex($"T_S1_LaneUp_{p.name}_Normal")); lane.SetTextureScale("_DetailAlbedoMap", new Vector2((L[2] - L[0]) / 1.2f, (L[3] - L[1]) / 1.2f)); lane.SetTextureOffset("_DetailAlbedoMap", new Vector2(Mathf.Repeat((L[0] - R[0]) / 1.2f, 1), Mathf.Repeat((L[1] - R[1]) / 1.2f, 1)));
        }
        M["Stair3"] = StairMaterial("Stair3", UJ.stair_map_m); foreach (var m in M.Values) if (!C.ContainsValue(m)) EditorUtility.SetDirty(m); AssetDatabase.SaveAssets(); ground = CJ.ground_height_map; groundTex = "T_S1_GroundHeightMap"; return M;
    }
    static void LaneUp()
    {
        UJ = JsonUtility.FromJson<UpJson>(File.ReadAllText(UpFbx.Replace(".fbx", ".json"))); foreach (var p in UJ.lane_pieces) { ImportTex($"T_S1_LaneUp_{p.name}_BaseSmooth", true, false, true, false, 2048); ImportTex($"T_S1_LaneUp_{p.name}_Normal", false, true, true, false, 2048); var tx = Tex($"T_S1_LaneUp_{p.name}_BaseSmooth"); Say($"upper lane map {p.name} in Unity: {tx.width} x {tx.height}, {tx.format}"); }
        ImportTex("T_S1_LaneUp_GroundHeightMap", false, false, true, true); var M = upMats = UpMaterials(cornerMats); upRoot = ImportModel(UpFbx, "S1_LaneUp_R1", M);
        Transform K(string n) => root.GetComponentsInChildren<Transform>(true).Where(t => t.name == n).Single();
        foreach (var n in new[] { "S1_C1", "S1_C2", "S1_E4", "S1_E5", "S1_C1_Openings", "S1_C2_Openings", "S1_E4_Openings", "S1_E5_Openings", "S1_Projection_S1_C1", "S1_Spot_3" })
        { var r = K(n).GetComponent<MeshRenderer>(); r.enabled = false; Say($"renderer off, collider {(r.GetComponent<MeshCollider>() != null ? "kept" : "none")}: {n}"); }
        foreach (var n in new[] { "S1_Closure_j", "S1_Joint_E4_C03", "S1_Joint_E5_C04" }) { var r = K(n).GetComponent<MeshRenderer>(); Say($"{n}: {string.Join(", ", r.sharedMaterials.Select(q => q == null ? "-" : q.name))} -> {M["Render_Splash"].name}"); r.sharedMaterials = r.sharedMaterials.Select(_ => M["Render_Splash"]).ToArray(); }
        // new plaster on the existing houses: only the listed slots, on every renderer of the house, only in this scene
        var count = new Dictionary<string, int>(); foreach (var r in UnityEngine.Object.FindObjectsByType<MeshRenderer>(FindObjectsInactive.Exclude, FindObjectsSortMode.InstanceID))
        {
            if (r.transform.IsChildOf(upRoot.transform) || r.transform.IsChildOf(lowRoot.transform) || r.transform.IsChildOf(cornerRoot.transform)) continue; var list = r.sharedMaterials; bool any = false;
            for (int i = 0; i < list.Length; i++) foreach (var (house, old, now) in new[] { ("S5B_C01", "PlasterInc_Blue", "Brick"), ("S5B_C03", "PlasterOld_Coral", "PlasterOld_Coral"), ("S5B_C04", "PlasterInc_Grey", "PlasterInc_Grey"), ("CL08_D02", "PlasterInc_Sage", "PlasterInc_Sage"), ("CL08_D04", "PlasterOld_White", "PlasterOld_White"), ("CL08_D04", "PlasterInc_Grey", "PlasterInc_Grey"), ("CL08_D04", "Brick", "Render_Splash"), ("CL08_Wedge_D02_D04_LeanTo", "PlasterOld_White", "PlasterOld_White") })
                    if (r.name.StartsWith(house + "_") && list[i] != null && list[i].name == "M_B2_" + old) { list[i] = M[house + " " + now]; any = true; count.TryGetValue(house + " " + old, out int k); count[house + " " + old] = k + 1; Say($"{r.name} slot {i}: M_B2_{old} -> {list[i].name}"); break; }
            if (any) r.sharedMaterials = list;
        }
        if (count.Count != 8) throw new Exception($"only {count.Count} of 8 plaster slots found on the existing houses: {string.Join(", ", count.Keys)}");
        RemoveWallPiece();
        // one ground only: the old one is cut out of every ground object inside the lane area and under the stair, renderer and collider
        var rect = UJ.cut_rects.Select(q => Rect(q.rect[0], q.rect[1], q.rect[2], q.rect[3])).ToList(); foreach (var g in UnityEngine.Object.FindObjectsByType<MeshFilter>(FindObjectsInactive.Exclude, FindObjectsSortMode.InstanceID).Select(q => q.gameObject).Where(g => g.name.StartsWith("TERRAIN_")).ToList()) CutGround(g, rect, 0f, 7.5f, "LaneUp");
        var walk = upRoot.GetComponentsInChildren<Transform>().Single(t => t.name == "S1_LaneUp_Walk"); UnityEngine.Object.DestroyImmediate(walk.GetComponent<MeshRenderer>()); walk.gameObject.AddComponent<MeshCollider>().sharedMesh = walk.GetComponent<MeshFilter>().sharedMesh; Physics.SyncTransforms(); Say("walking surface: S1_LaneUp_Walk, collider only"); PlaceStair(upRoot, "S1_Stair3", "S1_STAIR_3");
        var block = upRoot.GetComponentsInChildren<Transform>().Single(t => t.name == "S1_C2_Step_Walk"); UnityEngine.Object.DestroyImmediate(block.GetComponent<MeshRenderer>()); block.gameObject.AddComponent<MeshCollider>().sharedMesh = block.GetComponent<MeshFilter>().sharedMesh; Physics.SyncTransforms(); Say("doorstep of S1_C2: S1_C2_Step_Walk, collider only");
    }
    /// <summary>The piece of the old retaining wall at the head of the third stair: 61 triangles leave a copy of the mesh, for the renderer and the collider. Every other triangle keeps its vertices and its place in the list.</summary>
    static void RemoveWallPiece()
    {
        var mf = UnityEngine.Object.FindObjectsByType<MeshFilter>(FindObjectsInactive.Exclude, FindObjectsSortMode.InstanceID).Single(q => q.name == "WALL_District_Retaining_Rails"); var old = mf.sharedMesh; var m = UnityEngine.Object.Instantiate(old); m.name = old.name + "_LaneUp"; var v = old.vertices.Select(q => S1Data.B(mf.transform.TransformPoint(q))).ToArray(); int gone = 0, stay = 0;
        for (int s = 0; s < old.subMeshCount; s++) { var t = old.GetTriangles(s); var keep = new List<int>(); for (int i = 0; i < t.Length; i += 3) { var q = new[] { v[t[i]], v[t[i + 1]], v[t[i + 2]] }; if (q.All(p => p.x > 15.9f && p.x < 16.7f && p.y > 47.3f && p.y < 48.7f)) { gone++; continue; } stay++; keep.Add(t[i]); keep.Add(t[i + 1]); keep.Add(t[i + 2]); } m.SetTriangles(keep, s, false); }
        m.bounds = old.bounds; if (gone != 61) throw new Exception($"{gone} instead of 61 triangles of the old wall piece found"); AssetDatabase.CreateAsset(m, $"{Dir}/Meshes/{++meshNo:000}_{m.name}.asset"); var c = mf.GetComponent<MeshCollider>(); bool same = c != null && c.sharedMesh == old; mf.sharedMesh = m; if (c != null) c.sharedMesh = m; Say($"{mf.name}: {gone} triangles removed, {stay} stay; collider {(c == null ? "none" : same ? "the same mesh" : "had another mesh, replaced")}");
    }
    /// <summary>Two probes for the upper lane: the landing between S1_C2 and S5B_C03, and the lower part from the foot of the stair to the market. Without them the glass there mirrors the open sky (compare a capture with NOUPPROBE=1).</summary>
    static void UpProbe() { Probe("S1_LaneUp_ReflectionProbe_A", U(12.6f, 49.2f, 7.1f), U(8f, 48f, 5.2f), U(16.6f, 51f, 11f), upRoot); Probe("S1_LaneUp_ReflectionProbe_B", U(23.7f, 46.2f, 5.4f), U(16.6f, 36.9f, 2.8f), U(31.4f, 53.6f, 9.6f), upRoot); }
    static bool InUp(float x, float y) => UJ.lane_rects.Any(q => x > q.rect[0] + .01f && x < q.rect[2] - .01f && y > q.rect[1] + .01f && y < q.rect[3] - .01f) || x > 15.61f && x < 20.4f && y > 47.35f && y < 50.99f;
    /// <summary>Criteria 6 and 8 for the upper lane: on a 5 cm grid over the floor the child or the adult can reach, a ray from 1.0 m above the visible ground down. Also visible height minus walking height, and both heights on the edges shared with the corner.</summary>
    static void UpCheck()
    {
        Physics.SyncTransforms(); D.BuildRegion(); var temp = new List<GameObject>(); Transform In(GameObject of, string n) => of.GetComponentsInChildren<Transform>().Single(q => q.name == n);
        MeshCollider Vis(GameObject of, string n) { var t = In(of, n); var tmp = new GameObject("tmp_" + n); temp.Add(tmp); tmp.transform.SetPositionAndRotation(t.position, t.rotation); tmp.transform.localScale = t.lossyScale; var mc = tmp.AddComponent<MeshCollider>(); mc.sharedMesh = t.GetComponent<MeshFilter>().sharedMesh; return mc; }
        var vis = new List<MeshCollider> { Vis(upRoot, "S1_LaneUp"), Vis(upRoot, "S1_Stair3") }; var south = Vis(cornerRoot, "S1_Lane"); Physics.SyncTransforms(); var all = temp.Select(t => t.GetComponent<Collider>()).ToHashSet();
        var body = UnityEngine.Object.FindFirstObjectByType<Favela.PlayableController>().transform; var seen = new HashSet<Vector2Int>(); foreach (var c in D.ReachCells(1, 1).Concat(D.ReachCells(2, 1))) seen.Add(new Vector2Int(Mathf.RoundToInt(c.x * 10), Mathf.RoundToInt(c.y * 10)));
        int rays = 0, holes = 0, second = 0, wrong = 0, steps = 0, noVis = 0, off = 0, on = 0, twice = 0; float lo = 9, hi = -9; var first = new SortedDictionary<string, int>(); var ex = new List<string>(); var dz = new List<float>();
        foreach (var c in seen) for (int i = 0; i < 2; i++) for (int j = 0; j < 2; j++)
        {
            float x = c.x * .1f + i * .05f, y = c.y * .1f + j * .05f; if (!InUp(x, y) || x < 15.59f && y < 48.01f) continue; rays++; float z = -99; string top = ""; foreach (var m in vis) if (m.Raycast(new Ray(U(x, y, 20), Vector3.down), out var h, 40) && h.point.y > z) { z = h.point.y; top = m.name; }
            var up = Physics.RaycastAll(U(x, y, (z < -50 ? 5f : z) + 1f), Vector3.down, 12).Where(h => !all.Contains(h.collider) && !h.transform.IsChildOf(body)).OrderBy(h => h.distance).ToList(); bool step = up.Count > 0 && (up[0].collider.name.EndsWith("_Structure") || up[0].collider.name == "S1_C2_Step_Walk");
            if (z < -50 && !step) { noVis++; if (ex.Count < 40) ex.Add($"no visible ground ({x:0.00},{y:0.00})"); continue; } if (up.Count == 0) { holes++; if (ex.Count < 40) ex.Add($"hole ({x:0.00},{y:0.00})"); continue; }
            var n = up[0].collider.name; first.TryGetValue(n, out int k); first[n] = k + 1; if (step) steps++; else if (n != "S1_LaneUp_Walk" && n != "S1_Stair3_Walk") { wrong++; if (ex.Count < 40) ex.Add($"first hit {n} ({x:0.00},{y:0.00}) z {up[0].point.y:0.000}, visible {z:0.000}"); }
            if (up.Any(h => h.collider.name.StartsWith("TERRAIN_") && h.collider.name != "TERRAIN_Stage1_Concrete_Gray")) { second++; if (ex.Count < 40) ex.Add($"old ground ({x:0.00},{y:0.00})"); }
            if (up.Count(h => h.collider.name == "S1_LaneUp_Walk" || h.collider.name == "S1_Lane_Walk") > 1) { twice++; if (ex.Count < 40) ex.Add($"two walking surfaces ({x:0.00},{y:0.00})"); }
            if (n == "S1_LaneUp_Walk" && top == "tmp_S1_LaneUp") { float d = z - up[0].point.y; on++; lo = Mathf.Min(lo, d); hi = Mathf.Max(hi, d); dz.Add(Mathf.Abs(d)); if (Mathf.Abs(d) > .02f) { off++; if (ex.Count < 60) ex.Add($"visible - walking {d * 100:0.0} cm at ({x:0.00},{y:0.00})"); } }
        }
        if (rays == 0 || on == 0) throw new Exception("criterion 8 found no reachable floor in the upper lane"); dz.Sort(); Say($"CRITERION 8 UPPER LANE: {rays} rays; first hit {string.Join(", ", first.Select(q => q.Key + " " + q.Value))}; of these on doorsteps {steps}; anything else {wrong}; holes {holes}; old ground under the lane {second}; two walking surfaces {twice}; no visible ground {noVis}; visible minus walking {lo * 100:0.00} to {hi * 100:0.00} cm over {on} points, 95 % within {dz[(int)(dz.Count * .95f)] * 100:0.00} cm, beyond 2 cm {off}");
        // criterion 6: height step over y = 48 and the short edge x = 15.6 beside it, 0.2 mm on both sides, every 2 cm between the houses
        float worstV = 0, worstW = 0; int pts = 0, none = 0; var walks = new[] { In(upRoot, "S1_LaneUp_Walk").GetComponent<Collider>(), In(cornerRoot, "S1_Lane_Walk").GetComponent<Collider>() };
        float At(Collider c, float x, float y) => c.Raycast(new Ray(U(x, y, 20), Vector3.down), out var h, 40) ? h.point.y : float.NaN;
        void Edge(float x0, float y0, float x1, float y1) { float a = At(vis[0], x0, y0), b = At(south, x1, y1), c = At(walks[0], x0, y0), d = At(walks[1], x1, y1); if (float.IsNaN(a + b + c + d)) { none++; ex.Add($"joint: no ground at ({x0:0.00},{y0:0.00})"); return; } pts++; worstV = Mathf.Max(worstV, Mathf.Abs(a - b)); worstW = Mathf.Max(worstW, Mathf.Abs(c - d)); }
        for (float x = 8.02f; x < 15.59f; x += .02f) Edge(x, 48.0002f, x, 47.9998f); for (float y = 47.58f; y < 47.99f; y += .02f) Edge(15.6002f, y, 15.5998f, y);
        Say($"CRITERION 6 HEIGHT: {pts} points on the shared edges, {none} without ground; largest step of the visible ground {worstV * 100:0.000} cm, of the walking surface {worstW * 100:0.000} cm"); foreach (var e in ex) Say("  " + e); foreach (var t in temp) UnityEngine.Object.DestroyImmediate(t);
    }
}
