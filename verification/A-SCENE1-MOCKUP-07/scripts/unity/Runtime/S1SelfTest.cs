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
    /// <summary>Scripted Play Mode run through the real PlayableController. Only starts with -s1SelfTest walk|side|call|random|capture|holes (comma separated) on the command line.</summary>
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
            foreach (var (k, f) in new (string, Func<IEnumerator>)[] { ("walk", Walks), ("side", Sidewalks), ("call", Calls), ("random", RandomRuns), ("capture", Captures), ("holes", Holes) })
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
        /// <summary>Criterion 4: preset 1, the route out and back once, and the short cut once in the finished street.</summary>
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
        /// <summary>Criterion 6: presets 1 and 2, walking and running, three angles through each side. After the call the keys are released: no second call may follow.</summary>
        IEnumerator Calls()
        {
            callRec = new List<string> { "run,overshoot_m,back_inside_s,control_back_s,camera_min_m,camera_mean_m" }; var start = new Vector3(25.45f, 15.1f, 2.42f); float kerb = 11.68f;
            var sets = new (string side, Vector2? via, Vector2 d, float[] an)[] { ("south", null, Vector2.down, new[] { -10f, 0f, 10f }), ("west", new Vector2(24.95f, 12.12f), Vector2.left, new[] { -5f, 0f, 5f }), ("east", new Vector2(25.95f, 12.12f), Vector2.right, new[] { -5f, 0f, 5f }) };
            foreach (var s in sets) foreach (int preset in new[] { 1, 2 }) foreach (bool run in new[] { false, true }) foreach (float an in s.an)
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
        /// <summary>Criterion 5: door - stair - sidewalk and back, and the home sidewalk x 18 to 34 (path from net.py), with the father's call and the safety net off, 2 runs each.</summary>
        IEnumerator Sidewalks()
        {
            cam.enabled = false; m.Call.Cancel(); m.Call.enabled = false; lim.enabled = false; var stair = new List<Vector3> { new Vector3(25.45f, 16.2f, 2.43f), new Vector3(25.45f, 15f, 0), new Vector3(25.45f, 12.4f, 0), new Vector3(25.4f, 12.05f, .92f) };
            foreach (int preset in new[] { 1, 2 }) foreach (var (n, line) in new[] { ("door to (25.4,12.05)", stair), ("home sidewalk", S1Side(preset)) }) for (int i = 1; i <= 2; i++) foreach (bool back in new[] { false, true })
            {
                m.SetPreset(preset); var l = line.ToList(); if (back) l.Reverse(); Put(l[0]); yield return Settle(15); float lowest = 9; camTrack = _ => lowest = Mathf.Min(lowest, Bp.z); yield return Follow(l.Skip(1).ToList(), false, 3); camTrack = null;
                Report($"{(preset == 1 ? "child" : "adult")} {n}{(back ? ", back" : "")}, run {i}, lowest z {lowest:0.00}");
            }
            m.SetPreset(1); m.ResetPlayer(); yield return null; m.Call.enabled = true; lim.enabled = true; cam.enabled = true;
        }
        List<Vector3> S1Side(int preset) { var v = m.Data.One("side" + preset).v; var l = new List<Vector3>(); for (int i = 0; i < v.Length; i += 3) l.Add(new Vector3(v[i], v[i + 1], v[i + 2])); return l; }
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
            foreach (var q in new[] { new Vector2(25.4f, 11.75f), new Vector2(23.8f, 11.9f), new Vector2(27.0f, 11.9f), new Vector2(25.4f, 12.05f), new Vector2(26.4f, 12.0f), new Vector2(24.6f, 12.0f), new Vector2(25.4f, 13.4f) }) eyes.Add(("sidewalk and stair", q)); foreach (var r in m.Data.All("viewadd")) eyes.Add(("view " + r.id, new Vector2(r.v[0], r.v[1])));   // the views from the road too: slits at the foot of the kerb are visible only from there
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
            foreach (var r in m.Data.All("viewadd")) foreach (int preset in new[] { 1, 3 }) if (preset == 3 || r.id == "home_sidewalk_close" || r.id == "sidewalk_where_the_father_calls") yield return View($"{r.id}_{(preset == 1 ? "childcam" : "eye1m")}", r.v, preset);
            // the call text at the turn lines, triggered by really walking there with the child camera
            lim.enabled = true; m.Call.enabled = true; m.SetPreset(1);
            foreach (var (id, from, d, file) in new[] { ("cadde", new Vector3(25.45f, 13.2f, 1.4f), Vector2.down, "call_text_on_the_sidewalk") })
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
            foreach (bool later in new[] { false })
            {
                m.SetLater(later); foreach (var g in drawn) Destroy(g); drawn.Clear(); IEnumerable<Vector2> V(string k) => m.Data.Line(k).Select(p => (Vector2)p); Draw(V("route_out"), Color.red, .25f); Draw(V("route_into_lot"), new Color(1, .5f, 0), .25f); if (later) Draw(V("shortcut"), new Color(.1f, .3f, 1f), .3f);
                foreach (var pl in m.Call.Places) { Draw(pl.first, new Color(1, .9f, .1f), .22f); Draw(pl.turn, new Color(1, .1f, .8f), .3f); } yield return null; yield return null; Shot("topdown", cam);
            }
        }
    }
}
#endif
