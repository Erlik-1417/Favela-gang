// A-CL08-PILOT-01B CL08 probe. Copied ONLY into the disposable Unity copy (Assets/CL08Pilot01/); never added to the repository project.
// Derived from verification/A-MKT-INT-01/scripts/unity/MktProbe.cs (same metrics, new paths). Starts only when Unity runs with
// -cl08Probe <outDir> (FavelaR4CL08Verify.Probe opens FavelaCompositionV2IntegratedR4_CL08.unity and enters Play Mode). Deterministic 1/60 s
// steps. Production PlayableController + HybridCameraV2 as serialized; input through PlayableController.inputOverride.
//   1. OverlapCapsule sweeps every 0.10 m (r 0.30 and r 0.32 = radius + skin; body from the local walking surface + 0.30 m step allowance up to
//      1.80 m) along Rua S3, Rua S1 and Rua S4 (centre line and 0.40 m toward CL08), street -> every CL08 front door (D02/D04 into the alcove),
//      street -> quintal gate, along the lean-to mouth, and at the Plaza key-view eye. Every collider counts (terrain, stairs, R3 and CL08).
//   2. Scripted CharacterController walks (S3 south -> north, S1 west -> east, S4, every CL08 entrance up its risers, quintal gate) with the
//      camera yaw eased toward the walking direction, plus 360 deg yaw sweeps at the S3 bend, the D02 / D04 alcoves, the quintal gate and the
//      Plaza eye. Per frame: camera clearance (largest free sphere), wall clipping (clearance < near-plane corner distance), occlusion
//      pivot -> camera, player line of sight camera -> chest and head, body hidden.
//   3. 1280x720 captures with the 1.80 m mannequin at fixed poses (JPEG q90).
using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using UnityEngine;
using UnityEngine.Rendering;

