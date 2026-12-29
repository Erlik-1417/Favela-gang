// A-SCENE1-LANE-03, from A-SCENE1-LANE-02 and A-SCENE1-LANE-01: the lower part of the narrow lane, put into the scene after the test corner (S1Corner.cs). Runs only in the disposable Unity copy.
// The grey houses S1_A1, S1_A2, S1_D0, S1_D1, S1_C4 lose their renderers and keep their mesh colliders; the new models have none. Only the lane brings its own smooth walking surface.
using System; using System.Collections.Generic; using System.IO; using System.Linq; using UnityEditor; using UnityEngine; using UnityEngine.Rendering;
public static partial class S1Build
{
    const string LowFbx = "Assets/Favela/Models/Scene1LaneLowR1/favela_scene1_lane_low_r1.fbx";
    [Serializable] class LowJson { public GMap ground_height_map; public float stair_map_m; public float[] lane_uv_rect, without_rect, beside_rect; }
    static LowJson LJ; static GameObject lowRoot;
    static Dictionary<string, Material> LowMaterials(Dictionary<string, Material> C)
    {
        ground = LJ.ground_height_map; groundTex = "T_S1_LaneLow_GroundHeightMap";      // rising damp needs the ground of this area
        (string, float)[] Set(float scale, float cut, float damp) => new[] { ("_PeelScale", scale), ("_PeelThreshold", cut), ("_PeelMortarWidth", .014f), ("_DampStrength", damp), ("_DampHeight", .5f), ("_SunFade", .06f) }; var none = ("_PeelStrength", 0f); (string, float) Damp(float d) => ("_DampStrength", d);
        // tints a little cooler than the drawings, as in the test corner; peel values from fit_peel.py, the cut a little lower on A1, D1, A2 and the lower part of W2 so that as much brick shows as in the pictures; the same numbers as PLASTER in build_scene1_lane_low_r1.py
        var M = new Dictionary<string, Material>
        {
            ["PlasterOld_BlueDeep"] = Plaster("PlasterOld_BlueDeep", "PlasterOld_Blue", .235f, .42f, .63f, Set(1.02f, .742f, .4f), 2.25f, .665f), ["Dado_Navy"] = Plaster("Dado_Navy", "PlasterOld_Blue", .096f, .18f, .315f, Set(1.02f, .742f, .4f), 2.25f, .665f),
            ["PlasterOld_Coral"] = Plaster("PlasterOld_Coral", "PlasterOld_Coral", .61f, .39f, .32f, Set(1.21f, .67f, .4f), 2.15f, .755f), ["Dado_Maroon"] = Plaster("Dado_Maroon", "PlasterOld_Coral", .30f, .134f, .115f, Set(1.21f, .67f, .4f), 2.15f, .755f),
            ["PlasterOld_White"] = Plaster("PlasterOld_White_Low", "PlasterOld_White", .68f, .76f, .87f, Set(1.90f, .69f, .4f), 2.85f, .735f), ["Dado_Green"] = Plaster("Dado_Green", "PlasterOld_Turq", .165f, .31f, .26f, Set(1.90f, .69f, .4f), 2.85f, .735f),
            ["PlasterInc_Pink"] = Plaster("PlasterInc_Pink", "PlasterInc_Pink", .62f, .51f, .54f, Set(1.50f, .631f, .4f)), ["Render_Splash"] = Plaster("Render_Splash_Low", "PlasterOld_White", .34f, .38f, .44f, Set(1.94f, .74f, .5f)),
            ["PlasterInc_Sage"] = Plaster("PlasterInc_Sage_Low", "PlasterInc_Sage", .42f, .58f, .49f, Set(1.58f, .613f, .4f)), ["PlasterOld_Ochre"] = Plaster("PlasterOld_Ochre_Low", "PlasterOld_Ochre", .68f, .57f, .33f, Set(1.06f, .735f, .4f)), ["PlasterInc_Ochre"] = Plaster("PlasterInc_Ochre_Low", "PlasterInc_Ochre", .68f, .57f, .33f, Set(1.29f, .690f, .4f)),
            ["White_Trim"] = Wall("White_Trim_Low", "PlasterOld_White", .80f, .82f, .80f, none, Damp(0), ("_SunFade", .05f)), ["Render_Grey"] = Wall("Render_Grey_Low", "WallConcrete", .43f, .47f, .53f, Damp(.4f), ("_StreakStrength", .5f)),
            ["Door_Metal_Green"] = Wall("DoorMetal_Green", "DoorMetal_Green", .15f, .31f, .24f), ["Door_Metal_Blue"] = Wall("DoorMetal_Blue", "DoorMetal_Blue", .115f, .25f, .46f), ["Iron_Rust"] = Wall("Iron_Rust", "DoorMetal_Maroon", .17f, .075f, .042f),
        };
        // everything without rising damp is the material of the corner, as it is
        foreach (var k in new[] { "Door_Metal_Grey", "Door_Wood", "Frame_White", "Frame_Alu", "Frame_Wood", "Shutter_White", "Shutter_Green", "Brick", "Concrete", "Concrete_Sill", "Glass", "Grille", "Metal_Dark", "Meter", "PVC", "Rebar", "Cable", "Tank_Blue", "Cloth_White", "Cloth_Red", "Cloth_Blue", "Cloth_Yellow", "Corrugated", "Crack", "Weed", "Collider" }) M[k] = C[k];
        foreach (var q in new[] { "Brick", "Concrete", "Concrete_Sill", "PVC", "Meter" }) if (M[q].GetFloat("_DampStrength") + M[q].GetFloat("_StreakStrength") > 0) throw new Exception(q + " reads the ground map of the corner");
        // the lane: own maps, the shared concrete grain in the phase of the corner, so that the grain runs on over the joint
        var L = LJ.lane_uv_rect; var R = CJ.lane_uv_rect; var lane = M["LaneLow"] = Make("Lane_Low", C["Lane"]); lane.SetTexture("_BaseMap", Tex("T_S1_LaneLow_BaseSmooth")); lane.SetTexture("_BumpMap", Tex("T_S1_LaneLow_Normal")); lane.SetTextureScale("_DetailAlbedoMap", new Vector2((L[2] - L[0]) / 1.2f, (L[3] - L[1]) / 1.2f)); lane.SetTextureOffset("_DetailAlbedoMap", new Vector2(Mathf.Repeat((L[0] - R[0]) / 1.2f, 1), Mathf.Repeat((L[1] - R[1]) / 1.2f, 1)));
        M["Stair1"] = StairMaterial("Stair1", LJ.stair_map_m); foreach (var m in M.Values) if (!C.ContainsValue(m)) EditorUtility.SetDirty(m); AssetDatabase.SaveAssets(); ground = CJ.ground_height_map; groundTex = "T_S1_GroundHeightMap"; return M;
    }
    static void LaneLow()
    {
        LJ = JsonUtility.FromJson<LowJson>(File.ReadAllText(LowFbx.Replace(".fbx", ".json"))); ImportTex("T_S1_LaneLow_BaseSmooth", true, false, true, false, 8192); ImportTex("T_S1_LaneLow_Normal", false, true, true, false, 8192); ImportTex("T_S1_LaneLow_GroundHeightMap", false, false, true, true); var tx = Tex("T_S1_LaneLow_BaseSmooth"); Say($"lane map in Unity: {tx.width} x {tx.height}, {tx.format}");
        var M = LowMaterials(cornerMats); lowRoot = ImportModel(LowFbx, "S1_LaneLow_R1", M);
        Transform K(string n) => root.GetComponentsInChildren<Transform>(true).Where(t => t.name == n).Single();
        foreach (var n in new[] { "S1_A1", "S1_A2", "S1_D0", "S1_D1", "S1_C4", "S1_Projection_S1_D1", "S1_Projection_S1_A2", "S1_A1_Openings", "S1_A2_Openings", "S1_D1_Openings", "S1_C4_Openings", "S1_Spot_1" })
        { var r = K(n).GetComponent<MeshRenderer>(); r.enabled = false; Say($"renderer off, collider {(r.GetComponent<MeshCollider>() != null ? "kept" : "none")}: {n}"); }
        void Put(string n, string m) { var r = K(n).GetComponent<MeshRenderer>(); Say($"{n}: {string.Join(", ", r.sharedMaterials.Select(q => q == null ? "-" : q.name))} -> {M[m].name}"); r.sharedMaterials = r.sharedMaterials.Select(_ => M[m]).ToArray(); }
        Put("S1_IronGate_a_frame", "Iron_Rust"); Put("S1_IronGate_a_door", "Iron_Rust"); Put("S1_Closure_b_Brick", "Brick"); Put("S1_Closure_b_Bars", "Grille"); Put("S1_Joint_C4_W2", "Render_Grey"); M["GatePaint"] = AssetDatabase.LoadAssetAtPath<Material>($"{S1Mat}/M_S1_GatePaint_Dark.mat"); Put("S1_GateLeaf", "GatePaint");
        // new plaster on the two existing houses: only the listed slots, only in this scene
        int slots = 0; foreach (var r in UnityEngine.Object.FindObjectsByType<MeshRenderer>(FindObjectsInactive.Exclude, FindObjectsSortMode.InstanceID).Where(q => q.name.StartsWith("NEW_W1_") || q.name.StartsWith("NEW_W2_")))
        {
            if (r.transform.IsChildOf(lowRoot.transform)) continue; var list = r.sharedMaterials; bool any = false;
            for (int i = 0; i < list.Length; i++) foreach (var (house, old, now) in new[] { ("NEW_W1_", "M_B2_PlasterInc_Sage", "PlasterInc_Sage"), ("NEW_W2_", "M_B2_PlasterInc_Ochre", "PlasterInc_Ochre"), ("NEW_W2_", "M_B2_PlasterOld_Ochre", "PlasterOld_Ochre") }) if (r.name.StartsWith(house) && list[i] != null && list[i].name == old) { list[i] = M[now]; any = true; slots++; Say($"{r.name} slot {i}: {old} -> {M[now].name}"); }
            if (any) r.sharedMaterials = list;
        }
        if (slots < 3) throw new Exception($"only {slots} plaster slots found on NEW_W1 and NEW_W2");
        // one ground only: the old one is cut out of every ground object inside the lane area, renderer and collider
        var L = LJ.lane_uv_rect; var Q = LJ.without_rect; var rect = new List<Vector2[]> { Rect(L[0], L[1], L[2], Q[1]), Rect(Q[2], Q[1], L[2], L[3]) }; var E = LJ.beside_rect; if (E == null || E.Length != 4) throw new Exception("beside_rect missing"); rect.Add(Rect(E[0], E[1], E[2], E[3]));
        foreach (var g in UnityEngine.Object.FindObjectsByType<MeshFilter>(FindObjectsInactive.Exclude, FindObjectsSortMode.InstanceID).Select(q => q.gameObject).Where(g => g.name.StartsWith("TERRAIN_")).ToList()) CutGround(g, rect, 0f, 7.5f, "LaneLow");
        var walk = lowRoot.GetComponentsInChildren<Transform>().Single(t => t.name == "S1_LaneLow_Walk"); UnityEngine.Object.DestroyImmediate(walk.GetComponent<MeshRenderer>()); walk.gameObject.AddComponent<MeshCollider>().sharedMesh = walk.GetComponent<MeshFilter>().sharedMesh; Physics.SyncTransforms(); Say("walking surface: S1_LaneLow_Walk, collider only"); PlaceStair(lowRoot, "S1_Stair1", "S1_STAIR_1"); ClearUnderFirstStair(); FillBesideFirstStair();
    }
    /// <summary>A second probe in the lower lane. The one of the corner is not enough: without this one the glass in the shaded lane mirrors the blue sky (compare a capture with NOLOWPROBE=1).</summary>
    static void LowProbe() => Probe("S1_LaneLow_ReflectionProbe", U(15.6f, 24.5f, 3.6f), U(13f, 15.4f, 0f), U(19.7f, 34.5f, 9.5f), lowRoot);
    static bool InLow(float x, float y) { var L = LJ.lane_uv_rect; var Q = LJ.without_rect; return x > L[0] + .01f && x < L[2] - .01f && y > L[1] + .01f && y < L[3] - .01f && !(x < Q[2] + .01f && y > Q[1] - .01f); }
    /// <summary>Criterion 6 for the lower lane: on a 5 cm grid over the floor the child or the adult can reach, a ray from 1.0 m above the visible ground down. Also visible height minus walking height, and both heights on the two shared edges with the corner.</summary>
    static void LowCheck()
    {
        Physics.SyncTransforms(); D.BuildRegion(); var temp = new List<GameObject>();
        MeshCollider Vis(GameObject of, string n) { var t = of.GetComponentsInChildren<Transform>().Single(q => q.name == n); var tmp = new GameObject("tmp_" + n); temp.Add(tmp); tmp.transform.SetPositionAndRotation(t.position, t.rotation); tmp.transform.localScale = t.lossyScale; var mc = tmp.AddComponent<MeshCollider>(); mc.sharedMesh = t.GetComponent<MeshFilter>().sharedMesh; return mc; }
        var vis = new List<MeshCollider> { Vis(lowRoot, "S1_LaneLow"), Vis(lowRoot, "S1_Stair1"), Vis(cornerRoot, "S1_Stair2") }; var upper = Vis(cornerRoot, "S1_Lane"); Physics.SyncTransforms(); var all = temp.Select(t => t.GetComponent<Collider>()).ToHashSet();
        var body = UnityEngine.Object.FindFirstObjectByType<Favela.PlayableController>().transform; var seen = new HashSet<Vector2Int>(); foreach (var c in D.ReachCells(1, 1).Concat(D.ReachCells(2, 1))) seen.Add(new Vector2Int(Mathf.RoundToInt(c.x * 10), Mathf.RoundToInt(c.y * 10)));
        int rays = 0, holes = 0, second = 0, wrong = 0, steps = 0, noVis = 0, off = 0, on = 0, twice = 0; float lo = 9, hi = -9; var first = new SortedDictionary<string, int>(); var ex = new List<string>(); var dz = new List<float>();
        foreach (var c in seen) for (int i = 0; i < 2; i++) for (int j = 0; j < 2; j++)
        {
            float x = c.x * .1f + i * .05f, y = c.y * .1f + j * .05f; if (!InLow(x, y)) continue; rays++; float z = -99; string top = ""; foreach (var m in vis) if (m.Raycast(new Ray(U(x, y, 20), Vector3.down), out var h, 40) && h.point.y > z) { z = h.point.y; top = m.name; }
            if (z < -50) { noVis++; if (ex.Count < 40) ex.Add($"no visible ground ({x:0.00},{y:0.00})"); continue; }
            var hits = Physics.RaycastAll(U(x, y, z + 1f), Vector3.down, 12).Where(h => !all.Contains(h.collider) && !h.transform.IsChildOf(body)).OrderBy(h => h.distance).ToList(); if (hits.Count == 0) { holes++; if (ex.Count < 40) ex.Add($"hole ({x:0.00},{y:0.00})"); continue; }
            var n = hits[0].collider.name; first.TryGetValue(n, out int k); first[n] = k + 1; if (n == "NEW_W1_Structure" || n == "NEW_W2_Structure" || n == "S1_E1_Structure") steps++; else if (n != "S1_LaneLow_Walk" && n != "S1_Stair1_Walk" && n != "S1_Stair2_Walk") { wrong++; if (ex.Count < 40) ex.Add($"first hit {n} ({x:0.00},{y:0.00}) z {hits[0].point.y:0.000}, visible {z:0.000}"); }
            if (hits.Any(h => h.collider.name.StartsWith("TERRAIN_") && h.collider.name != "TERRAIN_Stage1_Concrete_Gray")) { second++; if (ex.Count < 40) ex.Add($"old ground ({x:0.00},{y:0.00})"); }
            if (hits.Count(h => h.collider.name == "S1_LaneLow_Walk" || h.collider.name == "S1_Lane_Walk") > 1) { twice++; if (ex.Count < 40) ex.Add($"two walking surfaces ({x:0.00},{y:0.00})"); }
            if (n == "S1_LaneLow_Walk" && top == "tmp_S1_LaneLow") { float d = z - hits[0].point.y; on++; lo = Mathf.Min(lo, d); hi = Mathf.Max(hi, d); dz.Add(Mathf.Abs(d)); if (Mathf.Abs(d) > .02f) { off++; if (ex.Count < 60) ex.Add($"visible - walking {d * 100:0.0} cm at ({x:0.00},{y:0.00})"); } }
        }
        if (rays == 0) throw new Exception("criterion 6 found no reachable floor in the lower lane"); dz.Sort(); Say($"CRITERION 6 LOWER LANE: {rays} rays; first hit {string.Join(", ", first.Select(q => q.Key + " " + q.Value))}; of these on doorsteps {steps}; anything else {wrong}; holes {holes}; old ground under the lane {second}; two walking surfaces {twice}; no visible ground {noVis}; visible minus walking {lo * 100:0.00} to {hi * 100:0.00} cm over {on} points, 95 % within {dz[(int)(dz.Count * .95f)] * 100:0.00} cm, beyond 2 cm {off}");
        // criterion 4: height step over the shared edges, 0.2 mm on both sides, every 2 cm between the houses
        float worstV = 0, worstW = 0; int pts = 0, covered = 0; var stair2 = cornerRoot.GetComponentsInChildren<Transform>().Single(t => t.name == "S1_Stair2_Walk").GetComponent<Collider>(); var walks = new[] { lowRoot.GetComponentsInChildren<Transform>().Single(t => t.name == "S1_LaneLow_Walk").GetComponent<Collider>(), cornerRoot.GetComponentsInChildren<Transform>().Single(t => t.name == "S1_Lane_Walk").GetComponent<Collider>() };
        float At(Collider c, float x, float y) => c.Raycast(new Ray(U(x, y, 20), Vector3.down), out var h, 40) ? h.point.y : float.NaN;
        void Edge(float x0, float y0, float x1, float y1) { float xm = (x0 + x1) / 2, ym = (y0 + y1) / 2, a = At(vis[0], x0, y0), b = At(upper, x1, y1), c = At(walks[0], x0, y0), d = At(walks[1], x1, y1); if (float.IsNaN(a + b + c + d) && !float.IsNaN(At(stair2, xm, ym))) { covered++; return; } if (float.IsNaN(a + b + c + d)) { ex.Add($"joint: no ground at ({xm:0.00},{ym:0.00})"); worstV = 9; return; } pts++; if (Mathf.Abs(a - b) > worstV) worstV = Mathf.Abs(a - b); worstW = Mathf.Max(worstW, Mathf.Abs(c - d)); }
        for (float x = 13.12f; x < 15.59f; x += .02f) Edge(x, LJ.without_rect[1] - .0002f, x, LJ.without_rect[1] + .0002f); for (float y = 32.42f; y < 34.28f; y += .02f) Edge(LJ.without_rect[2] + .0002f, y, LJ.without_rect[2] - .0002f, y);
        Say($"CRITERION 4 HEIGHT: {pts} points on the shared edges ({covered} more lie under the second stair), largest step of the visible ground {worstV * 100:0.000} cm, of the walking surface {worstW * 100:0.000} cm"); foreach (var e in ex) Say("  " + e); foreach (var t in temp) UnityEngine.Object.DestroyImmediate(t);
    }
}
