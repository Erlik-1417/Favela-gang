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
    /// <summary>Scripted Play Mode run through the real PlayableController. Only starts with -s1SelfTest walk|short|stair|side|edge|reach|call|beat|push|random|fence|capture (comma separated) on the command line.</summary>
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
            foreach (var (k, f) in new (string, Func<IEnumerator>)[] { ("walk", Walks), ("short", ShortCut), ("reach", Reaches), ("call", Calls), ("beat", Beat), ("push", Pushes), ("random", RandomRuns), ("stair", StairRuns), ("side", Sidewalks), ("edgectl", EdgeControl), ("edge", EdgeRuns), ("fence", FenceRuns), ("capture", Captures), ("holes", Holes) })
            {
                if (!what.Split(',').Contains(k)) continue; m.SetLater(false); m.SetGate(false); m.SetPreset(1); m.ResetPlayer(); yield return Settle(5); float t0 = Time.realtimeSinceStartup; int e0 = errors; yield return f(); Verdict($"Console errors during this part: {errors - e0}", errors == e0); Debug.Log($"S1T part {k} took {Time.realtimeSinceStartup - t0:0} s real time"); File.WriteAllText($"{outDir}/data/play_{k}.txt", o.ToString()); o.Clear();
            }
            Verdict($"Console errors during Play Mode: {errors} {string.Join(" | ", errs)} (not counted: {searchErrs} known Editor exception from UnityEditor.Search startup indexing)", errors == 0);
            File.WriteAllText($"{outDir}/data/play_console.txt", o.ToString()); Debug.Log(ok ? "S1TEST_OK" : "S1TEST_FAIL"); UnityEditor.EditorApplication.Exit(ok ? 0 : 1);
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
        IEnumerator Walks()
        {
            var outp = m.Data.Line("route_out").ToList(); var pas = m.Data.Line("passage").ToList(); var back = Enumerable.Reverse(outp).ToList();
            int ia = outp.FindIndex(p => (p - pas[0]).magnitude < .01f), ib = outp.FindIndex(p => (p - pas[pas.Count - 1]).magnitude < .01f);
            var shortOut = outp.Take(ia).Concat(pas).Concat(outp.Skip(ib + 1)).ToList(); var shortBack = Enumerable.Reverse(shortOut).ToList();
            foreach (int preset in new[] { 1, 2 })
            {
                string n = preset == 1 ? "child" : "adult"; m.SetPreset(preset); m.ResetPlayer(); yield return Settle(20);
                int tx = m.Call.TextCount; yield return Follow(outp, false, 3); Report($"{n} walk, gate closed, door to lot", true); yield return Follow(back, false, 3); Report($"{n} walk, gate closed, lot to door", true);
                Log($"  on-screen counter after both: {m.Walked:0.0} m, {m.Elapsed:0.0} s"); Verdict($"{n}: father texts on the route: {m.Call.TextCount - tx}", m.Call.TextCount == tx);
                m.ResetPlayer(); yield return Settle(10); yield return Follow(outp, true, 3); Report($"{n} run, gate closed, door to lot");
                m.SetGate(true); yield return Follow(shortBack, false, 3); Report($"{n} walk, gate open, lot to door through the passage"); yield return Follow(shortOut, false, 3); Report($"{n} walk, gate open, door to lot through the passage");
                m.ResetPlayer(); yield return Settle(10); Verdict($"{n}: reset closes the gate and returns to the start", !m.GateOpen && ((Vector2)Bp - new Vector2(25.45f, 16.2f)).magnitude < .1f);
                var toGate = outp.Take(ia).Concat(pas).ToList(); yield return Follow(toGate, false, 4); GateLine("lane side", false);
                Put(outp[ib]); yield return Settle(10); yield return Follow(Enumerable.Reverse(pas).ToList(), true, 4); GateLine("market side", true);
                void GateLine(string side, bool beyond) { var g = m.Data.One("gate").v; float r = (g[2] + 90f) * Mathf.Deg2Rad, along = Vector2.Dot((Vector2)Bp - new Vector2(g[0], g[1]), new Vector2(Mathf.Cos(r), Mathf.Sin(r))); Verdict($"{n}: closed gate stops the player from the {side} ({Mathf.Abs(along):0.00} m before the gate line)", !wr.done && (beyond ? along > 0 : along < 0)); }
            }
        }
        void Put(Vector3 b) { m.Teleport(S1Data.U(b.x, b.y, b.z + .03f), m.rig.yaw); }
        /// <summary>Criterion 5: preset 1 walks to every reach point, starting on the route. Then the camera loop around the open ground.</summary>
        IEnumerator Reaches()
        {
            foreach (bool later in new[] { false, true }) foreach (var t in later ? m.Data.All("reachpoint").Concat(m.Data.All("reachpoint_later")).ToList() : m.Data.All("reachpoint").ToList())
            {
                m.SetLater(later); m.SetPreset(1); m.SetGate(false); m.Call.Cancel();
                var goal = new Vector2(t.v[0], t.v[1]); var row = m.Data.All(later ? "path_later" : "path").FirstOrDefault(q => q.id == t.id); if (row == null) { Verdict($"reach point {t.id} ({goal.x},{goal.y}): no path", false); continue; }
                var l = new List<Vector3>(); for (int i = 0; i < row.v.Length; i += 3) l.Add(new Vector3(row.v[i], row.v[i + 1], row.v[i + 2])); Put(l[0]); yield return Settle(10); int c0 = lim.Corrections; l.Add(new Vector3(goal.x, goal.y, 0)); yield return Follow(l.Skip(1).ToList(), false, 3);
                float d = ((Vector2)Bp - goal).magnitude; Verdict($"{(later ? "finished street" : "roadworks")}, reach point {t.id} ({goal.x},{goal.y}): from the route at ({l[0].x:0.0},{l[0].y:0.0}), {wr.dist:0.0} m walked, ends {d:0.00} m from it at z {Bp.z:0.00}, longest without progress {wr.stuck:0.00} s, safety net {lim.Corrections - c0}", d <= .3f && lim.Corrections == c0);
            }
        }
        IEnumerator ShortCut()
        {
            m.SetLater(true); var r = m.Data.Line("shortcut").ToList(); var back = Enumerable.Reverse(r).ToList(); foreach (int preset in new[] { 1, 2 }) foreach (bool run in new[] { false, true })
            {
                string n = (preset == 1 ? "child" : "adult") + (run ? " run" : " walk"); m.SetPreset(preset); m.ResetPlayer(); yield return Settle(20); Verdict($"{n}: R keeps the finished street", m.Later); int tx = m.Call.TextCount;
                yield return Follow(r, run, 3); Report($"{n}, finished street, door to lot"); Verdict($"  length {wr.dist:0.0} m within 20 +- 2", Mathf.Abs(wr.dist - 20) <= 2); yield return Follow(back, run, 3); Report($"{n}, finished street, lot to door"); Verdict($"  length {wr.dist:0.0} m within 20 +- 2; father texts {m.Call.TextCount - tx}", Mathf.Abs(wr.dist - 20) <= 2 && m.Call.TextCount == tx);
            }
            m.SetPreset(1); Put(new Vector3(31.0f, 24.5f, 2.43f)); yield return Settle(10); m.SetLater(false); yield return Settle(5); Verdict($"K back to the roadworks while standing in the lane: the player starts again at the door ({Bp.x:0.0},{Bp.y:0.0})", ((Vector2)Bp - new Vector2(25.45f, 16.2f)).magnitude < .1f);
            Put(new Vector3(15.4f, 28f, 2.05f)); yield return Settle(10); m.SetLater(true); yield return Settle(5); Verdict("K elsewhere leaves the player where it stands", ((Vector2)Bp - new Vector2(15.4f, 28f)).magnitude < .1f);
        }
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
                r.minY = Mathf.Min(r.minY, b.y); bool near = c.Depth(pl, b, out float d1, out float d2); if (near) { if (d2 > r.over) { r.over = d2; r.side = id != "cadde" ? "-" : b.y < 11.4f ? "south" : b.x < 23.4f ? "west" : b.x > 27.2f ? "east" : "-"; } } if (Mathf.Abs(Mathf.DeltaAngle(yaw, m.rig.yaw)) > .01f) r.yawKept = false;
                if (!r.first && c.FirstCalls > f0) { r.first = true; r.firstAt = d1; r.t1 = c.Text; }
                if (tTurn < 0 && c.Turns > t0) { r.second = true; tTurn = time; r.t2 = c.Text; }
                if (tTurn >= 0) { float cd = m.rig.Distance; r.camMin = Mathf.Min(r.camMin, cd); r.camSum += cd; r.camN++; if (r.back < 0 && d2 < 0) r.back = time - tTurn; if (!c.Active) { r.control = time - tTurn; break; } }
            }
            input = default; r.end = Bp; r.blocked = c.Blocked > bl0; r.corr = lim.Corrections - c0; cr = r; callRec.Add(string.Join(",", tag.Replace(",", ""), r.over.ToString("0.000"), r.back.ToString("0.00"), r.control.ToString("0.00"), r.camMin.ToString("0.00"), (r.camSum / Mathf.Max(1, r.camN)).ToString("0.00")));
        }
        IEnumerator Calls()
        {
            callRec = new List<string> { "run,overshoot_m,back_inside_s,control_back_s,camera_min_m,camera_mean_m" }; float limitJump = .003f;
            var sideCount = new Dictionary<string, int>();
            foreach (bool later in new[] { false, true })
            {
                m.SetLater(later); var sets = new List<(string id, string n, Vector3[] from, Vector2 d, float[] an, bool needFirst)>
                {
("cadde", "street, straight down the stair", new[] { new Vector3(25.45f, 15.1f, 2.42f) }, Vector2.down, new[] { -40f, -20f, 0f, 20f, 40f }, true),
                    ("cadde", "street, west side", new[] { new Vector3(25.45f, 15.1f, 2.42f), new Vector3(24.95f, 11.9f, 0) }, Vector2.left, new[] { -14f, -7f, 0f, 7f, 14f }, true), ("cadde", "street, east side", new[] { new Vector3(25.45f, 15.1f, 2.42f), new Vector3(25.95f, 11.9f, 0) }, Vector2.right, new[] { -14f, -7f, 0f, 7f, 14f }, true),
                    ("cadde", "street, corner (27.2,12.4)", new[] { new Vector3(25.45f, 15.1f, 2.42f), new Vector3(25.95f, 11.9f, 0) }, Vector2.right, new[] { 18f, 24f, 30f, 38f, 46f }, true),
                    ("ust", "upper street", new[] { new Vector3(24.35f, 52.2f, 4.25f) }, Vector2.up, new[] { -24f, -12f, 0f, 9f, 18f }, true),
                    ("dogu", "east of the lot", new[] { new Vector3(45.6f, 40.5f, 3.4f) }, Vector2.right, new[] { -24f, -12f, 0f, 12f, 24f }, true)
                };
                foreach (var s in sets) foreach (int preset in new[] { 1, 2 }) foreach (bool run in new[] { false, true })
                {
                    m.SetPreset(preset); int bad = 0; float over = 0, back = 0, ctl = 0, jump = 0, cam0 = 9, camS = 0, sp = 0; int corr = 0, blk = 0; float minY = 99; var texts = new HashSet<string>(); var sides = new List<string>(); var notes = new List<string>(); foreach (float an in s.an)
                    {
                        m.Call.Cancel(); Put(s.from[0]); yield return Settle(15); Aim(s.from.Length > 1 ? Vector2.down : Turn(s.d, an)); yield return Settle(90); yield return OneCall(s.id, Turn(s.d, an), run, $"{(later ? "finished" : "roadworks")} {s.n} preset {preset} {(run ? "run" : "walk")} {an}", s.from.Length > 1 ? (Vector2)s.from[1] : (Vector2?)null); var r = cr; sides.Add(r.side); sideCount[r.side] = sideCount.TryGetValue(r.side, out int sc) ? sc + 1 : 1;
                        bool good = r.second && (r.first || !s.needFirst) && r.over <= .3f && r.back >= 0 && r.back <= 3 && r.control >= 0 && r.control <= 3.001f && r.jump <= limitJump && r.yawKept && r.corr == 0 && (s.id != "cadde" || preset != 1 || r.minY > 11.25f); if (r.blocked) blk++; minY = Mathf.Min(minY, r.minY); texts.Add(r.t1); texts.Add(r.t2);
                        if (!good) { bad++; notes.Add($"{an} deg: first {r.first} second {r.second} over {r.over:0.00} back {r.back:0.00} control {r.control:0.00} jump {r.jump:0.0000} yaw kept {r.yawKept} net {r.corr} end ({r.end.x:0.00},{r.end.y:0.00})"); }
                        over = Mathf.Max(over, r.over); back = Mathf.Max(back, r.back); ctl = Mathf.Max(ctl, r.control); jump = Mathf.Max(jump, r.jump); cam0 = Mathf.Min(cam0, r.camMin); camS += r.camSum / Mathf.Max(1, r.camN); sp = Mathf.Max(sp, r.speed); corr += r.corr;
                    }
                    texts.Remove(""); Verdict($"{(later ? "finished street" : "roadworks")}, {s.n}, preset {preset} {(run ? "run " : "walk")}: 5 runs, bad {bad}; past the turn line {over:0.00} m, back inside after {back:0.00} s, control after {ctl:0.00} s, frame move above speed {jump:0.0000} m, top speed {sp:0.00}, camera distance min {cam0:0.00} mean {camS / 5:0.00}, walk back ended early by an obstacle {blk}, texts seen {texts.Count}{(s.id == "cadde" ? $", southmost y {minY:0.00}, sides crossed " + string.Join(" ", sides) : "")} {string.Join(" | ", notes)}", bad == 0);
                }
            }
            Verdict($"street: runs per side of the turn line: {string.Join(", ", sideCount.Where(k => k.Key != "-").Select(k => k.Key + " " + k.Value))}", new[] { "south", "west", "east" }.All(k => sideCount.ContainsKey(k) && sideCount[k] >= 5));
            // the first text comes back only after 4 s inside; the texts take turns
            m.SetLater(false); m.SetPreset(1); m.ResetPlayer(); m.Call.Cancel(); Put(new Vector3(25.45f, 14.2f, 2.1f)); yield return Settle(10); int n0 = m.Call.FirstCalls; IEnumerator Out(float s) { Aim(Vector2.down); input = new PlayerInput { move = Vector2.up }; for (int i = 0; i < s * 60; i++) yield return null; } IEnumerator In(float s) { Aim(Vector2.up); input = new PlayerInput { move = Vector2.up }; for (int i = 0; i < s * 60; i++) yield return null; input = default; }
            yield return Out(1.1f); int n1 = m.Call.FirstCalls; float sSlow = new Vector2(pc.Velocity.x, pc.Velocity.z).magnitude; yield return In(1.2f); yield return Settle(60); yield return Out(1.3f); int n2 = m.Call.FirstCalls; yield return In(1.6f); yield return Settle(300); yield return Out(1.4f); int n3 = m.Call.FirstCalls; input = default;
            Verdict($"first text: shown {n1 - n0} on the way out, {n2 - n1} again after about 2 s inside, {n3 - n2} after more than 4 s inside; child speed beyond the line {sSlow:0.00} m/s (60 % of {m.BaseWalk:0.00})", n1 - n0 == 1 && n2 == n1 && n3 - n2 == 1 && Mathf.Abs(sSlow - .6f * m.BaseWalk) < .02f);
            File.WriteAllLines($"{outDir}/data/call_runs.csv", callRec);
        }
        /// <summary>Criterion 8: 60 s of holding a direction outward and 60 s of random input per place, preset and state.</summary>
        IEnumerator Beat()
        {
            cam.enabled = false; foreach (bool later in new[] { false, true }) foreach (int preset in new[] { 1, 2 }) foreach (var (id, from, d) in new[] { ("cadde", new Vector3(25.4f, 11.9f, .92f), Vector2.down), ("ust", new Vector3(24.35f, 52.2f, 4.25f), Vector2.up), ("dogu", new Vector3(46.8f, 40.5f, 3.4f), Vector2.right) }) foreach (bool random in new[] { false, true })
            {
                m.SetLater(later); m.SetPreset(preset); m.Call.Cancel(); Put(from); input = default; yield return Settle(10); var pl = m.Call.Places.First(q => q.id == id); var rnd = new System.Random(5 + preset); float over = -9, held = 0, worstHeld = 0, minY = 99; int t0 = m.Call.Turns, c0 = lim.Corrections; Vector3 at = default; var place = new Vector2(from.x, from.y);
                for (int f = 0; f < 3600; f++)
                {
                    if (f % (random ? 30 : 600) == 0) { float an = random ? rnd.Next(-110, 111) : new[] { 0f, 35f, -35f, 65f, -65f, 15f }[f / 600]; Aim(Turn(d, an)); input = new PlayerInput { move = random && rnd.Next(6) == 0 ? new Vector2(rnd.Next(-1, 2), rnd.Next(-1, 2)) : Vector2.up, run = !random || rnd.Next(3) > 0 }; }
                    yield return null; if (m.Call.Depth(pl, Bp, out _, out float d2) && d2 > over) { over = d2; at = Bp; } held = m.Call.Active ? held + Time.deltaTime : 0; worstHeld = Mathf.Max(worstHeld, held); if (id == "cadde") minY = Mathf.Min(minY, Bp.y); if (((Vector2)Bp - place).magnitude > 14) { Put(from); }
                }
                input = default; for (int f = 0; f < 200; f++) yield return null; int t1 = m.Call.Turns; for (int f = 0; f < 480; f++) yield return null; int after = m.Call.Turns - t1 + (m.Call.Active ? 1 : 0); Verdict($"{(later ? "finished street" : "roadworks")}, {id}, preset {preset}, {(random ? "random input" : "held outward")} 60 s: called back {m.Call.Turns - t0} times, furthest past the turn line {over:0.00} m at ({at.x:0.0},{at.y:0.0}), longest without control {worstHeld:0.00} s, calls in the 8 s after the keys are released {after}{(id == "cadde" ? $", southmost y {minY:0.00}" : "")}, safety net {lim.Corrections - c0}", after == 0 && (id != "cadde" || preset != 1 || minY > 11.25f) && over <= .5f && worstHeld <= 3.001f && m.Call.Turns > t0 && lim.Corrections == c0);
            }
            cam.enabled = true;
        }
        /// <summary>Criterion 4: every fence segment, nine angles at three places, walking and running.</summary>
        IEnumerator FenceRuns()
        {
            cam.enabled = false; foreach (int preset in new[] { 1, 2 }) foreach (var f in m.Data.All("fence")) foreach (bool run in new[] { false, true })
            {
                m.SetPreset(preset); Vector2 a = new Vector2(f.v[0], f.v[1]), b = new Vector2(f.v[2], f.v[3]), n = new Vector2(-(b - a).y, (b - a).x).normalized, side = new Vector2(25.5f, 15); if (Vector2.Dot(side - a, n) < 0) n = -n; int runs = 0, passed = 0, fell = 0, touched = 0; float top = 0;
                foreach (float u in new[] { .25f, .5f, .75f }) for (int an = -60; an <= 60; an += 15)
                {
                    Vector3 from = default; bool found = false; foreach (float off in new[] { .9f, .7f, .5f, .35f }) { var st = Vector2.Lerp(a, b, u) + n * off; if (m.Data.ReachDistance(st, preset, out float z) < .08f) { from = new Vector3(st.x, st.y, z); found = true; break; } } if (!found) continue; runs++; m.Call.Cancel(); Put(from); input = default; yield return null; yield return null;
                    Aim(Turn(-n, an)); input = new PlayerInput { move = Vector2.up, run = run }; hit.hits.Clear(); bool low = false, cr2 = false; Vector2 pv = Bp; for (int k = 0; k < 120; k++) { yield return null; cr2 |= Crossed(pv, Bp, a, b); pv = Bp; if (Bp.z < from.z - .7f) low = true; if (Mathf.Abs(Vector2.Dot((Vector2)Bp - a, n)) < .5f) top = Mathf.Max(top, Bp.z - from.z); }
                    if (cr2) passed++; if (low) fell++; if (hit.hits.Keys.Any(k => k.StartsWith("S1_Fence"))) touched++;
                }
                input = default; Verdict($"preset {preset} {(run ? "run " : "walk")}, fence {f.id}: {runs} runs at -60 to 60 degrees, passed {passed}, fell into the trench {fell}, touched the fence {touched}, highest rise beside it {top:0.00} m", passed == 0 && fell == 0 && runs >= 9);
            }
            // the lot side: tape and sign, from the lot
            var signCol = FindObjectsByType<Collider>(FindObjectsSortMode.None).First(c => c.name == "S1_Sign"); foreach (bool sign in new[] { true, false }) foreach (int preset in new[] { 1, 2 }) foreach (bool run in new[] { false, true })
            {
                signCol.enabled = sign; m.SetPreset(preset); var t = m.Data.One("tape").v; Vector2 a = new Vector2(t[0], t[1]), b = new Vector2(t[2], t[3]), n = new Vector2(-(b - a).y, (b - a).x).normalized; if (Vector2.Dot(new Vector2(33.2f, 31) - a, n) < 0) n = -n; int runs = 0, passed = 0, low = 0, tp = 0, sg = 0; float top = 0;
                foreach (float u in new[] { .1f, .3f, .5f, .7f, .9f }) for (int an = -60; an <= 60; an += 15)
                {
                    var at = Vector2.Lerp(a, b, u); Vector3 from = default; bool found = false; foreach (float off in new[] { 2.2f, 1.8f, 1.5f, 1.2f, .9f, .6f }) { var st = at + Turn(n, an) * off; if (m.Data.ReachDistance(st, preset, out float z) < .08f) { from = new Vector3(st.x, st.y, z); found = true; break; } } if (!found) continue; runs++; m.Call.Cancel(); Put(from); input = default; yield return null; yield return null;
                    Aim(-Turn(n, an)); input = new PlayerInput { move = Vector2.up, run = run }; hit.hits.Clear(); bool cr2 = false, l2 = false; Vector2 pv = Bp; for (int k = 0; k < 210; k++) { yield return null; cr2 |= Crossed(pv, Bp, a, b); pv = Bp; if (Bp.z < from.z - .7f) l2 = true; top = Mathf.Max(top, Bp.z - from.z); }
                    if (cr2) passed++; if (l2) low++; if (hit.hits.ContainsKey("S1_Tape")) tp++; if (hit.hits.ContainsKey("S1_Sign")) sg++;
                }
                input = default; Verdict($"preset {preset} {(run ? "run " : "walk")}, {(sign ? "tape and sign" : "tape alone, sign collider switched off for this test,")} from the lot: {runs} runs at -60 to 60 degrees, passed {passed}, fell into the trench {low}, touched the tape {tp}, touched the sign {sg}, highest rise {top:0.00} m", passed == 0 && low == 0 && runs >= 9 && (sign ? sg > 0 : tp > 0));
            }
            signCol.enabled = true;
            cam.enabled = true;
        }
        List<(Vector3 p, Vector2 d, string n)> PushPoints(int preset) => m.Data.All($"push{m.Data.State}_{preset}").Select(r => (new Vector3(r.v[0], r.v[1], r.v[2]), new Vector2(r.v[3], r.v[4]), $"#{r.id} ({r.v[0]:0.0},{r.v[1]:0.0})")).ToList();
        List<float[]> Closed() { var l = m.Data.All("closure").Select(c => c.v).ToList(); l.AddRange(m.Data.All("lanewall").Select(c => c.v)); if (!m.Later) { l.AddRange(m.Data.All("fence").Select(c => c.v)); l.Add(m.Data.One("tape").v); } l.Add(m.Data.One("yard").v); var g = m.Data.One("gate").v; float r = g[2] * Mathf.Deg2Rad; var d = new Vector2(Mathf.Cos(r), Mathf.Sin(r)) * g[3] / 2; l.Add(new[] { g[0] - d.x, g[1] - d.y, g[0] + d.x, g[1] + d.y }); return l; }
        const float Tol = .25f;   // how far the body centre may be from the nearest cell of the reachable floor (cells are 0.1 m, contact skin 0.02 m)
        /// <summary>Criteria 6 and 7: run outward every metre along the whole edge of the reachable floor, all gates shut.</summary>
        IEnumerator Pushes()
        {
            cam.enabled = false; m.SetGate(false); var closed = Closed();
            foreach (bool later in new[] { false, true }) foreach (int preset in new[] { 1, 2 })
            {
                m.SetLater(later); closed = Closed(); string stn = later ? "finished street, " : "roadworks, "; int called = 0; float air = 0; string airAt = "";
                m.SetPreset(preset); var pts = PushPoints(preset); int esc = 0, fall = 0, still = 0; var limits = new List<string>(); var bad = new List<string>(); var loose = new List<string>(); float worst = 0, worstDrop = 0; var by = new SortedDictionary<string, int>();
                foreach (var t in pts)
                {
                    m.Call.Cancel(); int k0 = m.Call.Turns; Put(t.p); input = default; yield return null; yield return null; int c0 = lim.Corrections; Aim(t.d); input = new PlayerInput { move = Vector2.up, run = true }; float e = 0, drop = 0, peak = Bp.z; var seen = new HashSet<string>(); var tr = new List<string>();
                    int frames = preset == 1 ? 110 : 80; for (int f = 0; f < frames || seen.Count == 0 && m.Call.Turns == k0 && f < 400; f++) { hit.hits.Clear(); yield return null; Sample(preset, ref e, ref drop); if (pc.Grounded) { if (peak - Bp.z > air) { air = peak - Bp.z; airAt = $"{t.n} to ({Bp.x:0.0},{Bp.y:0.0},{Bp.z:0.0})"; } peak = Bp.z; } foreach (var k in hit.hits.Keys) seen.Add(k); if (f % 4 == 0) tr.Add($"({Bp.x:0.00},{Bp.y:0.00},{Bp.z:0.00}){string.Join("+", hit.hits.Keys)}"); }
                    string last = string.Join("+", hit.hits.Keys.OrderBy(k => k)); bool cl = m.Call.Turns > k0; if (cl) called++; if (seen.Count == 0 && !cl) { still++; loose.Add($"{t.n} ends at ({Bp.x:0.0},{Bp.y:0.0})"); } string key = cl ? "(the father's call)" : seen.Count == 0 ? "(nothing touched)" : last == "" ? "(slid along) " + string.Join("+", seen.OrderBy(k => k)) : last; by.TryGetValue(key, out int cnt); by[key] = cnt + 1;
                    if (lim.Corrections > c0) limits.Add($"{t.n} at ({Bp.x:0.00},{Bp.y:0.00},{Bp.z:0.00})"); string through = Through(t.p, closed); worst = Mathf.Max(worst, e); worstDrop = Mathf.Max(worstDrop, drop); if (e > Tol || through != null) esc++; if (drop > .5f) fall++;
                    if ((e > Tol || through != null || drop > .5f) && bad.Count < 25) bad.Add($"{t.n}: {through} off the reachable floor {e:0.00}, below it {drop:0.00}, at ({Bp.x:0.00},{Bp.y:0.00},{Bp.z:0.00}), every 4th frame: {string.Join(" ", tr)}");
                }
                input = default; Log($"{stn}preset {preset}: deepest free drop onto reachable ground {air:0.00} m {airAt}; called back in {called} pushes");
                Verdict($"{stn}preset {preset}: {pts.Count} outward pushes at run speed: escapes {esc}, falls {fall}, furthest off the reachable floor {worst:0.000} m, furthest below it {worstDrop:0.00} m", esc == 0 && fall == 0); foreach (var b in bad) Log("   " + b);
                Verdict($"{stn}preset {preset}: stopped by the safety net {limits.Count} times {string.Join("; ", limits)}", limits.Count == 0);
                Verdict($"{stn}preset {preset}: pushes that touched nothing and were not called back {still} {string.Join("; ", loose)}", still == 0); Log($"preset {preset}: what stopped the player, by object: " + string.Join(", ", by.OrderByDescending(k => k.Value).Select(k => $"{k.Key} {k.Value}")));
            }
            Log("roofs or eaves overhead at the end of a push (an eave over the lane is normal): " + string.Join(", ", under.Select(k => $"{k.Key} ({k.Value.x:0.0},{k.Value.y:0.0})")));
            // every closure at run speed: 3 places across it, straight and 35 degrees to each side
            m.SetLater(true); closed = Closed(); var names = m.Data.All("closure").Select(c => c.id).Append("d").Concat(m.Data.All("lanewall").Select(c => "lane wall " + c.id)).ToList(); var tmp = closed.ToList(); int nc = m.Data.All("closure").Count(), nl = m.Data.All("lanewall").Count(); closed = tmp.Take(nc).Append(tmp[tmp.Count - 1]).Concat(tmp.Skip(nc).Take(nl)).ToList();
            foreach (int preset in new[] { 1, 2 })
            {
                m.SetPreset(preset); float rad = pc.GetComponent<CharacterController>().radius; for (int ci = 0; ci < names.Count; ci++)
                {
                    var c = closed[ci]; Vector2 a = new Vector2(c[0], c[1]), b = new Vector2(c[2], c[3]), dir = (b - a).normalized, n0 = new Vector2(-dir.y, dir.x);
                    foreach (var n in new[] { n0, -n0 })
                    {
                        int bad = 0, touched = 0, runs = 0; foreach (float u in new[] { .3f, .5f, .7f }) foreach (float an in new[] { -35f, 0f, 35f })
                        {
                            Vector3 from = default; bool found = false; foreach (float off in new[] { .9f, .7f, .5f }) { var st = Vector2.Lerp(a, b, u) + n * off; if (m.Data.ReachDistance(st, preset, out float z) < .08f) { from = new Vector3(st.x, st.y, z); found = true; break; } } if (!found) continue; runs++;
                            Put(from); input = default; yield return null; yield return null; float r = an * Mathf.Deg2Rad; var w = -n; Aim(new Vector2(w.x * Mathf.Cos(r) - w.y * Mathf.Sin(r), w.x * Mathf.Sin(r) + w.y * Mathf.Cos(r))); input = new PlayerInput { move = Vector2.up, run = true }; hit.hits.Clear(); bool cr2 = false; Vector2 pv = Bp; for (int f = 0; f < 90; f++) { yield return null; cr2 |= Crossed(pv, Bp, a, b); pv = Bp; }
                            if (cr2) bad++; if (hit.hits.Keys.Any(k => k.StartsWith("S1_Closure_" + names[ci]) || k == "S1_LaneWall_" + names[ci].Substring(names[ci].Length - 1) && names[ci].StartsWith("lane") || names[ci] == "d" && k == "S1_GateLeaf")) touched++;
                        }
                        input = default; if (runs > 0) Verdict($"preset {preset}: closure {names[ci]}{(names[ci] == "d" ? (n == n0 ? " (one side)" : " (other side)") : "")}, {runs} runs into it: passed {bad}, touched the closure itself {touched}", bad == 0); 
                    }
                }
            }
            cam.enabled = true;
        }
        /// <summary>Criterion 7: 180 s of random running per preset, gates shut, a new place every 20 s.</summary>
        IEnumerator RandomRuns()
        {
            cam.enabled = false; m.SetGate(false); foreach (bool later in new[] { false, true }) foreach (int preset in new[] { 1, 2 })
            {
                m.SetLater(later); var closed = Closed(); int k0 = m.Call.Turns;
                m.SetPreset(preset); var pts = PushPoints(preset); var rnd = new System.Random(17); float e = 0, d = 0, far = 0; int c0 = lim.Corrections, passed = 0; var from = pts[0].p; Put(from); Vector3 worstAt = default; var tail = new Queue<string>(); bool traced = false;
                for (int f = 0; f < 10800; f++) { if (f % 45 == 0) { m.rig.yaw = rnd.Next(360); input = new PlayerInput { move = Vector2.up, run = true }; } if (f % 1200 == 1199) { from = pts[rnd.Next(pts.Count)].p; Put(from); } yield return null; float e1 = e; Sample(preset, ref e, ref d); if (!traced) { if (f % 3 == 0) { tail.Enqueue($"({Bp.x:0.00},{Bp.y:0.00},{Bp.z:0.00}){string.Join("+", hit.hits.Keys)}"); if (tail.Count > 30) tail.Dequeue(); hit.hits.Clear(); } if (e > Tol) { traced = true; Log($"  preset {preset}: first time off the reachable floor, frame {f}, heading {m.rig.yaw:0}, last 1.5 s: {string.Join(" ", tail)}"); } } if (e > e1) worstAt = Bp; if (f % 30 == 0 && Through(from, closed) == "inside") passed++; far += pc.Velocity.magnitude / 60; }
                input = default; Verdict($"{(later ? "finished street" : "roadworks")}, preset {preset}: random running, 180 s, {far:0} m, called back {m.Call.Turns - k0} times: furthest off the reachable floor {e:0.000} m at ({worstAt.x:0.0},{worstAt.y:0.0}), furthest below it {d:0.00} m, inside a house {passed}, safety net {lim.Corrections - c0}", e <= Tol && d <= .5f && passed == 0 && lim.Corrections == c0);
            }
            cam.enabled = true;
        }
        /// <summary>Criterion 5: door - stair - street and back. The way back is a separate run with the father's call switched off.</summary>
        IEnumerator StairRuns()
        {
            var door = new Vector3(25.45f, 16.2f, 2.43f); var goal = new Vector3(25.4f, 11.6f, .92f);
            foreach (bool later in new[] { false, true }) foreach (int preset in new[] { 1, 2 }) foreach (bool run in new[] { false, true }) for (int i = 0; i < 5; i++)
            {
                m.SetLater(later); m.SetPreset(preset); float x = new[] { 24.85f, 25.15f, 25.45f, 25.75f, 26.05f }[i]; string n = $"{(later ? "finished street" : "roadworks")}, {(preset == 1 ? "child" : "adult")} {(run ? "run" : "walk")} {i + 1}, stair at x {x:0.00}"; var way = new[] { new Vector3(x, 15.0f, 0), new Vector3(x, 12.1f, 0) };
                for (int up = 0; up < 2; up++)
                {
                    m.Call.enabled = up == 0; m.SetPreset(preset); m.Call.Cancel(); Put(up == 0 ? door : goal); yield return Settle(20); float camMin = 9, camSum = 0; int camN = 0; camTrack = d => { var b = Bp; if (b.y < 14.8f && b.y > 12.3f) { camMin = Mathf.Min(camMin, d); camSum += d; camN++; } }; int t0 = m.Call.Turns;
                    yield return Follow(up == 0 ? new List<Vector3> { way[0], way[1], goal } : new List<Vector3> { way[1], way[0], door }, run, 3); camTrack = null; Report($"{n}, {(up == 0 ? "down, call on" : "up, call off")}"); Verdict($"  camera distance on the stair min {camMin:0.00} mean {camSum / Mathf.Max(1, camN):0.00} m; called back {m.Call.Turns - t0}", m.Call.Turns == t0);
                }
            }
            m.Call.enabled = true; m.SetLater(false);
            foreach (int preset in new[] { 1, 2 }) foreach (var p in new[] { new Vector3(25.4f, 11.6f, .92f), new Vector3(23.8f, 11.8f, .92f), new Vector3(26.8f, 11.8f, .92f), new Vector3(25.4f, 13.45f, 1.45f) }) { m.SetPreset(preset); m.Call.Cancel(); Put(p); yield return Settle(60); var b0 = Bp; yield return Settle(300); Verdict($"preset {preset} stands still 5 s at ({p.x},{p.y}): moved {(Bp - b0).magnitude:0.000} m", (Bp - b0).magnitude < .02f); }
        }
        /// <summary>Criterion 8: along both sidewalks and across the street, with the father's call and the safety net off. The paths come from net.py (side rows: preset, line, points).</summary>
        IEnumerator Sidewalks()
        {
            cam.enabled = false; m.Call.Cancel(); m.Call.enabled = false; lim.enabled = false;
            foreach (int preset in new[] { 1, 2 }) foreach (var r in m.Data.All("side" + preset)) foreach (bool back in new[] { false, true }) foreach (bool run in new[] { false, true })
            {
                m.SetPreset(preset); m.Call.Cancel(); var l = new List<Vector3>(); for (int i = 0; i < r.v.Length; i += 3) l.Add(new Vector3(r.v[i], r.v[i + 1], r.v[i + 2])); if (back) l.Reverse(); Put(l[0]); yield return Settle(15); float lowest = 9; camTrack = _ => lowest = Mathf.Min(lowest, Bp.z);
                yield return Follow(l.Skip(1).ToList(), run, 3); camTrack = null; Report($"{(preset == 1 ? "child" : "adult")} {(run ? "run " : "walk")} {r.id}{(back ? ", back" : "")} from ({l[0].x:0.0},{l[0].y:0.0})"); Verdict($"  stayed on the ground, lowest z {lowest:0.00}", lowest > .3f);
            }
            m.SetPreset(1); m.ResetPlayer(); yield return null; m.Call.enabled = true; lim.enabled = true; cam.enabled = true;
        }
        Action<float> camTrack;
        /// <summary>What the player stands on, by collider, not by height: stair risers would trip a height limit. The probe is a little narrower than the body, so a wall touched from the side does not count.</summary>
        bool OnEdge()
        {
            var cc = pc.GetComponent<CharacterController>(); float r = cc.radius * .9f; var o = pc.transform.TransformPoint(cc.center); float reach = cc.height / 2 - r + .06f;
            return Physics.SphereCastAll(o, r, Vector3.down, reach, ~0, QueryTriggerInteraction.Ignore).Any(h => h.distance > 0 && (h.collider.name.StartsWith("S1_Edge") || h.collider.name.StartsWith("S1_Pillar")));
        }
        /// <summary>Control for EdgeRuns: a player put on top of the edge must be recognised, otherwise its zeros mean nothing. The safety net is off, it would push the player off again outside the reachable floor.</summary>
        IEnumerator EdgeControl()
        {
            cam.enabled = false; lim.enabled = false; var ed = m.Data.All("edge").ToList();
            foreach (bool later in new[] { false, true }) foreach (int preset in new[] { 1, 2 })
            {
                m.SetLater(later); m.SetPreset(preset); int seen = 0, no = 0; var miss = new List<string>();
                foreach (var e in ed)
                {
                    var c = new Vector2(e.v[0] + e.v[2], e.v[1] + e.v[3]) / 2; float top = Physics.RaycastAll(S1Data.U(c.x, c.y, 8), Vector3.down, 8).Where(h => h.collider.name.StartsWith("S1_Edge")).Select(h => S1Data.B(h.point).z).DefaultIfEmpty(-9).Max();
                    m.Call.Cancel(); input = default; Put(new Vector3(c.x, c.y, top + .02f)); yield return null; yield return null; if (OnEdge()) { seen++; continue; } bool pushed = (new Vector2(Bp.x, Bp.y) - c).magnitude > .25f; if (pushed) no++; /* a pillar in the middle of a short piece leaves no room to stand */
                    var cc = pc.GetComponent<CharacterController>(); var under = Physics.SphereCastAll(pc.transform.TransformPoint(cc.center), cc.radius * .9f, Vector3.down, 3, ~0, QueryTriggerInteraction.Ignore).Where(h => h.collider != cc).OrderBy(h => h.distance).Take(3).Select(h => $"{h.collider.name} {h.distance:0.00}"); var near = Physics.OverlapSphere(pc.transform.TransformPoint(cc.center), cc.radius + .1f).Where(h => h != cc).Select(h => h.name).Distinct();
                    miss.Add($"piece {e.id} {(pushed ? "no room to stand" : "MISSED")}, put at ({c.x:0.00},{c.y:0.00},{top:0.00}), now ({Bp.x:0.00},{Bp.y:0.00},{Bp.z:0.00}), below: {string.Join(", ", under)}, beside: {string.Join(", ", near)}");
                }
                Verdict($"{(later ? "finished street" : "roadworks")}, preset {preset}, player placed on top of each edge piece: recognised {seen} of {ed.Count - no}, no room to stand {no} {string.Join(" | ", miss)}", seen + no == ed.Count && seen >= 11);
            }
            Put(new Vector3(25.45f, 16.2f, 2.45f)); yield return null; lim.enabled = true; cam.enabled = true;
        }
        /// <summary>Criterion 6: every piece of the terrace edge and every joint between pieces, from every side the player can stand on.</summary>
        IEnumerator EdgeRuns()
        {
            cam.enabled = false; var ed = m.Data.All("edge").Select(r => (id: r.id, a: new Vector2(r.v[0], r.v[1]), b: new Vector2(r.v[2], r.v[3]))).ToList();
            var targets = new List<(string n, Vector2 at, Vector2 nn, int piece)>();
            for (int i = 0; i < ed.Count; i++) { var d = (ed[i].b - ed[i].a).normalized; var n = new Vector2(-d.y, d.x); foreach (float sg in new[] { 1f, -1f }) { foreach (float u in new[] { .2f, .5f, .8f }) targets.Add(("piece " + ed[i].id, Vector2.Lerp(ed[i].a, ed[i].b, u), n * sg, i)); if (i + 1 < ed.Count && (ed[i + 1].a - ed[i].b).magnitude < .01f) { var d2 = (ed[i + 1].b - ed[i + 1].a).normalized; var n2 = (n + new Vector2(-d2.y, d2.x)).normalized; targets.Add(("joint " + ed[i].id + "-" + ed[i + 1].id, ed[i].b, n2 * sg, i)); } } }
            foreach (bool later in new[] { false, true }) foreach (int preset in new[] { 1, 2 }) foreach (bool run in new[] { false, true })
            {
                m.SetLater(later); m.SetPreset(preset); int runs = 0, bad = 0, touched = 0, net0 = lim.Corrections; var notes = new List<string>(); var per = new SortedDictionary<string, int>(); foreach (var t in targets) per[t.n] = 0;
                foreach (var t in targets) for (int an = -60; an <= 60; an += 20)
                {
                    Vector3 from = default; bool found = false; foreach (float off in new[] { .9f, .7f, .5f }) { var st = t.at + Turn(t.nn, an) * off; if (Enumerable.Range(0, ed.Count).All(k => !Crossed(st, t.at + t.nn * .05f, ed[k].a, ed[k].b)) && m.Data.ReachDistance(st, preset, out float z) < .08f) { from = new Vector3(st.x, st.y, z); found = true; break; } } if (!found) continue;
                    runs++; per[t.n]++; m.Call.Cancel(); Put(from); input = default; yield return null; yield return null; Aim(-Turn(t.nn, an)); input = new PlayerInput { move = Vector2.up, run = run }; hit.hits.Clear(); bool cr2 = false, onto = false, lost = false; Vector2 pv = Bp;
                    for (int f = 0; f < 80; f++) { yield return null; var b = Bp; foreach (var e in ed) cr2 |= Crossed(pv, b, e.a, e.b); pv = b; if (m.Data.ReachDistance(b, preset, out float z2) > Tol || b.z < z2 - .5f) lost = true; if (OnEdge()) onto = true; if (m.Call.Active) break; }
                    if (hit.hits.Keys.Any(k => k.StartsWith("S1_Edge_") || k.StartsWith("S1_Pillar"))) touched++; if (cr2 || onto || lost) { bad++; if (notes.Count < 12) notes.Add($"{t.n} from ({from.x:0.00},{from.y:0.00}) {an} deg: crossed {cr2} on top {onto} off the floor {lost}, ends ({Bp.x:0.00},{Bp.y:0.00},{Bp.z:0.00})"); }
                }
                int net = lim.Corrections - net0;
                input = default; var none = per.Where(k => k.Value == 0).Select(k => k.Key).ToList(); Verdict($"{(later ? "finished street" : "roadworks")}, preset {preset} {(run ? "run " : "walk")}: {runs} runs into 13 pieces and their joints, touched the edge {touched}, got over, through, onto it or off the floor {bad}, safety net {net} {string.Join("; ", notes)}", bad == 0 && net == 0 && runs > 150); Log($"   runs per target: {string.Join(", ", per.Select(k => k.Key + " " + k.Value))}{(none.Count > 0 ? " | not reachable, so not tested: " + string.Join(", ", none) : "")}");
            }
            cam.enabled = true;
        }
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
        void Shot(string n, Camera c)
        {
            var rt = new RenderTexture(1280, 720, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 }; var old = c.targetTexture; c.targetTexture = rt; c.Render(); c.Render(); RenderTexture.active = rt; var t = new Texture2D(1280, 720, TextureFormat.RGB24, false); t.ReadPixels(new Rect(0, 0, 1280, 720), 0, 0); t.Apply(); RenderTexture.active = null; c.targetTexture = old; File.WriteAllBytes($"{outDir}/captures/{n}.jpg", t.EncodeToJPG(88)); Destroy(t); rt.Release(); Log("capture " + n);
        }
        /// <summary>Looks round from eye height at places the player reaches, against a magenta background. A background pixel below the horizon is a hole in the ground or the end of the world.</summary>
        IEnumerator Holes()
        {
            lim.enabled = false; m.Call.Cancel(); m.Call.enabled = false; m.SetPreset(3); m.SetLater(false); yield return null; yield return null; m.rig.enabled = false; m.enabled = false; foreach (var r in pc.bodyRenderers) if (r != null) r.enabled = false;
            bool fog = RenderSettings.fog; RenderSettings.fog = false; var u = UnityEngine.Rendering.Universal.CameraExtensions.GetUniversalAdditionalCameraData(cam); u.renderPostProcessing = false; cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = new Color(1, 0, 1, 1); cam.nearClipPlane = .03f; cam.farClipPlane = 900; cam.orthographic = false; cam.fieldOfView = 60; int worst = 0;
            var eyes = new List<(string n, Vector2 p)>(); foreach (var r in m.Data.All("reachpoint")) eyes.Add(("reach " + r.id, new Vector2(r.v[0], r.v[1]))); var l = m.Data.Line("route_out"); for (int i = 0; i + 1 < l.Length; i++) for (float t = 0; t < 1; t += 2.5f / Mathf.Max(2.5f, ((Vector2)(l[i + 1] - l[i])).magnitude)) eyes.Add(("route", Vector2.Lerp(l[i], l[i + 1], t)));
            foreach (var q in new[] { new Vector2(25.4f, 11.35f), new Vector2(23.8f, 11.7f), new Vector2(27.0f, 11.7f), new Vector2(25.4f, 11.9f), new Vector2(26.4f, 12.0f), new Vector2(24.6f, 12.0f), new Vector2(25.4f, 13.4f) }) eyes.Add(("sidewalk and stair", q));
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
            lim.enabled = false; m.Call.Cancel(); m.Call.enabled = false;   // views outside the reachable floor
            IEnumerator View(string file, float[] v, int preset)
            {
                m.SetPreset(preset); m.Teleport(S1Data.U(v[0], v[1], v[2] + .03f), S1Data.Yaw(v[3])); m.rig.pitch = preset == 1 ? 14 : 0; yield return Settle(150); m.Call.Cancel(); yield return null; yield return null; var b = Bp; Log($"{file}: player ({b.x:0.00},{b.y:0.00},{b.z:0.00}), camera {S1Data.B(cam.transform.position).ToString("0.00")}, distance {m.rig.Distance:0.00}"); Shot(file, cam);
            }
            foreach (var r in m.Data.All("viewadd")) foreach (int preset in new[] { 1, 3 }) yield return View($"{r.id}_{(preset == 1 ? "childcam" : "eye1m")}", r.v, preset);
            foreach (var r in m.Data.All("viewtape")) yield return View($"{r.id}_eye1m", r.v, 3);
            foreach (var r in m.Data.All("moment").Where(q => q.id == "1" || q.id == "4" || q.id == "5")) yield return View($"moment{r.id}_eye1m", r.v, 3);
            // the call text at the turn lines, triggered by really walking there with the child camera
            lim.enabled = true; m.Call.enabled = true; m.SetPreset(1);
            foreach (var (id, from, d, file) in new[] { ("cadde", new Vector3(25.45f, 13.2f, 1.4f), Vector2.down, "call_text_on_the_sidewalk"), ("dogu", new Vector3(47.0f, 40.5f, 3.4f), Vector2.right, "call_text_at_the_east_opening") })
            {
                m.Call.Cancel(); m.Call.Places.First(q => q.id == id).next = 0; Aim(d); m.rig.pitch = 14; Put(from); yield return Settle(90); int n0 = m.Call.Turns; float t0 = 0; while (m.Call.Turns == n0 && t0 < 10) { t0 += Time.deltaTime; Aim(d); input = new PlayerInput { move = Vector2.up }; yield return null; }
                yield return null; Verdict($"{file}: {m.Call.Text}, child at ({Bp.x:0.00},{Bp.y:0.00},{Bp.z:0.00}), camera distance {m.rig.Distance:0.00}", m.Call.Text != "" && m.Call.Turns > n0); Shot(file, cam); input = default; yield return Settle(120);
            }
            IEnumerator Frames(int n) { for (int i = 0; i < n; i++) yield return null; }
            m.Call.Cancel(); m.SetPreset(3); yield return null; yield return null; m.rig.enabled = false; m.enabled = false; foreach (var r in pc.bodyRenderers) if (r != null) r.enabled = false;
            RenderSettings.fog = false; var lm = new Material(Shader.Find("Universal Render Pipeline/Unlit")); var drawn = new List<GameObject>();
            void Draw(IEnumerable<Vector2> l, Color c, float w) { var g = new GameObject("line").AddComponent<LineRenderer>(); drawn.Add(g.gameObject); g.material = new Material(lm); g.material.SetColor("_BaseColor", c); g.widthMultiplier = w; g.alignment = LineAlignment.TransformZ; g.transform.rotation = Quaternion.Euler(90, 0, 0); var a = l.ToArray(); g.positionCount = a.Length; g.SetPositions(a.Select(p => S1Data.U(p.x, p.y, 20)).ToArray()); g.shadowCastingMode = ShadowCastingMode.Off; }
            cam.orthographic = true; cam.orthographicSize = 31.5f; cam.nearClipPlane = 1; cam.farClipPlane = 120; cam.transform.SetPositionAndRotation(S1Data.U(30, 26.6f, 60), Quaternion.Euler(90, 180, 0));
            // drawn ground against its colliders: a pixel that shows only the background where a ray from above hits a surface is a surface that is not drawn
            var ucd = UnityEngine.Rendering.Universal.CameraExtensions.GetUniversalAdditionalCameraData(cam); bool pp = ucd.renderPostProcessing; var cf = cam.clearFlags; var bg = cam.backgroundColor;
            foreach (bool later in new[] { false, true })
            {
                m.SetLater(later); yield return null; yield return null; ucd.renderPostProcessing = false; cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = new Color(1, 0, 1, 1);
                var rt = new RenderTexture(1280, 720, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB); cam.targetTexture = rt; cam.Render(); cam.Render(); RenderTexture.active = rt; var tx = new Texture2D(1280, 720, TextureFormat.RGB24, false); tx.ReadPixels(new Rect(0, 0, 1280, 720), 0, 0); tx.Apply(); RenderTexture.active = null; cam.targetTexture = null; var px = tx.GetPixels32(); Destroy(tx); rt.Release();
                int tested = 0, miss = 0; var by = new Dictionary<string, int>(); Vector3 first = default; var ct = cam.transform;
                for (int y = 1; y < 720; y += 3) for (int x = 1; x < 1280; x += 3)
                {
                    var o = ct.position + ct.right * (((x + .5f) / 640 - 1) * 31.5f * 1280 / 720) + ct.up * (((y + .5f) / 360 - 1) * 31.5f); var bp = S1Data.B(o); if (bp.x < .3f || bp.x > 59.7f || bp.y < .3f || bp.y > 57.9f) continue;
                    if (!Physics.Raycast(o, Vector3.down, out var h, 110, ~0, QueryTriggerInteraction.Ignore)) continue; if (h.collider.name == "Player") continue; tested++; var c = px[y * 1280 + x]; if (c.r > 200 && c.g < 60 && c.b > 200) { if (miss++ == 0) first = S1Data.B(h.point); by.TryGetValue(h.collider.name, out int k); by[h.collider.name] = k + 1; }
                }
                Verdict($"drawn against colliders from above, {(later ? "finished street" : "roadworks")}: {tested} pixels with a surface below, not drawn {miss} {string.Join(", ", by.Select(k => k.Key + " " + k.Value))}{(miss > 0 ? " first at " + first.ToString("0.00") : "")}", tested > 20000 && !by.Keys.Any(k => k.StartsWith("TERRAIN_") || k.StartsWith("S1_Street_")));
            }
            ucd.renderPostProcessing = pp; cam.clearFlags = cf; cam.backgroundColor = bg;
            foreach (bool later in new[] { false, true })
            {
                m.SetLater(later); foreach (var g in drawn) Destroy(g); drawn.Clear(); IEnumerable<Vector2> V(string k) => m.Data.Line(k).Select(p => (Vector2)p); Draw(V("route_out"), Color.red, .25f); Draw(V("route_into_lot"), new Color(1, .5f, 0), .25f); if (later) Draw(V("shortcut"), new Color(.1f, .3f, 1f), .3f);
                foreach (var pl in m.Call.Places) { Draw(pl.first, new Color(1, .9f, .1f), .22f); Draw(pl.turn, new Color(1, .1f, .8f), .3f); } yield return null; yield return null; Shot(later ? "topdown_later" : "topdown_age3", cam);
            }
        }
    }
}
#endif
