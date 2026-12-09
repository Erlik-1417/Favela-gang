// A-STAGEA-B1-01 Batch 5A probe. Copied ONLY into the disposable Unity copy (Assets/StageA5A01/); never added to the repository project.
// Derived from verification/A-CL08-PILOT-01/phase4b/scripts/unity/CL08Probe.cs (same metrics and helpers, new paths). Starts only when Unity
// runs with -s5aProbe <outDir> (FavelaR5StageA5AVerify.Probe opens FavelaCompositionV2IntegratedR5_StageA5A.unity and enters Play Mode).
// Deterministic 1/60 s steps. Production PlayableController + HybridCameraV2 as serialized; input through PlayableController.inputOverride.
//   1. OverlapCapsule sweeps every 0.10 m (r 0.30 and r 0.32; body from the local walking surface + 0.30 m step allowance up to 1.80 m) along
//      Rua S12 (CL01), Rua Principal (CL03) and Rua S4 (CL10), centre line and 0.40 m toward the batch; street -> every 5A front door up its
//      steps; S11 -> B02 annex door; Rua Principal -> B03 / S2 gap gate; S4 -> closed D05 quintal gate; inside the yard gate -> yard door steps; beco behind D06
//      toward CL08. Every collider counts (terrain, stairs, R4 and 5A).
//   2. Scripted CharacterController walks along the three streets, into every entrance, S4 to the closed quintal gate, and inside the yard to the yard door, with
//      yaw sweeps at the gates and in the yard. Per frame: camera clearance, wall clipping, occlusion pivot -> camera, player line of sight.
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

