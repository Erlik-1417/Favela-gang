// A-R1-SURFACE-01 diagnostic probe. Runs ONLY in a disposable copy of unity/FavelaURPTest (never in the repository project).
// It opens FavelaCompositionV2PlayableR1.unity, never saves it, and changes meshes/lights only in memory.
//   Unity.exe -batchmode -projectPath <copy> -executeMethod SurfaceProbe.Run -surfaceShots <shots.json> -surfaceOut <dir> -logFile <log>
// Shot coordinates are Blender world metres; Unity = (-Bx, Bz, -By) (R1 build report axisMapping).
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

public static class SurfaceProbe
{
    // A-R1-C1-FIX-01: the only change to the accepted probe (1261c4e) is this scene override (-surfaceScene); default = R1 scene
    static string ScenePath => Arg("-surfaceScene") ?? "Assets/Favela/Scenes/FavelaCompositionV2PlayableR1.unity";

    [Serializable] public class Op { public string op; public string obj; public string mat; public float[] normal; public float[] boxMin; public float[] boxMax; public float dist; public float value; }
    [Serializable] public class Variant { public string name; public Op[] ops; }
    [Serializable] public class Shot { public string name; public float[] eye; public float[] target; public float[] step; public float[] yawStepDeg; public int frames = 24; public float[] roiMin; public float[] roiMax; public float darkLum = -1f; public float eyeAboveGround = -1f; public Variant[] variants; }
    [Serializable] public class Shots { public int width = 1280; public int height = 720; public Shot[] shots; public string traceObject; public float[] traceMin; public float[] traceMax; }

    static Vector3 B(float[] v) => new Vector3(-v[0], v[2], -v[1]);
    static Vector3 Bn(float[] v) => new Vector3(-v[0], v[2], -v[1]).normalized;
    static string Arg(string k) { var a = Environment.GetCommandLineArgs(); int i = Array.IndexOf(a, k); return i >= 0 && i + 1 < a.Length ? a[i + 1] : null; }
    static string F(Vector3 v) => $"[{v.x:F4},{v.y:F4},{v.z:F4}]";

    public static void Run()
    {
        int code = 0;
        try { Execute(); }
        catch (Exception e) { Debug.LogError("[probe] " + e); code = 1; }
        EditorApplication.Exit(code);
    }