namespace Favela.CL08Probe
{
    public static class CL08ProbeBootstrap
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Init()
        {
            var args = Environment.GetCommandLineArgs();
            int i = Array.IndexOf(args, "-cl08Probe");
            if (i < 0 || i + 1 >= args.Length) return;
            var pc = UnityEngine.Object.FindFirstObjectByType<PlayableController>();
            if (pc == null) { Debug.LogError("CL08PROBE no PlayableController"); return; }
            new GameObject("CL08Probe").AddComponent<CL08Probe>().Begin(pc, args[i + 1]);
        }
    }

    [DefaultExecutionOrder(32000)]   // after HybridCameraV2.LateUpdate
    public class CL08Probe : MonoBehaviour
    {
        static Vector3 B(float x, float y, float z) => new Vector3(-x, z, -y);
        static float YawB(float bx, float by) => Mathf.Atan2(-bx, -by) * Mathf.Rad2Deg;
        static Vector2 BXY(Vector3 u) => new Vector2(-u.x, -u.z);
        static readonly CultureInfo I = CultureInfo.InvariantCulture;

        // street centre lines (Blender x, y; neighborhood_layout_v3 STREETS, every 4th point = ~2 m)
        static readonly (float x, float y)[] S3 = { (24.0f, 36.0f), (24.34f, 37.56f), (24.77f, 39.78f), (24.8f, 42.0f), (24.03f, 43.85f), (22.85f, 45.69f), (22.05f, 47.54f),
                                                    (22.31f, 49.38f), (23.36f, 51.23f), (24.37f, 53.08f), (24.58f, 55.07f), (24.06f, 57.38f), (23.4f, 59.35f) };
        static readonly (float x, float y)[] S1 = { (26.53f, 35.27f), (28.5f, 35.0f), (30.57f, 35.44f), (32.54f, 36.19f), (34.5f, 36.6f), (36.5f, 36.44f), (38.5f, 35.94f), (40.5f, 35.2f) };
        static readonly (float x, float y)[] S4 = { (40.0f, 35.5f), (40.87f, 36.92f), (42.07f, 38.96f), (42.92f, 41.04f), (42.65f, 43.02f), (41.5f, 44.98f), (41.0f, 47.0f),
                                                    (41.85f, 48.65f), (43.32f, 50.33f), (44.64f, 52.09f), (45.11f, 54.01f), (44.87f, 56.3f), (44.36f, 58.48f), (44.0f, 60.0f) };

        PlayableController pc; CharacterController cc; HybridCamera cam; Camera ucam; Transform target; string outDir;
        PlayerInput cur;
        string phase = "init"; bool sampling;
        readonly StringBuilder csv = new StringBuilder("phase,frame,bx,by,feetZ,camDist,clearance,clip,occluded,occluder,losChest,losHead,bodyHidden\n");
        readonly Dictionary<string, PhaseStats> stats = new Dictionary<string, PhaseStats>();
        readonly List<string> shots = new List<string>();
        readonly List<string> routeLog = new List<string>();
        int frame; bool routeOk = true; float nearCorner;

        [Serializable] class PhaseStats { public string phase; public int frames, clip, occluded, losBlocked, bodyHidden; public float minClearance = 9f, sumDist, minDist = 99f; public string worstOccluder = ""; }
        [Serializable] class SweepResult { public string path; public float radius; public int samples, blocked, blockedByCL08; public string firstBlocked = ""; public string blockers = ""; }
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
                    float g = GroundAt(x, y);
                    var p = B(x, y, 0f);
                    var o = Others(new Vector3(p.x, g + 0.30f + r, p.z), new Vector3(p.x, g + 1.80f - r, p.z), r);
                    s.samples++;
                    if (o.Count > 0)
                    {
                        s.blocked++; if (o.Any(q => q.StartsWith("CL08_"))) s.blockedByCL08++;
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
                Sweep("S3_centre", S3, r);
                Sweep("S3_0.40_toward_CL08", Offset(S3, 0.40f), r);
                Sweep("S1_centre", S1, r);
                Sweep("S1_0.40_toward_CL08", Offset(S1, -0.40f), r);
                Sweep("S4_centre", S4, r);
                Sweep("S4_0.40_toward_CL08", Offset(S4, -0.40f), r);
                Sweep("D01_entrance_up_risers", new[] { (24.58f, 56.5f), (25.51f, 56.56f), (26.42f, 56.27f) }, r);
                Sweep("D02_door_into_alcove", new[] { (23.3f, 52.4f), (24.25f, 52.66f), (25.16f, 52.37f), (25.82f, 52.15f) }, r);
                Sweep("D02_door80_into_alcove", new[] { (22.9f, 51.2f), (23.84f, 51.38f), (24.74f, 51.08f), (25.41f, 50.87f) }, r);
                Sweep("D03_entrance_from_S1", new[] { (36.3f, 36.5f), (36.06f, 37.51f), (35.79f, 38.42f) }, r);
                Sweep("D04_door_into_alcove", new[] { (24.6f, 41.4f), (24.91f, 41.59f), (25.78f, 41.97f), (26.15f, 42.13f) }, r);
                Sweep("S1_to_quintal_gate", new[] { (30.3f, 35.5f), (30.2f, 37.4f), (30.09f, 38.43f) }, r);
                // run 1 used (24.75,48.30)->(24.85,45.30): 0.40 m inside the 0.9 m mouth notch, grazing D02's front corner (a probe-path error).
                // Corrected: along the line joining the two host front corners D02 (24.36,48.42) and D04 (24.88,45.18), 0.35 m toward the street.
                Sweep("lean_to_mouth_S3_side", new[] { (24.015f, 48.365f), (24.535f, 45.125f) }, r);
                Sweep("plaza_key_view_eye", new[] { (30.0f, 32.3f), (31.0f, 32.3f) }, r);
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
            // 2. walks
            Teleport(S3[0].x, S3[0].y, YawB(0f, 1f)); yield return Frames(1.5f);
            yield return Walk("walk_S3_south_to_north", S3.Skip(1).ToArray());
            Teleport(S1[0].x, S1[0].y, YawB(1f, 0f)); yield return Frames(1.5f);
            yield return Walk("walk_S1_west_to_east", S1.Skip(1).ToArray());
            Teleport(S4[0].x, S4[0].y, YawB(0.5f, 1f)); yield return Frames(1.5f);
            yield return Walk("walk_S4_south_to_north", S4.Skip(1).Take(8).ToArray());
            Teleport(23.0f, 41.2f, YawB(1f, 0.4f)); yield return Frames(1.5f);
            yield return Walk("walk_D04_into_alcove_and_back", new[] { (24.91f, 41.59f), (25.78f, 41.97f), (26.12f, 42.12f), (24.91f, 41.59f), (24.2f, 43.6f) });
            Teleport(22.5f, 50.9f, YawB(1f, 0f)); yield return Frames(1.5f);
            yield return Walk("walk_D02_both_alcoves", new[] { (23.84f, 51.38f), (24.74f, 51.08f), (25.38f, 50.88f), (23.84f, 51.38f), (24.25f, 52.66f), (25.16f, 52.37f), (25.79f, 52.16f), (24.25f, 52.66f), (23.9f, 54.4f) });
            Teleport(24.3f, 56.6f, YawB(1f, 0f)); yield return Frames(1.5f);
            yield return Walk("walk_D01_up_risers_and_back", new[] { (25.51f, 56.56f), (26.42f, 56.27f), (25.51f, 56.56f), (24.4f, 57.6f) });
            Teleport(36.4f, 36.4f, YawB(0f, 1f)); yield return Frames(1.5f);
            yield return Walk("walk_D03_entrance_and_back", new[] { (36.06f, 37.51f), (35.79f, 38.40f), (36.06f, 37.51f), (36.5f, 36.4f) });
            Teleport(30.3f, 35.4f, YawB(0f, 1f)); yield return Frames(1.5f);
            yield return Walk("walk_S1_to_quintal_gate", new[] { (30.2f, 37.4f), (30.09f, 38.40f), (30.3f, 35.6f) });
            yield return YawSweep("yawsweep_S3_bend", 22.3f, 47.2f);
            yield return YawSweep("yawsweep_D04_alcove_front", 24.91f, 41.59f);
            yield return YawSweep("yawsweep_D02_alcove_front", 24.0f, 51.9f);
            yield return YawSweep("yawsweep_quintal_gate", 30.12f, 38.2f);
            yield return YawSweep("yawsweep_plaza_key_view", 30.5f, 32.3f);
            // 3. captures with the 1.80 m mannequin (gameplay camera)
            yield return Shot("P01_S3_bend_toward_D04_D02_D01", 24.6f, 40.2f, -0.05f, 1f, 10f);
            yield return Shot("P02_D02_D04_entries_leanto_tank", 21.2f, 46.3f, 1f, 0.1f, 0f);
            yield return Shot("P03_S1_D03_annexes_D01", 33.2f, 36.0f, 0.15f, 1f, 6f);
            yield return Shot("P04_quintal_wall_gate", 30.3f, 36.6f, -0.05f, 1f, 10f);
            yield return Shot("P05_plaza_landmark_sightline", 30.5f, 32.3f, 27.5f, 25.7f, 2f);
            yield return Shot("P06_skyline_CL08_with_R3", 23.6f, 58.6f, 0.45f, -1f, 2f);
            yield return Shot("P07_D01_entrance_risers", 24.4f, 57.4f, 0.9f, -0.45f, 10f);
            yield return Shot("P08_S4_D03_side_and_rear_annexes", 41.4f, 44.6f, -1f, -0.05f, 8f);
            Finish();
        }

        void Finish()
        {
            res.phases = stats.Values.Where(s => !s.phase.StartsWith("shot_") && !s.phase.EndsWith("_settle")).ToList();
            foreach (var p in res.phases) p.minClearance = Mathf.Round(p.minClearance * 1000f) / 1000f;
            res.routeLog = routeLog; res.captures = shots;
            var s30 = res.sweeps.Where(s => Mathf.Approximately(s.radius, 0.30f)).ToList();
            int blocked30 = s30.Sum(s => s.blocked), samples30 = s30.Sum(s => s.samples), cl30 = s30.Sum(s => s.blockedByCL08);
            int streetBlocked = s30.Where(s => s.path.StartsWith("S3_") || s.path.StartsWith("S1_") || s.path.StartsWith("S4_")).Sum(s => s.blocked);
            int clip = res.phases.Sum(p => p.clip), occ = res.phases.Sum(p => p.occluded), los = res.phases.Sum(p => p.losBlocked), frames = res.phases.Sum(p => p.frames);
            res.checks.Add($"{(streetBlocked == 0 ? "PASS" : "FAIL")} capsule r0.30 h1.80 free along S3 / S1 / S4 (centre + 0.40 m toward CL08): {streetBlocked} blocked samples");
            res.checks.Add($"{(blocked30 == 0 ? "PASS" : "FAIL")} capsule r0.30 h1.80 all paths: {samples30 - blocked30}/{samples30} samples free on {s30.Count} paths ({cl30} blocked samples touch CL08)");
            res.checks.Add($"{(routeOk ? "PASS" : "FAIL")} scripted walks reached every waypoint ({routeLog.Count} segments)");
            res.checks.Add($"{(clip == 0 ? "PASS" : "FAIL")} wall clipping: {clip} of {frames} sampled frames with camera clearance < near-plane corner {nearCorner:0.000} m");
            res.checks.Add($"{(occ == 0 ? "PASS" : "FAIL")} occluded frames (pivot -> camera blocked): {occ} of {frames}");
            res.checks.Add($"{(los == 0 ? "PASS" : "INFO")} frames with mannequin visible but chest and head line of sight blocked: {los} of {frames}");
            res.passed = blocked30 == 0 && routeOk && clip == 0 && occ == 0;
            File.WriteAllText(Path.Combine(outDir, "cl08_probe_result.json"), JsonUtility.ToJson(res, true));
            File.WriteAllText(Path.Combine(outDir, "cl08_probe_telemetry.csv"), csv.ToString());
            Debug.Log($"CL08PROBE_DONE passed={res.passed} frames={frames} clip={clip} occluded={occ} sweepsBlocked={blocked30} streetBlocked={streetBlocked} cl08Blocked={cl30} route={routeOk} shots={shots.Count}");
#if UNITY_EDITOR
            UnityEditor.EditorApplication.Exit(res.passed ? 0 : 2);
#endif
        }
    }
}
