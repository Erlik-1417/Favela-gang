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
    /// <summary>Scripted Play Mode run through the real PlayableController. Only starts with -s1SelfTest aa|walk|gates|call|random|capture|holes (comma separated) on the command line.</summary>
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
            System.Globalization.CultureInfo.CurrentCulture = System.Globalization.CultureInfo.InvariantCulture;
            Application.logMessageReceived += (c, st, t) => { if (t == LogType.Error || t == LogType.Exception || t == LogType.Assert) { if (st.Contains("UnityEditor.Search.")) { searchErrs++; return; } errors++; if (errs.Count < 10) errs.Add(c); if (t == LogType.Exception && st.Contains("S1SelfTest")) { Debug.Log("S1TEST_FAIL exception in the test itself: " + c); UnityEditor.EditorApplication.Exit(3); } } };
            m = FindFirstObjectByType<S1Mockup>(); lim = m.GetComponent<S1RouteLimit>(); pc = m.player; hit = pc.gameObject.AddComponent<S1HitLog>(); cam = m.rig.GetComponent<Camera>(); outDir = Arg("-s1Out"); Directory.CreateDirectory(outDir + "/captures"); Time.captureDeltaTime = 1f / 60; QualitySettings.vSyncCount = 0; pc.inputOverride = () => input; StartCoroutine(All());
        }
        IEnumerator All()
        {
            string what = Arg("-s1SelfTest"); yield return null; yield return null;
            var s = Bp; Log($"start pose ({s.x:0.00},{s.y:0.00},{s.z:0.00}) yaw {m.rig.yaw:0} preset {m.Preset} gate open {m.GateOpen}");
            foreach (var (k, f) in new (string, Func<IEnumerator>)[] { ("aa", AntiAliasing), ("walk", Walks), ("gates", Gates), ("call", Calls), ("random", RandomRuns), ("capture", Captures), ("holes", Holes) })
            {
                if (!what.Split(',').Contains(k)) continue; m.SetLater(false); m.SetGate(false); m.SetPreset(1); m.ResetPlayer(); yield return Settle(5); float t0 = Time.realtimeSinceStartup; int e0 = errors; yield return f(); Verdict($"Console errors during this part: {errors - e0}", errors == e0); Debug.Log($"S1T part {k} took {Time.realtimeSinceStartup - t0:0} s real time"); File.WriteAllText($"{outDir}/data/play_{k}.txt", o.ToString()); o.Clear();
            }
            Verdict($"Console errors during Play Mode: {errors} {string.Join(" | ", errs)} (not counted: {searchErrs} known Editor exception from UnityEditor.Search startup indexing)", errors == 0);
            File.WriteAllText($"{outDir}/data/play_console{Arg("-s1Tag")}.txt", o.ToString()); Debug.Log(ok ? "S1TEST_OK" : "S1TEST_FAIL"); UnityEditor.EditorApplication.Exit(ok ? 0 : 1);
        }
        /// <summary>The camera rig only matters for the camera: without a picture it is switched off, which makes the long runs faster.</summary>
        void Update() { if (cam != null && !cam.enabled && m.rig.enabled) m.rig.enabled = false; }
        static bool Crossed(Vector2 p, Vector2 q, Vector2 a, Vector2 b) { Vector2 d = b - a, n = new Vector2(-d.y, d.x); float s0 = Vector2.Dot(p - a, n), s1 = Vector2.Dot(q - a, n); if (s0 * s1 > 0 || s0 == s1) return false; float t = Vector2.Dot(Vector2.Lerp(p, q, s0 / (s0 - s1)) - a, d) / d.sqrMagnitude; return t > -.02f && t < 1.02f; }
        void Aim(Vector2 d) { m.rig.yaw = Mathf.Atan2(-d.x, -d.y) * Mathf.Rad2Deg; }
        struct WalkResult { public bool done; public float dist, time, stuck, maxStep, maxDz; public int corr; public Vector3 end; }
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
                    var b = Bp; float h = ((Vector2)(b - prev)).magnitude; r.dist += h; r.time += Time.deltaTime; r.maxStep = Mathf.Max(r.maxStep, h - speed * Time.deltaTime); r.maxDz = Mathf.Max(r.maxDz, Mathf.Abs(b.z - prev.z)); prev = b;
                    if (recs != null && r.dist >= recNext) { recNext += .5f; pendingRec = true; recS = r.dist; }
                }
            }
            input = default; r.done = true; r.end = Bp; r.corr = lim.Corrections - c0; wr = r;
        }
        void Report(string n, bool lengthCheck = false)
        {
            Verdict($"{n}: {(wr.done ? "arrived" : "STOPPED")} at ({wr.end.x:0.00},{wr.end.y:0.00},{wr.end.z:0.00}), {wr.dist:0.0} m, {wr.time:0.0} s, longest without progress {wr.stuck:0.00} s, largest frame move above speed {wr.maxStep:0.000} m, largest frame height change {wr.maxDz:0.000} m, limiter corrections {wr.corr}", wr.done && wr.stuck <= 2 && wr.maxStep < .05f && wr.maxDz < .35f);
            if (lengthCheck) Verdict($"  length {wr.dist:0.0} m within 74 +- 3", Mathf.Abs(wr.dist - 74) <= 3);
        }
        bool pendingRec; float recS;
        void LateUpdate() { camTrack?.Invoke(m.rig.Distance); if (!pendingRec || recs == null) return; pendingRec = false; var v2 = (HybridCameraV2)m.rig; recs.Add((recS, Bp, m.rig.Distance, v2.Constrained)); rec.Add(string.Format(System.Globalization.CultureInfo.InvariantCulture, "{0:0.0},{1:0.00},{2:0.00},{3:0.00},{4:0.00},{5:0.00},{6},{7:0}", recS, Bp.x, Bp.y, Bp.z, m.rig.Distance, (cam.transform.position - pc.transform.position - Vector3.up * m.rig.pivotHeight).magnitude, v2.Constrained ? 1 : 0, cam.transform.eulerAngles.x)); }
        void StartRecord() { rec = new List<string> { "walked_m,x,y,z,distance_m,camera_to_pivot_m,constrained,pitch_deg" }; recs = new List<(float, Vector3, float, bool)>(); recNext = 0; }
        void EndRecord(string n)
        {
            File.WriteAllLines($"{outDir}/data/camera_record_{n}.csv", rec); int c = recs.Count, near = recs.Count(r => r.dist < 1.2f), con = recs.Count(r => r.con);
            string Where(Func<(float s, Vector3 p, float dist, bool con), bool> f) { var o2 = new List<string>(); int i = 0; while (i < c) { if (!f(recs[i])) { i++; continue; } int j = i; while (j + 1 < c && f(recs[j + 1])) j++; o2.Add($"{recs[i].s:0.0}-{recs[j].s:0.0} m from ({recs[i].p.x:0.0},{recs[i].p.y:0.0}) to ({recs[j].p.x:0.0},{recs[j].p.y:0.0}), min {recs.Skip(i).Take(j - i + 1).Min(r => r.dist):0.00} m"); i = j + 1; } return string.Join("; ", o2); }
            Log($"camera record {n}: {c} samples, distance min {recs.Min(r => r.dist):0.00} mean {recs.Average(r => r.dist):0.00} max {recs.Max(r => r.dist):0.00} m"); Log($"  distance < 1.2 m: {near} samples, {100f * near / c:0.0}% | {Where(r => r.dist < 1.2f)}"); Log($"  Constrained: {con} samples, {100f * con / c:0.0}% | {Where(r => r.con)}"); recs = null;
        }
        IEnumerator Settle(int n) { input = default; for (int i = 0; i < n; i++) yield return null; }
        /// <summary>Criterion 5: preset 1, the route out and back once, and the short cut once in the finished street.</summary>
        IEnumerator Walks()
        {
            var outp = m.Data.Line("route_out").ToList(); int tx = m.Call.TextCount; yield return Settle(20);
            yield return Follow(outp, false, 3); Report("child walk, home to lot", true); yield return Follow(Enumerable.Reverse(outp).ToList(), false, 3); Report("child walk, lot to home", true); Verdict($"father texts on the route: {m.Call.TextCount - tx}", m.Call.TextCount == tx);
            m.SetLater(true); m.ResetPlayer(); yield return Settle(20); yield return Follow(m.Data.Line("shortcut").ToList(), false, 3); Report("child walk, finished street, short cut to the lot"); m.SetLater(false);
        }
        void Put(Vector3 b) { m.Teleport(S1Data.U(b.x, b.y, b.z + .03f), m.rig.yaw); }
        // ---------- the father's call ----------
        static Vector2 Turn(Vector2 v, float deg) { float r = deg * Mathf.Deg2Rad; return new Vector2(v.x * Mathf.Cos(r) - v.y * Mathf.Sin(r), v.x * Mathf.Sin(r) + v.y * Mathf.Cos(r)); }
        class CallRun { public bool first, second, returned, timedOut, yawKept = true; public bool blocked; public float minY = 99; public float firstAt, over, back = -1, control = -1, jump, speed, camMin = 9, camSum; public int camN, corr; public string t1 = "", t2 = "", side = "-"; public Vector3 end; }
        CallRun cr; List<string> callRec;
        /// <summary>Holds one direction until the call has turned the child round and given control back.</summary>
        IEnumerator OneCall(string id, Vector2 dir, bool run, string tag, Vector2? via = null)
        {
            var c = m.Call; var pl = c.Places.First(q => q.id == id); var r = new CallRun(); int bl0 = c.Blocked, f0 = c.FirstCalls, t0 = c.Turns, c0 = lim.Corrections; float time = 0, tTurn = -1; Aim(via.HasValue ? via.Value - (Vector2)Bp : dir); input = new PlayerInput { move = Vector2.up, run = run }; float yaw = m.rig.yaw; var prev = Bp; float vPrev = 0;
            while (time < 24)
            {
                if (via.HasValue) { var g = via.Value - (Vector2)Bp; if (g.magnitude < .1f) via = null; Aim(via.HasValue ? g : dir); yaw = m.rig.yaw; }
                yield return null; float dt = Time.deltaTime; time += dt; var b = Bp; float h = ((Vector2)(b - prev)).magnitude, v = new Vector2(pc.Velocity.x, pc.Velocity.z).magnitude; prev = b; r.jump = Mathf.Max(r.jump, h - Mathf.Max(v, vPrev) * dt); r.speed = Mathf.Max(r.speed, v); vPrev = v;
                r.minY = Mathf.Min(r.minY, b.y); bool near = c.Depth(pl, b, out float d1, out float d2); if (near) { if (d2 > r.over) { r.over = d2; r.side = id != "cadde" ? "-" : b.x > 23.4f && b.x < 27.2f ? "south" : b.x < 23.4f ? "west" : b.x > 27.2f ? "east" : "-"; } } if (Mathf.Abs(Mathf.DeltaAngle(yaw, m.rig.yaw)) > .01f) r.yawKept = false;
                if (!r.first && c.FirstCalls > f0) { r.first = true; r.firstAt = d1; r.t1 = c.Text; }
                if (tTurn < 0 && c.Turns > t0) { r.second = true; tTurn = time; r.t2 = c.Text; }
                if (tTurn >= 0) { float cd = m.rig.Distance; r.camMin = Mathf.Min(r.camMin, cd); r.camSum += cd; r.camN++; if (r.back < 0 && d2 < 0) r.back = time - tTurn; if (!c.Active) { r.control = time - tTurn; break; } }
            }
            input = default; r.end = Bp; r.blocked = c.Blocked > bl0; r.corr = lim.Corrections - c0; cr = r; callRec.Add(string.Join(",", tag.Replace(",", ""), r.over.ToString("0.000"), r.back.ToString("0.00"), r.control.ToString("0.00"), r.camMin.ToString("0.00"), (r.camSum / Mathf.Max(1, r.camN)).ToString("0.00")));
        }
        /// <summary>Criterion 6: preset 1, walking and running, once through each side. After the call the keys are released: no second call may follow.</summary>
        IEnumerator Calls()
        {
            callRec = new List<string> { "run,overshoot_m,back_inside_s,control_back_s,camera_min_m,camera_mean_m" }; var start = new Vector3(25.45f, 15.1f, 2.42f); float kerb = 11.68f;
            var sets = new (string side, Vector2? via, Vector2 d, float[] an)[] { ("south", null, Vector2.down, new[] { 0f }), ("west", new Vector2(24.95f, 12.12f), Vector2.left, new[] { 0f }), ("east", new Vector2(25.95f, 12.12f), Vector2.right, new[] { 0f }) };
            foreach (var s in sets) foreach (int preset in new[] { 1 }) foreach (bool run in new[] { false, true }) foreach (float an in s.an)
            {
                m.SetPreset(preset); m.Call.Cancel(); Put(start); yield return Settle(15); Aim(Vector2.down); yield return Settle(30); yield return OneCall("cadde", Turn(s.d, an), run, $"{s.side} preset {preset} {(run ? "run" : "walk")} {an}", s.via); var r = cr; int t0 = m.Call.Turns; yield return Settle(180); int again = m.Call.Turns - t0;
                m.Call.Depth(m.Call.Places.First(q => q.id == "cadde"), r.end, out _, out float left);
                bool good = r.second && r.first && r.side == s.side && r.back >= 0 && r.back <= 3 && r.control >= 0 && r.control <= 3.001f && r.jump <= .003f && r.yawKept && r.corr == 0 && again == 0 && !m.Call.Active && (preset != 1 || r.minY > kerb);
                Verdict($"{s.side}, preset {preset} {(run ? "run " : "walk")}, {an} deg: went out {r.side}, past the turn line {r.over:0.00} m, back inside after {r.back:0.00} s, control after {r.control:0.00} s at {-left:0.00} m inside{(r.blocked ? " (ended early by an obstacle)" : "")}, southmost y {r.minY:0.00}, jump {r.jump:0.0000} m, safety net {r.corr}, calls in the 3 s after the keys are released {again}", good);
            }
            File.WriteAllLines($"{outDir}/data/call_runs.csv", callRec);
        }
        List<(Vector3 p, Vector2 d, string n)> PushPoints(int preset) => m.Data.All($"push{m.Data.State}_{preset}").Select(r => (new Vector3(r.v[0], r.v[1], r.v[2]), new Vector2(r.v[3], r.v[4]), $"#{r.id} ({r.v[0]:0.0},{r.v[1]:0.0})")).ToList();
        List<float[]> Closed() { var l = m.Data.All("closure").Select(c => c.v).ToList(); l.AddRange(m.Data.All("lanewall").Select(c => c.v)); if (!m.Later) { l.AddRange(m.Data.All("fence").Select(c => c.v)); l.Add(m.Data.One("tape").v); } l.Add(m.Data.One("yard").v); var g = m.Data.One("gate").v; float r = g[2] * Mathf.Deg2Rad; var d = new Vector2(Mathf.Cos(r), Mathf.Sin(r)) * g[3] / 2; l.Add(new[] { g[0] - d.x, g[1] - d.y, g[0] + d.x, g[1] + d.y }); return l; }
        const float Tol = .25f;   // how far the body centre may be from the nearest cell of the reachable floor (cells are 0.1 m, contact skin 0.02 m)
        /// <summary>Criterion 7: 60 s of random running per state with preset 1, gates shut, a new place every 10 s.</summary>
        IEnumerator RandomRuns()
        {
            cam.enabled = false; m.SetGate(false); foreach (bool later in new[] { false, true }) foreach (int preset in new[] { 1 })
            {
                m.SetLater(later); var closed = Closed(); int k0 = m.Call.Turns;
                m.SetPreset(preset); var pts = PushPoints(preset); var rnd = new System.Random(17); float e = 0, d = 0, far = 0; int c0 = lim.Corrections, passed = 0; var from = pts[0].p; Put(from); Vector3 worstAt = default; var tail = new Queue<string>(); bool traced = false;
                for (int f = 0; f < 3600; f++) { if (f % 45 == 0) { m.rig.yaw = rnd.Next(360); input = new PlayerInput { move = Vector2.up, run = true }; } if (f % 600 == 599) { from = pts[rnd.Next(pts.Count)].p; Put(from); } yield return null; float e1 = e; Sample(preset, ref e, ref d); if (!traced) { if (f % 3 == 0) { tail.Enqueue($"({Bp.x:0.00},{Bp.y:0.00},{Bp.z:0.00}){string.Join("+", hit.hits.Keys)}"); if (tail.Count > 30) tail.Dequeue(); hit.hits.Clear(); } if (e > Tol) { traced = true; Log($"  preset {preset}: first time off the reachable floor, frame {f}, heading {m.rig.yaw:0}, last 1.5 s: {string.Join(" ", tail)}"); } } if (e > e1) worstAt = Bp; if (f % 30 == 0 && Through(from, closed) == "inside") passed++; far += pc.Velocity.magnitude / 60; }
                input = default; Verdict($"{(later ? "finished street" : "roadworks")}, preset {preset}: random running, 60 s, {far:0} m, called back {m.Call.Turns - k0} times: furthest off the reachable floor {e:0.000} m at ({worstAt.x:0.0},{worstAt.y:0.0}), furthest below it {d:0.00} m, inside a house {passed}, safety net {lim.Corrections - c0}", e <= Tol && d <= .5f && passed == 0 && lim.Corrections == c0);
            }
            cam.enabled = true;
        }
        /// <summary>Criterion 3: presets 1 and 2 walk and run into gates a and g, 3 angles, 3 s each, with the father's call and the safety net off.</summary>
        IEnumerator Gates()
        {
            cam.enabled = false; m.Call.Cancel(); m.Call.enabled = false; lim.enabled = false;
            foreach (var (id, from, d, ground) in new[] { ("a", new Vector2(15.1f, 17.0f), Vector2.down, 1.15f), ("g", new Vector2(42.4f, 42.0f), Vector2.up, 3.55f) }) foreach (int preset in new[] { 1, 2 }) foreach (bool run in new[] { false, true }) foreach (float an in new[] { -25f, 0f, 25f })
            {
                m.SetPreset(preset); float off = m.Data.ReachDistance(from, preset, out float z); if (float.IsNaN(z)) { Verdict($"gate {id}: start is not on the reachable floor", false); continue; }
                var c = m.Data.All("closure").First(q => q.id == id).v; var mid = new Vector2((c[0] + c[2]) / 2, (c[1] + c[3]) / 2); Put(new Vector3(from.x, from.y, z)); yield return Settle(15); hit.hits.Clear(); Aim(Turn(d, an)); float far = -9, top = -9;
                for (int f = 0; f < 180; f++) { input = new PlayerInput { move = Vector2.up, run = run }; yield return null; float s = Vector2.Dot((Vector2)Bp - mid, d); far = Mathf.Max(far, s); if (s > -.8f) top = Mathf.Max(top, Bp.z - ground); }
                input = default; bool touched = hit.hits.ContainsKey("S1_Closure_" + id); Verdict($"gate {id}, preset {preset} {(run ? "run " : "walk")}, {an} deg: touched {touched}, body centre at most {far:0.000} m from the gate line (negative = in front), feet at most {top:0.000} m above the ground there, end ({Bp.x:0.00},{Bp.y:0.00},{Bp.z:0.00})", touched && far < -.06f && top < .10f);
            }
            m.SetPreset(1); m.ResetPlayer(); yield return null; m.Call.enabled = true; lim.enabled = true; cam.enabled = true;
        }
        Action<float> camTrack;
        /// <summary>Independent of the safety net: is the player inside a new building or just beyond a closure?</summary>
        string Through(Vector3 from, List<float[]> closed)
        {
            Vector2 p = Bp; foreach (var b in m.Data.All("building")) if (S1Data.Inside(p, S1Data.Poly(b.v, 2))) return "inside";
            foreach (var c in closed) { Vector2 a = new Vector2(c[0], c[1]), d = new Vector2(c[2], c[3]) - a, n = new Vector2(-d.y, d.x).normalized; float t = Vector2.Dot(p - a, d) / d.sqrMagnitude, s0 = Vector2.Dot((Vector2)from - a, n), s1 = Vector2.Dot(p - a, n); if (t > 0 && t < 1 && s0 * s1 < 0 && Mathf.Abs(s1) < 1.5f) return "beyond a closure"; }
            var hits = Physics.RaycastAll(pc.transform.position + Vector3.up * .4f, Vector3.up, 25f); foreach (var h in hits) if (h.collider.name.EndsWith("_Roof") || h.collider.name.StartsWith("BLD_")) under[h.collider.name] = Bp; return null;
        }
        readonly Dictionary<string, Vector3> under = new Dictionary<string, Vector3>();
        void Sample(int preset, ref float e, ref float drop) { var b = Bp; float d = m.Data.ReachDistance(b, preset, out float z); e = Mathf.Max(e, d); if (!float.IsNaN(z)) drop = Mathf.Max(drop, z - b.z); }
        // ---------- captures ----------
        // The picture is the Game view itself, read at the end of the frame. URP takes the MSAA of a camera with a target texture from that texture, so a separate render texture would not show what the player sees.
        // Needs an Editor window: in batch mode no Game view is drawn.
        UnityEditor.EditorWindow gameView; Color32[] shot;
        IEnumerator OpenGameView()
        {
            if (Application.isBatchMode) { Verdict("the captures need an Editor window: run_unity.sh window capture", false); yield break; }
            var t = typeof(UnityEditor.EditorWindow).Assembly.GetType("UnityEditor.GameView"); foreach (var o1 in Resources.FindObjectsOfTypeAll(t)) { var w1 = (UnityEditor.EditorWindow)o1; Log($"Game view found: {w1.position}, docked {w1.docked}"); w1.Close(); } yield return null; yield return null;   // exactly one Game view; run_unity.sh removes the window layout afterwards
            gameView = (UnityEditor.EditorWindow)ScriptableObject.CreateInstance(t); gameView.Show(); gameView.Focus(); cam.ResetAspect(); Vector2 size = new Vector2(1280, 741);
            for (int i = 0; i < 12 && (Screen.width != 1280 || Screen.height != 720 || i < 2); i++) { gameView.position = new Rect(60, 60, size.x, size.y); for (int k = 0; k < 5; k++) { gameView.Repaint(); yield return new WaitForEndOfFrame(); } float ppp = UnityEditor.EditorGUIUtility.pixelsPerPoint; size += new Vector2(1280 - Screen.width, 720 - Screen.height) / ppp; }
            int views = Resources.FindObjectsOfTypeAll(t).Length; Verdict($"Game view {Screen.width}x{Screen.height}, open Game views {views}, camera {cam.pixelWidth}x{cam.pixelHeight}, aspect {cam.aspect:0.000}", Screen.width == 1280 && Screen.height == 720 && views == 1 && Mathf.Abs(cam.aspect - 16f / 9) < .002f);
        }
        IEnumerator Shot(string n)
        {
            shot = null; m.enabled = false; for (int i = 0; i < 4; i++) { gameView.Repaint(); yield return new WaitForEndOfFrame(); }   // without the on-screen label
            var t = new Texture2D(Screen.width, Screen.height, TextureFormat.RGB24, false); t.ReadPixels(new Rect(0, 0, Screen.width, Screen.height), 0, 0); t.Apply(); m.enabled = true; var px = t.GetPixels32(); bool black = px.All(p => p.r + p.g + p.b < 12); File.WriteAllBytes($"{outDir}/captures/{n}.jpg", t.EncodeToJPG(88)); Verdict($"capture {n}: Game view {t.width}x{t.height}, camera to the screen {cam.targetTexture == null}, black {black}; {AaState()}", !black && t.width == 1280 && t.height == 720 && cam.targetTexture == null); if (!black) shot = px; Destroy(t);
        }
        UnityEngine.Rendering.Universal.UniversalRenderPipelineAsset Urp => (UnityEngine.Rendering.Universal.UniversalRenderPipelineAsset)GraphicsSettings.currentRenderPipeline;
        UnityEngine.Rendering.Universal.UniversalAdditionalCameraData CamData => cam.GetComponent<UnityEngine.Rendering.Universal.UniversalAdditionalCameraData>();
        string AaState() => $"MSAA {Urp.msaaSampleCount}, {CamData.antialiasing}, quality {CamData.antialiasingQuality}";
        void SetAa(bool on) { Urp.msaaSampleCount = on ? 4 : 1; CamData.antialiasing = on ? UnityEngine.Rendering.Universal.AntialiasingMode.SubpixelMorphologicalAntiAliasing : UnityEngine.Rendering.Universal.AntialiasingMode.None; }
        /// <summary>Criterion 8: reads the settings back before anything has touched them.</summary>
        IEnumerator AntiAliasing()
        {
            var on = Camera.allCameras; Log($"active cameras: {string.Join(", ", on.Select(c => c.name))}; pipeline asset {Urp.name}; {AaState()}; allowMSAA {cam.allowMSAA}, post-processing {CamData.renderPostProcessing}");
            Verdict("anti-aliasing on the active camera", on.Length == 1 && on[0] == cam && Urp.msaaSampleCount == 4 && cam.allowMSAA && CamData.renderPostProcessing && CamData.antialiasing == UnityEngine.Rendering.Universal.AntialiasingMode.SubpixelMorphologicalAntiAliasing && CamData.antialiasingQuality == UnityEngine.Rendering.Universal.AntialiasingQuality.High); yield break;
        }
        /// <summary>Looks round from eye height at places the player reaches, against a magenta background. A background pixel below the horizon is a hole in the ground or the end of the world.</summary>
        IEnumerator Holes()
        {
            lim.enabled = false; m.Call.Cancel(); m.Call.enabled = false; m.SetPreset(3); m.SetLater(false); yield return null; yield return null; m.rig.enabled = false; m.enabled = false; foreach (var r in pc.bodyRenderers) if (r != null) r.enabled = false;
            bool fog = RenderSettings.fog; RenderSettings.fog = false; var u = UnityEngine.Rendering.Universal.CameraExtensions.GetUniversalAdditionalCameraData(cam); u.renderPostProcessing = false; cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = new Color(1, 0, 1, 1); cam.nearClipPlane = .03f; cam.farClipPlane = 900; cam.orthographic = false; cam.fieldOfView = 60; int worst = 0;
            var eyes = new List<(string n, Vector2 p)>(); foreach (var r in m.Data.All("reachpoint")) eyes.Add(("reach " + r.id, new Vector2(r.v[0], r.v[1]))); var l = m.Data.Line("route_out"); for (int i = 0; i + 1 < l.Length; i++) for (float t = 0; t < 1; t += 2.5f / Mathf.Max(2.5f, ((Vector2)(l[i + 1] - l[i])).magnitude)) eyes.Add(("route", Vector2.Lerp(l[i], l[i + 1], t)));
            foreach (var q in new[] { new Vector2(25.4f, 11.75f), new Vector2(23.8f, 11.9f), new Vector2(27.0f, 11.9f), new Vector2(25.4f, 12.05f), new Vector2(26.4f, 12.0f), new Vector2(24.6f, 12.0f), new Vector2(25.4f, 13.4f) }) eyes.Add(("sidewalk and stair", q)); foreach (var r in m.Data.All("viewadd")) eyes.Add(("view " + r.id, new Vector2(r.v[0], r.v[1])));   // the views from the road too: slits at the foot of the kerb are visible only from there
            foreach (var q in new[] { new Vector2(13.5f, 10f), new Vector2(25.4f, 12.05f), new Vector2(35f, 10f), new Vector2(25.6f, 17.1f) }) eyes.Add(("view of the seventh mockup", q));   // its other two capture positions are among this mockup's own
            var rt = new RenderTexture(1280, 720, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB); var tx = new Texture2D(1280, 720, TextureFormat.RGB24, false); int near = 0, edge = 0, views = 0; var by = new Dictionary<string, int>(); cam.targetTexture = rt; float th = Mathf.Tan(30 * Mathf.Deg2Rad);
            foreach (var (n, p) in eyes)
            {
                float z = -99; foreach (var h in Physics.RaycastAll(S1Data.U(p.x, p.y, 12), Vector3.down, 20, ~0, QueryTriggerInteraction.Ignore)) if ((h.collider.name.StartsWith("TERRAIN_") || h.collider.name.StartsWith("S1_Street_") || h.collider.name.StartsWith("S1_Lot") || h.collider.name.StartsWith("S1_HomeStair") || h.collider.name.StartsWith("S1_STAIR")) && h.point.y > z) z = h.point.y; if (z < -50) { Log($"no ground at {p}"); continue; }
                foreach (float eh in new[] { 1.0f, 1.6f }) foreach (float pitch in new[] { 31f, 75f }) for (int k = 0; k < (pitch > 60 ? 3 : 4); k++)
                {
                    cam.transform.SetPositionAndRotation(S1Data.U(p.x, p.y, z + eh), Quaternion.Euler(pitch, k * (pitch > 60 ? 120 : 90), 0)); cam.Render(); RenderTexture.active = rt; tx.ReadPixels(new Rect(0, 0, 1280, 720), 0, 0); views++; var px = tx.GetRawTextureData<byte>(); var ct = cam.transform; Vector3 f = ct.forward, ri = ct.right * th * 1280 / 720, up = ct.up * th;
                    int vn = 0, vi = 0; for (int y = 0; y < 720; y++) for (int x = 0; x < 1280; x++)
                    {
                        int j = (y * 1280 + x) * 3; if (px[j] < 200 || px[j + 1] > 60 || px[j + 2] < 200) continue; var d = f + ri * ((x + .5f) / 640 - 1) + up * ((y + .5f) / 360 - 1); if (d.y > -.02f) continue;
                        if (++vn > 200000) break; var g = S1Data.B(ct.position + d * (eh / -d.y)); bool inside = g.x > 0 && g.x < 60 && g.y > -4 && g.y < 60; if (inside) near++; else edge++; if (inside) vi++; if ((vn & 15) != 1 && vn > 400) continue; string key = (inside ? "hole near " : "world edge toward ") + $"({(inside ? Mathf.Round(g.x) : Mathf.Clamp(Mathf.Round(g.x / 20) * 20, -100, 160))}, {(inside ? Mathf.Round(g.y) : Mathf.Clamp(Mathf.Round(g.y / 20) * 20, -100, 160))}) seen from {n} ({p.x:0.0}, {p.y:0.0})"; by.TryGetValue(key, out int c); by[key] = c + 1;
                    }
                    if (vi > worst) { worst = vi; File.WriteAllBytes($"{Application.dataPath}/../../work/holes_worst.png", tx.EncodeToPNG()); Log($"  worst view so far: {vi} pixels from {n} ({p.x:0.0}, {p.y:0.0}), eye {eh} m above z {z:0.00}, pitch {pitch}, turn {k}"); }
                }
                yield return null;
            }
            RenderTexture.active = null; cam.targetTexture = null; rt.Release(); Verdict($"background seen below the horizon, {eyes.Count} places, {views} views: {near} pixels inside the neighborhood", near == 0); Log($"  toward the outside: {edge} pixels"); foreach (var k in by.OrderByDescending(q => q.Value).Take(40)) Log($"  {k.Value} px {k.Key}");
        }
        IEnumerator Captures()
        {
            lim.enabled = false; m.Call.Cancel(); m.Call.enabled = false; m.SetPreset(3);   // views outside the reachable floor
            IEnumerator Go(string file, float[] v) { m.Teleport(S1Data.U(v[0], v[1], v[2] + .03f), S1Data.Yaw(v[3])); m.rig.pitch = 0; yield return Settle(150); var b = Bp; Log($"{file}: player ({b.x:0.00},{b.y:0.00},{b.z:0.00}), camera {S1Data.B(cam.transform.position).ToString("0.00")}"); }
            yield return OpenGameView(); if (gameView == null) yield break;
            foreach (var r in m.Data.All("viewadd")) { yield return Go(r.id, r.v); yield return Shot(r.id + "_eye1m"); }
            const string N = "terrace_railing_and_barred_windows"; yield return Go(N, new[] { 23.6f, 14.5f, 2.43f, 250f });
            SetAa(false); yield return null; yield return Shot(N + "_aa_off"); var off = shot; float t0 = 0, t1 = 0; yield return FrameMs(v => t0 = v); SetAa(true); yield return null; yield return Shot(N + "_aa_on"); var on = shot; yield return FrameMs(v => t1 = v); if (off == null || on == null) yield break;
            int diff = 0; for (int i = 0; i < off.Length; i++) if (Mathf.Abs(off[i].r - on[i].r) + Mathf.Abs(off[i].g - on[i].g) + Mathf.Abs(off[i].b - on[i].b) > 45) diff++;
            Verdict($"off and on differ clearly in {diff} of {off.Length} pixels", diff > 1000); Log($"whole Editor frame with the 1280x720 Game view, 300 frames each: {t0:0.00} ms off, {t1:0.00} ms on");
        }
        IEnumerator FrameMs(Action<float> set) { for (int i = 0; i < 30; i++) { gameView.Repaint(); yield return new WaitForEndOfFrame(); } var w = System.Diagnostics.Stopwatch.StartNew(); for (int i = 0; i < 300; i++) { gameView.Repaint(); yield return new WaitForEndOfFrame(); } set(w.ElapsedMilliseconds / 300f); }
    }
}
#endif