    static void Execute()
    {
        System.Threading.Thread.CurrentThread.CurrentCulture = System.Globalization.CultureInfo.InvariantCulture;
        var cfg = JsonUtility.FromJson<Shots>(File.ReadAllText(Arg("-surfaceShots")));
        string outDir = Arg("-surfaceOut"); Directory.CreateDirectory(outDir);
        EditorSceneManager.OpenScene(ScenePath, OpenSceneMode.Single);
        var log = new StringBuilder();
        log.AppendLine($"scene {ScenePath}"); log.AppendLine($"unity {Application.unityVersion}; graphics {SystemInfo.graphicsDeviceType} {SystemInfo.graphicsDeviceName}; reversedZ {SystemInfo.usesReversedZBuffer}");
        var urp = GraphicsSettings.currentRenderPipeline as UniversalRenderPipelineAsset;
        if (urp != null) log.AppendLine($"urp asset {urp.name}: shadowDistance {urp.shadowDistance}, cascades {urp.shadowCascadeCount}, mainShadowRes {urp.mainLightShadowmapResolution}, depthBias {urp.shadowDepthBias}, normalBias {urp.shadowNormalBias}, msaa {urp.msaaSampleCount}");

        // ---- source-to-import trace on the imported mesh
        if (!string.IsNullOrEmpty(cfg.traceObject)) log.Append(Trace(cfg));

        // ---- probe camera that copies the scene camera's projection
        var sceneCam = Camera.main;
        var camGo = new GameObject("ProbeCam"); var cam = camGo.AddComponent<Camera>();
        cam.fieldOfView = sceneCam.fieldOfView; cam.nearClipPlane = sceneCam.nearClipPlane; cam.farClipPlane = sceneCam.farClipPlane;
        cam.clearFlags = sceneCam.clearFlags; cam.backgroundColor = sceneCam.backgroundColor;
        var acd = cam.GetUniversalAdditionalCameraData(); acd.renderPostProcessing = sceneCam.GetUniversalAdditionalCameraData().renderPostProcessing; acd.antialiasing = sceneCam.GetUniversalAdditionalCameraData().antialiasing;
        log.AppendLine($"probe camera: fov {cam.fieldOfView}, near {cam.nearClipPlane}, far {cam.farClipPlane}, postFX {acd.renderPostProcessing}, AA {acd.antialiasing}");
        sceneCam.gameObject.SetActive(false);
        var player = GameObject.Find("Player"); if (player != null) foreach (var r in player.GetComponentsInChildren<Renderer>()) r.enabled = false;
        var sun = UnityEngine.Object.FindObjectsByType<Light>(FindObjectsSortMode.None).First(l => l.type == LightType.Directional);
        log.AppendLine($"sun {sun.name}: shadows {sun.shadows}, bias {sun.shadowBias}, normalBias {sun.shadowNormalBias}, rot {F(sun.transform.eulerAngles)}");

        var rt = new RenderTexture(cfg.width, cfg.height, 24, RenderTextureFormat.ARGB32) { antiAliasing = 1 }; rt.Create();
        log.AppendLine($"render target {rt.width}x{rt.height}, depthStencil {rt.depthStencilFormat}");
        cam.targetTexture = rt;
        var csv = new StringBuilder("shot,variant,frame,eye_blender,roi_px,roi_mean_lum,changed_frac_vs_prev,dark_frac\n");

        foreach (var shot in cfg.shots)
        {
            foreach (var variant in shot.variants)
            {
                var undo = Apply(variant, sun, cam, log, shot.name);
                var crops = new List<Texture2D>();
                float[] prev = null; RectInt? roi0 = null;
                for (int f = 0; f < shot.frames; f++)
                {
                    var eyeB = new float[3]; for (int k = 0; k < 3; k++) eyeB[k] = shot.eye[k] + (shot.step != null ? shot.step[k] * f : 0f);
                    var eye = B(eyeB); var tgt = B(shot.target);
                    if (shot.eyeAboveGround > 0f && Physics.Raycast(new Vector3(eye.x, eye.y + 30f, eye.z), Vector3.down, out var hitG, 80f)) { eye.y = hitG.point.y + shot.eyeAboveGround; eyeB[2] = eye.y; }
                    cam.transform.position = eye;
                    cam.transform.rotation = Quaternion.LookRotation(tgt - eye, Vector3.up);
                    if (shot.yawStepDeg != null) cam.transform.Rotate(Vector3.up, shot.yawStepDeg[0] * f, Space.World);
                    cam.Render();
                    RenderTexture.active = rt;
                    var tex = new Texture2D(rt.width, rt.height, TextureFormat.RGB24, false);
                    tex.ReadPixels(new Rect(0, 0, rt.width, rt.height), 0, 0); tex.Apply();
                    if (roi0 == null) roi0 = Roi(cam, shot, rt); RectInt roi = roi0.Value;   // fixed screen ROI from frame 0
                    var lum = new float[roi.width * roi.height];
                    double sum = 0; int dark = 0, changed = 0;
                    for (int y = 0; y < roi.height; y++) for (int x = 0; x < roi.width; x++)
                    {
                        var c = tex.GetPixel(roi.x + x, roi.y + y);
                        float l = 0.2126f * c.r + 0.7152f * c.g + 0.0722f * c.b;
                        lum[y * roi.width + x] = l; sum += l; if (shot.darkLum > 0 && l < shot.darkLum) dark++;
                    }
                    if (prev != null && prev.Length == lum.Length) for (int i = 0; i < lum.Length; i++) if (Mathf.Abs(lum[i] - prev[i]) > 0.08f) changed++;
                    prev = lum;
                    csv.AppendLine($"{shot.name},{variant.name},{f},\"{eyeB[0]:F3} {eyeB[1]:F3} {eyeB[2]:F3}\",{roi.width}x{roi.height}@{roi.x}_{roi.y},{sum / lum.Length:F4},{(f == 0 ? "" : ((float)changed / lum.Length).ToString("F4"))},{(shot.darkLum > 0 ? ((float)dark / lum.Length).ToString("F4") : "")}");
                    if (f == 0 || f == shot.frames / 2) File.WriteAllBytes(Path.Combine(outDir, $"{shot.name}__{variant.name}__f{f:00}.png"), tex.EncodeToPNG());
                    var crop = new Texture2D(roi.width, roi.height, TextureFormat.RGB24, false); crop.SetPixels(tex.GetPixels(roi.x, roi.y, roi.width, roi.height)); crop.Apply();
                    crops.Add(crop);
                    UnityEngine.Object.DestroyImmediate(tex);
                }
                File.WriteAllBytes(Path.Combine(outDir, $"{shot.name}__{variant.name}__roi_strip.png"), Strip(crops).EncodeToPNG());
                foreach (var c in crops) UnityEngine.Object.DestroyImmediate(c);
                undo();
            }
        }
        File.WriteAllText(Path.Combine(outDir, "probe_metrics.csv"), csv.ToString());
        File.WriteAllText(Path.Combine(outDir, "probe_log.txt"), log.ToString());
        Debug.Log("[probe] done\n" + log);
    }

