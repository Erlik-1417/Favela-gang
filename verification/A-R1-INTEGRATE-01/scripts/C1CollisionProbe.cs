// A-R1-C1-FIX-01 disposable-project Play Mode collision probe (runtime part; place outside an Editor folder in the disposable copy).
// Starts only with -c1CollisionProbe. Disables PlayableController input and drives the scene's own CharacterController with cc.Move
// (gravity -2 m/s), at the R1 walk/run speeds, against and along the corrected panel. Coordinates in Blender metres; Unity = (-Bx, Bz, -By).
// Writes C1CollisionResult.json to the project root and exits the editor.
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEngine;

public class C1CollisionProbe : MonoBehaviour
{
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    static void Boot()
    {
        if (Array.IndexOf(Environment.GetCommandLineArgs(), "-c1CollisionProbe") < 0) return;
        new GameObject("C1CollisionProbe").AddComponent<C1CollisionProbe>();
    }

    [Serializable] public class Run { public string name; public float speed; public float[] startB; public float[] dirB; public float seconds; public float[] endB; public float minBx; public float zoneMinSpeed, zoneMeanSpeed, outsideMeanSpeed; public int stallFrames; public float bxInZone, bxOutsideZone; }
    [Serializable] public class Ray1 { public string name; public float[] fromB; public string hitObject; public float hitBx; }
    [Serializable] public class Result { public string scene, collider; public int colliderVerts; public bool colliderSharesRenderMesh; public float colliderPanelPlaneBx; public List<Ray1> rays = new List<Ray1>(); public List<Run> runs = new List<Run>(); public string error; }

    static Vector3 B(float x, float y, float z) => new Vector3(-x, z, -y);
    static float[] ToB(Vector3 u) => new[] { (float)Math.Round(-u.x, 4), (float)Math.Round(-u.z, 4), (float)Math.Round(u.y, 4) };
    const float Dt = 1f / 60f;
    readonly Result r = new Result();

    IEnumerator Start()
    {
        yield return null; yield return null;
        try { Setup(); } catch (Exception e) { r.error = e.ToString(); Finish(); yield break; }
        var cc = FindFirstObjectByType<CharacterController>();
        var tests = new (string, float, float, float, float, float, float)[] {
            ("push_west_panel_centre_walk", 1.6f, 50.6f, 14.65f, -1f, 0f, 2.0f),
            ("push_west_wall_south_of_panel_walk", 1.6f, 50.6f, 13.7f, -1f, 0f, 2.0f),
            ("push_west_panel_centre_run", 3.4f, 50.6f, 14.65f, -1f, 0f, 1.2f),
            ("slide_north_walk", 1.6f, 49.6f, 13.0f, -0.35f, 1f, 2.6f),
            ("slide_south_walk", 1.6f, 49.6f, 16.3f, -0.35f, -1f, 2.6f),
            ("slide_north_run", 3.4f, 49.6f, 13.0f, -0.35f, 1f, 1.25f),
            ("slide_south_run", 3.4f, 49.6f, 16.3f, -0.35f, -1f, 1.25f),
        };
        foreach (var t in tests) yield return Drive(cc, t.Item1, t.Item2, t.Item3, t.Item4, t.Item5, t.Item6, t.Item7);
        Finish();
    }

