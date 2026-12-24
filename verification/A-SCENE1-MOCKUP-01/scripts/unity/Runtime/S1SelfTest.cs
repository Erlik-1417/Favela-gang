#if UNITY_EDITOR
using System; using System.Collections; using System.Collections.Generic; using System.IO; using System.Linq; using System.Text; using Favela; using UnityEngine; using UnityEngine.Rendering;
namespace Scene1Mockup
{
    /// <summary>Scripted Play Mode run through the real PlayableController. Only starts with -s1SelfTest walk|push|capture (comma separated) on the command line.</summary>
    public class S1SelfTest : MonoBehaviour
    {
        static string Arg(string n) { var a = Environment.GetCommandLineArgs(); int i = Array.IndexOf(a, n); return i >= 0 && i + 1 < a.Length ? a[i + 1] : null; }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)] static void Boot() { if (Arg("-s1SelfTest") != null) new GameObject("S1SelfTest").AddComponent<S1SelfTest>(); }
        S1Mockup m; S1RouteLimit lim; PlayableController pc; Camera cam; PlayerInput input; StringBuilder o = new StringBuilder(); int errors, searchErrs; List<string> errs = new List<string>(); string outDir; bool ok = true;
        void Log(string s) { o.AppendLine(s); Debug.Log("S1T " + s); }
        void Verdict(string s, bool pass) { ok &= pass; Log((pass ? "PASS " : "FAIL ") + s); }
        Vector3 Bp => S1Data.B(pc.transform.position);
        void Start()
        {
            Application.logMessageReceived += (c, st, t) => { if (t == LogType.Error || t == LogType.Exception || t == LogType.Assert) { if (st.Contains("UnityEditor.Search.")) { searchErrs++; return; } errors++; if (errs.Count < 10) errs.Add(c); } };
            m = FindFirstObjectByType<S1Mockup>(); lim = m.GetComponent<S1RouteLimit>(); pc = m.player; cam = m.rig.GetComponent<Camera>(); outDir = Arg("-s1Out"); Time.captureDeltaTime = 1f / 60; QualitySettings.vSyncCount = 0; pc.inputOverride = () => input; StartCoroutine(All());
        }
        IEnumerator All()
        {
            string what = Arg("-s1SelfTest"); yield return null; yield return null;
            var s = Bp; Log($"start pose ({s.x:0.00},{s.y:0.00},{s.z:0.00}) yaw {m.rig.yaw:0} preset {m.Preset} gate open {m.GateOpen}");
            if (what.Contains("walk")) yield return Walks(); if (what.Contains("push")) yield return Pushes(); if (what.Contains("capture")) yield return Captures();
            Verdict($"Console errors during Play Mode: {errors} {string.Join(" | ", errs)} (not counted: {searchErrs} known Editor exception from UnityEditor.Search startup indexing)", errors == 0);
            File.WriteAllText($"{outDir}/data/play_{what.Replace(',', '_')}.txt", o.ToString()); Debug.Log(ok ? "S1TEST_OK" : "S1TEST_FAIL"); UnityEditor.EditorApplication.Exit(ok ? 0 : 1);
        }
        void Aim(Vector2 d) { m.rig.yaw = Mathf.Atan2(-d.x, -d.y) * Mathf.Rad2Deg; }
        struct WalkResult { public bool done; public float dist, time, stuck, maxStep, maxDz; public int corr; public Vector3 end; }
        WalkResult wr;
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
                }
            }
            input = default; r.done = true; r.end = Bp; r.corr = lim.Corrections - c0; wr = r;
        }
        void Report(string n, bool lengthCheck = false)
        {
            Verdict($"{n}: {(wr.done ? "arrived" : "STOPPED")} at ({wr.end.x:0.00},{wr.end.y:0.00},{wr.end.z:0.00}), {wr.dist:0.0} m, {wr.time:0.0} s, longest without progress {wr.stuck:0.00} s, largest frame move above speed {wr.maxStep:0.000} m, largest frame height change {wr.maxDz:0.000} m, limiter corrections {wr.corr}", wr.done && wr.stuck <= 2 && wr.maxStep < .05f && wr.maxDz < .35f);
            if (lengthCheck) Verdict($"  length {wr.dist:0.0} m within 76 +- 3", Mathf.Abs(wr.dist - 76) <= 3);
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
                yield return Follow(outp, false, 3); Report($"{n} walk, gate closed, door to lot", true); yield return Follow(back, false, 3); Report($"{n} walk, gate closed, lot to door", true);
                Log($"  on-screen counter after both: {m.Walked:0.0} m, {m.Elapsed:0.0} s");
                m.ResetPlayer(); yield return Settle(10); yield return Follow(outp, true, 3); Report($"{n} run, gate closed, door to lot");
                m.SetGate(true); yield return Follow(shortBack, false, 3); Report($"{n} walk, gate open, lot to door through the passage"); yield return Follow(shortOut, false, 3); Report($"{n} walk, gate open, door to lot through the passage");
                m.ResetPlayer(); yield return Settle(10); Verdict($"{n}: reset closes the gate and returns to the start", !m.GateOpen && ((Vector2)Bp - new Vector2(25.45f, 16.2f)).magnitude < .1f);
                var toGate = outp.Take(ia).Concat(pas).ToList(); yield return Follow(toGate, false, 4); GateLine("lane side", false);
                Put(outp[ib]); yield return Settle(10); yield return Follow(Enumerable.Reverse(pas).ToList(), true, 4); GateLine("market side", true);
                void GateLine(string side, bool beyond) { var g = m.Data.One("gate").v; float r = 52f * Mathf.Deg2Rad, along = Vector2.Dot((Vector2)Bp - new Vector2(g[0], g[1]), new Vector2(Mathf.Cos(r), Mathf.Sin(r))); Verdict($"{n}: closed gate stops the player from the {side} ({Mathf.Abs(along):0.00} m before the gate line)", !wr.done && (beyond ? along > 0 : along < 0)); }
            }
        }
        void Put(Vector3 b) { m.Teleport(S1Data.U(b.x, b.y, b.z + .03f), m.rig.yaw); }
        IEnumerator Pushes()
        {
            cam.enabled = false; m.SetGate(true); var pts = new List<(Vector3 p, Vector2 d, string n)>();
            foreach (var k in new[] { "route_out", "route_into_lot", "passage" }) { var l = m.Data.Line(k); float acc = 0, next = 0; for (int i = 0; i + 1 < l.Length; i++) { float len = ((Vector2)(l[i + 1] - l[i])).magnitude; Vector2 d = ((Vector2)(l[i + 1] - l[i])).normalized; for (; next <= acc + len; next += 1) { var p = Vector3.Lerp(l[i], l[i + 1], (next - acc) / len); p.z += .17f; pts.Add((p, new Vector2(-d.y, d.x), $"{k} s={next:0} left")); pts.Add((p, new Vector2(d.y, -d.x), $"{k} s={next:0} right")); } acc += len; } }
            void Ring(Vector2[] q, string n) { Vector2 c = q.Aggregate(Vector2.zero, (a, b) => a + b) / q.Length; for (int i = 0; i < q.Length; i++) { var a = q[i]; var b = q[(i + 1) % q.Length]; float L = (b - a).magnitude; var nn = new Vector2(b.y - a.y, a.x - b.x) / L; if (Vector2.Dot(nn, c - a) > 0) nn = -nn; for (float s = .4f; s < L; s += 1) { var p = Vector2.Lerp(a, b, s / L) - nn * .5f; pts.Add((new Vector3(p.x, p.y, 3.2f), nn, $"{n} edge {i} at {s:0.0}")); } } }
            Ring(S1Data.Poly(m.Data.One("lot").v), "lot"); var ap = m.Data.One("apron").v; Ring(new[] { new Vector2(ap[0], ap[1]), new Vector2(ap[2], ap[1]), new Vector2(ap[2], ap[3]), new Vector2(ap[0], ap[3]) }, "apron");
            foreach (int preset in new[] { 1, 2 })
            {
                m.SetPreset(preset); int esc = 0, fall = 0; float worst = 0, worstDrop = 0; var bad = new List<string>();
                foreach (var t in pts)
                {
                    Put(t.p); input = default; yield return null; yield return null; Aim(t.d); input = new PlayerInput { move = Vector2.up, run = true };
                    float e = 0, drop = 0; for (int f = 0; f < (preset == 1 ? 100 : 70); f++) { yield return null; Sample(ref e, ref drop); }
                    worst = Mathf.Max(worst, e); worstDrop = Mathf.Max(worstDrop, drop); if (e > .10f) esc++; if (drop > .5f) fall++; if ((e > .10f || drop > .5f) && bad.Count < 15) bad.Add($"{t.n}: outside {e:0.00}, below plan {drop:0.00}, at ({Bp.x:0.00},{Bp.y:0.00},{Bp.z:0.00})");
                }
                Verdict($"preset {preset}: {pts.Count} outward pushes at run speed, escapes {esc}, falls {fall}, furthest outside the allowed area {worst:0.000} m, furthest below the plan height {worstDrop:0.00} m", esc == 0 && fall == 0); foreach (var b in bad) Log("   " + b);
                // extra: random running for 2 simulated minutes
                var rnd = new System.Random(17); Put(pts[0].p); float e2 = 0, d2 = 0, far = 0; for (int f = 0; f < 7200; f++) { if (f % 45 == 0) { m.rig.yaw = rnd.Next(360); input = new PlayerInput { move = Vector2.up, run = true }; } if (f % 1200 == 1199) Put(pts[rnd.Next(pts.Count)].p); yield return null; Sample(ref e2, ref d2); far += pc.Velocity.magnitude / 60; }
                Verdict($"preset {preset}: random running, 120 s: furthest outside {e2:0.000} m, furthest below plan {d2:0.00} m", e2 <= .10f && d2 <= .5f);
            }
            cam.enabled = true; m.SetGate(false);
        }
        void Sample(ref float e, ref float drop)
        {
            var b = Bp; var p = (Vector2)b; e = Mathf.Max(e, (m.Data.Clamp(p) - p).magnitude); float best = 1e9f, z = 3.2f;
            foreach (var k in new[] { "route_out", "route_into_lot", "passage" }) { var l = m.Data.Line(k); for (int i = 0; i + 1 < l.Length; i++) { Vector2 a = l[i], c = (Vector2)l[i + 1] - a; float t = Mathf.Clamp01(Vector2.Dot(p - a, c) / c.sqrMagnitude), d = (p - a - c * t).magnitude; if (d < best) { best = d; z = Mathf.Lerp(l[i].z, l[i + 1].z, t); } } }
            drop = Mathf.Max(drop, z - b.z);
        }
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
            m.SetPreset(3); m.rig.enabled = false; m.enabled = false; foreach (var r in pc.bodyRenderers) if (r != null) r.enabled = false; cam.fieldOfView = 60;
            foreach (var s in m.Data.All("stair")) { bool dn = s.v[2] > s.v[5]; Vector3 a = new Vector3(s.v[0], s.v[1], s.v[2]), b = new Vector3(s.v[3], s.v[4], s.v[5]); if (!dn) (a, b) = (b, a); Vector2 d = ((Vector2)(b - a)).normalized; var e = a - (Vector3)d * .7f + Vector3.forward * 1.5f; cam.transform.position = S1Data.U(e.x, e.y, e.z); cam.transform.LookAt(S1Data.U(b.x, b.y, b.z)); yield return null; Shot("down_" + s.id, cam); }
            { var e = new Vector3(15.95f, 33.4f, 2.48f + 1.0f); cam.transform.position = S1Data.U(e.x, e.y, e.z); cam.transform.LookAt(S1Data.U(17.8f, 35.95f, 2.85f + 1.0f)); yield return null; Shot("gate_closed_lane_side", cam); }
            RenderSettings.fog = false; var lm = new Material(Shader.Find("Universal Render Pipeline/Unlit")); void Draw(string k, Color c) { var l = m.Data.Line(k); var g = new GameObject("line").AddComponent<LineRenderer>(); g.material = new Material(lm); g.material.SetColor("_BaseColor", c); g.widthMultiplier = .25f; g.alignment = LineAlignment.TransformZ; g.transform.rotation = Quaternion.Euler(90, 0, 0); g.positionCount = l.Length; g.SetPositions(l.Select(p => S1Data.U(p.x, p.y, 20)).ToArray()); g.shadowCastingMode = ShadowCastingMode.Off; }
            Draw("route_out", Color.red); Draw("route_into_lot", new Color(1, .5f, 0)); Draw("passage", Color.blue);
            cam.orthographic = true; cam.orthographicSize = 21.5f; cam.nearClipPlane = 1; cam.farClipPlane = 120; cam.transform.SetPositionAndRotation(S1Data.U(27, 33.5f, 60), Quaternion.Euler(90, 180, 0)); yield return null; Shot("topdown_route", cam);
        }
    }
}
#endif