    static RectInt Roi(Camera cam, Shot s, RenderTexture rt)
    {
        if (s.roiMin == null) return new RectInt(rt.width / 4, rt.height / 4, rt.width / 2, rt.height / 2);
        float x0 = 1e9f, y0 = 1e9f, x1 = -1e9f, y1 = -1e9f;
        for (int i = 0; i < 8; i++)
        {
            var p = new float[] { (i & 1) == 0 ? s.roiMin[0] : s.roiMax[0], (i & 2) == 0 ? s.roiMin[1] : s.roiMax[1], (i & 4) == 0 ? s.roiMin[2] : s.roiMax[2] };
            var sp = cam.WorldToScreenPoint(B(p));
            x0 = Mathf.Min(x0, sp.x); x1 = Mathf.Max(x1, sp.x); y0 = Mathf.Min(y0, sp.y); y1 = Mathf.Max(y1, sp.y);
        }
        int ix0 = Mathf.Clamp((int)x0, 0, rt.width - 2), iy0 = Mathf.Clamp((int)y0, 0, rt.height - 2);
        int ix1 = Mathf.Clamp((int)x1, ix0 + 1, rt.width - 1), iy1 = Mathf.Clamp((int)y1, iy0 + 1, rt.height - 1);
        return new RectInt(ix0, iy0, ix1 - ix0, iy1 - iy0);
    }

    static Texture2D Strip(List<Texture2D> crops)
    {
        // contact sheet: up to 8 columns, scaled to <=160 px tall per cell
        int cols = Mathf.Min(8, crops.Count), rows = (crops.Count + cols - 1) / cols;
        int cw = crops[0].width, ch = crops[0].height; float sc = Mathf.Min(1f, 200f / Mathf.Max(cw, ch)); sc = Mathf.Max(sc, Mathf.Min(3f, 160f / ch));
        int w = Mathf.Max(1, (int)(cw * sc)), h = Mathf.Max(1, (int)(ch * sc));
        var sheet = new Texture2D(cols * (w + 2), rows * (h + 2), TextureFormat.RGB24, false);
        var fill = Enumerable.Repeat(Color.black, sheet.width * sheet.height).ToArray(); sheet.SetPixels(fill);
        for (int i = 0; i < crops.Count; i++)
        {
            int cx = (i % cols) * (w + 2), cy = (rows - 1 - i / cols) * (h + 2);
            for (int y = 0; y < h; y++) for (int x = 0; x < w; x++)
                sheet.SetPixel(cx + x, cy + y, crops[i].GetPixel(Mathf.Min(cw - 1, (int)(x / sc)), Mathf.Min(ch - 1, (int)(y / sc))));
        }
        sheet.Apply(); return sheet;
    }

    // ---- in-memory variant ops; every op returns an undo
    static Action Apply(Variant v, Light sun, Camera cam, StringBuilder log, string shot)
    {
        var undos = new List<Action>();
        if (v.ops != null) foreach (var op in v.ops)
        {
            switch (op.op)
            {
                case "shadows_off": { var s = sun.shadows; sun.shadows = LightShadows.None; undos.Add(() => sun.shadows = s); break; }
                case "near": { var n = cam.nearClipPlane; cam.nearClipPlane = op.value; undos.Add(() => cam.nearClipPlane = n); break; }
                case "hide_object": { var r = Find(op.obj).GetComponent<Renderer>(); r.enabled = false; undos.Add(() => r.enabled = true); break; }
                case "remove_tris":
                case "offset_tris":
                {
                    var mf = Find(op.obj).GetComponent<MeshFilter>(); var mr = mf.GetComponent<MeshRenderer>();
                    var orig = mf.sharedMesh; var m = UnityEngine.Object.Instantiate(orig);
                    var verts = m.vertices; var tf = mf.transform; var n = Bn(op.normal);
                    Vector3 bmin = Vector3.Min(B(op.boxMin), B(op.boxMax)), bmax = Vector3.Max(B(op.boxMin), B(op.boxMax));
                    int hit = 0; var moved = new HashSet<int>();
                    for (int sm = 0; sm < m.subMeshCount; sm++)
                    {
                        if (!string.IsNullOrEmpty(op.mat) && !mr.sharedMaterials[sm].name.StartsWith(op.mat)) continue;
                        var tris = m.GetTriangles(sm).ToList(); var keep = new List<int>();
                        for (int t = 0; t < tris.Count; t += 3)
                        {
                            Vector3 a = tf.TransformPoint(verts[tris[t]]), b = tf.TransformPoint(verts[tris[t + 1]]), c = tf.TransformPoint(verts[tris[t + 2]]);
                            var tn = Vector3.Cross(b - a, c - a).normalized;
                            bool inside = Inside(a, bmin, bmax) && Inside(b, bmin, bmax) && Inside(c, bmin, bmax);
                            if (inside && Vector3.Dot(tn, n) > 0.999f)
                            {
                                hit++;
                                if (op.op == "offset_tris") { keep.Add(tris[t]); keep.Add(tris[t + 1]); keep.Add(tris[t + 2]); for (int k = 0; k < 3; k++) moved.Add(tris[t + k]); }
                            }
                            else { keep.Add(tris[t]); keep.Add(tris[t + 1]); keep.Add(tris[t + 2]); }
                        }
                        m.SetTriangles(keep, sm);
                    }
                    if (op.op == "offset_tris") { var lo = tf.InverseTransformVector(n * op.dist); foreach (var i in moved) verts[i] += lo; m.vertices = verts; m.RecalculateBounds(); }
                    mf.sharedMesh = m;
                    log.AppendLine($"[{shot}/{v.name}] {op.op} {op.obj}/{op.mat}: {hit} triangles, {moved.Count} vertices moved {op.dist} m");
                    undos.Add(() => { mf.sharedMesh = orig; UnityEngine.Object.DestroyImmediate(m); });
                    break;
                }
                default: throw new Exception("unknown op " + op.op);
            }
        }
        return () => { for (int i = undos.Count - 1; i >= 0; i--) undos[i](); };
    }

