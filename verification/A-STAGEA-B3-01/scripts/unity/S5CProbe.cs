// A-STAGEA-B3-01 Batch 5C (Final Stage A) probe. Copied ONLY into the disposable Unity copy (Assets/StageA5C01/); never added to the repository project.
// Revision 1 (Owner Play Mode, 2026-12-12): A01-A03 removed (their street stretches, doors, A01 counter stand, A01 rear-door yaw sweep and
// shots P01-P03 dropped; route stretch past the former A01 kept as a west-slope regression); P08 renamed; P09 = rebuilt F02 floor-1 balcony.
// Derived from the A-STAGEA-B2-01 Batch 5B probe (same metrics and helpers); paths from data/probe_paths_5c.json (scripts/probe_paths_5c.py).
// Starts only with -s5cProbe <outDir> (FavelaR7StageAFinalVerify.Probe opens FavelaCompositionV2IntegratedR7_StageAFinal.unity and enters Play Mode).
//   1. OverlapCapsule sweeps every 0.10 m (r 0.30 and r 0.32; walking surface + 0.30 m step allowance up to 1.80 m) along Rua Principal (P: A01, A04)
//      and Rua da Volta (S1: A02, A03, A05): centre line and 0.40 m toward the kiosk; every 5C door spur; the A01 / A05 counter stands; the
//      PlayableSelfTestCompV2R1 route stretches past A01 (x 21.45) and A05; 0.476 m in front of every street-edge curb run (19 host groups).
//   2. Scripted CharacterController walks along those paths, up every 5C door spur and back, onto every curb run from the street (step-on);
//      yaw sweeps on the route beside A01 and A05, at the A01 rear staff door, the A05 side door and under the A04 cable.
//   3. 8 JPEG captures, 1280x720, with the 1.80 m mannequin at fixed poses.
using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using UnityEngine;
using UnityEngine.Rendering;