    void Setup()
    {
        r.scene = gameObject.scene.name;
        var pc = FindFirstObjectByType<Favela.PlayableController>(); if (pc != null) pc.enabled = false;
        var shell = GameObject.Find("BLD_M1_Mercadinho_Shell");
        var mc = shell.GetComponent<MeshCollider>(); var mf = shell.GetComponent<MeshFilter>();
        r.collider = mc.sharedMesh.name; r.colliderVerts = mc.sharedMesh.vertexCount; r.colliderSharesRenderMesh = mc.sharedMesh == mf.sharedMesh;
        // the collider's panel plane: vertices with the panel outline and the outermost x
        var vs = mc.sharedMesh.vertices.Select(v => shell.transform.TransformPoint(v)).Where(u => -u.z > 14.19f && -u.z < 15.11f && u.y > 1.04f && u.y < 3.16f && -u.x > 48.9f && -u.x < 49.02f);
        r.colliderPanelPlaneBx = (float)Math.Round(vs.Max(u => -u.x), 4);
        foreach (var (n, bx, by, bz) in new[] { ("panel_centre", 50.5f, 14.65f, 2.0f), ("panel_near_top", 50.5f, 14.65f, 3.1f), ("panel_near_south_edge", 50.5f, 14.22f, 2.0f), ("wall_south_of_panel", 50.5f, 14.1f, 2.0f), ("wall_north_of_panel", 50.5f, 15.2f, 2.0f) })
        {
            var ray = new Ray1 { name = n, fromB = new[] { bx, by, bz } };
            if (Physics.Raycast(B(bx, by, bz), new Vector3(1, 0, 0), out var hit, 3f)) { ray.hitObject = hit.collider.name; ray.hitBx = (float)Math.Round(-hit.point.x, 4); }
            r.rays.Add(ray);
        }
    }

    IEnumerator Drive(CharacterController cc, string name, float speed, float sx, float sy, float dx, float dy, float seconds)
    {
        var start = B(sx, sy, 30f);
        if (Physics.Raycast(start, Vector3.down, out var g, 60f)) start.y = g.point.y + 0.05f;
        cc.enabled = false; cc.transform.position = start; cc.enabled = true;
        for (int i = 0; i < 10; i++) { cc.Move(Vector3.down * 0.05f); yield return null; }
        var dirU = new Vector3(-dx, 0, -dy).normalized;
        var run = new Run { name = name, speed = speed, startB = ToB(cc.transform.position), dirB = new[] { dx, dy }, seconds = seconds, minBx = 99f };
        var zone = new List<float>(); var outside = new List<float>(); var inZoneX = new List<float>(); var outX = new List<float>();
        int frames = Mathf.RoundToInt(seconds / Dt), stall = 0;
        bool slide = Mathf.Abs(dy) > 0.5f;
        for (int f = 0; f < frames; f++)
        {
            var p0 = cc.transform.position;
            cc.Move(dirU * speed * Dt + Vector3.down * 2f * Dt);
            var p1 = cc.transform.position;
            float by = -p1.z, bx = -p1.x;
            run.minBx = Mathf.Min(run.minBx, bx);
            if (slide)
            {
                float v = Mathf.Abs(-(p1.z - p0.z)) / Dt;   // speed along Blender Y
                bool contact = bx < 49.40f;
                if (contact && by > 14.0f && by < 15.3f) { zone.Add(v); inZoneX.Add(bx); }
                else if (contact) { outside.Add(v); if (by > 13.3f && by < 16.0f) outX.Add(bx); }
                if (contact && v * Dt < 0.001f) stall++;
            }
            yield return null;
        }
        run.endB = ToB(cc.transform.position);
        run.minBx = (float)Math.Round(run.minBx, 4);
        if (slide)
        {
            run.zoneMinSpeed = zone.Count > 0 ? (float)Math.Round(zone.Min(), 3) : -1; run.zoneMeanSpeed = zone.Count > 0 ? (float)Math.Round(zone.Average(), 3) : -1;
            run.outsideMeanSpeed = outside.Count > 0 ? (float)Math.Round(outside.Average(), 3) : -1; run.stallFrames = stall;
            run.bxInZone = inZoneX.Count > 0 ? (float)Math.Round(inZoneX.Average(), 4) : -1; run.bxOutsideZone = outX.Count > 0 ? (float)Math.Round(outX.Average(), 4) : -1;
        }
        r.runs.Add(run);
    }

    void Finish()
    {
        File.WriteAllText(Path.Combine(Directory.GetParent(Application.dataPath).FullName, "C1CollisionResult.json"), JsonUtility.ToJson(r, true));
        Debug.Log("[c1collision] done " + (r.error ?? "ok"));
#if UNITY_EDITOR
        UnityEditor.EditorApplication.Exit(r.error == null ? 0 : 1);
#endif
    }
}
