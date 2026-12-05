// A-MKT-INT-01 Mercadinho interior probe. Copied ONLY into the disposable Unity copy (Assets/MktInt01/); never added to the repository project.
// Starts only when Unity runs with  -mktProbe <outDir>  (FavelaR3MktV2Verify.Probe opens FavelaCompositionV2IntegratedR3_MktV2.unity and enters
// Play Mode). Deterministic 1/60 s steps. Production PlayableController + HybridCameraV2 as serialized; input through PlayableController.inputOverride.
//   1. OverlapCapsule sweeps (r 0.30 and r 0.32 = radius + skin, h 1.80, lifted 0.05 m off the floor) every 0.10 m along the shopfront, all aisles,
//      the counter zone (customer side and behind the counter), the stockroom doorway and the stockroom aisle.
//   2. Scripted CharacterController walk through the whole interior (street -> shopfront -> counter -> behind counter -> gondola aisles ->
//      stockroom -> east aisle / coolers / produce -> street), camera yaw eased toward the walking direction, plus three 360 deg yaw sweeps.
//      Per frame: camera clearance (largest free sphere, binary search, non-player colliders), wall clipping (clearance < near-plane corner
//      distance), occlusion pivot -> camera (A-TEMP-CAMERA-01 definition), player line of sight camera -> chest and head, body hidden.
//   3. 1280x720 captures with the 1.80 m mannequin at fixed poses (JPEG q92 to keep evidence lean).
using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using UnityEngine;
using UnityEngine.Rendering;

