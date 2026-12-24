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
    /// <summary>Scripted Play Mode run through the real PlayableController. Only starts with -s1SelfTest walk|reach|push|random|curb|capture (comma separated) on the command line.</summary>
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
            Application.logMessageReceived += (c, st, t) => { if (t == LogType.Error || t == LogType.Exception || t == LogType.Assert) { if (st.Contains("UnityEditor.Search.")) { searchErrs++; return; } errors++; if (errs.Count < 10) errs.Add(c); } };
            m = FindFirstObjectByType<S1Mockup>(); lim = m.GetComponent<S1RouteLimit>(); pc = m.player; hit = pc.gameObject.AddComponent<S1HitLog>(); cam = m.rig.GetComponent<Camera>(); outDir = Arg("-s1Out"); Time.captureDeltaTime = 1f / 60; QualitySettings.vSyncCount = 0; pc.inputOverride = () => input; StartCoroutine(All());
        }
        IEnumerator All()
        {
            string what = Arg("-s1SelfTest"); yield return null; yield return null;
            var s = Bp; Log($"start pose ({s.x:0.00},{s.y:0.00},{s.z:0.00}) yaw {m.rig.yaw:0} preset {m.Preset} gate open {m.GateOpen}");
            foreach (var (k, f) in new (string, Func<IEnumerator>)[] { ("walk", Walks), ("reach", Reaches), ("push", Pushes), ("random", RandomRuns), ("curb", CurbRuns), ("capture", Captures) })
            {
                if (!what.Contains(k)) continue; float t0 = Time.realtimeSinceStartup; int e0 = errors; yield return f(); Verdict($"Console errors during this part: {errors - e0}", errors == e0); Debug.Log($"S1T part {k} took {Time.realtimeSinceStartup - t0:0} s real time"); File.WriteAllText($"{outDir}/data/play_{k}.txt", o.ToString()); o.Clear();
            }
            Verdict($"Console errors during Play Mode: {errors} {string.Join(" | ", errs)} (not counted: {searchErrs} known Editor exception from UnityEditor.Search startup indexing)", errors == 0);
            File.WriteAllText($"{outDir}/data/play_console.txt", o.ToString()); Debug.Log(ok ? "S1TEST_OK" : "S1TEST_FAIL"); UnityEditor.EditorApplication.Exit(ok ? 0 : 1);
        }
        void Aim(Vector2 d) { m.rig.yaw = Mathf.Atan2(-d.x, -d.y) * Mathf.Rad2Deg; }
        struct WalkResult { public bool done; public float dist, time, stuck, maxStep, maxDz; public int corr; public Vector3 end; }
        WalkResult wr; List<string> rec; float recNext; List<(float s, Vector3 p, float dist, bool con)> recs;
        IEnumerator Follow(List<Vector3> pts, bool run, float limit)
        {
            var r = new WalkResult(); int c0 = lim.Corrections; var prev = Bp; float speed = run ? pc.runSpeed : pc.walkSpeed;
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
        void LateUpdate() { if (!pendingRec || recs == null) return; pendingRec = false; var v2 = (HybridCameraV2)m.rig; recs.Add((recS, Bp, m.rig.Distance, v2.Constrained)); rec.Add(string.Format(System.Globalization.CultureInfo.InvariantCulture, "{0:0.0},{1:0.00},{2:0.00},{3:0.00},{4:0.00},{5:0.00},{6},{7:0}", recS, Bp.x, Bp.y, Bp.z, m.rig.Distance, (cam.transform.position - pc.transform.position - Vector3.up * m.rig.pivotHeight).magnitude, v2.Constrained ? 1 : 0, cam.transform.eulerAngles.x)); }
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
                if (preset == 1) StartRecord(); yield return Follow(outp, false, 3); if (preset == 1) EndRecord("child_door_to_lot"); Report($"{n} walk, gate closed, door to lot", true);
                if (preset == 1) StartRecord(); yield return Follow(back, false, 3); if (preset == 1) EndRecord("child_lot_to_door"); Report($"{n} walk, gate closed, lot to door", true);
                Log($"  on-screen counter after both: {m.Walked:0.0} m, {m.Elapsed:0.0} s");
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
            m.SetPreset(1); m.SetGate(false);
            foreach (var t in m.Data.All("reachpoint"))
            {
                var goal = new Vector2(t.v[0], t.v[1]); var row = m.Data.All("path").FirstOrDefault(q => q.id == t.id); if (row == null) { Verdict($"reach point {t.id} ({goal.x},{goal.y}): no path", false); continue; }
                var l = new List<Vector3>(); for (int i = 0; i < row.v.Length; i += 3) l.Add(new Vector3(row.v[i], row.v[i + 1], row.v[i + 2])); Put(l[0]); yield return Settle(10); int c0 = lim.Corrections; l.Add(new Vector3(goal.x, goal.y, 0)); yield return Follow(l.Skip(1).ToList(), false, 3);
                float d = ((Vector2)Bp - goal).magnitude; Verdict($"reach point {t.id} ({goal.x},{goal.y}): from the route at ({l[0].x:0.0},{l[0].y:0.0}), {wr.dist:0.0} m walked, ends {d:0.00} m from it at z {Bp.z:0.00}, longest without progress {wr.stuck:0.00} s, safety net {lim.Corrections - c0}", d <= .3f && lim.Corrections == c0);
            }
            var loop = m.Data.Line("loop").ToList();
            foreach (var (n, pts) in new[] { ("open_ground_loop_counterclockwise", Enumerable.Reverse(loop).ToList()), ("open_ground_loop_clockwise", loop) }) { Put(pts[0]); yield return Settle(60); StartRecord(); yield return Follow(pts, false, 3); EndRecord(n); Report("child loop around the open ground, " + n); }
        }
        List<(Vector3 p, Vector2 d, string n)> PushPoints(int preset) => m.Data.All("push" + preset).Select(r => (new Vector3(r.v[0], r.v[1], r.v[2]), new Vector2(r.v[3], r.v[4]), $"#{r.id} ({r.v[0]:0.0},{r.v[1]:0.0})")).ToList();
        List<float[]> Closed() { var l = m.Data.All("closure").Select(c => c.v).ToList(); var g = m.Data.One("gate").v; float r = g[2] * Mathf.Deg2Rad; var d = new Vector2(Mathf.Cos(r), Mathf.Sin(r)) * g[3] / 2; l.Add(new[] { g[0] - d.x, g[1] - d.y, g[0] + d.x, g[1] + d.y }); return l; }
        const float Tol = .25f;   // how far the body centre may be from the nearest cell of the reachable floor (cells are 0.1 m, contact skin 0.02 m)
        /// <summary>Criteria 6 and 7: run outward every metre along the whole edge of the reachable floor, all gates shut.</summary>
        IEnumerator Pushes()
        {
            cam.enabled = false; m.SetGate(false); var closed = Closed();
            foreach (int preset in new[] { 1, 2 })
            {
                m.SetPreset(preset); var pts = PushPoints(preset); int esc = 0, fall = 0, still = 0, curb = 0; float curbX0 = 99, curbX1 = -99; var limits = new List<string>(); var bad = new List<string>(); var loose = new List<string>(); float worst = 0, worstDrop = 0; var by = new SortedDictionary<string, int>();
                foreach (var t in pts)
                {
                    Put(t.p); input = default; yield return null; yield return null; int c0 = lim.Corrections, h0 = lim.CurbHolds; Aim(t.d); input = new PlayerInput { move = Vector2.up, run = true }; float e = 0, drop = 0; var seen = new HashSet<string>(); var tr = new List<string>();
                    int frames = preset == 1 ? 110 : 80; for (int f = 0; f < frames; f++) { hit.hits.Clear(); yield return null; Sample(preset, ref e, ref drop); foreach (var k in hit.hits.Keys) seen.Add(k); if (f % 4 == 0) tr.Add($"({Bp.x:0.00},{Bp.y:0.00},{Bp.z:0.00}){string.Join("+", hit.hits.Keys)}"); }
                    string last = string.Join("+", hit.hits.Keys.OrderBy(k => k)); if (seen.Count == 0) { still++; loose.Add($"{t.n} ends at ({Bp.x:0.0},{Bp.y:0.0})"); } string key = seen.Count == 0 ? "(nothing touched)" : last == "" ? "(slid along) " + string.Join("+", seen.OrderBy(k => k)) : last; by.TryGetValue(key, out int cnt); by[key] = cnt + 1;
                    if (lim.CurbHolds > h0) { curb++; curbX0 = Mathf.Min(curbX0, Bp.x); curbX1 = Mathf.Max(curbX1, Bp.x); } if (lim.Corrections > c0) limits.Add($"{t.n} at ({Bp.x:0.00},{Bp.y:0.00},{Bp.z:0.00})"); string through = Through(t.p, closed); worst = Mathf.Max(worst, e); worstDrop = Mathf.Max(worstDrop, drop); if (e > Tol || through != null) esc++; if (drop > .5f) fall++;
                    if ((e > Tol || through != null || drop > .5f) && bad.Count < 25) bad.Add($"{t.n}: {through} off the reachable floor {e:0.00}, below it {drop:0.00}, at ({Bp.x:0.00},{Bp.y:0.00},{Bp.z:0.00}), every 4th frame: {string.Join(" ", tr)}");
                }
                input = default;
                Verdict($"preset {preset}: {pts.Count} outward pushes at run speed: escapes {esc}, falls {fall}, furthest off the reachable floor {worst:0.000} m, furthest below it {worstDrop:0.00} m", esc == 0 && fall == 0); foreach (var b in bad) Log("   " + b);
                Verdict($"preset {preset}: stopped by the safety net {limits.Count} times {string.Join("; ", limits)}", limits.Count == 0); Log($"preset {preset}: held on top of the terrace curb in {curb} pushes" + (curb > 0 ? $" (end positions x {curbX0:0.0}-{curbX1:0.0}), the exception in the brief" : "")); if (preset == 1 && curb > 0) ok = false;
                Log($"preset {preset}: pushes that touched nothing {still} {string.Join("; ", loose)}"); Log($"preset {preset}: what stopped the player, by object: " + string.Join(", ", by.OrderByDescending(k => k.Value).Select(k => $"{k.Key} {k.Value}")));
            }
            Log("roofs or eaves overhead at the end of a push (an eave over the lane is normal): " + string.Join(", ", under.Select(k => $"{k.Key} ({k.Value.x:0.0},{k.Value.y:0.0})")));
            // every closure at run speed: 3 places across it, straight and 35 degrees to each side
            var names = m.Data.All("closure").Select(c => c.id).Append("d").ToList();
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
                            Put(from); input = default; yield return null; yield return null; float r = an * Mathf.Deg2Rad; var w = -n; Aim(new Vector2(w.x * Mathf.Cos(r) - w.y * Mathf.Sin(r), w.x * Mathf.Sin(r) + w.y * Mathf.Cos(r))); input = new PlayerInput { move = Vector2.up, run = true }; hit.hits.Clear(); for (int f = 0; f < 90; f++) yield return null;
                            if (Vector2.Dot((Vector2)Bp - a, n) < 0) bad++; if (hit.hits.Keys.Any(k => k.StartsWith("S1_Closure_" + names[ci]) || names[ci] == "d" && k == "S1_GateLeaf")) touched++;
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
            cam.enabled = false; m.SetGate(false); var closed = Closed(); foreach (int preset in new[] { 1, 2 })
            {
                m.SetPreset(preset); var pts = PushPoints(preset); var rnd = new System.Random(17); float e = 0, d = 0, far = 0; int c0 = lim.Corrections, h0 = lim.CurbHolds, passed = 0; var from = pts[0].p; Put(from); Vector3 worstAt = default; var tail = new Queue<string>(); bool traced = false;
                for (int f = 0; f < 10800; f++) { if (f % 45 == 0) { m.rig.yaw = rnd.Next(360); input = new PlayerInput { move = Vector2.up, run = true }; } if (f % 1200 == 1199) { from = pts[rnd.Next(pts.Count)].p; Put(from); } yield return null; float e1 = e; Sample(preset, ref e, ref d); if (!traced) { if (f % 3 == 0) { tail.Enqueue($"({Bp.x:0.00},{Bp.y:0.00},{Bp.z:0.00}){string.Join("+", hit.hits.Keys)}"); if (tail.Count > 30) tail.Dequeue(); hit.hits.Clear(); } if (e > Tol) { traced = true; Log($"  preset {preset}: first time off the reachable floor, frame {f}, heading {m.rig.yaw:0}, last 1.5 s: {string.Join(" ", tail)}"); } } if (e > e1) worstAt = Bp; if (f % 30 == 0 && Through(from, closed) == "inside") passed++; far += pc.Velocity.magnitude / 60; }
                input = default; Verdict($"preset {preset}: random running, 180 s, {far:0} m: furthest off the reachable floor {e:0.000} m at ({worstAt.x:0.0},{worstAt.y:0.0}), furthest below it {d:0.00} m, inside a house {passed}, safety net {lim.Corrections - c0}, frames held on the terrace curb {lim.CurbHolds - h0}", e <= Tol && d <= .5f && passed == 0 && lim.Corrections == c0);
            }
            cam.enabled = true;
        }
        /// <summary>Preset 1 runs and walks into the terrace curb at many angles; it must never get on top of it.</summary>
        IEnumerator CurbRuns()
        {
            cam.enabled = false; m.SetPreset(1); int n = 0, up = 0; var at = new List<string>();
            foreach (bool run in new[] { true, false }) for (float x = 20.5f; x < 29.3f; x += x < 23f ? .25f : .6f) for (int an = -85; an <= 85; an += 10)
            {
                Vector2 st = default; float z = 0; bool free = false; foreach (float y in new[] { 15.6f, 15.4f, 15.25f }) { st = new Vector2(x, y); if (m.Data.ReachDistance(st, 1, out z) < .08f) { free = true; break; } } if (!free) continue; n++; Put(new Vector3(st.x, st.y, z)); input = default; yield return null; yield return null; float r = an * Mathf.Deg2Rad; Aim(new Vector2(Mathf.Sin(r), -Mathf.Cos(r))); input = new PlayerInput { move = Vector2.up, run = run };
                float top = -9; for (int f = 0; f < 90; f++) { yield return null; top = Mathf.Max(top, Bp.y < 15.4f ? Bp.z : -9); } if (top > 2.71f) { up++; at.Add($"x {x:0.0} {an} deg {(run ? "run" : "walk")}"); }
            }
            input = default; Verdict($"preset 1: {n} runs into the terrace curb at -85 to 85 degrees: got on top {up} times {string.Join("; ", at)}", up == 0); cam.enabled = true;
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
        IEnumerator Captures()
        {
            foreach (var r in m.Data.All("moment")) foreach (int preset in new[] { 1, 3 })
            {
                m.SetPreset(preset); m.Teleport(S1Data.U(r.v[0], r.v[1], r.v[2] + .03f), S1Data.Yaw(r.v[3])); m.rig.pitch = preset == 1 ? 14 : 0; yield return Settle(150);
                var b = Bp; Log($"moment {r.id} preset {preset}: player ({b.x:0.00},{b.y:0.00},{b.z:0.00}), camera {S1Data.B(cam.transform.position).ToString("0.00")}, distance {m.rig.Distance:0.00}"); Shot($"moment{r.id}_{(preset == 1 ? "childcam" : "eye1m")}", cam);
            }
            m.SetPreset(1); m.Teleport(S1Data.U(45.2f, 41.6f, 3.46f), S1Data.Yaw(219)); m.rig.pitch = 14; yield return Settle(150); Log($"open ground from the northeast corner: player ({Bp.x:0.00},{Bp.y:0.00},{Bp.z:0.00}), camera {S1Data.B(cam.transform.position).ToString("0.00")}, distance {m.rig.Distance:0.00}"); Shot("open_ground_northeast_childcam", cam);
            m.SetPreset(3); m.rig.enabled = false; m.enabled = false; foreach (var r in pc.bodyRenderers) if (r != null) r.enabled = false; cam.fieldOfView = 60;
            // changed closures, from the walkable side at 1.0 m eye height: the reachable place 2-14 m away that sees the most of it
            var pts = m.Data.ReachCells(1, 3).ToList();
            var cl = m.Data.All("closure").Select(c => (c.id, a: new Vector2(c.v[0], c.v[1]), b: new Vector2(c.v[2], c.v[3]), h: c.v[4])).ToList();
            foreach (var c in cl.Where(c => "eghijkl".Contains(c.id)).OrderBy(c => c.id))
            {
                Vector2 mid = (c.a + c.b) / 2; float gz = 0; foreach (var h in Physics.RaycastAll(S1Data.U(mid.x, mid.y, 12), Vector3.down, 30)) if (h.collider.name.StartsWith("TERRAIN_")) gz = Mathf.Max(gz, h.point.y);
                Vector3 best = pts[0]; float bs = -1e9f; int bn = 0; foreach (var p in pts)
                {
                    var e = S1Data.U(p.x, p.y, p.z + 1f); int seen = 0; for (int i = 0; i < 5; i++) foreach (float hh in new[] { .4f, 1.2f, 2.0f }) { var q = Vector2.Lerp(c.a, c.b, .08f + .21f * i); var tq = S1Data.U(q.x, q.y, gz + Mathf.Min(hh, c.h - .1f)); if (!Physics.Linecast(e, tq, out var hit) || (hit.point - tq).magnitude < .35f || hit.collider.transform.IsChildOf(pc.transform)) seen++; }
                    if (new[] { new Vector2(27, 16.7f), new Vector2(11, 36.55f), new Vector2(32.2f, 32) }.Any(fg => { Vector2 v = mid - (Vector2)p; float t = Mathf.Clamp01(Vector2.Dot(fg - (Vector2)p, v) / v.sqrMagnitude); return ((Vector2)p + v * t - fg).magnitude < .75f; })) continue; float dist = (p - new Vector3(mid.x, mid.y, gz)).magnitude; if (dist > 14) continue; float score = seen - Mathf.Abs(dist - 4f) * .25f - (dist < 1.5f ? 9 : 0) - 3 * (1 - Mathf.Abs(Vector2.Dot(((Vector2)p - mid).normalized, new Vector2(-(c.b - c.a).y, (c.b - c.a).x).normalized))); if (score > bs) { bs = score; best = p; bn = seen; }
                }
                cam.transform.position = S1Data.U(best.x, best.y, best.z + 1f); cam.transform.LookAt(S1Data.U(mid.x, mid.y, gz + 1.1f)); yield return null; Log($"closure {c.id}: seen from ({best.x:0.0},{best.y:0.0}), {bn} of 15 points visible"); Shot("closure_" + c.id, cam);
            }
            RenderSettings.fog = false; var lm = new Material(Shader.Find("Universal Render Pipeline/Unlit")); void Draw(string k, Color c) { var l = m.Data.Line(k); var g = new GameObject("line").AddComponent<LineRenderer>(); g.material = new Material(lm); g.material.SetColor("_BaseColor", c); g.widthMultiplier = .25f; g.alignment = LineAlignment.TransformZ; g.transform.rotation = Quaternion.Euler(90, 0, 0); g.positionCount = l.Length; g.SetPositions(l.Select(p => S1Data.U(p.x, p.y, 20)).ToArray()); g.shadowCastingMode = ShadowCastingMode.Off; }
            {   // floor that preset 1 can reach: blue checker, 0.2 m cells
                var v = new List<Vector3>(); var ix = new List<int>(); foreach (var q in m.Data.ReachCells(1, 2)) { int gx = Mathf.RoundToInt(q.x / .2f), gy = Mathf.RoundToInt(q.y / .2f); if ((gx + gy) % 2 != 0) continue; int i0 = v.Count; v.Add(S1Data.U(q.x - .1f, q.y - .1f, 19)); v.Add(S1Data.U(q.x + .1f, q.y - .1f, 19)); v.Add(S1Data.U(q.x + .1f, q.y + .1f, 19)); v.Add(S1Data.U(q.x - .1f, q.y + .1f, 19)); ix.AddRange(new[] { i0, i0 + 1, i0 + 2, i0, i0 + 2, i0 + 3 }); }
                var me = new Mesh { indexFormat = IndexFormat.UInt32 }; me.SetVertices(v); me.SetTriangles(ix, 0); var go = new GameObject("reach"); go.AddComponent<MeshFilter>().sharedMesh = me; var mr = go.AddComponent<MeshRenderer>(); mr.shadowCastingMode = ShadowCastingMode.Off; mr.sharedMaterial = new Material(lm); mr.sharedMaterial.SetColor("_BaseColor", new Color(.1f, .55f, 1f)); mr.sharedMaterial.SetFloat("_Cull", 0);
            }
            Draw("route_out", Color.red); Draw("route_into_lot", new Color(1, .5f, 0)); Draw("passage", Color.blue);
            cam.orthographic = true; cam.orthographicSize = 21.5f; cam.nearClipPlane = 1; cam.farClipPlane = 120; cam.transform.SetPositionAndRotation(S1Data.U(27, 33.5f, 60), Quaternion.Euler(90, 180, 0)); yield return null; Shot("topdown_route", cam);
        }
    }
}
#endif
