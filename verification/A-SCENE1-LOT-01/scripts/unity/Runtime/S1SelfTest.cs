#if UNITY_EDITOR
using System; using System.Collections; using System.Collections.Generic; using System.IO; using System.Linq; using System.Text; using Favela; using UnityEngine; using UnityEngine.Rendering;
namespace Scene1Mockup
{
    /// <summary>Remembers what the CharacterController ran into sideways.</summary>
    public class S1HitLog : MonoBehaviour
    {
        public readonly Dictionary<string, int> hits = new Dictionary<string, int>();
        void OnControllerColliderHit(ControllerColliderHit h) { if (Mathf.Abs(h.normal.y) > .7f || Vector3.Dot(h.moveDirection, h.normal) > -.05f) return; hits.TryGetValue(h.collider.name, out int n); hits[h.collider.name] = n + 1; }
    }
    /// <summary>Scripted Play Mode run through the real PlayableController. Only starts with -s1SelfTest aa|walk|stoop|walls|wedge|low|stairs|up|lot|views|cost|shaders (comma separated) on the command line.</summary>
    [DefaultExecutionOrder(500)]
    public class S1SelfTest : MonoBehaviour
    {
        static string Arg(string n) { var a = Environment.GetCommandLineArgs(); int i = Array.IndexOf(a, n); return i >= 0 && i + 1 < a.Length ? a[i + 1] : null; }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)] static void Boot() { if (Arg("-s1SelfTest") != null) new GameObject("S1SelfTest").AddComponent<S1SelfTest>(); }
        S1HitLog hit; S1Mockup m; S1RouteLimit lim; PlayableController pc; Camera cam; PlayerInput input; StringBuilder o = new StringBuilder(); int errors, searchErrs; List<string> errs = new List<string>(); string outDir; bool ok = true;
        void Log(string s) { o.AppendLine(s); Debug.Log("S1T " + s); }
        void Verdict(string s, bool pass) { ok &= pass; Log((pass ? "PASS " : "FAIL ") + s); }
        Vector3 Bp => S1Data.B(pc.transform.position);
        void Start()
        {
            Application.runInBackground = true;   // the run must not stop while another window is in front
            System.Globalization.CultureInfo.CurrentCulture = System.Globalization.CultureInfo.InvariantCulture;
            Application.logMessageReceived += (c, st, t) => { if (t == LogType.Error || t == LogType.Exception || t == LogType.Assert) { if (st.Contains("UnityEditor.Search.")) { searchErrs++; return; } errors++; if (errs.Count < 10) errs.Add(c); if (t == LogType.Exception && st.Contains("S1SelfTest")) { Debug.Log("S1TEST_FAIL exception in the test itself: " + c); UnityEditor.EditorApplication.Exit(3); } } };
            m = FindFirstObjectByType<S1Mockup>(); lim = m.GetComponent<S1RouteLimit>(); pc = m.player; hit = pc.gameObject.AddComponent<S1HitLog>(); cam = m.rig.GetComponent<Camera>(); outDir = Arg("-s1Out"); Directory.CreateDirectory(outDir + "/captures"); Time.captureDeltaTime = 1f / 60; QualitySettings.vSyncCount = 0; pc.inputOverride = () => input; StartCoroutine(All());
        }
        IEnumerator All()
        {
            string what = Arg("-s1SelfTest"); UnityEditor.ShaderUtil.allowAsyncCompilation = false; yield return null; yield return null;
            var s = Bp; if (Arg("-s1NoUpProbe") != null) foreach (var q in FindObjectsByType<ReflectionProbe>(FindObjectsSortMode.None).Where(q => q.name.StartsWith("S1_LaneUp_ReflectionProbe"))) { q.enabled = false; Log("probe switched off: " + q.name); }
            if (Arg("-s1NoLotProbe") != null) foreach (var q in FindObjectsByType<ReflectionProbe>(FindObjectsSortMode.None).Where(q => q.name == "S1_Lot_ReflectionProbe" || q.name == "S1_Shop_ReflectionProbe")) { q.enabled = false; Log("probe switched off for this run: " + q.name); }
            if (Arg("-s1NoLamp") != null) foreach (var q in FindObjectsByType<Light>(FindObjectsSortMode.None).Where(q => q.name == "S1_mkt_Light")) { q.enabled = false; Log("light switched off for this run: " + q.name); }
            if (Arg("-s1NoLowProbe") != null) foreach (var q in FindObjectsByType<ReflectionProbe>(FindObjectsSortMode.None).Where(q => q.name == "S1_LaneLow_ReflectionProbe")) { q.enabled = false; Log("probe switched off: " + q.name); }
            Log($"start pose ({s.x:0.00},{s.y:0.00},{s.z:0.00}) yaw {m.rig.yaw:0} preset {m.Preset} gate open {m.GateOpen}");
            foreach (var (k, f) in new (string, Func<IEnumerator>)[] { ("aa", AntiAliasing), ("walk", Walks), ("stoop", Stoop), ("walls", LaneWalls), ("wedge", Wedge), ("low", LowWalls), ("stairs", Stairs), ("up", UpWalls), ("lot", LotWalls), ("views", Views), ("cost", Cost), ("shaders", ShaderCost) })
            {
                if (!what.Split(',').Contains(k)) continue; m.SetLater(false); m.SetGate(false); m.SetPreset(1); m.ResetPlayer(); yield return Settle(5); float t0 = Time.realtimeSinceStartup; int e0 = errors; yield return f(); Verdict($"Console errors during this part: {errors - e0}", errors == e0); Debug.Log($"S1T part {k} took {Time.realtimeSinceStartup - t0:0} s real time"); File.WriteAllText($"{outDir}/data/play_{k}{(Arg("-s1Tag").EndsWith("baseline") ? "_baseline" : "")}.txt", o.ToString()); o.Clear();
            }
            Verdict($"Console errors during Play Mode: {errors} {string.Join(" | ", errs)} (not counted: {searchErrs} known Editor exception from UnityEditor.Search startup indexing)", errors == 0);
            File.WriteAllText($"{outDir}/data/play_console{Arg("-s1Tag")}.txt", o.ToString()); Debug.Log(ok ? "S1TEST_OK" : "S1TEST_FAIL"); UnityEditor.EditorApplication.Exit(ok ? 0 : 1);
        }
        /// <summary>The camera rig only matters for the camera: without a picture it is switched off, which makes the long runs faster.</summary>
        void Update() { if (cam != null && !cam.enabled && m.rig.enabled) m.rig.enabled = false; }
        static bool Crossed(Vector2 p, Vector2 q, Vector2 a, Vector2 b) { Vector2 d = b - a, n = new Vector2(-d.y, d.x); float s0 = Vector2.Dot(p - a, n), s1 = Vector2.Dot(q - a, n); if (s0 * s1 > 0 || s0 == s1) return false; float t = Vector2.Dot(Vector2.Lerp(p, q, s0 / (s0 - s1)) - a, d) / d.sqrMagnitude; return t > -.02f && t < 1.02f; }
        void Aim(Vector2 d) { m.rig.yaw = Mathf.Atan2(-d.x, -d.y) * Mathf.Rad2Deg; }
        struct WalkResult { public bool done; public float dist, time, stuck, maxStep, maxDz; public int corr; public Vector3 end, jump; }
        WalkResult wr; List<string> rec; float recNext; List<(float s, Vector3 p, float dist, bool con)> recs;
        IEnumerator Follow(List<Vector3> pts, bool run, float limit)
        {
            var r = new WalkResult(); int c0 = lim.Corrections; var prev = Bp; float speed = run ? m.BaseRun : m.BaseWalk;
            for (int i = 0; i < pts.Count; i++)
            {
                float best = 1e9f, since = 0;
                while (true)
                {
                    Vector2 d = (Vector2)pts[i] - (Vector2)Bp; if (d.magnitude < 0.08f) break;
                    if (d.magnitude < best - 0.02f) { best = d.magnitude; since = 0; } else since += Time.deltaTime; r.stuck = Mathf.Max(r.stuck, since);
                    if (since > limit) { r.end = Bp; r.corr = lim.Corrections - c0; wr = r; input = default; yield break; }
                    Aim(d); input = new PlayerInput { move = Vector2.up, run = run }; yield return null;
                    var b = Bp; float h = ((Vector2)(b - prev)).magnitude; r.dist += h; r.time += Time.deltaTime; r.maxStep = Mathf.Max(r.maxStep, h - speed * Time.deltaTime); if (Mathf.Abs(b.z - prev.z) > r.maxDz) { r.maxDz = Mathf.Abs(b.z - prev.z); r.jump = b; } prev = b;
                    if (recs != null && r.dist >= recNext) { recNext += .5f; pendingRec = true; recS = r.dist; }
                }
            }
            input = default; r.done = true; r.end = Bp; r.corr = lim.Corrections - c0; wr = r;
        }
        void Report(string n, bool lengthCheck = false)
        {
            Verdict($"{n}: {(wr.done ? "arrived" : "STOPPED")} at ({wr.end.x:0.00},{wr.end.y:0.00},{wr.end.z:0.00}), {wr.dist:0.0} m, {wr.time:0.0} s, longest without progress {wr.stuck:0.00} s, largest frame move above speed {wr.maxStep:0.000} m, largest frame height change {wr.maxDz:0.000} m{(wr.maxDz > .1f ? $" at ({wr.jump.x:0.00},{wr.jump.y:0.00},{wr.jump.z:0.00})" : "")}, limiter corrections {wr.corr}", wr.done && wr.stuck <= 2 && wr.maxStep < .05f && wr.maxDz < .35f);
            if (lengthCheck) Verdict($"  length {wr.dist:0.0} m within 74 +- 3", Mathf.Abs(wr.dist - 74) <= 3);
        }
        bool pendingRec; float recS;
        void LateUpdate() { watch?.Invoke(); camTrack?.Invoke(m.rig.Distance); if (!pendingRec || recs == null) return; pendingRec = false; var v2 = (HybridCameraV2)m.rig; recs.Add((recS, Bp, m.rig.Distance, v2.Constrained)); rec.Add(string.Format(System.Globalization.CultureInfo.InvariantCulture, "{0:0.0},{1:0.00},{2:0.00},{3:0.00},{4:0.00},{5:0.00},{6},{7:0}", recS, Bp.x, Bp.y, Bp.z, m.rig.Distance, (cam.transform.position - pc.transform.position - Vector3.up * m.rig.pivotHeight).magnitude, v2.Constrained ? 1 : 0, cam.transform.eulerAngles.x)); }
        void StartRecord() { rec = new List<string> { "walked_m,x,y,z,distance_m,camera_to_pivot_m,constrained,pitch_deg" }; recs = new List<(float, Vector3, float, bool)>(); recNext = 0; }
        void EndRecord(string n)
        {
            File.WriteAllLines($"{outDir}/data/camera_record_{n}.csv", rec); int c = recs.Count, near = recs.Count(r => r.dist < 1.2f), con = recs.Count(r => r.con);
            string Where(Func<(float s, Vector3 p, float dist, bool con), bool> f) { var o2 = new List<string>(); int i = 0; while (i < c) { if (!f(recs[i])) { i++; continue; } int j = i; while (j + 1 < c && f(recs[j + 1])) j++; o2.Add($"{recs[i].s:0.0}-{recs[j].s:0.0} m from ({recs[i].p.x:0.0},{recs[i].p.y:0.0}) to ({recs[j].p.x:0.0},{recs[j].p.y:0.0}), min {recs.Skip(i).Take(j - i + 1).Min(r => r.dist):0.00} m"); i = j + 1; } return string.Join("; ", o2); }
            Log($"camera record {n}: {c} samples, distance min {recs.Min(r => r.dist):0.00} mean {recs.Average(r => r.dist):0.00} max {recs.Max(r => r.dist):0.00} m"); Log($"  distance < 1.2 m: {near} samples, {100f * near / c:0.0}% | {Where(r => r.dist < 1.2f)}"); Log($"  Constrained: {con} samples, {100f * con / c:0.0}% | {Where(r => r.con)}"); recs = null;
        }
        IEnumerator Settle(int n) { input = default; for (int i = 0; i < n; i++) yield return null; }
        /// <summary>Criterion 5: preset 1, the route out and back once.</summary>
        IEnumerator Walks()
        {
            var outp = m.Data.Line("route_out").ToList();
            foreach (int preset in new[] { 1, 2 })
            {
                m.SetPreset(preset); m.ResetPlayer(); int tx = m.Call.TextCount; yield return Settle(20);
                yield return Follow(outp, false, 3); Report($"preset {preset}, home to lot", true); yield return Follow(Enumerable.Reverse(outp).ToList(), false, 3); Report($"preset {preset}, lot to home", true); Verdict($"father texts on the route: {m.Call.TextCount - tx}", m.Call.TextCount == tx);
            }
            m.SetPreset(1);
        }
        void Put(Vector3 b) { m.Teleport(S1Data.U(b.x, b.y, b.z + .03f), m.rig.yaw); }
        /// <summary>Criterion 4: presets 1 and 2 from the second yellow spot up to the door of S5B_C02, 1 s against it, and back. Each frame: distance of the body centre to the wall plane, and a capsule 3 cm thinner, bottom raised by the step offset, that may touch nothing.</summary>
        IEnumerator Stoop()
        {
            var v = m.Data.One("housedoor").v; Vector2 a = new Vector2(v[0], v[1]), b = new Vector2(v[2], v[3]), c = (a + b) / 2, al = (b - a).normalized, n = new Vector2(al.y, -al.x); var sp = m.Data.All("spot").ElementAt(1).v; var spot = new Vector2(sp[0], sp[1]); if (Vector2.Dot(spot - c, n) < 0) n = -n; var cc = pc.GetComponent<CharacterController>();
            foreach (int preset in new[] { 1, 2 })
            {
                m.SetPreset(preset); m.Data.ReachDistance(spot, preset, out float z); Put(new Vector3(spot.x, spot.y, z)); yield return Settle(20); float near = 9; int inside = 0; var what = new HashSet<string>(); watch = () =>
                {
                    var q = (Vector2)Bp - c; if (Mathf.Abs(Vector2.Dot(q, al)) < 1f) near = Mathf.Min(near, Vector2.Dot(q, n)); float r = cc.radius - .03f; var foot = pc.transform.position;
                    foreach (var h in Physics.OverlapCapsule(foot + Vector3.up * (cc.stepOffset + .03f + r), foot + Vector3.up * (cc.height - .03f - r), r, ~0, QueryTriggerInteraction.Ignore)) if (!h.transform.IsChildOf(pc.transform)) { inside++; what.Add(h.name); }
                };
                Vector2 front = c + n * 1.2f, at = c + n * (cc.radius + .08f); yield return Follow(new List<Vector3> { front, at }, false, 3); float top = Bp.z; Report($"preset {preset}, yellow spot to the door"); Verdict($"  feet at the door z {top:0.000}, door sill {v[4]:0.00}", Mathf.Abs(top - v[4]) < .06f);
                Aim(-n); for (int i = 0; i < 60; i++) { input = new PlayerInput { move = Vector2.up }; yield return null; } input = default; Log($"  after 1 s against the door: body centre {Vector2.Dot((Vector2)Bp - c, n):0.000} m in front of the wall face, z {Bp.z:0.000}");
                yield return Follow(new List<Vector3> { front, spot }, false, 3); Report($"preset {preset}, door back to the yellow spot"); watch = null; Verdict($"  body centre never closer to the wall face than {near:0.000} m (radius {cc.radius:0.00}), frames inside a collider {inside} {string.Join(", ", what)}", near > cc.radius - .03f && inside == 0);
            }
        }
        /// <summary>Criterion 7: along both walls of the lane, up and down, presets 1 and 2. The points are the outermost cells of the flood fill.</summary>
        IEnumerator LaneWalls()
        {
            foreach (int preset in new[] { 1, 2 }) foreach (var side in new[] { "west", "east" })
            {
                m.SetPreset(preset); var pts = S1Data.Line3(m.Data.All("lanewalk").First(q => q.id == side + "_" + preset).v); Put(pts[0]); yield return Settle(20);
                yield return Follow(pts, false, 3); Report($"preset {preset}, {side} wall, up the lane"); yield return Follow(Enumerable.Reverse(pts).ToList(), false, 3); Report($"preset {preset}, {side} wall, down the lane");
            }
            m.SetPreset(1);
        }
        /// <summary>A-SCENE1-LANE-01, criterion 7: along both walls of the lower lane and back, and through gate d into the lot and back, presets 1 and 2.</summary>
        IEnumerator LowWalls()
        {
            var pass = m.Data.Line("passage").ToList();
            foreach (int preset in new[] { 1, 2 })
            {
                foreach (var side in new[] { "west", "east" })
                {
                    m.SetPreset(preset); m.SetGate(false); var pts = S1Data.Line3(m.Data.All("lowwalk").First(q => q.id == side + "_" + preset).v); Put(pts[0]); yield return Settle(20);
                    yield return Follow(pts, false, 3); Report($"preset {preset}, lower lane, {side} wall, up, {pts.Count} points"); yield return Follow(Enumerable.Reverse(pts).ToList(), false, 3); Report($"preset {preset}, lower lane, {side} wall, down");
                }
                m.SetGate(true); Put(pass[0]); yield return Settle(90); yield return Follow(pass, false, 3); Report($"preset {preset}, through gate d (open {m.GateOpen})"); yield return Follow(Enumerable.Reverse(pass).ToList(), false, 3); Report($"preset {preset}, back through gate d");
                foreach (var line in m.Data.All("gatewalk").Where(q => q.id.EndsWith("_" + preset))) { var way = S1Data.Line3(line.v); Put(way[0]); yield return Settle(20); hit.hits.Clear(); yield return Follow(way, false, 3); Report($"preset {preset}, open gate, {line.id}, uphill"); yield return Follow(Enumerable.Reverse(way).ToList(), false, 3); Report($"preset {preset}, open gate, {line.id}, downhill"); Log($"  ran into: {string.Join(", ", hit.hits.Select(q => q.Key + " " + q.Value))}"); }
                m.SetGate(false); foreach (var line in m.Data.All("shutwalk").Where(q => q.id.EndsWith("_" + preset))) { var way = S1Data.Line3(line.v); Put(way[0]); yield return Settle(20); hit.hits.Clear(); yield return Follow(way, false, 3); Report($"preset {preset}, shut gate, {line.id}, there"); yield return Follow(Enumerable.Reverse(way).ToList(), false, 3); Report($"preset {preset}, shut gate, {line.id}, back"); Log($"  ran into: {string.Join(", ", hit.hits.Select(q => q.Key + " " + q.Value))}"); }
            }
            m.SetPreset(1);
        }
        /// <summary>A-SCENE1-LANE-02, criterion 7: up and down both stairs along the left wall, in the middle and along the right wall, presets 1 and 2.</summary>
        IEnumerator Stairs()
        {
            foreach (int preset in new[] { 1, 2 }) foreach (var line in m.Data.All("stairwalk").Where(q => q.id.EndsWith("_" + preset)))
            {
                m.SetPreset(preset); m.SetGate(false); var pts = S1Data.Line3(line.v); Put(pts[0]); yield return Settle(20); hit.hits.Clear();
                yield return Follow(pts, false, 3); Report($"preset {preset}, {line.id}, up, {pts.Count} points"); yield return Follow(Enumerable.Reverse(pts).ToList(), false, 3); Report($"preset {preset}, {line.id}, down"); Log($"  ran into: {string.Join(", ", hit.hits.Select(q => q.Key + " " + q.Value))}");
            }
            m.SetPreset(1);
        }
        /// <summary>A-SCENE1-LANE-04, criterion 9: along every wall of the upper lane and back, presets 1 and 2. The third stair and the place of the old wall piece are lines of the part "stairs".</summary>
        IEnumerator UpWalls()
        {
            foreach (int preset in new[] { 1, 2 }) foreach (var line in m.Data.All("upwalk").Where(q => q.id.EndsWith("_" + preset)))
            {
                m.SetPreset(preset); m.SetGate(false); var pts = S1Data.Line3(line.v); Put(pts[0]); yield return Settle(20); hit.hits.Clear();
                yield return Follow(pts, false, 3); Report($"preset {preset}, upper lane, {line.id}, out, {pts.Count} points"); yield return Follow(Enumerable.Reverse(pts).ToList(), false, 3); Report($"preset {preset}, upper lane, {line.id}, back"); Log($"  ran into: {string.Join(", ", hit.hits.Select(q => q.Key + " " + q.Value))}");
            }
            m.SetPreset(1);
        }
        /// <summary>A-SCENE1-LOT-01, criterion 10: along all walls and piles of the lot, between the piles, into the shop and around its furniture, along the goods in front of the market, over every doorstep. The first two also in the finished street.</summary>
        IEnumerator LotWalls()
        {
            foreach (int preset in new[] { 1, 2 }) { m.SetPreset(preset); m.ToLot(); yield return Settle(20); var b = Bp; Verdict($"preset {preset}, key L: player at ({b.x:0.00},{b.y:0.00},{b.z:0.00}), rig yaw {m.rig.yaw:0.0}, wanted {S1Data.Yaw(22.5f):0.0}", new Vector2(b.x - 33.2f, b.y - 35.8f).magnitude < .1f && Mathf.Abs(Mathf.DeltaAngle(m.rig.yaw, S1Data.Yaw(22.5f))) < 1); }
            foreach (int preset in new[] { 1, 2 }) foreach (var line in m.Data.All("lotwalk").Where(q => q.id.EndsWith("_" + preset))) foreach (bool later in line.id.StartsWith("walls") || line.id.StartsWith("goal") ? new[] { false, true } : new[] { false })
            {
                m.SetPreset(preset); m.SetGate(false); m.SetLater(later); var pts = S1Data.Line3(line.v); Put(pts[0]); yield return Settle(20); hit.hits.Clear();
                yield return Follow(pts, false, 3); Report($"preset {preset}, {(later ? "finished street" : "roadworks")}, lot, {line.id}, {pts.Count} points"); if (line.id.StartsWith("shop") || line.id.StartsWith("goal")) { yield return Follow(Enumerable.Reverse(pts).ToList(), false, 3); Report($"preset {preset}, lot, {line.id}, back"); } Log($"  ran into: {string.Join(", ", hit.hits.Select(q => q.Key + " " + q.Value))}");
            }
            m.SetPreset(1); m.SetLater(false);
        }
        /// <summary>From the lane to the last reachable point of the wedge beside S5B_C02, one second further against the walls, and out again.</summary>
        IEnumerator Wedge()
        {
            foreach (var (preset, id, place, way) in new[] { (1, "1", "the wedge", new Vector2(-1, .2f)), (2, "2", "the wedge", new Vector2(-1, .2f)), (1, "notch1", "the notch beside step 9", new Vector2(.05f, -1)), (2, "notch2", "the notch beside step 9", new Vector2(.05f, -1)) })
            {
                m.SetPreset(preset); var pts = S1Data.Line3(m.Data.All("wedgewalk").First(q => q.id == id).v); Put(pts[0]); yield return Settle(20); yield return Follow(pts, false, 3); Report($"preset {preset}, into {place}");
                Aim(way); for (int i = 0; i < 60; i++) { input = new PlayerInput { move = Vector2.up }; yield return null; } input = default; Log($"  after 1 s further in: ({Bp.x:0.00},{Bp.y:0.00},{Bp.z:0.00})"); yield return Follow(Enumerable.Reverse(pts).ToList(), false, 3); Report($"preset {preset}, out of {place}");
            }
            m.SetPreset(1);
        }
        Action watch;
        Action<float> camTrack;
        // ---------- captures ----------
        // The picture is the Game view itself, read at the end of the frame. URP takes the MSAA of a camera with a target texture from that texture, so a separate render texture would not show what the player sees.
        // Needs an Editor window: in batch mode no Game view is drawn.
        UnityEditor.EditorWindow gameView; Color32[] shot;
        IEnumerator OpenGameView()
        {
            if (Application.isBatchMode) { Verdict("the captures need an Editor window: run_unity.sh window capture", false); yield break; }
            var t = typeof(UnityEditor.EditorWindow).Assembly.GetType("UnityEditor.GameView"); foreach (var o1 in Resources.FindObjectsOfTypeAll(t)) { var w1 = (UnityEditor.EditorWindow)o1; Log($"Game view found: {w1.position}, docked {w1.docked}"); w1.Close(); } yield return null; yield return null;   // exactly one Game view; run_unity.sh removes the window layout afterwards
            gameView = (UnityEditor.EditorWindow)ScriptableObject.CreateInstance(t); gameView.Show(); gameView.Focus(); cam.ResetAspect(); Vector2 size = new Vector2(1440, 831);
            for (int i = 0; i < 12 && (Screen.width != 1440 || Screen.height != 810 || i < 2); i++) { gameView.position = new Rect(60, 60, size.x, size.y); for (int k = 0; k < 5; k++) { gameView.Repaint(); yield return new WaitForEndOfFrame(); } float ppp = UnityEditor.EditorGUIUtility.pixelsPerPoint; size += new Vector2(1440 - Screen.width, 810 - Screen.height) / ppp; }
            int views = Resources.FindObjectsOfTypeAll(t).Length; Verdict($"Game view {Screen.width}x{Screen.height}, open Game views {views}, camera {cam.pixelWidth}x{cam.pixelHeight}, aspect {cam.aspect:0.000}", Screen.width == 1440 && Screen.height == 810 && views == 1 && Mathf.Abs(cam.aspect - 16f / 9) < .002f);
        }
        IEnumerator Shot(string n)
        {
            shot = null; m.enabled = false; for (int i = 0; i < 3; i++) { gameView.Repaint(); yield return new WaitForEndOfFrame(); } while (UnityEditor.ShaderUtil.anythingCompiling) { gameView.Repaint(); yield return new WaitForEndOfFrame(); } for (int i = 0; i < 4; i++) { gameView.Repaint(); yield return new WaitForEndOfFrame(); }   // without the on-screen label
            var t = new Texture2D(Screen.width, Screen.height, TextureFormat.RGB24, false); t.ReadPixels(new Rect(0, 0, Screen.width, Screen.height), 0, 0); t.Apply(); m.enabled = true; var px = t.GetPixels32(); bool black = px.All(p => p.r + p.g + p.b < 12); File.WriteAllBytes($"{outDir}/captures/{n}.jpg", t.EncodeToJPG(88)); Verdict($"capture {n}: Game view {t.width}x{t.height}, camera to the screen {cam.targetTexture == null}, black {black}; {AaState()}", !black && t.width == 1440 && t.height == 810 && cam.targetTexture == null); if (!black) shot = px; Destroy(t);
        }
        UnityEngine.Rendering.Universal.UniversalRenderPipelineAsset Urp => (UnityEngine.Rendering.Universal.UniversalRenderPipelineAsset)GraphicsSettings.currentRenderPipeline;
        UnityEngine.Rendering.Universal.UniversalAdditionalCameraData CamData => cam.GetComponent<UnityEngine.Rendering.Universal.UniversalAdditionalCameraData>();
        static object Hidden(object o, string n) { for (var t = o.GetType(); t != null; t = t.BaseType) { const System.Reflection.BindingFlags B = System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.DeclaredOnly; var p = t.GetProperty(n, B); if (p != null) return p.GetValue(o); var f = t.GetField(n, B); if (f != null) return f.GetValue(o); } throw new Exception("no member " + n); }
        int RendererIndex { get { int i = (int)Hidden(CamData, "m_RendererIndex"); return i < 0 ? (int)Hidden(Urp, "m_DefaultRendererIndex") : i; } }
        UnityEngine.Rendering.Universal.ScriptableRendererData RendererData => Urp.rendererDataList[RendererIndex];
        /// <summary>The feature in the renderer data and the same feature in the renderer the camera really uses.</summary>
        List<UnityEngine.Rendering.Universal.ScriptableRendererFeature> Ssao() => RendererData.rendererFeatures.Concat((List<UnityEngine.Rendering.Universal.ScriptableRendererFeature>)Hidden(CamData.scriptableRenderer, "rendererFeatures")).Where(q => q != null && q.name == "ScreenSpaceAmbientOcclusion").ToList();
        static string AoState(UnityEngine.Rendering.Universal.ScriptableRendererFeature q) { var s = Hidden(q, "m_Settings"); return $"AOMethod {Hidden(s, "AOMethod")}, Falloff {Hidden(s, "Falloff")}"; }
        string AaState() => $"MSAA {Urp.msaaSampleCount}, {CamData.antialiasing}, quality {CamData.antialiasingQuality}";
        /// <summary>Criterion 7: reads the settings back before anything has touched them.</summary>
        IEnumerator AntiAliasing()
        {
            var on = Camera.allCameras; Log($"active cameras: {string.Join(", ", on.Select(c => c.name))}; pipeline asset {Urp.name}; {AaState()}; allowMSAA {cam.allowMSAA}, post-processing {CamData.renderPostProcessing}");
            Verdict("anti-aliasing on the active camera", on.Length == 1 && on[0] == cam && Urp.msaaSampleCount == 4 && cam.allowMSAA && CamData.renderPostProcessing && CamData.antialiasing == UnityEngine.Rendering.Universal.AntialiasingMode.SubpixelMorphologicalAntiAliasing && CamData.antialiasingQuality == UnityEngine.Rendering.Universal.AntialiasingQuality.High);
            var f = Ssao(); Log($"renderer of the camera: {CamData.scriptableRenderer.GetType().Name}, index {RendererIndex}, data {RendererData.name}; its features: {string.Join(", ", RendererData.rendererFeatures.Select(q => q.name + " active " + q.isActive))}"); Verdict($"ambient occlusion: {f.Count} feature objects ScreenSpaceAmbientOcclusion found (renderer data and live renderer), active {f.Count(q => q.isActive)}; {string.Join("; ", f.Select(AoState))}", f.Count == 2 && f.All(q => q.isActive && AoState(q) == "AOMethod InterleavedGradient, Falloff 10")); yield break;
        }
        /// <summary>Puts the player camera itself, with all its settings, on a view of the data file; the player waits out of sight.</summary>
        IEnumerator Look(S1Data.Row r)
        {
            m.enabled = false; m.rig.enabled = false; m.Teleport(S1Data.U(27f, 17f, 2.6f), 0); Vector3 p = S1Data.U(r.v[0], r.v[1], r.v[2]), q = S1Data.U(r.v[3], r.v[4], r.v[5]);
            cam.transform.SetPositionAndRotation(p, Quaternion.LookRotation(q - p, Mathf.Abs((q - p).normalized.y) > .9f ? S1Data.U(0, 1, 0) : Vector3.up)); cam.fieldOfView = r.v[6]; yield return Settle(3);
        }
        IEnumerator Views()
        {
            lim.enabled = false; m.Call.Cancel(); m.Call.enabled = false; m.SetPreset(3); yield return OpenGameView(); if (gameView == null) yield break; var figures = FindObjectsByType<Renderer>(FindObjectsSortMode.None).Where(q => q.enabled && !q.transform.IsChildOf(pc.transform) && q.GetComponentsInParent<Transform>().Any(t => t.name.Contains("Figure"))).ToList();   // the approved house view has no figure
            foreach (var r in m.Data.All("cornerview").Where(q => Arg("-s1Only") == null || Arg("-s1Only").Split(',').Contains(q.id))) { foreach (var g in figures) g.enabled = r.id != "house" && !r.id.StartsWith("fix_") && !r.id.StartsWith("lot_"); yield return Look(r); m.SetGate(r.id.EndsWith("_open")); yield return Settle(2); yield return Shot((Arg("-s1Tag").EndsWith("baseline") ? "baseline_" : "") + r.id); }
            m.enabled = true;
        }
        /// <summary>Criterion 9: frame time and draw calls at the six views, 240 frames each after 60 to settle. The clock is the real one, vertical sync is off.</summary>
        IEnumerator Cost()
        {
            lim.enabled = false; m.Call.Cancel(); m.Call.enabled = false; m.SetPreset(3); if (gameView == null) yield return OpenGameView(); if (gameView == null) yield break; Time.captureDeltaTime = 0; Application.targetFrameRate = -1;
            foreach (var r in m.Data.All("cornerview").Where(q => Arg("-s1Only") != null ? Arg("-s1Only").Split(',').Contains(q.id) : !q.id.StartsWith("close_")))
            {
                yield return Look(r); for (int i = 0; i < 60; i++) { gameView.Repaint(); yield return new WaitForEndOfFrame(); }
                var ms = new List<double>(); for (int i = 0; i < 240; i++) { double t0 = Time.realtimeSinceStartupAsDouble; gameView.Repaint(); yield return new WaitForEndOfFrame(); ms.Add((Time.realtimeSinceStartupAsDouble - t0) * 1000); }
                ms.Sort(); Log($"cost {r.id}: frame median {ms[120]:0.00} ms, 95 % {ms[228]:0.00} ms; draw calls {UnityEditor.UnityStats.drawCalls}, batches {UnityEditor.UnityStats.batches}, set-pass calls {UnityEditor.UnityStats.setPassCalls}, triangles {UnityEditor.UnityStats.triangles}");
            }
            Time.captureDeltaTime = 1f / 60; m.enabled = true;
        }
        /// <summary>A-SCENE1-CORNER-03: what the plaster shader costs. One session; at every view all shaders take turns (-s1Rounds times, 3 by default; 100 frames each after 25 to settle), each on copies of the same plaster materials, so nothing else differs.
        /// "old" is FavelaTriplanarLit with the mask map of the old plaster, "now" the shader of the project, every other name a file in Assets/S1ShaderVariants. -s1Shot 1 also saves one picture per shader and view.</summary>
        IEnumerator ShaderCost()
        {
            lim.enabled = false; m.Call.Cancel(); m.Call.enabled = false; m.SetPreset(3); if (gameView == null) yield return OpenGameView(); if (gameView == null) yield break; Application.targetFrameRate = -1;
            var rs = FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None).Where(r => r.enabled && r.sharedMaterials.Any(q => q != null && q.shader.name == "Favela/TriplanarLitBroken")).ToList(); var orig = rs.Select(r => r.sharedMaterials).ToList(); var mats = orig.SelectMany(q => q).Where(q => q != null && q.shader.name == "Favela/TriplanarLitBroken").Distinct().ToList(); Log($"plaster: {mats.Count} materials on {rs.Count} renderers");
            var mask = UnityEditor.AssetDatabase.LoadAssetAtPath<Material>("Assets/Favela/Materials/StageB2/M_B2_PlasterOld_Turq.mat").GetTexture("_MaskMap"); if (mask == null) throw new Exception("no mask map"); var sets = new List<(string n, Dictionary<Material, Material> d)>();
            void Add(string n, Shader s) { if (s == null || UnityEditor.ShaderUtil.ShaderHasError(s)) throw new Exception("shader broken or missing: " + n); var d = new Dictionary<Material, Material>(); foreach (var q in mats) { var c = new Material(q); c.shader = s; c.shaderKeywords = q.shaderKeywords; if (n == "old") { c.SetTexture("_MaskMap", mask); c.SetFloat("_PeelMortarWidth", .014f); } d[q] = c; } sets.Add((n, d)); }
            Add("old", Shader.Find("Favela/TriplanarLit")); Add("now", Shader.Find("Favela/TriplanarLitBroken")); foreach (var g in UnityEditor.AssetDatabase.FindAssets("t:Shader", new[] { "Assets/S1ShaderVariants" }).Select(UnityEditor.AssetDatabase.GUIDToAssetPath).OrderBy(q => q)) Add(Path.GetFileNameWithoutExtension(g), UnityEditor.AssetDatabase.LoadAssetAtPath<Shader>(g));
            void Use(Dictionary<Material, Material> d) { for (int i = 0; i < rs.Count; i++) rs[i].sharedMaterials = orig[i].Select(q => q != null && d != null && d.TryGetValue(q, out var c) ? c : q).ToArray(); }
            int rounds = int.Parse(Arg("-s1Rounds") ?? "3"); var sum = new List<string>(); var want = Arg("-s1Only")?.Split(',');
            foreach (var r in m.Data.All("cornerview").Where(q => want != null ? want.Contains(q.id) : !q.id.StartsWith("close_") && !q.id.StartsWith("puddle_")))
            {
                yield return Look(r); Time.captureDeltaTime = 0; var med = sets.ToDictionary(q => q.n, q => new List<double>()); var draw = new Dictionary<string, int>();
                for (int k = 0; k < rounds; k++) foreach (var s in sets)
                {
                    Use(s.d); for (int i = 0; i < 25; i++) { gameView.Repaint(); yield return new WaitForEndOfFrame(); } while (UnityEditor.ShaderUtil.anythingCompiling) yield return new WaitForEndOfFrame();
                    var ms = new List<double>(); for (int i = 0; i < 100; i++) { double t0 = Time.realtimeSinceStartupAsDouble; gameView.Repaint(); yield return new WaitForEndOfFrame(); ms.Add((Time.realtimeSinceStartupAsDouble - t0) * 1000); }
                    ms.Sort(); med[s.n].Add(ms[50]); draw[s.n] = UnityEditor.UnityStats.drawCalls;
                }
                double old = med["old"].Average(); foreach (var s in sets) Log($"shader {r.id,-24} {s.n,-28} median ms {string.Join(" ", med[s.n].Select(q => q.ToString("0.00")))}  mean {med[s.n].Average():0.00}  over old {med[s.n].Average() - old:+0.00;-0.00}  draw calls {draw[s.n]}");
                if (Arg("-s1Shot") != null) { Time.captureDeltaTime = 1f / 60; foreach (var s in sets) { Use(s.d); yield return Shot($"{r.id}__{s.n}"); } }
            }
            Use(null); Time.captureDeltaTime = 1f / 60; m.enabled = true;
        }
    }
}
#endif