namespace Favela.MktProbe
{
    public static class MktProbeBootstrap
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Init()
        {
            var args = Environment.GetCommandLineArgs();
            int i = Array.IndexOf(args, "-mktProbe");
            if (i < 0 || i + 1 >= args.Length) return;
            var pc = UnityEngine.Object.FindFirstObjectByType<PlayableController>();
            if (pc == null) { Debug.LogError("MKTPROBE no PlayableController"); return; }
            new GameObject("MktProbe").AddComponent<MktProbe>().Begin(pc, args[i + 1]);
        }
    }

    [DefaultExecutionOrder(32000)]   // after HybridCameraV2.LateUpdate
    public class MktProbe : MonoBehaviour
    {
        static Vector3 B(float x, float y, float z) => new Vector3(-x, z, -y);
        static float YawB(float bx, float by) => Mathf.Atan2(-bx, -by) * Mathf.Rad2Deg;
        static Vector2 BXY(Vector3 u) => new Vector2(-u.x, -u.z);
        const float Floor = 1.05f;
        static readonly CultureInfo I = CultureInfo.InvariantCulture;

        PlayableController pc; CharacterController cc; HybridCamera cam; Camera ucam; Transform target; string outDir;
        PlayerInput cur;
        string phase = "init"; bool sampling;
        readonly StringBuilder csv = new StringBuilder("phase,frame,bx,by,feetZ,camDist,clearance,clip,occluded,occluder,losChest,losHead,bodyHidden,inside\n");
        readonly Dictionary<string, PhaseStats> stats = new Dictionary<string, PhaseStats>();
        readonly List<string> log = new List<string>();
        readonly List<object> sweeps = new List<object>();
        readonly List<string> shots = new List<string>();
        readonly List<string> routeLog = new List<string>();
        int frame; bool routeOk = true; float nearCorner;

        [Serializable] class PhaseStats { public string phase; public int frames, clip, occluded, losBlocked, bodyHidden; public float minClearance = 9f, sumDist, minDist = 99f; public string worstOccluder = ""; }
        [Serializable] class SweepResult { public string path; public float radius; public int samples, blocked; public string firstBlocked = ""; public string blockers = ""; }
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
            StartCoroutine(Run());
        }

        bool IsSelf(Collider c) => c != null && c.transform.IsChildOf(target);
        readonly Collider[] buf = new Collider[64];
        string Others(Vector3 a, Vector3 b, float r)
        {
            int n = Physics.OverlapCapsuleNonAlloc(a, b, r, buf, ~0, QueryTriggerInteraction.Ignore);
            var names = new List<string>();
            for (int i = 0; i < n; i++) if (!IsSelf(buf[i])) names.Add(buf[i].name);
            return string.Join("+", names.Distinct());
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
        float GroundAt(float bx, float by)
        {
            float best = float.MaxValue, y = Floor;
            foreach (var h in Physics.RaycastAll(B(bx, by, Floor + 1.0f), Vector3.down, 2.5f, ~0, QueryTriggerInteraction.Ignore))
                if (!IsSelf(h.collider) && h.distance < best) { best = h.distance; y = h.point.y; }
            return y;
        }

        // ---------------------------------------------------------------- 1. capsule sweeps
        void Sweep(string name, (float x, float y) a, (float x, float y) b, float r)
        {
            var s = new SweepResult { path = $"{name} ({a.x:0.00},{a.y:0.00})->({b.x:0.00},{b.y:0.00})", radius = r };
            float len = Mathf.Sqrt((b.x - a.x) * (b.x - a.x) + (b.y - a.y) * (b.y - a.y));
            int n = Mathf.Max(1, Mathf.RoundToInt(len / 0.10f));
            var bl = new HashSet<string>();
            for (int i = 0; i <= n; i++)
            {
                float t = i / (float)n, x = Mathf.Lerp(a.x, b.x, t), y = Mathf.Lerp(a.y, b.y, t);
                float g = GroundAt(x, y) + 0.05f;
                var p = B(x, y, 0f);
                string o = Others(new Vector3(p.x, g + 0.30f, p.z), new Vector3(p.x, g + 1.50f, p.z), r);
                s.samples++;
                if (o != "") { s.blocked++; if (s.firstBlocked == "") s.firstBlocked = $"({x:0.00},{y:0.00}) {o}"; foreach (var q in o.Split('+')) bl.Add(q); }
            }
            s.blockers = string.Join(",", bl);
            res.sweeps.Add(s);
        }

        void Sweeps()
        {
            foreach (float r in new[] { 0.30f, 0.32f })
            {
                Sweep("shopfront_x40.75-45.05", (40.75f, 12.55f), (45.05f, 12.55f), r);
                Sweep("shopfront_inner_x40.75-45.05", (40.75f, 12.95f), (45.05f, 12.95f), r);
                Sweep("south_aisle", (41.95f, 13.40f), (46.30f, 13.40f), r);
                Sweep("counter_customer_aisle", (42.27f, 13.20f), (42.27f, 17.10f), r);
                Sweep("behind_counter_aisle", (40.50f, 15.45f), (40.50f, 17.10f), r);
                Sweep("behind_counter_entry", (40.50f, 16.90f), (42.27f, 16.90f), r);
                Sweep("central_aisle_to_doorway", (44.35f, 12.60f), (44.35f, 17.10f), r);
                Sweep("doorway_into_stockroom", (44.65f, 16.90f), (44.65f, 18.70f), r);
                Sweep("stockroom_aisle", (41.10f, 18.45f), (47.40f, 18.45f), r);
                Sweep("north_aisle", (41.95f, 16.80f), (47.30f, 16.80f), r);
                Sweep("east_aisle_coolers", (46.85f, 14.10f), (46.85f, 17.10f), r);
                Sweep("produce_front", (46.05f, 14.00f), (47.40f, 14.00f), r);   // interior SE corner (stand moved outside in Revision 1)
                Sweep("street_frontage_past_produce_stand", (44.00f, 11.25f), (48.60f, 11.25f), r);   // Revision 1: stand front y 11.70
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
        bool Inside() { var b = BXY(target.position); return b.x > 39.8f && b.x < 48.7f && b.y > 12.7f && b.y < 19.7f; }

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
            File.WriteAllBytes(Path.Combine(outDir, "captures", label + ".jpg"), tex.EncodeToJPG(92));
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
               .Append(hidden ? 1 : 0).Append(',').Append(Inside() ? 1 : 0).Append('\n');
        }

        // ---------------------------------------------------------------- run
        IEnumerator Run()
        {
            yield return Frames(0.5f);
            Sweeps();
            // 2. walk: street -> shopfront -> counter front -> behind the counter -> gondola aisles -> stockroom -> east side -> street
            Teleport(42.9f, 10.4f, YawB(0f, 1f)); yield return Frames(1.5f);
            yield return Walk("walk_street_to_counter", new[] { (42.9f, 12.4f), (42.9f, 13.3f), (42.27f, 13.9f), (42.27f, 16.8f) });
            yield return Walk("walk_behind_counter", new[] { (41.0f, 16.95f), (40.5f, 16.8f), (40.5f, 15.5f), (40.5f, 16.8f), (41.6f, 16.95f) });
            yield return Walk("walk_gondola_aisles", new[] { (42.27f, 16.8f), (42.27f, 13.4f), (44.35f, 13.4f), (44.35f, 16.8f) });
            yield return Walk("walk_into_stockroom", new[] { (44.65f, 17.1f), (44.65f, 18.45f), (41.2f, 18.45f), (47.3f, 18.45f), (44.65f, 18.45f), (44.65f, 16.9f) });
            yield return Walk("walk_coolers_produce", new[] { (46.85f, 16.8f), (46.85f, 14.2f), (47.4f, 14.0f), (46.0f, 14.0f), (45.9f, 13.3f) });
            yield return Walk("walk_out_to_street", new[] { (43.6f, 13.0f), (42.9f, 12.4f), (42.9f, 10.5f) });
            yield return Walk("walk_street_past_produce_stand", new[] { (44.5f, 11.1f), (48.0f, 11.1f), (44.5f, 11.1f) });   // Revision 1
            yield return YawSweep("yawsweep_counter_aisle", 42.27f, 15.0f);
            yield return YawSweep("yawsweep_central_aisle", 44.35f, 15.1f);
            yield return YawSweep("yawsweep_stockroom", 44.65f, 18.45f);
            // 3. captures with the 1.80 m mannequin (gameplay camera)
            yield return Shot("U01_street_view_looking_in", 42.9f, 10.3f, 0f, 1f, 10f);
            yield return Shot("U02_entrance_overview", 43.5f, 12.95f, 0f, 1f);
            yield return Shot("U03_checkout_counter", 42.35f, 15.2f, -1f, -0.15f);
            yield return Shot("U04_gondola_aisles", 44.35f, 13.3f, 0f, 1f);
            yield return Shot("U05_coolers_produce", 46.4f, 13.95f, 1f, 0.25f);   // east aisle south end; Revision 1: SE corner now open, coolers in view
            yield return Shot("U06_stockroom_entry", 44.65f, 16.6f, 0f, 1f);
            yield return Shot("U07_stockroom_aisle", 45.6f, 18.45f, -1f, 0f);
            yield return Shot("U01b_street_oblique_coolers", 40.6f, 9.9f, 0.79f, 0.61f, 8f);   // west half of Rua Principal, sight line through the shopfront to the east-wall coolers
            yield return Shot("U08_frontage_produce_stand", 47.7f, 10.9f, -0.55f, 1f, 12f);   // Revision 1: produce stand on the frontage
            Finish();
        }

        void Finish()
        {
            res.phases = stats.Values.Where(s => !s.phase.StartsWith("shot_") && !s.phase.EndsWith("_settle")).ToList();
            foreach (var p in res.phases) p.minClearance = Mathf.Round(p.minClearance * 1000f) / 1000f;
            res.routeLog = routeLog; res.captures = shots;
            int sweepBlocked30 = res.sweeps.Where(s => Mathf.Approximately(s.radius, 0.30f)).Sum(s => s.blocked);
            int samples30 = res.sweeps.Where(s => Mathf.Approximately(s.radius, 0.30f)).Sum(s => s.samples);
            int clip = res.phases.Sum(p => p.clip), occ = res.phases.Sum(p => p.occluded), los = res.phases.Sum(p => p.losBlocked), frames = res.phases.Sum(p => p.frames);
            res.checks.Add($"{(sweepBlocked30 == 0 ? "PASS" : "FAIL")} capsule r0.30 h1.80 sweeps: {samples30 - sweepBlocked30}/{samples30} samples free on {res.sweeps.Count / 2} paths");
            res.checks.Add($"{(routeOk ? "PASS" : "FAIL")} scripted interior walk reached every waypoint ({routeLog.Count} segments)");
            res.checks.Add($"{(clip == 0 ? "PASS" : "FAIL")} wall clipping: {clip} of {frames} sampled frames with camera clearance < near-plane corner {nearCorner:0.000} m");
            res.checks.Add($"{(occ == 0 ? "PASS" : "FAIL")} occluded frames (pivot -> camera blocked): {occ} of {frames}");
            res.checks.Add($"{(los == 0 ? "PASS" : "INFO")} frames with mannequin visible but chest and head line of sight blocked: {los} of {frames}");
            res.passed = sweepBlocked30 == 0 && routeOk && clip == 0 && occ == 0;
            File.WriteAllText(Path.Combine(outDir, "mkt_probe_result.json"), JsonUtility.ToJson(res, true));
            File.WriteAllText(Path.Combine(outDir, "mkt_probe_telemetry.csv"), csv.ToString());
            Debug.Log($"MKTPROBE_DONE passed={res.passed} frames={frames} clip={clip} occluded={occ} sweepsBlocked={sweepBlocked30} route={routeOk} shots={shots.Count}");
#if UNITY_EDITOR
            UnityEditor.EditorApplication.Exit(res.passed ? 0 : 2);
#endif
        }
    }
}