namespace Favela.S5AProbe
{
    public static class S5AProbeBootstrap
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Init()
        {
            var args = Environment.GetCommandLineArgs();
            int i = Array.IndexOf(args, "-s5aProbe");
            if (i < 0 || i + 1 >= args.Length) return;
            var pc = UnityEngine.Object.FindFirstObjectByType<PlayableController>();
            if (pc == null) { Debug.LogError("S5APROBE no PlayableController"); return; }
            new GameObject("S5AProbe").AddComponent<S5AProbe>().Begin(pc, args[i + 1]);
        }
    }

    [DefaultExecutionOrder(32000)]   // after HybridCameraV2.LateUpdate
    public class S5AProbe : MonoBehaviour
    {
        static Vector3 B(float x, float y, float z) => new Vector3(-x, z, -y);
        static float YawB(float bx, float by) => Mathf.Atan2(-bx, -by) * Mathf.Rad2Deg;
        static Vector2 BXY(Vector3 u) => new Vector2(-u.x, -u.z);
        static readonly CultureInfo I = CultureInfo.InvariantCulture;

        // street centre lines (Blender x, y; neighborhood_layout_v3 STREETS, every 4th point = ~2 m)
        static readonly (float x, float y)[] S12 = { (14.0f, 15.2f), (12.39f, 14.86f), (10.11f, 14.4f), (8.0f, 14.2f), (5.84f, 14.72f), (3.95f, 15.42f), (1.75f, 15.39f), (0.3f, 15.07f) };
        static readonly (float x, float y)[] RP = { (0.3f, 9.55f), (1.46f, 9.35f), (3.56f, 8.99f), (5.88f, 8.68f), (8.0f, 8.6f), (10.04f, 8.98f), (11.98f, 9.65f), (13.96f, 10.24f), (15.95f, 10.43f) };
        static readonly (float x, float y)[] S4 = { (40.0f, 35.5f), (40.87f, 36.92f), (42.07f, 38.96f), (42.92f, 41.04f), (42.65f, 43.02f), (41.5f, 44.98f), (41.0f, 47.0f),
                                                    (41.85f, 48.65f), (43.32f, 50.33f), (44.64f, 52.09f), (45.11f, 54.01f), (44.87f, 56.3f), (44.36f, 58.48f), (44.0f, 60.0f) };
        // entrances: (far, foot, on the steps 0.35 m before the door; D05 door80: + 0.45 m inside its 0.90 m alcove) from favela_res.data.stagea_5a.W(plot, door centre, -2.6 / -1.4 / -0.35)
        static readonly (string n, (float x, float y)[] p)[] Doors = {
            ("B01_door", new[] { (2.91f, 15.51f), (3.31f, 16.65f), (3.65f, 17.64f) }), ("B02_door", new[] { (6.51f, 13.94f), (6.91f, 15.07f), (7.25f, 16.06f) }),
            ("B03_roll", new[] { (10.78f, 8.72f), (10.79f, 7.52f), (10.80f, 6.47f) }), ("B03_door", new[] { (8.63f, 8.71f), (8.64f, 7.51f), (8.65f, 6.46f) }),
            ("B04_door", new[] { (3.98f, 8.68f), (3.99f, 7.48f), (4.00f, 6.43f) }), ("D05_door80_alcove", new[] { (41.85f, 47.81f), (40.68f, 48.09f), (39.66f, 48.34f), (38.89f, 48.53f) }),
            ("D05_door", new[] { (42.15f, 49.02f), (40.98f, 49.31f), (39.96f, 49.56f) }), ("D06_door", new[] { (44.36f, 56.87f), (43.19f, 57.16f), (42.17f, 57.40f) }) };
        // the quintal gate leaf is closed (static, like the CL08 quintal gate): S4 -> outside face of the gate (D05 local (-1.325, -0.40));
        // inside the yard: inner face of the gate (-1.325, 0.60) -> foot of the yard-door steps (-1.50, 1.15) -> up the steps (-0.60 / -0.35, 1.15)
        static readonly (float x, float y)[] QuintalOut = { (41.3f, 45.9f), (39.57f, 46.03f), (39.18f, 46.12f) };
        static readonly (float x, float y)[] Yard = { (38.20f, 46.35f), (37.63f, 46.31f), (37.84f, 47.19f), (37.90f, 47.43f) };
        static readonly (float x, float y)[] B03Gap = { (12.68f, 8.6f), (12.68f, 7.43f), (12.68f, 6.48f) };      // to the gate leaf (B03 local (-0.385, -0.35))
        static readonly (float x, float y)[] AnnexS11 = { (13.3f, 24.2f), (13.10f, 23.38f), (12.97f, 23.01f) };  // S11 -> B02 annex door80 (north end)
        static readonly (float x, float y)[] BecoD06 = { (34.82f, 55.74f), (35.65f, 59.14f) };                    // D05 local (7.0 / 10.5, 6.1): behind D06, CL08 side
        PlayableController pc; CharacterController cc; HybridCamera cam; Camera ucam; Transform target; string outDir;
        PlayerInput cur;
        string phase = "init"; bool sampling;
        readonly StringBuilder csv = new StringBuilder("phase,frame,bx,by,feetZ,camDist,clearance,clip,occluded,occluder,losChest,losHead,bodyHidden\n");
        readonly Dictionary<string, PhaseStats> stats = new Dictionary<string, PhaseStats>();
        readonly List<string> shots = new List<string>();
        readonly List<string> routeLog = new List<string>();
        int frame; bool routeOk = true; float nearCorner;

        [Serializable] class PhaseStats { public string phase; public int frames, clip, occluded, losBlocked, bodyHidden; public float minClearance = 9f, sumDist, minDist = 99f; public string worstOccluder = ""; }
        [Serializable] class SweepResult { public string path; public float radius; public int samples, blocked, blockedBy5A; public string firstBlocked = ""; public string blockers = ""; }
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
                        s.blocked++; if (o.Any(q => q.StartsWith("S5A_"))) s.blockedBy5A++;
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
                Sweep("S12_centre", S12, r);
                Sweep("S12_0.40_toward_CL01", Offset(S12, 0.40f), r);
                Sweep("RP_centre", RP, r);
                Sweep("RP_0.40_toward_CL03", Offset(RP, 0.40f), r);
                Sweep("S4_centre", S4, r);
                Sweep("S4_0.40_toward_CL10", Offset(S4, -0.40f), r);
                foreach (var d in Doors) Sweep(d.n + "_entrance_up_steps", d.p, r);
                Sweep("S4_to_quintal_gate_outside_face", QuintalOut, r);
                Sweep("yard_gate_inner_face_to_yard_door_steps", Yard, r);
                Sweep("RP_to_B03_S2_gap_gate", B03Gap, r);
                Sweep("S11_to_B02_annex_door", AnnexS11, r);
                Sweep("beco_behind_D06_CL08_side", BecoD06, r);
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
            Teleport(S12[0].x, S12[0].y, YawB(-1f, 0f)); yield return Frames(1.5f);
            yield return Walk("walk_S12_east_to_west", S12.Skip(1).ToArray());
            Teleport(RP[0].x, RP[0].y, YawB(1f, 0f)); yield return Frames(1.5f);
            yield return Walk("walk_RP_west_to_east", RP.Skip(1).ToArray());
            Teleport(S4[3].x, S4[3].y, YawB(0f, 1f)); yield return Frames(1.5f);
            yield return Walk("walk_S4_south_to_north", S4.Skip(4).Take(9).ToArray());
            foreach (var d in Doors)
            {
                Teleport(d.p[0].x, d.p[0].y, YawB(d.p[1].x - d.p[0].x, d.p[1].y - d.p[0].y)); yield return Frames(1.5f);
                yield return Walk("walk_" + d.n + "_up_steps_and_back", d.p.Skip(1).Concat(d.p.Reverse().Skip(1)).ToArray());
            }
            Teleport(QuintalOut[0].x, QuintalOut[0].y, YawB(-1f, 0f)); yield return Frames(1.5f);
            yield return Walk("walk_S4_to_quintal_gate_and_back", new[] { QuintalOut[1], QuintalOut[2], QuintalOut[0] });
            Teleport(Yard[0].x, Yard[0].y, YawB(-0.36f, 0.84f)); yield return Frames(1.5f);
            yield return Walk("walk_yard_gate_to_yard_door_steps_and_back", Yard.Skip(1).Concat(Yard.Reverse().Skip(1)).ToArray());
            Teleport(B03Gap[0].x, B03Gap[0].y, YawB(0f, -1f)); yield return Frames(1.5f);
            yield return Walk("walk_RP_to_B03_gap_gate_and_back", new[] { B03Gap[1], B03Gap[2], B03Gap[0] });
            yield return YawSweep("yawsweep_quintal_gate", 39.18f, 46.12f);
            yield return YawSweep("yawsweep_d05_yard", 38.20f, 46.35f);
            yield return YawSweep("yawsweep_b03_gap_gate", 12.68f, 7.2f);
            yield return YawSweep("yawsweep_S12_B01_B02", 5.0f, 14.9f);
            // 3. captures with the 1.80 m mannequin (gameplay camera)
            yield return Shot("P01_CL01_S12_B01_B02", 1.6f, 15.2f, 1f, 0.32f, 8f);
            yield return Shot("P02_CL01_S12_B02_annex", 13.0f, 15.0f, -1f, 0.55f, 8f);
            yield return Shot("P03_CL03_RP_B03_S2_gate", 13.6f, 9.9f, -0.30f, -1f, 10f);
            yield return Shot("P04_CL03_RP_B04_B03", 1.6f, 9.0f, 1f, -0.35f, 8f);
            yield return Shot("P05_CL10_S4_D05_D06", 42.4f, 43.4f, -0.25f, 1f, 8f);
            yield return Shot("P06_D05_quintal_gate_closure", 40.9f, 45.5f, -1f, 0.25f, 10f);
            yield return Shot("P07_D05_yard_door_steps", 38.20f, 46.35f, -0.36f, 0.84f, 12f);
            yield return Shot("P08_skyline_CL10_CL08", 44.3f, 58.9f, -0.45f, -1f, 2f);
            Finish();
        }

        void Finish()
        {
            res.phases = stats.Values.Where(s => !s.phase.StartsWith("shot_") && !s.phase.EndsWith("_settle")).ToList();
            foreach (var p in res.phases) p.minClearance = Mathf.Round(p.minClearance * 1000f) / 1000f;
            res.routeLog = routeLog; res.captures = shots;
            var s30 = res.sweeps.Where(s => Mathf.Approximately(s.radius, 0.30f)).ToList();
            int blocked30 = s30.Sum(s => s.blocked), samples30 = s30.Sum(s => s.samples), cl30 = s30.Sum(s => s.blockedBy5A);
            int streetBlocked = s30.Where(s => s.path.StartsWith("S12_") || s.path.StartsWith("RP_") || s.path.StartsWith("S4_")).Sum(s => s.blocked);
            int clip = res.phases.Sum(p => p.clip), occ = res.phases.Sum(p => p.occluded), los = res.phases.Sum(p => p.losBlocked), frames = res.phases.Sum(p => p.frames);
            res.checks.Add($"{(streetBlocked == 0 ? "PASS" : "FAIL")} capsule r0.30 h1.80 free along S12 / Rua Principal / S4 and their gate/door spurs from those streets: {streetBlocked} blocked samples");
            res.checks.Add($"{(blocked30 == 0 ? "PASS" : "FAIL")} capsule r0.30 h1.80 all paths: {samples30 - blocked30}/{samples30} samples free on {s30.Count} paths ({cl30} blocked samples touch S5A)");
            res.checks.Add($"{(routeOk ? "PASS" : "FAIL")} scripted walks reached every waypoint ({routeLog.Count} segments)");
            res.checks.Add($"{(clip == 0 ? "PASS" : "FAIL")} wall clipping: {clip} of {frames} sampled frames with camera clearance < near-plane corner {nearCorner:0.000} m");
            res.checks.Add($"{(occ == 0 ? "PASS" : "FAIL")} occluded frames (pivot -> camera blocked): {occ} of {frames}");
            res.checks.Add($"{(los == 0 ? "PASS" : "INFO")} frames with mannequin visible but chest and head line of sight blocked: {los} of {frames}");
            res.passed = blocked30 == 0 && routeOk && clip == 0 && occ == 0;
            File.WriteAllText(Path.Combine(outDir, "s5a_probe_result.json"), JsonUtility.ToJson(res, true));
            File.WriteAllText(Path.Combine(outDir, "s5a_probe_telemetry.csv"), csv.ToString());
            Debug.Log($"S5APROBE_DONE passed={res.passed} frames={frames} clip={clip} occluded={occ} sweepsBlocked={blocked30} streetBlocked={streetBlocked} s5aBlocked={cl30} route={routeOk} shots={shots.Count}");
#if UNITY_EDITOR
            UnityEditor.EditorApplication.Exit(res.passed ? 0 : 2);
#endif
        }
    }
}
