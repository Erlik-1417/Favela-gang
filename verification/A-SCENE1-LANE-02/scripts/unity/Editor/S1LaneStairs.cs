// A-SCENE1-LANE-02: the two worn stairs from wall to wall and the plain rendered walls of S5A_B02. Called from S1Corner.cs and S1LaneLow.cs. Runs only in the disposable Unity copy.
using System; using System.Collections.Generic; using System.Linq; using UnityEditor; using UnityEngine; using UnityEngine.Rendering;
public static partial class S1Build
{
    /// <summary>Concrete of the stairs. Colour, moss and dirt are vertex colours of the mesh, so no new picture is needed; URP Lit ignores vertex colours, URP Particles/Lit multiplies them with the base map. Vertex colour 1 stands for .5 linear (COLOUR in worn_lane.py).</summary>
    static void AddStairMaterials(Dictionary<string, Material> M)
    {
        var grain = Tex("T_S1_ConcreteDetail_Grain"); double sum = 0; var x = new Texture2D(2, 2); x.LoadImage(System.IO.File.ReadAllBytes(AssetDatabase.GetAssetPath(grain))); var px = x.GetPixels32(); for (int i = 0; i < px.Length; i += 7) sum += px[i].g / 255.0; float mean = (float)(sum / ((px.Length + 6) / 7)); UnityEngine.Object.DestroyImmediate(x);
        foreach (var (key, bump) in new[] { ("Stair", 1.0f), ("StairBroken", 3.6f) })
        {
            var m = M[key] = Make(key, new Material(Shader.Find("Universal Render Pipeline/Particles/Lit"))); float k = .5f / mean; m.SetColor("_BaseColor", new Color(k, k, k, 1).gamma); m.SetTexture("_BaseMap", grain); m.SetTexture("_BumpMap", Tex("T_S1_ConcreteDetail_Normal")); m.SetFloat("_BumpScale", bump); m.EnableKeyword("_NORMALMAP"); m.SetFloat("_Smoothness", .08f); m.SetFloat("_Metallic", 0); EditorUtility.SetDirty(m);
        }
        Say($"stair materials: base map average {mean:0.000} (the grain picture is read as data, not as sRGB)");
    }
    /// <summary>Collider without renderer for the walking surface, and a hidden copy that only casts the shadow, because the particle shader has no shadow pass.</summary>
    static void PlaceStair(GameObject model, string name, string old)
    {
        Transform In(string n) => model.GetComponentsInChildren<Transform>().Single(t => t.name == n); var walk = In(name + "_Walk"); UnityEngine.Object.DestroyImmediate(walk.GetComponent<MeshRenderer>()); walk.gameObject.AddComponent<MeshCollider>().sharedMesh = walk.GetComponent<MeshFilter>().sharedMesh;
        var see = In(name).GetComponent<MeshRenderer>(); see.shadowCastingMode = ShadowCastingMode.Off; var g = new GameObject(name + "_Shadow"); g.transform.SetParent(see.transform.parent, false); g.transform.SetPositionAndRotation(see.transform.position, see.transform.rotation); g.transform.localScale = see.transform.localScale; g.AddComponent<MeshFilter>().sharedMesh = see.GetComponent<MeshFilter>().sharedMesh; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterials = see.sharedMaterials.Select(_ => cornerMats["Concrete"]).ToArray(); r.shadowCastingMode = ShadowCastingMode.ShadowsOnly; GameObjectUtility.SetStaticEditorFlags(g, StaticEditorFlags.BatchingStatic);
        var was = root.GetComponentsInChildren<Transform>(true).Single(t => t.name == old).gameObject; was.SetActive(false); Physics.SyncTransforms(); Say($"{name}: {see.GetComponent<MeshFilter>().sharedMesh.triangles.Length / 3} triangles, colours {see.GetComponent<MeshFilter>().sharedMesh.colors32.Length}; walking surface {walk.name}, collider only; {old} switched off");
    }
    /// <summary>The old ground and the loose cement patch under the first stair, 1 cm inside its open edges.</summary>
    static void ClearUnderFirstStair()
    {
        var under = new List<Vector2[]> { Rect(19.16f, 16.30f, 20.21f, 19.04f), Rect(20.19f, 15.66f, 21.99f, 19.09f) };
        foreach (var g in UnityEngine.Object.FindObjectsByType<MeshFilter>(FindObjectsInactive.Exclude, FindObjectsSortMode.InstanceID).Select(q => q.gameObject).Where(g => g.name.StartsWith("TERRAIN_")).ToList()) CutGround(g, under, 0f, 7.5f, "Stair1");
        var patch = root.GetComponentsInChildren<Transform>(true).Single(t => t.name == "S1_Patch_1").gameObject; var s = CutOut(patch.transform, patch.GetComponent<MeshFilter>().sharedMesh, under[1], 0f, 7.5f); Replace(patch, s, "Patch_1_Stair1"); Say($"S1_Patch_1: the part on the stair removed, {s.v.Count / 3} triangles stay");
    }
    /// <summary>Bare grey cement render with rain streaks instead of raw brick on the walls and the roof edge of S5A_B02, only in this scene.</summary>
    static void RenderB02(Func<string, GameObject> F)
    {
        var m = Wall("Render_Rain", "WallConcrete", .56f, .61f, .68f, ("_DampStrength", 0), ("_StreakStrength", .62f), ("_MacroVariationStrength", .07f)); AssetDatabase.SaveAssets(); int n = 0;
        foreach (var name in new[] { "S5A_B02_Walls", "S5A_B02_Roof" }) { var r = F(name).GetComponent<MeshRenderer>(); var list = r.sharedMaterials; for (int i = 0; i < list.Length; i++) if (list[i] != null && list[i].name == "M_B2_Brick") { list[i] = m; n++; Say($"{name} slot {i}: M_B2_Brick -> {m.name}"); } r.sharedMaterials = list; }
        if (n != 2) throw new Exception($"{n} brick slots on S5A_B02 instead of 2");
    }
}