    static bool Inside(Vector3 p, Vector3 a, Vector3 b) => p.x >= a.x - 1e-3f && p.y >= a.y - 1e-3f && p.z >= a.z - 1e-3f && p.x <= b.x + 1e-3f && p.y <= b.y + 1e-3f && p.z <= b.z + 1e-3f;

    static GameObject Find(string name)
    {
        var all = UnityEngine.Object.FindObjectsByType<MeshFilter>(FindObjectsInactive.Include, FindObjectsSortMode.None);
        var mf = all.FirstOrDefault(x => x.name == name) ?? throw new Exception("object not found: " + name);
        return mf.gameObject;
    }

    static string Trace(Shots cfg)
    {
        var sb = new StringBuilder();
        var go = Find(cfg.traceObject); var mf = go.GetComponent<MeshFilter>(); var mr = go.GetComponent<MeshRenderer>(); var m = mf.sharedMesh; var tf = go.transform;
        sb.AppendLine($"TRACE object '{go.name}' path '{HierPath(tf)}', mesh '{m.name}' asset '{AssetDatabase.GetAssetPath(m)}', verts {m.vertexCount}, submeshes {m.subMeshCount}, " +
                      $"pos {F(tf.position)} rot {F(tf.eulerAngles)} scale {F(tf.lossyScale)}, renderer bounds {F(mr.bounds.min)}..{F(mr.bounds.max)}, shadowCasting {mr.shadowCastingMode}, collider {(go.GetComponent<Collider>() != null)}");
        Vector3 bmin = Vector3.Min(B(cfg.traceMin), B(cfg.traceMax)), bmax = Vector3.Max(B(cfg.traceMin), B(cfg.traceMax));
        var verts = m.vertices;
        for (int sm = 0; sm < m.subMeshCount; sm++)
        {
            var tris = m.GetTriangles(sm);
            sb.AppendLine($"  submesh {sm}: material '{mr.sharedMaterials[sm].name}', triangles {tris.Length / 3}");
            for (int t = 0; t < tris.Length; t += 3)
            {
                Vector3 a = tf.TransformPoint(verts[tris[t]]), b = tf.TransformPoint(verts[tris[t + 1]]), c = tf.TransformPoint(verts[tris[t + 2]]);
                var mn = Vector3.Min(a, Vector3.Min(b, c)); var mx = Vector3.Max(a, Vector3.Max(b, c));
                if (mx.x < bmin.x || mn.x > bmax.x || mx.y < bmin.y || mn.y > bmax.y || mx.z < bmin.z || mn.z > bmax.z) continue;
                var n = Vector3.Cross(b - a, c - a).normalized;
                if (Mathf.Abs(n.x) < 0.99f) continue;   // only faces parallel to the wall plane
                sb.AppendLine($"    tri {t / 3} (idx {tris[t]},{tris[t + 1]},{tris[t + 2]}) n {F(n)} unity {F(mn)}..{F(mx)} blender [{-mx.x:F4},{-mx.z:F4},{mn.y:F4}]..[{-mn.x:F4},{-mn.z:F4},{mx.y:F4}]");
            }
        }
        return sb.ToString();
    }

    static string HierPath(Transform t) => t.parent == null ? t.name : HierPath(t.parent) + "/" + t.name;
}