namespace Favela.S5CProbe
{
    public static class S5CProbeBootstrap
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Init()
        {
            var args = Environment.GetCommandLineArgs();
            int i = Array.IndexOf(args, "-s5cProbe");
            if (i < 0 || i + 1 >= args.Length) return;
            var pc = UnityEngine.Object.FindFirstObjectByType<PlayableController>();
            if (pc == null) { Debug.LogError("S5CPROBE no PlayableController"); return; }
            new GameObject("S5CProbe").AddComponent<S5CProbe>().Begin(pc, args[i + 1]);
        }
    }

    [DefaultExecutionOrder(32000)]   // after HybridCameraV2.LateUpdate
    public class S5CProbe : MonoBehaviour
    {
        static Vector3 B(float x, float y, float z) => new Vector3(-x, z, -y);
        static float YawB(float bx, float by) => Mathf.Atan2(-bx, -by) * Mathf.Rad2Deg;
        static Vector2 BXY(Vector3 u) => new Vector2(-u.x, -u.z);
        static readonly CultureInfo I = CultureInfo.InvariantCulture;

        // ---- generated from data/probe_paths_5c.json (street stretch side: +1 = kiosk right of the listed walking direction)
        static readonly (string n, (float x, float y)[] p, int side)[] Streets = {
            ("P_A04", new[] { (38.54f, 10.12f), (39.06f, 10.03f), (39.57f, 9.94f), (40.07f, 9.84f), (40.57f, 9.74f), (41.06f, 9.64f), (41.55f, 9.54f), (42.04f, 9.45f), (42.52f, 9.37f), (43.01f, 9.30f), (43.50f, 9.24f), (44.00f, 9.20f), (44.50f, 9.17f), (45.01f, 9.15f), (45.51f, 9.13f), (46.02f, 9.13f), (46.53f, 9.13f), (47.03f, 9.14f), (47.54f, 9.16f), (48.04f, 9.19f), (48.54f, 9.22f), (49.03f, 9.27f), (49.52f, 9.33f), (50.00f, 9.40f), (50.52f, 9.50f), (51.04f, 9.64f), (51.56f, 9.81f), (52.08f, 9.99f), (52.59f, 10.18f) }, 1),
            ("S1_A05", new[] { (54.29f, 23.38f), (54.50f, 22.91f), (54.69f, 22.44f), (54.85f, 21.97f), (55.00f, 21.50f), (55.13f, 20.99f), (55.22f, 20.46f), (55.28f, 19.94f), (55.31f, 19.40f), (55.32f, 18.87f), (55.32f, 18.34f), (55.31f, 17.81f), (55.30f, 17.30f), (55.29f, 16.78f), (55.29f, 16.29f), (55.30f, 15.80f), (55.33f, 15.20f), (55.36f, 14.58f), (55.38f, 13.96f), (55.41f, 13.34f), (55.43f, 12.75f), (55.45f, 12.21f), (55.47f, 11.73f), (55.49f, 11.32f), (55.50f, 11.00f) }, 1),
        };
        static readonly (string n, (float x, float y)[] p)[] Doors = {
            ("A04_front_roll", new[] { (46.18f, 9.04f), (46.07f, 7.84f), (45.97f, 6.80f) }),
            ("A04_front_door80", new[] { (44.59f, 9.19f), (44.48f, 7.99f), (44.38f, 6.95f) }),
            ("A05_left_door80", new[] { (50.62f, 11.02f), (50.59f, 12.22f), (50.56f, 13.27f) }),
        };
        static readonly (string n, (float x, float y)[] p)[] Counters = {
            ("A05", new[] { (54.21f, 15.22f), (53.21f, 15.19f) }),
        };
        static readonly (string n, (float x, float y)[] p)[] Routes = {
            ("route_A01", new[] { (23.40f, 16.30f), (22.60f, 16.30f), (21.45f, 16.00f), (21.45f, 13.50f), (21.50f, 10.60f), (34.00f, 10.40f) }),
            ("route_A05", new[] { (47.20f, 10.90f), (48.50f, 11.00f), (53.60f, 12.60f), (53.90f, 16.00f), (53.90f, 18.20f), (52.00f, 18.20f), (49.60f, 18.20f), (48.00f, 18.20f) }),
        };
        static readonly (string n, (float x, float y)[] p)[] Curbs = {
            ("D01_run0", new[] { (27.23f, 58.86f), (27.08f, 58.40f), (26.93f, 57.94f), (26.78f, 57.49f), (26.64f, 57.03f) }),
            ("D01_run1", new[] { (26.15f, 55.53f), (25.97f, 54.97f) }),
            ("D02_run0", new[] { (25.70f, 54.13f), (25.54f, 53.63f), (25.38f, 53.13f) }),
            ("D02_run1", new[] { (24.49f, 50.39f), (24.35f, 49.96f), (24.22f, 49.54f), (24.08f, 49.12f), (23.94f, 48.69f) }),
            ("D03_run0", new[] { (32.71f, 37.47f), (33.18f, 37.61f), (33.64f, 37.75f), (34.11f, 37.89f), (34.58f, 38.03f), (35.04f, 38.17f) }),
            ("D03_run1", new[] { (36.55f, 38.63f), (37.05f, 38.78f), (37.54f, 38.93f), (38.04f, 39.08f) }),
            ("D04_run0", new[] { (24.50f, 44.87f), (24.69f, 44.43f), (24.88f, 44.00f), (25.07f, 43.56f), (25.25f, 43.12f), (25.44f, 42.69f) }),
            ("D04_run1", new[] { (26.07f, 41.24f), (26.26f, 40.79f), (26.46f, 40.34f), (26.65f, 39.90f), (26.84f, 39.45f), (27.04f, 39.01f) }),
            ("B01_run0", new[] { (0.85f, 18.49f), (1.36f, 18.31f), (1.86f, 18.13f), (2.36f, 17.96f), (2.87f, 17.78f) }),
            ("B01_run1", new[] { (4.36f, 17.26f), (5.02f, 17.03f) }),
            ("B02_run0", new[] { (5.16f, 16.66f), (5.60f, 16.51f), (6.03f, 16.35f), (6.47f, 16.20f) }),
            ("B02_run1", new[] { (7.96f, 15.68f), (8.54f, 15.48f) }),
            ("B03_run0", new[] { (7.86f, 6.58f), (7.43f, 6.57f) }),
            ("B04_run0", new[] { (7.17f, 6.58f), (6.69f, 6.57f), (6.21f, 6.57f), (5.74f, 6.57f), (5.26f, 6.56f), (4.79f, 6.56f) }),
            ("B04_run1", new[] { (3.21f, 6.55f), (2.69f, 6.54f), (2.17f, 6.54f), (1.65f, 6.54f) }),
            ("D05_run0", new[] { (40.27f, 50.29f), (40.39f, 50.78f), (40.51f, 51.26f), (40.62f, 51.74f), (40.74f, 52.22f), (40.86f, 52.71f), (40.98f, 53.19f), (41.09f, 53.67f) }),
            ("D06_run0", new[] { (41.44f, 53.86f), (41.55f, 54.31f), (41.67f, 54.77f), (41.78f, 55.23f), (41.89f, 55.69f), (42.00f, 56.15f), (42.11f, 56.61f) }),
            ("C01_run0", new[] { (1.24f, 46.55f), (1.61f, 46.18f), (1.97f, 45.82f), (2.34f, 45.46f) }),
            ("C01_run1", new[] { (3.47f, 44.35f), (3.81f, 44.01f), (4.16f, 43.67f), (4.51f, 43.32f), (4.85f, 42.98f), (5.20f, 42.64f) }),
            ("C02_run0", new[] { (8.72f, 37.59f), (8.31f, 37.85f), (7.91f, 38.12f), (7.50f, 38.38f), (7.09f, 38.64f), (6.68f, 38.91f) }),
            ("C02_run1", new[] { (5.36f, 39.77f), (4.92f, 40.05f), (4.49f, 40.33f), (4.05f, 40.61f) }),
            ("C03_run0", new[] { (11.30f, 46.87f), (11.27f, 46.39f), (11.25f, 45.92f), (11.22f, 45.44f) }),
            ("C03_run1", new[] { (11.14f, 43.86f), (11.12f, 43.41f), (11.10f, 42.96f), (11.07f, 42.51f), (11.05f, 42.06f), (11.03f, 41.60f) }),
            ("C04_run0", new[] { (23.11f, 54.02f), (23.03f, 54.53f), (22.94f, 55.04f), (22.85f, 55.55f) }),
            ("C04_run1", new[] { (22.59f, 57.10f), (22.51f, 57.58f), (22.43f, 58.06f), (22.35f, 58.54f), (22.26f, 59.02f), (22.18f, 59.50f) }),
            ("E02_run0", new[] { (51.41f, 54.66f), (51.80f, 54.32f), (52.20f, 53.99f), (52.59f, 53.65f) }),
            ("E02_run1", new[] { (53.79f, 52.63f), (54.19f, 52.29f), (54.58f, 51.96f), (54.98f, 51.62f) }),
            ("E03_run0", new[] { (56.92f, 47.77f), (56.58f, 48.07f), (56.24f, 48.37f), (55.90f, 48.67f), (55.56f, 48.97f), (55.21f, 49.26f) }),
            ("E03_run1", new[] { (54.02f, 50.30f), (53.66f, 50.62f), (53.30f, 50.94f), (52.93f, 51.25f) }),
            ("F01_run1", new[] { (51.76f, 6.41f), (51.64f, 5.93f), (51.52f, 5.45f), (51.41f, 4.98f), (51.29f, 4.50f), (51.17f, 4.03f), (51.05f, 3.55f), (50.94f, 3.08f), (50.82f, 2.60f) }),
            ("F02_run0", new[] { (55.69f, 28.52f), (56.16f, 28.92f) }),
            ("F02_run1", new[] { (57.36f, 29.94f), (57.72f, 30.25f), (58.09f, 30.56f), (58.45f, 30.87f) }),
            ("A05_run0", new[] { (53.13f, 13.77f), (53.11f, 14.24f), (53.10f, 14.72f), (53.09f, 15.19f), (53.08f, 15.66f), (53.06f, 16.14f), (53.05f, 16.61f) }),
        };
        static readonly (string n, (float x, float y)[] p)[] CurbCross = {
            ("D01_run0", new[] { (26.05f, 58.23f), (26.93f, 57.94f) }),
            ("D01_run1", new[] { (25.18f, 55.53f), (26.06f, 55.25f) }),
            ("D02_run0", new[] { (24.66f, 53.91f), (25.54f, 53.63f) }),
            ("D02_run1", new[] { (23.34f, 49.82f), (24.22f, 49.54f) }),
            ("D03_run0", new[] { (34.14f, 36.93f), (33.88f, 37.82f) }),
            ("D03_run1", new[] { (37.56f, 37.97f), (37.30f, 38.85f) }),
            ("D04_run0", new[] { (24.12f, 43.41f), (24.97f, 43.78f) }),
            ("D04_run1", new[] { (25.71f, 39.75f), (26.55f, 40.12f) }),
            ("B01_run0", new[] { (1.55f, 17.26f), (1.86f, 18.13f) }),
            ("B01_run1", new[] { (4.38f, 16.27f), (4.69f, 17.14f) }),
            ("B02_run0", new[] { (5.51f, 15.56f), (5.81f, 16.43f) }),
            ("B02_run1", new[] { (7.94f, 14.71f), (8.25f, 15.58f) }),
            ("B03_run0", new[] { (7.64f, 7.50f), (7.64f, 6.58f) }),
            ("B04_run0", new[] { (5.97f, 7.49f), (5.98f, 6.57f) }),
            ("B04_run1", new[] { (2.42f, 7.47f), (2.43f, 6.54f) }),
            ("D05_run0", new[] { (41.58f, 51.76f), (40.68f, 51.98f) }),
            ("D06_run0", new[] { (42.68f, 55.01f), (41.78f, 55.23f) }),
            ("C01_run0", new[] { (1.14f, 45.34f), (1.79f, 46.00f) }),
            ("C01_run1", new[] { (3.68f, 42.84f), (4.33f, 43.49f) }),
            ("C02_run0", new[] { (8.20f, 39.02f), (7.70f, 38.25f) }),
            ("C02_run1", new[] { (5.21f, 40.96f), (4.70f, 40.19f) }),
            ("C03_run0", new[] { (10.34f, 46.20f), (11.26f, 46.15f) }),
            ("C03_run1", new[] { (10.16f, 42.78f), (11.09f, 42.73f) }),
            ("C04_run0", new[] { (23.89f, 54.94f), (22.98f, 54.78f) }),
            ("C04_run1", new[] { (23.30f, 58.46f), (22.39f, 58.30f) }),
            ("E02_run0", new[] { (51.40f, 53.45f), (52.00f, 54.15f) }),
            ("E02_run1", new[] { (53.79f, 51.42f), (54.39f, 52.12f) }),
            ("E03_run0", new[] { (56.68f, 49.21f), (56.07f, 48.52f) }),
            ("E03_run1", new[] { (54.09f, 51.47f), (53.48f, 50.78f) }),
            ("F01_run1", new[] { (50.39f, 4.73f), (51.29f, 4.50f) }),
            ("F02_run0", new[] { (56.52f, 28.01f), (55.92f, 28.72f) }),
            ("F02_run1", new[] { (58.51f, 29.70f), (57.91f, 30.40f) }),
            ("A05_run0", new[] { (54.01f, 15.21f), (53.09f, 15.19f) }),
        };
        static readonly (string n, float x, float y, float hx, float hy, float pitch)[] Shots = {
            ("P04_A04_rerouted_cable_P", 47.20f, 9.50f, -1.00f, -0.55f, -8.0f),
            ("P05_A05_route_Mercadinho_stair_foot", 54.50f, 10.80f, -1.00f, 0.95f, 4.0f),
            ("P06_street_edge_curb_closeup", 52.12f, 7.87f, -0.24f, -0.97f, 18.0f),
            ("P07_wide_plaza_landmark", 30.50f, 32.30f, 27.50f, 25.70f, 0.0f),
            ("P08_wide_rua_principal_west_slope", 30.50f, 10.95f, -1.00f, 0.25f, 2.0f),
            ("P09_F02_balcony_S6", 58.70f, 28.53f, -2.85f, 0.36f, -14.0f),
        };
        PlayableController pc; CharacterController cc; HybridCamera cam; Camera ucam; Transform target; string outDir;
        PlayerInput cur;
        string phase = "init"; bool sampling;
        readonly StringBuilder csv = new StringBuilder("phase,frame,bx,by,feetZ,camDist,clearance,clip,occluded,occluder,losChest,losHead,bodyHidden\n");
        readonly Dictionary<string, PhaseStats> stats = new Dictionary<string, PhaseStats>();
        readonly List<string> shots = new List<string>();
        readonly List<string> routeLog = new List<string>();
        int frame; bool routeOk = true, curbOk = true; float nearCorner;

        [Serializable] class PhaseStats { public string phase; public int frames, clip, occluded, losBlocked, bodyHidden; public float minClearance = 9f, sumDist, minDist = 99f; public string worstOccluder = ""; }
        [Serializable] class SweepResult { public string path; public float radius; public int samples, blocked, blockedBy5C, blockedByEdge; public string firstBlocked = ""; public string blockers = ""; }
        [Serializable] class Result
        {
            public bool passed; public string scene; public float nearPlaneCornerDistance;
            public List<SweepResult> sweeps = new List<SweepResult>(); public List<PhaseStats> phases = new List<PhaseStats>();
            public List<string> routeLog = new List<string>(); public List<string> captures = new List<string>(); public List<string> setup = new List<string>();
            public List<string> checks = new List<string>(); public List<string> info = new List<string>();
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
                        s.blocked++; if (o.Any(q => q.StartsWith("S5C_"))) s.blockedBy5C++; if (o.Any(q => q.StartsWith("S5C_Edge_"))) s.blockedByEdge++;
                        if (s.firstBlocked == "") s.firstBlocked = $"({x:0.00},{y:0.00}) {string.Join("+", o)}";
                        foreach (var q in o) bl.Add(q);
                    }
                }
            }
            s.blockers = string.Join(",", bl);
            res.sweeps.Add(s);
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
                    if (t > limit) { if (name.StartsWith("curb_")) curbOk = false; else routeOk = false; routeLog.Add($"{name}: STUCK before ({w.x:0.00},{w.y:0.00}) at ({BXY(target.position).x:0.00},{BXY(target.position).y:0.00})"); break; }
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


        void Sweeps()
        {
            foreach (float r in new[] { 0.30f, 0.32f })
            {
                foreach (var st in Streets)
                {
                    Sweep("street_" + st.n + "_centre", st.p, r);
                    Sweep($"street_{st.n}_0.40_toward_kiosk", Offset(st.p, 0.40f * st.side), r);
                }
                foreach (var d in Doors) Sweep("door_" + d.n + "_spur", d.p, r);
                foreach (var d in Counters) Sweep("counter_" + d.n + "_stand", d.p, r);
                foreach (var d in Routes) Sweep(d.n, d.p, r);
                foreach (var d in Curbs) Sweep("curb_" + d.n, d.p, r);
            }
        }

        // ---------------------------------------------------------------- run
        IEnumerator Run()
        {
            yield return Frames(0.5f);
            Sweeps();
            foreach (var c in Counters)
            {
                float g = GroundAt(c.p[1].x, c.p[1].y);
                res.info.Add($"counter {c.n}: walking surface at the stand ({c.p[1].x:0.00},{c.p[1].y:0.00}) = {g:0.000} m (Blender z)");
            }
            // 2. walks: every street stretch end to end, the route stretches, every door spur up and back, counter stands, curb step-on
            foreach (var st in Streets)
            {
                Teleport(st.p[0].x, st.p[0].y, YawB(st.p[1].x - st.p[0].x, st.p[1].y - st.p[0].y)); yield return Frames(1.5f);
                yield return Walk("walk_" + st.n, st.p.Skip(1).ToArray());
            }
            foreach (var d in Routes)
            {
                Teleport(d.p[0].x, d.p[0].y, YawB(d.p[1].x - d.p[0].x, d.p[1].y - d.p[0].y)); yield return Frames(1.5f);
                yield return Walk("walk_" + d.n, d.p.Skip(1).ToArray());
            }
            foreach (var d in Doors.Concat(Counters))
            {
                Teleport(d.p[0].x, d.p[0].y, YawB(d.p[1].x - d.p[0].x, d.p[1].y - d.p[0].y)); yield return Frames(1.5f);
                yield return Walk("walk_" + d.n + "_in_and_back", d.p.Skip(1).Concat(d.p.Reverse().Skip(1)).ToArray());
            }
            foreach (var d in CurbCross)
            {
                Teleport(d.p[0].x, d.p[0].y, YawB(d.p[1].x - d.p[0].x, d.p[1].y - d.p[0].y)); yield return Frames(1.0f);
                yield return Walk("curb_" + d.n + "_step_on", d.p.Skip(1).ToArray());
            }
            yield return YawSweep("yawsweep_route_west_slope_exA01", 21.45f, 14.20f);
            yield return YawSweep("yawsweep_route_A05_front", 53.75f, 14.30f);
            yield return YawSweep("yawsweep_A05_south_staff_door", Doors[2].p[1].x, Doors[2].p[1].y);
            yield return YawSweep("yawsweep_A04_door_under_cable", Doors[1].p[1].x, Doors[1].p[1].y);
            // 3. captures with the 1.80 m mannequin (gameplay camera); poses from data/probe_paths_5c.json "shots"
            foreach (var s in Shots) yield return Shot(s.n, s.x, s.y, s.hx, s.hy, s.pitch);
            Finish();
        }

        void Finish()
        {
            res.phases = stats.Values.Where(s => !s.phase.StartsWith("shot_") && !s.phase.EndsWith("_settle")).ToList();
            foreach (var p in res.phases) p.minClearance = Mathf.Round(p.minClearance * 1000f) / 1000f;
            res.routeLog = routeLog; res.captures = shots;
            var s30 = res.sweeps.Where(s => Mathf.Approximately(s.radius, 0.30f)).ToList();
            var gate = s30.Where(s => !s.path.StartsWith("curb_")).ToList();
            var curb = s30.Where(s => s.path.StartsWith("curb_")).ToList();
            int blocked = gate.Sum(s => s.blocked), samples = gate.Sum(s => s.samples), by5C = gate.Sum(s => s.blockedBy5C);
            // gate = samples blocked by Batch 5C geometry; samples blocked only by unchanged R6 objects (identical meshes and transforms, verify
            // parity) are the R6 baseline and are listed, not gated
            int streetBlocked = gate.Where(s => s.path.StartsWith("street_") || s.path.StartsWith("route_")).Sum(s => s.blockedBy5C);
            int baseline = gate.Sum(s => s.blocked - s.blockedBy5C);
            foreach (var s in s30.Where(s => s.blocked > s.blockedBy5C)) res.info.Add($"R6-baseline blockers (no S5C) on {s.path}: {s.blocked - s.blockedBy5C} samples, first {s.firstBlocked}; {s.blockers}");
            foreach (var s in curb.Where(s => s.blockedBy5C > s.blockedByEdge)) res.info.Add($"5C non-curb geometry on curb path {s.path}: {s.blockedBy5C} samples, first {s.firstBlocked}; {s.blockers}");
            int curbEdge = curb.Sum(s => s.blockedByEdge), curbOther = curb.Sum(s => s.blocked), curbSamples = curb.Sum(s => s.samples);
            int clip = res.phases.Sum(p => p.clip), occ = res.phases.Sum(p => p.occluded), los = res.phases.Sum(p => p.losBlocked), frames = res.phases.Sum(p => p.frames);
            var rA01 = res.phases.Where(p => p.phase.Contains("A01") && (p.phase.Contains("route"))).ToList();
            res.checks.Add($"{(streetBlocked == 0 ? "PASS" : "FAIL")} capsule r0.30 h1.80 free of S5C geometry along Rua Principal / Rua da Volta stretches (centre, 0.40 m toward the kiosks) and the route stretches past A01 / A05: {streetBlocked} samples blocked by S5C");
            res.checks.Add($"{(by5C == 0 ? "PASS" : "FAIL")} capsule r0.30 h1.80 streets + route + door spurs + counter stands: {by5C} samples blocked by S5C geometry; {samples - blocked}/{samples} samples free on {gate.Count} paths ({baseline} blocked only by unchanged R6 objects, see info)");
            res.checks.Add($"{(curbEdge == 0 ? "PASS" : "FAIL")} street-edge curbs never block the capsule: {curbEdge} of {curbSamples} curb-path samples touch S5C_Edge_* ({curbOther} blocked by other geometry, reported in sweeps)");
            res.checks.Add($"{(routeOk ? "PASS" : "FAIL")} scripted walks (streets, route, door spurs, counter stands) reached every waypoint");
            res.checks.Add($"{(curbOk ? "PASS" : "FAIL")} curb step-on walks reached the curb line from the street on all {CurbCross.Length} runs");
            res.checks.Add($"{(clip == 0 ? "PASS" : "FAIL")} wall clipping: {clip} of {frames} sampled frames with camera clearance < near-plane corner {nearCorner:0.000} m");
            res.checks.Add($"{(occ == 0 ? "PASS" : "FAIL")} occluded frames (pivot -> camera blocked): {occ} of {frames}");
            res.checks.Add($"{(los == 0 ? "PASS" : "INFO")} frames with mannequin visible but chest and head line of sight blocked: {los} of {frames}");
            foreach (var p in rA01) res.info.Add($"camera on {p.phase}: {p.frames} frames, min clearance {p.minClearance:0.000} m, min distance {p.minDist:0.00} m, mean distance {(p.frames > 0 ? p.sumDist / p.frames : 0):0.00} m, clip {p.clip}, occluded {p.occluded}");
            res.passed = by5C == 0 && curbEdge == 0 && routeOk && curbOk && clip == 0 && occ == 0;
            File.WriteAllText(Path.Combine(outDir, "s5c_probe_result.json"), JsonUtility.ToJson(res, true));
            File.WriteAllText(Path.Combine(outDir, "s5c_probe_telemetry.csv"), csv.ToString());
            Debug.Log($"S5CPROBE_DONE passed={res.passed} frames={frames} clip={clip} occluded={occ} sweepsBlocked={blocked} streetBlocked={streetBlocked} s5cBlocked={by5C} curbEdgeBlocked={curbEdge} route={routeOk} curb={curbOk} shots={shots.Count}");
#if UNITY_EDITOR
            UnityEditor.EditorApplication.Exit(res.passed ? 0 : 2);
#endif
        }
    }
}
