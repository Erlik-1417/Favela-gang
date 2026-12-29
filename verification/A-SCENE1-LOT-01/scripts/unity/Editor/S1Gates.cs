// A-SCENE1-LANE-05: the two gates of the narrow lane, put into the scene after the upper lane (S1LaneUp.cs). Runs only in the disposable Unity copy.
// S1_Closure_i and S1_GateLeaf lose their renderers and keep their colliders. The new models have none. The leaf hangs under the Hinge of the mockup, so key G turns it together with the old collider.
using System; using System.Collections.Generic; using System.IO; using System.Linq; using UnityEditor; using UnityEngine; using UnityEngine.Rendering;
public static partial class S1Build
{
    const string GatesFbx = "Assets/Favela/Models/Scene1GatesR1/favela_scene1_gates_r1.fbx"; static float gateOpen = 77f;
    [Serializable] class GatesJson { public float[] hinge_axis_xy, leaf_direction_xy; public float open_angle_deg; }
    /// <summary>One map for both gates; the parts differ only in gloss and metal. Colours are in the map.</summary>
    static Material GateMat(string n, float smooth, float metal) { var m = LitMat(n, Color.white, smooth); m.SetTexture("_BaseMap", Tex("T_S1_Gates_Base")); m.SetTexture("_BumpMap", Tex("T_S1_Gates_Normal")); m.SetFloat("_BumpScale", 1); m.EnableKeyword("_NORMALMAP"); m.SetFloat("_Metallic", metal); EditorUtility.SetDirty(m); return m; }
    static void Gates()
    {
        var J = JsonUtility.FromJson<GatesJson>(File.ReadAllText(GatesFbx.Replace(".fbx", ".json"))); if (J.open_angle_deg < 45 || J.open_angle_deg > 90) throw new Exception("open angle missing in the JSON of the gates"); ImportTex("T_S1_Gates_Base", true, false, true, false, 2048); ImportTex("T_S1_Gates_Normal", false, true, true, false, 2048);
        var M = new Dictionary<string, Material> { ["Gate_Wood"] = GateMat("Gate_Wood", .14f, 0), ["Gate_Paint"] = GateMat("Gate_Paint", .30f, 0), ["Gate_Rust"] = GateMat("Gate_Rust", .14f, 0), ["Gate_Sheet"] = GateMat("Gate_Sheet", .34f, .15f), ["Gate_Steel"] = GateMat("Gate_Steel", .42f, .45f), ["Gate_Brass"] = GateMat("Gate_Brass", .45f, .5f) }; AssetDatabase.SaveAssets();
        var made = ImportModel(GatesFbx, "S1_Gates_R1", M); PrefabUtility.UnpackPrefabInstance(made, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
        Transform K(string n) => root.GetComponentsInChildren<Transform>(true).Single(t => t.name == n);
        foreach (var n in new[] { "S1_Closure_i", "S1_GateLeaf" }) { var r = K(n).GetComponent<MeshRenderer>(); r.enabled = false; if (r.GetComponent<MeshCollider>() == null) throw new Exception(n + " has no collider"); Say($"renderer off, collider kept: {n}"); }
        var h = U(J.hinge_axis_xy[0], J.hinge_axis_xy[1], 0); var at = gateHinge.position; float off = new Vector2(h.x - at.x, h.z - at.z).magnitude; if (off > .002f) throw new Exception($"the hinge of the model is {off * 1000:0.0} mm away from the Hinge of the scene");
        var leaf = made.GetComponentsInChildren<Transform>().Single(t => t.name == "S1_PassageGate_Leaf"); GameObjectUtility.SetStaticEditorFlags(leaf.gameObject, 0); leaf.SetParent(gateHinge, true); gateOpen = J.open_angle_deg; Say($"S1_PassageGate_Leaf hangs under {gateHinge.parent.name}/{gateHinge.name}, {off * 1000:0.00} mm beside its axis; key G opens it {gateOpen:0.0} degrees; posts and beam stand still, static");
    }
}
