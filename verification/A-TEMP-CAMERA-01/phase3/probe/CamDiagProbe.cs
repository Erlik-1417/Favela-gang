// A-TEMP-CAMERA-01C (Phase 3) real-environment probe: the Phase 2 probe with 11 IntegratedR2 scenarios (Blender-coordinate spawns snapped
// to the ground, per-scenario open doors) and an exact clearance measure (binary-searched OverlapSphere, valid for non-convex MeshColliders).
// Variants: P3 = fixed production HybridCameraV2 as serialized; A0 = pre-fix HybridCameraV2Baseline (6dd1353 text) swapped in.
// Phase 2 header:
// A-TEMP-CAMERA-01B (Phase 2) regression probe: copy of the Phase 1 probe; the variant-B/C camera swaps are removed and the
// production HybridCameraV2 in Sandbox_Gameplay_CameraR1 is tested as serialized. Telemetry and query replay are unchanged
// (the replayed queries still use plain Physics.SphereCast, so *_self columns show hits the fixed camera now ignores).
// Original Phase 1 header:
// A-TEMP-CAMERA-01 diagnostic probe. Copied ONLY into the disposable Unity project
// (%LOCALAPPDATA%\Temp\favela-camera-diag\FavelaURPTest\Assets\CamDiag\). Never added to the repository's Unity project.
//
// Starts only when Unity is launched with  -camDiagVariant <A|B|C>  [-camDiagOut <dir>].
//   A = production HybridCameraV2, unchanged (baseline / reproduction)
//   B = HybridCameraV2SelfFiltered: verbatim text copy of HybridCameraV2 whose 4 Physics.SphereCast calls skip the target's own colliders
//   C = production HybridCameraV2 with lookAheadTime = 0 (control: isolates the look-ahead pivot)
//
// Every frame (after the camera's LateUpdate, same physics state) the probe re-runs each HybridCameraV2 query with the
// original Physics.SphereCast / Raycast parameters and records the collider it hits, plus the camera's public state and
// private pivot (reflection). It drives the PlayableController through PlayableController.inputOverride.
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Text;
using UnityEngine;
using UnityEngine.Rendering;

