// A-STAGEA-B2-01 Batch 5B probe. Copied ONLY into the disposable Unity copy (Assets/StageA5B01/); never added to the repository project.
// Derived from the A-STAGEA-B1-01 Batch 5A probe (same metrics and helpers, new paths from data/probe_paths_5b.json).
// Starts only with -s5bProbe <outDir> (FavelaR6StageA5BVerify.Probe opens FavelaCompositionV2IntegratedR6_StageA5B.unity and enters Play Mode).
//   1. OverlapCapsule sweeps every 0.10 m (r 0.30 and r 0.32; walking surface + 0.30 m step allowance up to 1.80 m) along S2/S8/S3 (C01-C04),
//      S5/S10 (E01-E03), A4/S6 (F01-F02): centre line and 0.40 m toward the 5B homes; every 5B entrance up its steps (into recesses).
//   2. Scripted CharacterController walks along those streets and into every entrance; yaw sweeps at C03 / E01 recesses, F01, F02.
//   3. 1280x720 JPEG captures with the 1.80 m mannequin at fixed poses.
using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using UnityEngine;
using UnityEngine.Rendering;

namespace Favela.S5BProbe
{
    public static class S5BProbeBootstrap
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Init()
        {
            var args = Environment.GetCommandLineArgs();
            int i = Array.IndexOf(args, "-s5bProbe");
            if (i < 0 || i + 1 >= args.Length) return;
            var pc = UnityEngine.Object.FindFirstObjectByType<PlayableController>();
            if (pc == null) { Debug.LogError("S5BPROBE no PlayableController"); return; }
            new GameObject("S5BProbe").AddComponent<S5BProbe>().Begin(pc, args[i + 1]);
        }
    }

    [DefaultExecutionOrder(32000)]   // after HybridCameraV2.LateUpdate
    public class S5BProbe : MonoBehaviour
    {
        static Vector3 B(float x, float y, float z) => new Vector3(-x, z, -y);
        static float YawB(float bx, float by) => Mathf.Atan2(-bx, -by) * Mathf.Rad2Deg;
        static Vector2 BXY(Vector3 u) => new Vector2(-u.x, -u.z);
        static readonly CultureInfo I = CultureInfo.InvariantCulture;

        // street centre lines (Blender x, y; neighborhood_layout_v3 STREETS clipped to 9 m around the batch homes, ~2 m steps): data/probe_paths_5b.json
        static readonly (float x, float y)[] A4 = { (48.00f, 8.00f), (48.07f, 7.69f), (48.18f, 7.28f), (48.31f, 6.79f), (48.45f, 6.25f), (48.58f, 5.68f), (48.69f, 5.09f), (48.77f, 4.53f), (48.80f, 4.00f), (48.77f, 3.47f), (48.69f, 2.91f), (48.58f, 2.32f), (48.45f, 1.75f), (48.31f, 1.21f), (48.18f, 0.72f), (48.07f, 0.31f), (48.00f, 0.00f) };
        static readonly (float x, float y)[] S2 = { (12.78f, 35.45f), (12.30f, 35.81f), (11.83f, 36.17f), (11.37f, 36.52f), (10.92f, 36.87f), (10.50f, 37.20f), (10.09f, 37.53f), (9.68f, 37.86f), (9.27f, 38.21f), (8.87f, 38.56f), (8.46f, 38.91f), (8.05f, 39.26f), (7.64f, 39.61f), (7.23f, 39.96f), (6.82f, 40.31f), (6.42f, 40.64f), (6.01f, 40.97f), (5.60f, 41.29f), (5.20f, 41.60f), (4.75f, 41.93f), (4.27f, 42.26f), (3.77f, 42.60f), (3.27f, 42.93f), (2.76f, 43.26f), (2.27f, 43.57f), (1.79f, 43.88f), (1.34f, 44.16f), (0.93f, 44.41f), (0.56f, 44.64f), (0.25f, 44.84f), (0.00f, 45.00f) };
        static readonly (float x, float y)[] S3 = { (22.05f, 47.54f), (22.00f, 48.00f), (22.03f, 48.46f), (22.14f, 48.92f), (22.31f, 49.38f), (22.53f, 49.85f), (22.79f, 50.31f), (23.07f, 50.77f), (23.36f, 51.23f), (23.65f, 51.69f), (23.92f, 52.15f), (24.16f, 52.62f), (24.37f, 53.08f), (24.52f, 53.54f), (24.60f, 54.00f), (24.62f, 54.52f), (24.58f, 55.07f), (24.50f, 55.64f), (24.38f, 56.22f), (24.23f, 56.80f), (24.06f, 57.38f), (23.89f, 57.93f), (23.71f, 58.44f), (23.55f, 58.92f), (23.40f, 59.35f), (23.28f, 59.71f), (23.20f, 60.00f) };
        static readonly (float x, float y)[] S5 = { (46.50f, 32.00f), (46.66f, 32.25f), (46.86f, 32.57f), (47.09f, 32.95f), (47.35f, 33.37f), (47.63f, 33.83f), (47.94f, 34.31f), (48.26f, 34.81f), (48.59f, 35.30f), (48.94f, 35.77f), (49.29f, 36.22f), (49.64f, 36.64f), (50.00f, 37.00f), (50.40f, 37.35f), (50.82f, 37.69f), (51.26f, 38.00f), (51.71f, 38.30f), (52.17f, 38.58f), (52.64f, 38.85f), (53.12f, 39.10f), (53.60f, 39.34f), (54.07f, 39.57f), (54.54f, 39.79f) };
        static readonly (float x, float y)[] S6 = { (53.90f, 25.50f), (54.15f, 25.72f), (54.48f, 26.03f), (54.87f, 26.41f), (55.31f, 26.82f), (55.78f, 27.24f), (56.25f, 27.65f), (56.70f, 28.01f), (57.13f, 28.30f), (57.50f, 28.50f), (58.11f, 28.62f), (58.70f, 28.53f), (59.23f, 28.33f), (59.68f, 28.12f), (60.00f, 28.00f) };
        static readonly (float x, float y)[] S8 = { (9.50f, 38.00f), (9.53f, 38.28f), (9.58f, 38.62f), (9.64f, 39.00f), (9.71f, 39.44f), (9.79f, 39.91f), (9.87f, 40.41f), (9.96f, 40.94f), (10.04f, 41.50f), (10.12f, 42.07f), (10.19f, 42.65f), (10.25f, 43.23f), (10.30f, 43.81f), (10.32f, 44.39f), (10.33f, 44.95f), (10.31f, 45.49f), (10.27f, 46.01f), (10.20f, 46.50f), (10.08f, 47.00f), (9.92f, 47.50f), (9.71f, 47.99f), (9.47f, 48.48f), (9.21f, 48.97f), (8.93f, 49.45f), (8.63f, 49.93f), (8.33f, 50.41f), (8.03f, 50.88f) };
        static readonly (float x, float y)[] S10 = { (44.70f, 51.22f), (45.16f, 51.56f), (45.63f, 51.90f), (46.12f, 52.25f), (46.63f, 52.59f), (47.14f, 52.91f), (47.65f, 53.21f), (48.16f, 53.47f), (48.65f, 53.69f), (49.12f, 53.86f), (49.58f, 53.96f), (50.00f, 54.00f), (50.46f, 53.95f), (50.93f, 53.80f), (51.39f, 53.56f), (51.85f, 53.27f), (52.30f, 52.92f), (52.75f, 52.53f), (53.19f, 52.12f), (53.62f, 51.71f), (54.05f, 51.31f), (54.46f, 50.94f), (54.86f, 50.60f), (55.26f, 50.33f), (55.64f, 50.12f), (56.00f, 50.00f), (56.62f, 49.98f), (57.23f, 50.12f), (57.82f, 50.40f), (58.38f, 50.75f), (58.88f, 51.13f), (59.33f, 51.50f), (59.71f, 51.80f), (60.00f, 52.00f) };
        // homes stand on these sides (+1 = right of the listed walking direction)
        static readonly (string n, (float x, float y)[] p, int[] sides)[] Streets = {
            ("A4", A4, new[] { -1 }),
            ("S2", S2, new[] { -1, 1 }),
            ("S3", S3, new[] { -1 }),
            ("S5", S5, new[] { -1 }),
            ("S6", S6, new[] { -1 }),
            ("S8", S8, new[] { -1 }),
            ("S10", S10, new[] { -1, 1 }) };
        // entrances: (far: 0.5 m past the street centre line, max -2.6; foot -1.4, at the door -0.35 m; recessed doors: + up to recess - 0.35 m) from favela_res.data.stagea_5b (E01: chamfer frame)
        static readonly (string n, (float x, float y)[] p)[] Doors = {
            ("C01_door", new[] { (1.51f, 43.48f), (2.26f, 44.25f), (2.99f, 44.99f) }),
            ("C02_door", new[] { (6.98f, 40.82f), (6.52f, 40.11f), (5.95f, 39.23f) }),
            ("C03_door", new[] { (9.83f, 44.72f), (10.26f, 44.70f), (11.31f, 44.64f), (11.71f, 44.62f) }),
            ("C04_door", new[] { (24.78f, 56.67f), (23.63f, 56.48f), (22.60f, 56.30f) }),
            ("E01_door", new[] { (49.61f, 35.85f), (48.60f, 36.29f), (47.64f, 36.72f), (47.46f, 36.80f) }),
            ("E02_door", new[] { (52.38f, 52.19f), (52.59f, 52.43f), (53.27f, 53.23f), (53.40f, 53.39f) }),
            ("E03_door", new[] { (55.49f, 50.77f), (55.23f, 50.48f), (54.54f, 49.69f), (54.41f, 49.54f) }),
            ("F01_door", new[] { (49.89f, 7.68f), (51.05f, 7.39f), (52.07f, 7.14f) }),
            ("F02_door", new[] { (57.87f, 28.13f), (57.36f, 28.73f), (56.68f, 29.52f), (56.55f, 29.68f) }) };
        PlayableController pc; CharacterController cc; HybridCamera cam; Camera ucam; Transform target; string outDir;
        PlayerInput cur;
        string phase = "init"; bool sampling;
        readonly StringBuilder csv = new StringBuilder("phase,frame,bx,by,feetZ,camDist,clearance,clip,occluded,occluder,losChest,losHead,bodyHidden\n");
        readonly Dictionary<string, PhaseStats> stats = new Dictionary<string, PhaseStats>();
        readonly List<string> shots = new List<string>();
        readonly List<string> routeLog = new List<string>();
        int frame; bool routeOk = true; float nearCorner;

        [Serializable] class PhaseStats { public string phase; public int frames, clip, occluded, losBlocked, bodyHidden; public float minClearance = 9f, sumDist, minDist = 99f; public string worstOccluder = ""; }
        [Serializable] class SweepResult { public string path; public float radius; public int samples, blocked, blockedBy5B; public string firstBlocked = ""; public string blockers = ""; }
        [Serializable] class Result
        {
            public bool passed; public string scene; public float nearPlaneCornerDistance;
            public List<SweepResult> sweeps = new List<SweepResult>(); public List<PhaseStats> phases = new List<PhaseStats>();
            public List<string> routeLog = new List<string>(); public List<string> captures = new List<string>(); public List<string> setup = new List<string>();
            public List<string> checks = new List<string>();
        }
        readonly Result res = new Result();

        public void Begin(PlayableController controller, string dir)
        {
            pc = controller; outDir = dir; Directory.CreateDirectory(Path.Combine(outDir, "captures"));
            cc = pc.GetComponent<CharacterController>(); target = pc.transform; cam = pc.cameraRig; ucam = cam.GetComponent<Camera>();
            Time.captureDeltaTime = 1f / 60f; Application.targetFrameRate = -1;
            pc.inputOverride = () => cur;
            float th = Mathf.Tan(ucam.fieldOfView * 0.5f * Mathf.Deg2Rad), tw = th * 1280f / 720f;
            nearCorner = ucam.nearClipPlane * Mathf.Sqrt(1f + th * th + tw * tw);
            res.scene = UnityEngine.SceneManagement.SceneManager.GetActiveScene().path; res.nearPlaneCornerDistance = nearCorner;
            res.setup.Add($"camera {cam.GetType().FullName} fov {ucam.fieldOfView} near {ucam.nearClipPlane} -> near-plane corner distance {nearCorner:0.000} m at 1280x720");
            res.setup.Add($"CharacterController h {cc.height} r {cc.radius} center {cc.center} skin {cc.skinWidth} step {cc.stepOffset}; walk {pc.walkSpeed} m/s");
            res.setup.Add("sweep capsule: radius r, from walking surface + 0.30 m (step allowance = CharacterController.stepOffset) to + 1.80 m; every collider except the player counts");
            StartCoroutine(Run());
        }

        bool IsSelf(Collider c) => c != null && c.transform.IsChildOf(target);
        readonly Collider[] buf = new Collider[64];
        List<string> Others(Vector3 a, Vector3 b, float r)
        {
            int n = Physics.OverlapCapsuleNonAlloc(a, b, r, buf, ~0, QueryTriggerInteraction.Ignore);
            var names = new List<string>();
            for (int i = 0; i < n; i++) if (!IsSelf(buf[i])) names.Add(buf[i].name);
            return names.Distinct().ToList();
        }
        bool AnyOther(Vector3 p, float r)
        {
            int n = Physics.OverlapSphereNonAlloc(p, r, buf, ~0, QueryTriggerInteraction.Ignore);
            for (int i = 0; i < n; i++) if (!IsSelf(buf[i])) return true;
            return false;
        }
        float FreeRadius(Vector3 p, float max)
        {
            if (!AnyOther(p, max)) return max;
            float lo = 0f, hi = max;
            for (int i = 0; i < 10; i++) { float mid = 0.5f * (lo + hi); if (AnyOther(p, mid)) hi = mid; else lo = mid; }
            return lo;
        }
        /// walking surface: terrain / stairs height from above, then the highest surface within 1.0 m above it (entrance risers, plinths)
        float GroundAt(float bx, float by)
        {
            float terr = float.NaN;
            foreach (var h in Physics.RaycastAll(B(bx, by, 60f), Vector3.down, 80f, ~0, QueryTriggerInteraction.Ignore).OrderBy(h => h.distance))
            {
                if (IsSelf(h.collider)) continue;
                string n = h.collider.name;
                if (n.StartsWith("TERRAIN_") || n.StartsWith("STAIR_")) { terr = h.point.y; break; }
            }
            if (float.IsNaN(terr)) return 0f;
            float best = float.MaxValue, y = terr;
            foreach (var h in Physics.RaycastAll(B(bx, by, terr + 1.0f), Vector3.down, 1.6f, ~0, QueryTriggerInteraction.Ignore))
                if (!IsSelf(h.collider) && h.distance < best) { best = h.distance; y = h.point.y; }
            return y;
        }

        static (float x, float y)[] Offset((float x, float y)[] pts, float off)   // + = right of the walking direction
        {
            var o = new (float x, float y)[pts.Length];
            for (int i = 0; i < pts.Length; i++)
            {
                var a = pts[Mathf.Max(0, i - 1)]; var b = pts[Mathf.Min(pts.Length - 1, i + 1)];
                float dx = b.x - a.x, dy = b.y - a.y, l = Mathf.Sqrt(dx * dx + dy * dy);
                o[i] = (pts[i].x + dy / l * off, pts[i].y - dx / l * off);
            }
            return o;
        }

        // ---------------------------------------------------------------- 1. capsule sweeps
        void Sweep(string name, (float x, float y)[] pts, float r)
        {
            var s = new SweepResult { path = $"{name} ({pts[0].x:0.00},{pts[0].y:0.00})->({pts[pts.Length - 1].x:0.00},{pts[pts.Length - 1].y:0.00})", radius = r };
            var bl = new HashSet<string>();
            for (int k = 0; k + 1 < pts.Length; k++)
            {
                var a = pts[k]; var b = pts[k + 1];
                float len = Mathf.Sqrt((b.x - a.x) * (b.x - a.x) + (b.y - a.y) * (b.y - a.y));
                int n = Mathf.Max(1, Mathf.RoundToInt(len / 0.10f));
                for (int i = (k == 0 ? 0 : 1); i <= n; i++)
                {
                    float t = i / (float)n, x = Mathf.Lerp(a.x, b.x, t), y = Mathf.Lerp(a.y, b.y, t);
                    if (x < 0.4f || x > 59.6f || y < 0.4f || y > 59.6f) continue;   // the terrain ends at the 60 m map border
                    float g = GroundAt(x, y);
                    var p = B(x, y, 0f);
                    var o = Others(new Vector3(p.x, g + 0.30f + r, p.z), new Vector3(p.x, g + 1.80f - r, p.z), r);
                    s.samples++;
                    if (o.Count > 0)
                    {
                        s.blocked++; if (o.Any(q => q.StartsWith("S5B_"))) s.blockedBy5B++;
                        if (s.firstBlocked == "") s.firstBlocked = $"({x:0.00},{y:0.00}) {string.Join("+", o)}";
                        foreach (var q in o) bl.Add(q);
                    }
                }
            }
            s.blockers = string.Join(",", bl);
            res.sweeps.Add(s);
        }

        void Sweeps()
        {
            foreach (float r in new[] { 0.30f, 0.32f })
            {
                foreach (var st in Streets)
                {
                    Sweep(st.n + "_centre", st.p, r);
                    foreach (int side in st.sides) Sweep($"{st.n}_0.40_toward_5B_{(side > 0 ? "right" : "left")}", Offset(st.p, 0.40f * side), r);
                }
                foreach (var d in Doors) Sweep(d.n + "_entrance_up_steps", d.p, r);
            }
        }

        // ---------------------------------------------------------------- helpers
        IEnumerator Frames(float s) { float t = 0f; while (t < s) { t += Time.deltaTime; yield return null; } }
        void Teleport(float bx, float by, float yaw)
        {
            cur = default;
            float g = GroundAt(bx, by);
            cc.enabled = false; target.SetPositionAndRotation(B(bx, by, 0f) + Vector3.up * (g + 0.02f), Quaternion.Euler(0f, yaw, 0f)); cc.enabled = true;
            Physics.SyncTransforms(); pc.ResetMotion(); cam.yaw = yaw; cam.pitch = 14f;
        }

        IEnumerator Walk(string name, (float x, float y)[] pts)
        {
            phase = name; sampling = true;
            foreach (var w in pts)
            {
                Vector3 tgt = B(w.x, w.y, 0f);
                Vector3 d0 = tgt - target.position; d0.y = 0f;
                float limit = d0.magnitude / pc.walkSpeed * 2.5f + 2f, t = 0f;
                while (true)
                {
                    Vector3 d = tgt - target.position; d.y = 0f;
                    if (d.magnitude <= 0.15f) break;
                    if (t > limit) { routeOk = false; routeLog.Add($"{name}: STUCK before ({w.x:0.00},{w.y:0.00}) at ({BXY(target.position).x:0.00},{BXY(target.position).y:0.00})"); break; }
                    Vector3 dir = d.normalized;
                    float want = Mathf.Atan2(dir.x, dir.z) * Mathf.Rad2Deg;
                    cam.yaw = Mathf.MoveTowardsAngle(cam.yaw, want, 200f * Time.deltaTime);
                    Quaternion q = Quaternion.Euler(0f, cam.yaw, 0f);
                    Vector3 f = q * Vector3.forward, r = q * Vector3.right;
                    cur = new PlayerInput { move = new Vector2(Vector3.Dot(dir, r), Vector3.Dot(dir, f)) };
                    t += Time.deltaTime;
                    yield return null;
                }
            }
            cur = default; yield return Frames(0.3f);
            routeLog.Add($"{name}: end at ({BXY(target.position).x:0.00},{BXY(target.position).y:0.00}) feet {target.position.y:0.000}");
            sampling = false;
        }

        IEnumerator YawSweep(string name, float bx, float by)
        {
            Teleport(bx, by, YawB(0f, 1f)); phase = name + "_settle"; yield return Frames(1.5f);
            phase = name; sampling = true;
            float t = 0f, y0 = cam.yaw;
            while (t < 6f) { t += Time.deltaTime; cam.yaw = y0 + 360f * t / 6f; yield return null; }
            sampling = false;
        }

        IEnumerator Shot(string label, float bx, float by, float hx, float hy, float pitch = 14f)
        {
            Teleport(bx, by, YawB(hx, hy)); cam.pitch = pitch; phase = "shot_" + label;
            yield return Frames(2.5f);
            const int w = 1280, h = 720;
            var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 };
            rt.Create();
            for (int pass = 0; pass < 2; pass++)
            {
                var req = new RenderPipeline.StandardRequest { destination = rt };
                if (RenderPipeline.SupportsRenderRequest(ucam, req)) RenderPipeline.SubmitRenderRequest(ucam, req);
                else { ucam.targetTexture = rt; ucam.Render(); ucam.targetTexture = null; }
            }
            var prev = RenderTexture.active; RenderTexture.active = rt;
            var tex = new Texture2D(w, h, TextureFormat.RGB24, false);
            tex.ReadPixels(new Rect(0, 0, w, h), 0, 0); tex.Apply(); RenderTexture.active = prev;
            File.WriteAllBytes(Path.Combine(outDir, "captures", label + ".jpg"), tex.EncodeToJPG(90));
            rt.Release(); Destroy(rt); Destroy(tex);
            var c = cam.transform.position; var b = BXY(target.position);
            shots.Add($"{label}: player Blender ({b.x:0.00},{b.y:0.00},{target.position.y:0.00}) heading ({hx},{hy}) yaw {cam.yaw:0.0} pitch {cam.pitch:0.0}; camera Blender ({-c.x:0.00},{-c.z:0.00},{c.y:0.00}) distance {cam.Distance:0.00} m, body visible {pc.bodyRenderers[0].enabled}");
        }

        // ---------------------------------------------------------------- per-frame metrics
        void LateUpdate()
        {
            if (!sampling) return;
            frame++;
            Vector3 camPos = cam.transform.position, pivot = target.position + Vector3.up * cam.pivotHeight;
            float clear = FreeRadius(camPos, 0.5f);
            bool clip = clear < nearCorner;
            string occl = "";
            var dv = camPos - pivot;
            if (dv.magnitude > 1e-4f)
                foreach (var h in Physics.RaycastAll(pivot, dv.normalized, dv.magnitude, ~0, QueryTriggerInteraction.Ignore).OrderBy(h => h.distance))
                    if (!IsSelf(h.collider)) { occl = h.collider.name; break; }
            bool Los(float z)
            {
                Vector3 p = target.position + Vector3.up * z, v = p - camPos;
                foreach (var h in Physics.RaycastAll(camPos, v.normalized, v.magnitude, ~0, QueryTriggerInteraction.Ignore)) if (!IsSelf(h.collider)) return false;
                return true;
            }
            bool chest = Los(1.25f), head = Los(1.65f);
            bool hidden = pc.bodyRenderers.Length > 0 && pc.bodyRenderers[0] != null && !pc.bodyRenderers[0].enabled;
            if (!stats.TryGetValue(phase, out var s)) stats[phase] = s = new PhaseStats { phase = phase };
            s.frames++; if (clip) s.clip++; if (occl != "") { s.occluded++; s.worstOccluder = occl; } if (!chest && !head && !hidden) s.losBlocked++; if (hidden) s.bodyHidden++;
            s.minClearance = Mathf.Min(s.minClearance, clear); s.sumDist += cam.Distance; s.minDist = Mathf.Min(s.minDist, cam.Distance);
            var b = BXY(target.position);
            csv.Append(phase).Append(',').Append(frame).Append(',').Append(b.x.ToString("0.000", I)).Append(',').Append(b.y.ToString("0.000", I)).Append(',')
               .Append(target.position.y.ToString("0.000", I)).Append(',').Append(cam.Distance.ToString("0.000", I)).Append(',').Append(clear.ToString("0.000", I)).Append(',')
               .Append(clip ? 1 : 0).Append(',').Append(occl == "" ? 0 : 1).Append(',').Append(occl).Append(',').Append(chest ? 1 : 0).Append(',').Append(head ? 1 : 0).Append(',')
               .Append(hidden ? 1 : 0).Append('\n');
        }

        // ---------------------------------------------------------------- run
        IEnumerator Run()
        {
            yield return Frames(0.5f);
            Sweeps();
            // 2. walks: every street stretch end to end, every entrance up its steps (into the recess) and back
            foreach (var st in Streets)
            {
                Teleport(st.p[0].x, st.p[0].y, YawB(st.p[1].x - st.p[0].x, st.p[1].y - st.p[0].y)); yield return Frames(1.5f);
                yield return Walk("walk_" + st.n, st.p.Skip(1).ToArray());
            }
            foreach (var d in Doors)
            {
                Teleport(d.p[0].x, d.p[0].y, YawB(d.p[1].x - d.p[0].x, d.p[1].y - d.p[0].y)); yield return Frames(1.5f);
                yield return Walk("walk_" + d.n + "_up_steps_and_back", d.p.Skip(1).Concat(d.p.Reverse().Skip(1)).ToArray());
            }
            yield return YawSweep("yawsweep_C03_recess", Doors[2].p[2].x, Doors[2].p[2].y);
            yield return YawSweep("yawsweep_E01_chamfer_door", Doors[4].p[2].x, Doors[4].p[2].y);
            yield return YawSweep("yawsweep_F01_door_A4", Doors[7].p[1].x, Doors[7].p[1].y);
            yield return YawSweep("yawsweep_F02_door_S6", Doors[8].p[1].x, Doors[8].p[1].y);
            // 3. captures with the 1.80 m mannequin (gameplay camera); poses from data/probe_paths_5b.json "shots"
            yield return Shot("P01_S2_C01_C02", 3.27f, 42.93f, -1.01f, 1.32f, 8f);
            yield return Shot("P02_S8_C03", 10.27f, 46.01f, -0.01f, -1.31f, 8f);
            yield return Shot("P03_S3_C04", 24.50f, 55.64f, -0.87f, 0.84f, 8f);
            yield return Shot("P04_RuaDoAlto_E01_landmark_sightline", 47.00f, 33.00f, 11.00f, 25.00f, 0f);
            yield return Shot("P05_S10_E02_E03", 54.46f, 50.94f, -1.87f, 1.49f, 8f);
            yield return Shot("P06_A4_F01_rerouted_cable", 48.69f, 5.09f, 2.36f, 2.30f, 8f);
            yield return Shot("P07_S6_F02", 56.70f, 28.01f, 0.66f, 0.72f, 8f);
            yield return Shot("P08_skyline_S10_E02_E03_landmark", 49.12f, 53.86f, 8.88f, 4.14f, 0f);
            Finish();
        }

        void Finish()
        {
            res.phases = stats.Values.Where(s => !s.phase.StartsWith("shot_") && !s.phase.EndsWith("_settle")).ToList();
            foreach (var p in res.phases) p.minClearance = Mathf.Round(p.minClearance * 1000f) / 1000f;
            res.routeLog = routeLog; res.captures = shots;
            var s30 = res.sweeps.Where(s => Mathf.Approximately(s.radius, 0.30f)).ToList();
            int blocked30 = s30.Sum(s => s.blocked), samples30 = s30.Sum(s => s.samples), cl30 = s30.Sum(s => s.blockedBy5B);
            int streetBlocked = s30.Where(s => !s.path.Contains("_door_")).Sum(s => s.blocked);
            int clip = res.phases.Sum(p => p.clip), occ = res.phases.Sum(p => p.occluded), los = res.phases.Sum(p => p.losBlocked), frames = res.phases.Sum(p => p.frames);
            res.checks.Add($"{(streetBlocked == 0 ? "PASS" : "FAIL")} capsule r0.30 h1.80 free along S2 / S8 / S3 / S5 / S10 / A4 / S6 (centre and 0.40 m toward 5B): {streetBlocked} blocked samples");
            res.checks.Add($"{(blocked30 == 0 ? "PASS" : "FAIL")} capsule r0.30 h1.80 all paths: {samples30 - blocked30}/{samples30} samples free on {s30.Count} paths ({cl30} blocked samples touch S5B)");
            res.checks.Add($"{(routeOk ? "PASS" : "FAIL")} scripted walks reached every waypoint ({routeLog.Count} segments)");
            res.checks.Add($"{(clip == 0 ? "PASS" : "FAIL")} wall clipping: {clip} of {frames} sampled frames with camera clearance < near-plane corner {nearCorner:0.000} m");
            res.checks.Add($"{(occ == 0 ? "PASS" : "FAIL")} occluded frames (pivot -> camera blocked): {occ} of {frames}");
            res.checks.Add($"{(los == 0 ? "PASS" : "INFO")} frames with mannequin visible but chest and head line of sight blocked: {los} of {frames}");
            res.passed = blocked30 == 0 && routeOk && clip == 0 && occ == 0;
            File.WriteAllText(Path.Combine(outDir, "s5b_probe_result.json"), JsonUtility.ToJson(res, true));
            File.WriteAllText(Path.Combine(outDir, "s5b_probe_telemetry.csv"), csv.ToString());
            Debug.Log($"S5BPROBE_DONE passed={res.passed} frames={frames} clip={clip} occluded={occ} sweepsBlocked={blocked30} streetBlocked={streetBlocked} s5bBlocked={cl30} route={routeOk} shots={shots.Count}");
#if UNITY_EDITOR
            UnityEditor.EditorApplication.Exit(res.passed ? 0 : 2);
#endif
        }
    }
}