namespace Favela.Diag
{
    public static class CamDiagBootstrap
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Init()
        {
            var args = Environment.GetCommandLineArgs();
            int i = Array.IndexOf(args, "-camDiagVariant");
            if (i < 0 || i + 1 >= args.Length) return;
            var pc = UnityEngine.Object.FindFirstObjectByType<PlayableController>();
            if (pc == null) { Debug.LogError("CAMDIAG no PlayableController"); return; }
            int o = Array.IndexOf(args, "-camDiagOut");
            string outDir = o >= 0 && o + 1 < args.Length ? args[o + 1] : Path.Combine(Directory.GetParent(Application.dataPath).FullName, "CamDiag");
            new GameObject("CamDiagProbe").AddComponent<CamDiagProbe>().Begin(pc, args[i + 1], outDir);
        }
    }

    [DefaultExecutionOrder(32000)]   // after HybridCameraV2.LateUpdate
    public class CamDiagProbe : MonoBehaviour
    {
        // ---------------------------------------------------------------- scenario definition
        class Seg { public string name; public Vector2 move; public bool run; public float lookX; public float dur; public float[] shots = new float[0]; }
        class Scenario { public string name; public Vector3 spawn; public float yaw; public bool openDoor; public string[] open = new string[0]; public bool snap; public List<Seg> segs = new List<Seg>(); }

        // Blender (x, y, z) -> Unity (-x, z, -y); Blender heading (bx, by) -> camera yaw
        static Vector3 B(float x, float y, float z) => new Vector3(-x, z, -y);
        static float YawB(float bx, float by) => Mathf.Atan2(-bx, -by) * Mathf.Rad2Deg;
        // Phase 3 scenario in IntegratedR2: spawn given in Blender coordinates; feet snapped to the surface below (zGuess + 1.2 m, 3 m down)
        static Scenario R(string name, float x, float y, float zGuess, float bx, float by, List<Seg> segs, params string[] openDoors) =>
            new Scenario { name = name, spawn = B(x, y, zGuess), yaw = YawB(bx, by), open = openDoors, snap = true, segs = segs };
        static List<Seg> Down() => new List<Seg> { S("idle", 0, 0, false, 0, 2.0f, 1.9f), S("W_walk", 0, 1, false, 0, 2.6f, 0.7f, 1.2f), S("S_back", 0, -1, false, 0, 1.5f), S("idle_yawSweep", 0, 0, false, 0.5f, 2.5f) };

        static Seg S(string n, float x, float y, bool run, float look, float dur, params float[] shots) => new Seg { name = n, move = new Vector2(x, y), run = run, lookX = look, dur = dur, shots = shots };

        static List<Seg> Standard(float k) => new List<Seg>
        {
            S("idle", 0, 0, false, 0, 2.0f, 1.9f),
            S("W_walk", 0, 1, false, 0, 3.0f * k, 0.7f, 1.5f * k),   // 0.7 s = deepest A-variant dip on open ground
            S("W_run", 0, 1, true, 0, 2.0f * k, 1.2f * k),
            S("S_back", 0, -1, false, 0, 2.0f * k),
            S("A_left", -1, 0, false, 0, 1.8f * k),
            S("D_right", 1, 0, false, 0, 1.8f * k),
            S("W_yawSweep", 0, 1, false, 0.5f, 2.5f * k),
            S("idle_yawSweep", 0, 0, false, 0.5f, 2.5f),
        };

        // Phase 3: FavelaCompositionV2IntegratedR2_CameraR1. Coordinates from PlayableSelfTestCompV2R1 (Rua Principal, alley, Mercadinho,
        // roof stair) and from the V10 home route shifted by the home's integration offset (+22, +14, +2.4) (interior rooms and stair).
        List<Scenario> Scenarios() => new List<Scenario>
        {
            R("open_street_rua_principal", 24.0f, 10.5f, 1.0f, 1f, 0f, Standard(1f)),                       // heading east along Rua Principal
            R("doorway_front_outbound", 25.45f, 19.2f, 2.42f, 0f, -1f, Standard(1f), "Door_Front"),          // living room -> front door -> alley
            R("doorway_front_inbound", 25.45f, 16.4f, 2.42f, 0f, 1f, Standard(1f), "Door_Front"),            // alley -> front door -> living room
            R("interior_ground_room", 24.0f, 20.0f, 2.42f, 1f, 0f, Standard(1f)),                            // across the ground-floor room, east
            R("interior_upper_corridor", 29.33f, 20.55f, 5.3f, -1f, 0f, Standard(0.6f)),                      // upstairs hall -> corridor, west
            R("interior_stair_up", 28.96f, 24.4f, 2.42f, 0f, -1f, Standard(0.8f)),                           // home stair foot, climbing toward -y
            R("interior_stair_down", 28.96f, 20.75f, 5.3f, 0f, 1f, Down()),                                  // home stair head, descending toward +y
            R("alley_east", 23.4f, 16.3f, 2.42f, 1f, 0f, Standard(1f)),                                       // 2.2 m alley between facade and retaining wall
            R("mercadinho_se_corner", 47.5f, 11.0f, 0.9f, 1f, 0f, Standard(1f)),                              // along the shop's south wall, round its SE corner
            R("roof_stair_up", 53.9f, 18.2f, 1.2f, -1f, 0f, Standard(1f)),                                    // Mercadinho roof stair, up (west)
            R("roof_stair_down", 48.0f, 18.2f, 3.77f, 1f, 0f, Down()),                                        // roof stair, down (east)
        };

        float Settle = 1.5f;   // -camDiagSettle <s>; Phase 1 used 1.5 s, which does not fully re-converge after a collapsed W segment

        // ---------------------------------------------------------------- state
        PlayableController pc;
        CharacterController cc;
        HybridCamera cam;
        Camera unityCam;
        Transform target;
        string variant, outDir;
        PlayerInput current;
        List<Scenario> scenarios;
        int si = -1, gi = -1;
        float segClock;
        bool settling;
        int frame;
        readonly StringBuilder csv = new StringBuilder();
        readonly List<string> shotsTaken = new List<string>();
        readonly HashSet<string> shotDone = new HashSet<string>();
        readonly Dictionary<string, List<Row>> rows = new Dictionary<string, List<Row>>();
        int snapSeen;
        readonly List<string> snapLines = new List<string>();
        readonly List<string> setupLog = new List<string>();

        public void Begin(PlayableController controller, string v, string dir)
        {
            pc = controller; variant = v; outDir = dir;
            cc = pc.GetComponent<CharacterController>();
            target = pc.transform;
            Directory.CreateDirectory(outDir);
            Time.captureDeltaTime = 1f / 60f;   // deterministic dt
            Application.targetFrameRate = -1;

            var orig = pc.cameraRig as HybridCameraV2;
            if (orig == null) { Debug.LogError("CAMDIAG cameraRig is not HybridCameraV2"); return; }
            setupLog.Add($"scene camera component: {orig.GetType().FullName} target={orig.target?.name} controller={orig.controller?.name}");
            var args = Environment.GetCommandLineArgs();
            int si2 = Array.IndexOf(args, "-camDiagSettle");
            if (si2 >= 0 && si2 + 1 < args.Length) Settle = float.Parse(args[si2 + 1], CultureInfo.InvariantCulture);
            setupLog.Add($"settle per segment: {Settle.ToString(CultureInfo.InvariantCulture)} s");
            if (variant == "A0")
            {
                // pre-fix baseline: HybridCameraV2Baseline = verbatim text of HybridCameraV2.cs at 6dd1353 with only the class renamed,
                // generated by run_phase2.ps1 into the disposable copy. Swapped in with identical serialized values.
                var t = Type.GetType("Favela.HybridCameraV2Baseline, Assembly-CSharp");
                if (t == null) { Debug.LogError("CAMDIAG HybridCameraV2Baseline not compiled"); return; }
                string json = JsonUtility.ToJson(orig);
                orig.enabled = false;
                var nu = (HybridCamera)orig.gameObject.AddComponent(t);
                JsonUtility.FromJsonOverwrite(json, nu);
                nu.controller = orig.controller; nu.target = orig.target;
                pc.cameraRig = nu;
                cam = nu;
                setupLog.Add("variant A0: production HybridCameraV2 disabled; pre-fix HybridCameraV2Baseline (6dd1353 text) added with identical serialized values");
            }
            else
            {
                // variant P2 = fixed production HybridCameraV2 in Sandbox_Gameplay_CameraR1, as serialized
                cam = orig;
                setupLog.Add($"variant {variant}: production HybridCameraV2 as serialized in scene {UnityEngine.SceneManagement.SceneManager.GetActiveScene().path}");
            }
            var self = typeof(HybridCameraV2).GetMethod("CastNoSelf", BindingFlags.NonPublic | BindingFlags.Instance);
            setupLog.Add($"HybridCameraV2.CastNoSelf present: {self != null}");
            var mann = target.Find("PlayerMannequin_180cm");
            if (mann != null)
            {
                var rs = mann.GetComponentsInChildren<Renderer>(true);
                Bounds b = rs[0].bounds; foreach (var rr in rs) b.Encapsulate(rr.bounds);
                setupLog.Add($"mannequin runtime bounds: height={b.size.y:0.0000} soles={(b.min.y - target.position.y):0.0000} renderers={rs.Length} colliders={mann.GetComponentsInChildren<Collider>(true).Length}");
            }
            unityCam = cam.GetComponent<Camera>();
            // inventory of every collider on the player hierarchy (the self-collision candidates)
            foreach (var c in target.GetComponentsInChildren<Collider>(true))
                setupLog.Add($"player collider: {Path(c.transform)} type={c.GetType().Name} layer={c.gameObject.layer} enabled={c.enabled} trigger={c.isTrigger}" +
                             (c is CharacterController ch ? $" height={ch.height} radius={ch.radius} center={ch.center} skin={ch.skinWidth}" : ""));
            foreach (var r in pc.bodyRenderers) if (r != null) setupLog.Add($"body renderer: {Path(r.transform)} hasCollider={r.GetComponent<Collider>() != null}");

            pc.inputOverride = () => current;
            scenarios = Scenarios();
            csv.AppendLine(Header());
            NextScenario();
        }

        static string Path(Transform t) => t.parent == null ? t.name : Path(t.parent) + "/" + t.name;

        void NextScenario()
        {
            si++; gi = -1;
            if (si >= scenarios.Count) { Finish(); return; }
            NextSegment();
        }

        void NextSegment()
        {
            gi++;
            var sc = scenarios[si];
            if (gi >= sc.segs.Count) { NextScenario(); return; }
            // teleport + settle
            foreach (var d in pc.doors) if (d != null) d.SetOpen(sc.openDoor || sc.open.Any(n => d.name.EndsWith(n)), true);
            Vector3 spawn = sc.spawn;
            if (sc.snap)
            {
                // feet on the nearest surface below the spawn guess (player capsule ignored)
                float best = float.MaxValue;
                foreach (var h in Physics.RaycastAll(spawn + Vector3.up * 1.2f, Vector3.down, 3f, ~0, QueryTriggerInteraction.Ignore))
                    if (!IsSelf(h.collider) && h.distance < best) { best = h.distance; spawn.y = h.point.y + 0.03f; }
                if (best == float.MaxValue) setupLog.Add($"WARNING {sc.name}: no ground under spawn");
                else if (gi == 0) setupLog.Add($"{sc.name}: spawn Unity {spawn.ToString("F3")} yaw {sc.yaw:0.0} ground snapped {best - 1.2f:+0.000;-0.000} m from the guess; doors open: {string.Join(",", sc.open)}");
            }
            cc.enabled = false;
            target.SetPositionAndRotation(spawn, Quaternion.Euler(0f, sc.yaw, 0f));
            cc.enabled = true;
            Physics.SyncTransforms();
            pc.ResetMotion();
            cam.yaw = sc.yaw; cam.pitch = 14f;
            current = default;
            settling = true; segClock = 0f;
        }

        void Update()
        {
            if (pc == null || si < 0 || si >= scenarios.Count) return;
            // Update of the probe runs after PlayableController.Update (execution order) -> the input set here applies next frame.
            float dt = Time.deltaTime;
            segClock += dt;
            var seg = scenarios[si].segs[gi];
            if (settling && segClock >= Settle) { settling = false; segClock = 0f; current = new PlayerInput { move = seg.move, run = seg.run, look = new Vector2(seg.lookX, 0f) }; }
            else if (!settling && segClock >= seg.dur) { NextSegment(); }
        }

        // ---------------------------------------------------------------- telemetry
        struct Q { public bool hit; public string name, type; public int layer; public float dist; public bool self; }
        struct Row { public float t, dist, desired, extra, shoulder, open, pivotToCam, fitA, fitP, clear, aheadOff; public bool constrained, fitASelf, fitA0Self, laSelf, shSelf, safeSelf, occl, body, openSelf; public float repExtra, repExtraNS; }

        bool IsSelf(Collider c) => c != null && c.transform.IsChildOf(target);

        Q Make(RaycastHit h) => new Q { hit = true, name = h.collider.name, type = h.collider.GetType().Name, layer = h.collider.gameObject.layer, dist = h.distance, self = IsSelf(h.collider) };

        // exactly the production call: Physics.SphereCast(..., ~0, QueryTriggerInteraction.Ignore)
        Q Cast(Vector3 from, float r, Vector3 dir, float len)
        {
            if (len <= 0.001f || dir.sqrMagnitude < 1e-8f) return default;
            return Physics.SphereCast(from, r, dir.normalized, out var h, len, ~0, QueryTriggerInteraction.Ignore) ? Make(h) : default;
        }
        readonly RaycastHit[] buf = new RaycastHit[32];
        // same sweep, own colliders and initial overlaps skipped (SphereCast semantics)
        bool CastNoSelf(Vector3 from, float r, Vector3 dir, float len, out float dist)
        {
            dist = float.MaxValue;
            int n = Physics.SphereCastNonAlloc(from, r, dir.normalized, buf, len, ~0, QueryTriggerInteraction.Ignore);
            bool f = false;
            for (int i = 0; i < n; i++)
            {
                var h = buf[i];
                if (h.collider == null || IsSelf(h.collider) || (h.distance <= 0f && h.point == Vector3.zero)) continue;
                if (h.distance < dist) { dist = h.distance; f = true; }
            }
            return f;
        }

        float Fv(string n) => Convert.ToSingle(cam.GetType().GetField(n, BindingFlags.Public | BindingFlags.Instance).GetValue(cam));
        object Pv(string n) => cam.GetType().GetProperty(n, BindingFlags.Public | BindingFlags.Instance).GetValue(cam);
        float PrivF(string n) => (float)cam.GetType().GetField(n, BindingFlags.NonPublic | BindingFlags.Instance).GetValue(cam);
        Vector3 Ahead(Vector3 pivot) => (Vector3)cam.GetType().GetMethod("LookAheadPivot", BindingFlags.NonPublic | BindingFlags.Instance).Invoke(cam, new object[] { pivot });

        void LateUpdate()
        {
            if (pc == null || si < 0 || si >= scenarios.Count) return;
            frame++;
            var sc = scenarios[si]; var seg = scenarios[si].segs[gi];
            string phase = settling ? "settle" : "act";

            float r = cam.collisionRadius, pad = cam.collisionPadding, feeler = Fv("feelerExtraRadius");
            float pivotY = PrivF("pivotY");
            Vector3 pivot = new Vector3(target.position.x, pivotY, target.position.z);
            Vector3 ahead = Ahead(pivot);
            float desired = cam.DesiredDistance, distance = cam.Distance;
            float extra = (float)Pv("ExtraPitch"), shoulder = (float)Pv("Shoulder"), fov = (float)Pv("Fov");
            bool constrained = (bool)Pv("Constrained");
            float open = cam.Openness;
            float open01 = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(cam.indoorBelow, cam.outdoorAbove, open));
            float basePitch = cam.pitch + Fv("indoorBasePitchBonus") * (1f - open01);
            float maxPitchHard = Fv("maxPitchHard");
            float pitchNow = Mathf.Clamp(basePitch + extra, 0f, maxPitchHard);
            Quaternion rot = Quaternion.Euler(pitchNow, cam.yaw, 0f);
            Vector3 back = rot * Vector3.back, right = rot * Vector3.right;

            // look-ahead cast (LookAheadPivot line 190)
            Vector3 v = pc.Velocity; v.y = 0f; Vector3 step = v * Fv("lookAheadTime");
            Q la = step.magnitude >= 0.05f ? Cast(pivot, 0.25f, step, step.magnitude) : default;
            // Fit(pivot, back) / Fit(ahead, back) (line 119, Fit line 207)
            Q fitP = Cast(pivot, r + feeler, back, desired + pad);
            Q fitA = Cast(ahead, r + feeler, back, desired + pad);
            float fitPv = fitP.hit ? Mathf.Clamp(fitP.dist - pad, 0f, desired) : desired;
            float fitAv = fitA.hit ? Mathf.Clamp(fitA.dist - pad, 0f, desired) : desired;
            float fitANS = CastNoSelf(ahead, r + feeler, back, desired + pad, out var dNS) ? Mathf.Clamp(dNS - pad, 0f, desired) : desired;

            // pitch search replication (lines 100-110), with and without own colliders
            float comfort = Mathf.Min(Fv("comfortDistance"), desired);
            Q fitA0 = Cast(ahead, r + feeler, Quaternion.Euler(Mathf.Clamp(basePitch, 0f, maxPitchHard), cam.yaw, 0f) * Vector3.back, desired + pad);
            float repExtra = Search(pivot, ahead, basePitch, desired, comfort, r + feeler, pad, false, out bool repFound);
            float repExtraNS = Search(pivot, ahead, basePitch, desired, comfort, r + feeler, pad, true, out bool repFoundNS);

            // shoulder probe at full shoulder (line 129-130)
            float shoulderMax = Mathf.Lerp(Fv("shoulderIndoor"), Fv("shoulderOutdoor"), open01);
            float centre = Mathf.Min(desired, fitPv);
            Vector3 offS = back * Mathf.Max(centre, 0.3f) + right * shoulderMax;
            Q shP = Cast(pivot, r, offS, offS.magnitude + pad);
            Q shA = Cast(ahead, r, offS, offS.magnitude + pad);
            // safety: actual final offset (line 137 / 148)
            Vector3 camPos = cam.transform.position;
            Vector3 offset = camPos - pivot;
            Q safe = Cast(pivot, r, offset, offset.magnitude + pad);

            // openness (HybridCamera.MeasureOpenness)
            Vector3 origin = target.position + Vector3.up;
            int openSelf = 0; float sum = 0f;
            for (int i = 0; i < 8; i++)
            {
                Vector3 dir = Quaternion.Euler(0f, i * 45f, 0f) * Vector3.forward;
                if (Physics.Raycast(origin, dir, out var h, cam.probeRange, ~0, QueryTriggerInteraction.Ignore)) { sum += h.distance / cam.probeRange; if (IsSelf(h.collider)) openSelf++; }
                else sum += 1f;
            }
            bool ceilHit = Physics.Raycast(target.position + Vector3.up * cam.pivotHeight, Vector3.up, out var ch, cam.ceilingRange, ~0, QueryTriggerInteraction.Ignore);
            if (ceilHit && IsSelf(ch.collider)) openSelf++;
            float openNow = sum / 8f * (ceilHit ? ch.distance / cam.ceilingRange : 1f);

            // safety metrics: clearance to non-player geometry, occlusion pivot->camera, framing
            // clearance: largest sphere radius (<= 1 m, 2 mm resolution) around the camera that overlaps no non-player collider.
            // Exact for non-convex MeshColliders too (Phase 1/2 used ClosestPoint, which only matched the sandbox's box colliders).
            float clear = FreeRadius(camPos, 1f);
            string occl = "";
            foreach (var h in Physics.RaycastAll(pivot, (camPos - pivot).normalized, (camPos - pivot).magnitude, ~0, QueryTriggerInteraction.Ignore))
                if (!IsSelf(h.collider)) { occl = h.collider.name; break; }
            Vector3 vp = unityCam.WorldToViewportPoint(target.position + Vector3.up * 1.0f);
            bool body = pc.bodyRenderers.Length > 0 && pc.bodyRenderers[0] != null && pc.bodyRenderers[0].enabled;

            var snap = ((HybridCamera)cam).GetType().GetField("SnapLog").GetValue(cam) as List<string>;
            if (snap != null) while (snapSeen < snap.Count) { snapLines.Add($"{sc.name}/{seg.name}/{phase}: {snap[snapSeen]}"); snapSeen++; }

            var I = CultureInfo.InvariantCulture;
            string F(float x) => x.ToString("0.####", I);
            string QF(Q q) => q.hit ? $"1,{q.name.Replace(',', ';')},{q.type},{q.layer},{F(q.dist)},{(q.self ? 1 : 0)}" : "0,,,,,0";
            csv.Append(variant).Append(',').Append(sc.name).Append(',').Append(seg.name).Append(',').Append(phase).Append(',')
               .Append(frame).Append(',').Append(F(Time.time)).Append(',').Append(F(segClock)).Append(',')
               .Append(F(current.move.x)).Append(',').Append(F(current.move.y)).Append(',').Append(current.run ? 1 : 0).Append(',').Append(F(current.look.x)).Append(',')
               .Append($"{F(target.position.x)},{F(target.position.y)},{F(target.position.z)},{F(v.x)},{F(v.z)},{F(v.magnitude)},{F(cam.yaw)},{F(cam.pitch)},")
               .Append($"{F(pivot.x)},{F(pivot.y)},{F(pivot.z)},{F(ahead.x)},{F(ahead.y)},{F(ahead.z)},{F((ahead - pivot).magnitude)},")
               .Append($"{F(distance)},{F(desired)},{F(extra)},{F(shoulder)},{F(open)},{(constrained ? 1 : 0)},{F(fov)},{F(camPos.x)},{F(camPos.y)},{F(camPos.z)},{F(offset.magnitude)},{(body ? 1 : 0)},{snapLines.Count},")
               .Append(QF(la)).Append(',').Append(QF(fitP)).Append(',').Append(F(fitPv)).Append(',').Append(QF(fitA)).Append(',').Append(F(fitAv)).Append(',').Append(F(fitANS)).Append(',')
               .Append(QF(fitA0)).Append(',').Append($"{F(repExtra)},{(repFound ? 1 : 0)},{F(repExtraNS)},{(repFoundNS ? 1 : 0)},")
               .Append(QF(shP)).Append(',').Append(QF(shA)).Append(',').Append(QF(safe)).Append(',')
               .Append($"{openSelf},{F(openNow)},{F(clear)},{(occl == "" ? 0 : 1)},{occl.Replace(',', ';')},{F(vp.x)},{F(vp.y)},{F(vp.z)}").AppendLine();

            if (!settling)
            {
                string key = sc.name + "|" + seg.name;
                if (!rows.TryGetValue(key, out var list)) rows[key] = list = new List<Row>();
                list.Add(new Row
                {
                    t = segClock, dist = distance, desired = desired, extra = extra, shoulder = shoulder, open = open, pivotToCam = offset.magnitude, fitA = fitAv, fitP = fitPv,
                    clear = clear, aheadOff = (ahead - pivot).magnitude, constrained = constrained, fitASelf = fitA.hit && fitA.self, fitA0Self = fitA0.hit && fitA0.self, laSelf = la.hit && la.self,
                    shSelf = (shA.hit && shA.self) || (shP.hit && shP.self), safeSelf = safe.hit && safe.self, occl = occl != "", body = body, openSelf = openSelf > 0, repExtra = repExtra, repExtraNS = repExtraNS
                });
                foreach (float s in seg.shots)
                {
                    string label = $"{variant}_{sc.name}_{seg.name}_t{s.ToString("0.0", CultureInfo.InvariantCulture)}";
                    if (segClock >= s && shotDone.Add(label)) Shot(label);
                }
            }
        }

        readonly Collider[] freeBuf = new Collider[64];
        bool AnyOther(Vector3 p, float r)
        {
            int n = Physics.OverlapSphereNonAlloc(p, r, freeBuf, ~0, QueryTriggerInteraction.Ignore);
            for (int i = 0; i < n; i++) if (!IsSelf(freeBuf[i])) return true;
            return false;
        }
        float FreeRadius(Vector3 p, float max)
        {
            if (!AnyOther(p, max)) return max;
            float lo = 0f, hi = max;
            for (int i = 0; i < 9; i++) { float mid = 0.5f * (lo + hi); if (AnyOther(p, mid)) hi = mid; else lo = mid; }
            return lo;
        }

        float Search(Vector3 pivot, Vector3 ahead, float basePitch, float desired, float comfort, float rad, float pad, bool noSelf, out bool found)
        {
            float maxExtra = Fv("maxExtraPitch"), stepP = Fv("extraPitchStep"), maxLower = Fv("maxLowerPitch"), maxHard = Fv("maxPitchHard");
            float bestExtra = 0f, bestDist = -1f; found = false;
            for (int k = 0; k <= 2 * Mathf.CeilToInt(maxExtra / stepP) && !found; k++)
            {
                float extra = (k % 2 == 1 ? 1 : -1) * ((k + 1) / 2) * stepP;
                if (k == 0) extra = 0f;
                if (extra > maxExtra || extra < -maxLower) continue;
                float p = Mathf.Clamp(basePitch + extra, 0f, maxHard);
                Vector3 dir = Quaternion.Euler(p, cam.yaw, 0f) * Vector3.back;
                float fit = Mathf.Min(FitQ(pivot, dir, desired, rad, pad, noSelf), FitQ(ahead, dir, desired, rad, pad, noSelf));
                if (fit > bestDist + 0.01f) { bestDist = fit; bestExtra = extra; }
                if (fit >= desired - 0.02f || fit >= comfort) { bestDist = fit; bestExtra = extra; found = true; }
            }
            return bestExtra;
        }

        float FitQ(Vector3 from, Vector3 dir, float want, float rad, float pad, bool noSelf)
        {
            if (noSelf) return CastNoSelf(from, rad, dir, want + pad, out var d) ? Mathf.Clamp(d - pad, 0f, want) : want;
            return Physics.SphereCast(from, rad, dir, out var h, want + pad, ~0, QueryTriggerInteraction.Ignore) ? Mathf.Clamp(h.distance - pad, 0f, want) : want;
        }

        static string Header()
        {
            string Qh(string p) => $"{p}_hit,{p}_name,{p}_type,{p}_layer,{p}_dist,{p}_self";
            return "variant,scenario,segment,phase,frame,t,segT,inX,inY,run,lookX,px,py,pz,vx,vz,speed,yaw,pitch,pivotX,pivotY,pivotZ,aheadX,aheadY,aheadZ,aheadOffset," +
                   "Distance,DesiredDistance,ExtraPitch,Shoulder,Openness,Constrained,Fov,camX,camY,camZ,pivotToCam,bodyVisible,snapCount," +
                   Qh("LA") + "," + Qh("FitP") + ",FitP_fit," + Qh("FitA") + ",FitA_fit,FitA_fitNoSelf," + Qh("FitA0") + ",repBestExtra,repFound,repBestExtraNoSelf,repFoundNoSelf," +
                   Qh("ShP") + "," + Qh("ShA") + "," + Qh("Safe") + ",Open_selfHits,Open_now,clearance,occluded,occluder,viewX,viewY,viewZ";
        }

        void Shot(string label)
        {
            const int w = 1280, h = 720;
            var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 };
            rt.Create();
            for (int pass = 0; pass < 2; pass++)
            {
                var req = new RenderPipeline.StandardRequest { destination = rt };
                if (RenderPipeline.SupportsRenderRequest(unityCam, req)) RenderPipeline.SubmitRenderRequest(unityCam, req);
                else { unityCam.targetTexture = rt; unityCam.Render(); unityCam.targetTexture = null; }
            }
            var prev = RenderTexture.active; RenderTexture.active = rt;
            var tex = new Texture2D(w, h, TextureFormat.RGBA32, false);
            tex.ReadPixels(new Rect(0, 0, w, h), 0, 0); tex.Apply(); RenderTexture.active = prev;
            string dir = System.IO.Path.Combine(outDir, "captures");
            Directory.CreateDirectory(dir);
            File.WriteAllBytes(System.IO.Path.Combine(dir, label + ".png"), tex.EncodeToPNG());
            rt.Release(); Destroy(rt); Destroy(tex);
            shotsTaken.Add(label);
        }

        void Finish()
        {
            var I = CultureInfo.InvariantCulture;
            File.WriteAllText(System.IO.Path.Combine(outDir, $"telemetry_{variant}.csv"), csv.ToString());
            // per segment summary over the act phase; "steady" = last 60% of the segment
            var sb = new StringBuilder();
            sb.AppendLine("variant,scenario,segment,frames,meanDistance,minDistance,steadyMeanDistance,meanDesired,meanPivotToCam,minPivotToCam,meanExtraPitch,maxExtraPitch,meanShoulder,meanOpenness,constrainedPct,fitASelfPct,fitA0SelfPct,lookAheadSelfPct,shoulderSelfPct,safetySelfPct,opennessSelfPct,meanAheadOffset,meanFitA,minClearance,occludedPct,bodyHiddenPct,meanRepExtra,meanRepExtraNoSelf");
            foreach (var kv in rows)
            {
                var l = kv.Value; var parts = kv.Key.Split('|');
                float dur = l.Max(x => x.t);
                var st = l.Where(x => x.t >= 0.4f * dur).ToList(); if (st.Count == 0) st = l;
                string F(float x) => x.ToString("0.###", I);
                float P(Func<Row, bool> f) => 100f * l.Count(f) / l.Count;
                sb.AppendLine(string.Join(",", variant, parts[0], parts[1], l.Count, F(l.Average(x => x.dist)), F(l.Min(x => x.dist)), F(st.Average(x => x.dist)), F(l.Average(x => x.desired)),
                    F(l.Average(x => x.pivotToCam)), F(l.Min(x => x.pivotToCam)), F(l.Average(x => x.extra)), F(l.Max(x => x.extra)), F(l.Average(x => x.shoulder)), F(l.Average(x => x.open)),
                    F(P(x => x.constrained)), F(P(x => x.fitASelf)), F(P(x => x.fitA0Self)), F(P(x => x.laSelf)), F(P(x => x.shSelf)), F(P(x => x.safeSelf)), F(P(x => x.openSelf)),
                    F(l.Average(x => x.aheadOff)), F(l.Average(x => x.fitA)), F(l.Min(x => x.clear)), F(P(x => x.occl)), F(P(x => !x.body)), F(l.Average(x => x.repExtra)), F(l.Average(x => x.repExtraNS))));
            }
            File.WriteAllText(System.IO.Path.Combine(outDir, $"summary_{variant}.csv"), sb.ToString());
            File.WriteAllLines(System.IO.Path.Combine(outDir, $"setup_{variant}.txt"), setupLog.Concat(new[] { "--- SnapLog (first 12, production cap) ---" }).Concat(snapLines).Concat(new[] { "--- captures ---" }).Concat(shotsTaken));
            Debug.Log($"CAMDIAG_DONE variant={variant} frames={frame} shots={shotsTaken.Count} -> {outDir}");
#if UNITY_EDITOR
            UnityEditor.EditorApplication.Exit(0);
#else
            Application.Quit(0);
#endif
            pc = null;
        }
    }
}
