// A-SCALE-VAL-01 Unity collider probe + mannequin reference captures. Installed ONLY into the disposable Unity copy
// (%LOCALAPPDATA%\Temp\favela-camera-diag\FavelaURPTest\Assets\ScaleVal\) by run_unity_scaleval.ps1; never added to the repository's
// Unity project. Starts only when Unity is launched with  -scaleValProbes <probes.json> -scaleValOut <dir>.
//
// 1. Opens every DoorLeaf (immediate), then runs the same probes as blend_measure.py against the scene's PHYSICS colliders
//    (Physics.RaycastAll, triggers ignored, player hierarchy and DoorLeaf colliders skipped, queriesHitBackfaces on), plus a
//    CharacterController capsule fit test (OverlapCapsule r 0.30, h 1.80, feet on the measured floor) at every probe.
// 2. Disables PlayableController / HybridCameraV2, places the 1.80 m mannequin at fixed Blender coordinates, puts the camera at a
//    fixed pose and renders 1280x720 frames; writes the screen positions of measurement marks for annotation.
// Blender (x, y, z) -> Unity (-x, z, -y).
using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using System.Text.RegularExpressions;
using UnityEngine;
using UnityEngine.Rendering;

namespace Favela.ScaleVal
{
    public static class ScaleValBootstrap
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Init()
        {
            var a = Environment.GetCommandLineArgs();
            int i = Array.IndexOf(a, "-scaleValOut"), j = Array.IndexOf(a, "-scaleValProbes");
            if (i < 0 || j < 0 || i + 1 >= a.Length || j + 1 >= a.Length) return;
            var pc = UnityEngine.Object.FindFirstObjectByType<PlayableController>();
            if (pc == null) { Debug.LogError("SCALEVAL no PlayableController"); return; }
            new GameObject("ScaleValProbe").AddComponent<ScaleValProbe>().Begin(pc, a[j + 1], a[i + 1]);
        }
    }

    [Serializable] public class Probe
    {
        public string id, cat, label, type, axis, waxis;
        public float[] p, fp, a, b, scan, dir;
        public float z, za, zb;
    }

    public class ScaleValProbe : MonoBehaviour
    {
        static readonly CultureInfo I = CultureInfo.InvariantCulture;
        static readonly float[] HEIGHTS = { 0.3f, 1.0f, 1.675f };
        const float STEP = 0.05f, STEP_OFFSET = 0.30f, R = 0.30f, H = 1.80f, EYE = 1.675f;
        const int W = 1280, HGT = 720;

        PlayableController pc; Transform player; Camera ucam; string outDir, probePath;
        readonly List<string> log = new List<string>();

        public void Begin(PlayableController pc, string probes, string outDir)
        {
            this.pc = pc; player = pc.transform; probePath = probes; this.outDir = outDir;
            Directory.CreateDirectory(outDir);
            StartCoroutine(Run());
        }

        static Vector3 B(float x, float y, float z) => new Vector3(-x, z, -y);
        static Vector3 Ax(string a) => a == "x" ? Vector3.left : Vector3.back;   // Blender +x / +y in Unity
        static string F(float v) => float.IsNaN(v) ? "null" : Math.Round(v, 4).ToString("0.####", I);
        static string Q(string s) => s == null ? "null" : "\"" + s.Replace("\\", "/").Replace("\"", "'") + "\"";

        // ---------------------------------------------------------------- ray helpers
        bool Skip(Collider c)
        {
            if (c.isTrigger || c.transform.IsChildOf(player)) return true;
            if (c.GetComponentInParent<DoorLeaf>() != null) return true;
            return c.name.StartsWith("FX_") || c.name.StartsWith("FIG_");
        }
        struct Hit { public bool ok; public float d; public string n; public Vector3 p; }
        Hit Cast(Vector3 o, Vector3 d, float dist)
        {
            var hs = Physics.RaycastAll(o, d.normalized, dist, ~0, QueryTriggerInteraction.Ignore);
            Array.Sort(hs, (x, y) => x.distance.CompareTo(y.distance));
            foreach (var h in hs) if (!Skip(h.collider)) return new Hit { ok = true, d = h.distance, n = h.collider.name, p = h.point };
            return default;
        }
        // floor height (Blender z = Unity y) below Blender (x, y) from zGuess + 1.2 m, 3.5 m down
        (float z, string n) Floor(float x, float y, float zg)
        {
            var h = Cast(B(x, y, zg + 1.2f), Vector3.down, 3.5f);
            return h.ok ? (h.p.y, h.n) : (float.NaN, null);
        }
        (float d, string n) Up(float x, float y, float z)
        {
            var h = Cast(B(x, y, z + 0.02f), Vector3.up, 15f);
            return h.ok ? (h.d + 0.02f, h.n) : (float.NaN, null);
        }
        (float w, float p, string pn, float m, string mn) Width(float x, float y, float z, string axis, float maxd = 40f)
        {
            var a = Ax(axis); var o = B(x, y, z);
            var hp = Cast(o, a, maxd); var hm = Cast(o, -a, maxd);
            return (hp.ok && hm.ok ? hp.d + hm.d : float.NaN, hp.ok ? hp.d : float.NaN, hp.n, hm.ok ? hm.d : float.NaN, hm.n);
        }
        string WJ((float w, float p, string pn, float m, string mn) r) =>
            $"{{\"width\":{F(r.w)},\"plus\":{F(r.p)},\"plus_hit\":{Q(r.pn)},\"minus\":{F(r.m)},\"minus_hit\":{Q(r.mn)}}}";

        // capsule of the CharacterController with its feet on the measured floor
        string Fit(float x, float y, float fz)
        {
            var feet = B(x, y, fz);
            var cs = Physics.OverlapCapsule(feet + Vector3.up * (R + 0.03f), feet + Vector3.up * (H - R), R, ~0, QueryTriggerInteraction.Ignore)
                            .Where(c => !Skip(c)).Select(c => c.name).Distinct().ToList();
            return $"{{\"fits\":{(cs.Count == 0 ? "true" : "false")},\"overlaps\":[{string.Join(",", cs.Select(Q))}]}}";
        }

        // ---------------------------------------------------------------- probe types (ports of blend_measure.py)
        string MWidth(Probe pr, out float fz)
        {
            float x = pr.p[0], y = pr.p[1];
            var f = Floor(x, y, pr.z); fz = f.z;
            var sb = new StringBuilder($"\"floor_z\":{F(f.z)},\"floor_hit\":{Q(f.n)}");
            if (float.IsNaN(f.z)) return sb.ToString();
            var ws = new List<float>(); sb.Append(",\"widths\":{");
            for (int k = 0; k < HEIGHTS.Length; k++)
            {
                var w = Width(x, y, f.z + HEIGHTS[k], pr.axis); if (!float.IsNaN(w.w)) ws.Add(w.w);
                sb.Append((k > 0 ? "," : "") + $"\"{HEIGHTS[k].ToString(I)}\":" + WJ(w));
            }
            var u = Up(x, y, f.z);
            sb.Append($"}},\"min_width\":{F(ws.Count > 0 ? ws.Min() : float.NaN)},\"clear_height\":{F(u.d)},\"ceiling_hit\":{Q(u.n)},\"capsule\":{Fit(x, y, f.z)}");
            return sb.ToString();
        }

        (float d, string e) WalkDir(float x, float y, float fz, Vector3 d, float maxd = 30f)
        {
            var p = B(x, y, 0f); float zp = fz, dist = 0f;
            while (dist < maxd)
            {
                foreach (var hh in new[] { 0.35f, 1.0f })
                {
                    var h = Cast(new Vector3(p.x, zp + hh, p.z), d, STEP);
                    if (h.ok) return (dist + h.d, "wall: " + h.n);
                }
                var q = p + d * STEP;
                var hz = Cast(new Vector3(q.x, zp + 1.2f, q.z), Vector3.down, 3.5f);
                if (!hz.ok) return (dist, "no floor");
                float z = hz.p.y;
                if (z - zp > STEP_OFFSET) return (dist, $"step up {(z - zp).ToString("0.00", I)} m: {hz.n}");
                if (zp - z > STEP_OFFSET) return (dist, $"drop {(zp - z).ToString("0.00", I)} m to {hz.n}");
                p = q; zp = z; dist += STEP;
            }
            return (dist, $"open (>= {maxd:0} m)");
        }
        string MWalk(Probe pr)
        {
            var s = MWidth(pr, out float fz);
            if (float.IsNaN(fz)) return s;
            var a = Ax(pr.axis);
            var dp = WalkDir(pr.p[0], pr.p[1], fz, a); var dn = WalkDir(pr.p[0], pr.p[1], fz, -a);
            return s + $",\"walk\":{{\"plus\":{F(dp.d)},\"plus_edge\":{Q(dp.e)},\"minus\":{F(dn.d)},\"minus_edge\":{Q(dn.e)},\"width\":{F(dp.d + dn.d)},\"capsule_centre_corridor\":{F(dp.d + dn.d - 0.60f)}}}";
        }

        string MStair(Probe pr)
        {
            var a = new Vector2(pr.a[0], pr.a[1]); var b = new Vector2(pr.b[0], pr.b[1]);
            float L = (b - a).magnitude; int n = (int)(L / 0.01f);
            var pl = new List<(float s0, float s1, float z, int n, string hit)>();
            for (int i = 0; i <= n; i++)
            {
                float t = (float)i / n; var p = Vector2.Lerp(a, b, t);
                float zs = pr.za + (pr.zb - pr.za) * t + 1.6f;
                var h = Cast(B(p.x, p.y, zs), Vector3.down, 4f);
                if (!h.ok) continue;
                float s = Mathf.Round(t * L * 1000f) / 1000f;
                if (pl.Count > 0 && Mathf.Abs(h.p.y - pl[pl.Count - 1].z) < 0.012f) { var l = pl[pl.Count - 1]; pl[pl.Count - 1] = (l.s0, s, l.z, l.n + 1, l.hit); }
                else pl.Add((s, s, h.p.y, 1, h.n));
            }
            pl = pl.Where(q => q.n >= 3).ToList();
            var risers = new List<float>(); var treads = new List<float>(); var head = new List<float>(); var widths = new List<float>();
            var sb = new StringBuilder("\"plateaus\":[");
            for (int i = 0; i < pl.Count; i++)
            {
                var q = pl[i]; float len = q.s1 - q.s0 + 0.01f; bool mid = i > 0 && i < pl.Count - 1;
                if (i > 0) risers.Add(Mathf.Abs(q.z - pl[i - 1].z));
                if (mid) treads.Add(len);
                var c = Vector2.Lerp(a, b, ((q.s0 + q.s1) / 2f) / L);
                var u = Up(c.x, c.y, q.z); if (mid && !float.IsNaN(u.d)) head.Add(u.d);
                var w = new[] { 0.3f, 1.0f }.Select(hh => Width(c.x, c.y, q.z + hh, pr.waxis).w).Where(v => !float.IsNaN(v)).ToList();
                if (w.Count > 0 && mid) widths.Add(w.Min());
                sb.Append((i > 0 ? "," : "") + $"{{\"s0\":{F(q.s0)},\"s1\":{F(q.s1)},\"z\":{F(q.z)},\"len\":{F(len)},\"hit\":{Q(q.hit)},\"headroom\":{F(u.d)},\"head_hit\":{Q(u.n)},\"width\":{F(w.Count > 0 ? w.Min() : float.NaN)}}}");
            }
            string St(List<float> v) => v.Count == 0 ? "null" : $"{{\"n\":{v.Count},\"min\":{F(v.Min())},\"max\":{F(v.Max())},\"mean\":{F(v.Average())}}}";
            sb.Append($"],\"risers\":{St(risers)},\"treads\":{St(treads)},\"headroom\":{St(head)},\"width\":{St(widths)},\"total_rise\":{F(pl.Count > 1 ? pl[pl.Count - 1].z - pl[0].z : float.NaN)}");
            sb.Append($",\"riser_list\":[{string.Join(",", risers.Select(F))}],\"tread_list\":[{string.Join(",", treads.Select(F))}]");
            return sb.ToString();
        }

        string MRail(Probe pr)
        {
            if (pr.p != null && pr.p.Length == 2)
            {
                var top = Cast(B(pr.p[0], pr.p[1], pr.z + 4f), Vector3.down, 8f);
                var f = Floor(pr.fp[0], pr.fp[1], pr.z);
                return $"\"top_z\":{F(top.ok ? top.p.y : float.NaN)},\"top_hit\":{Q(top.n)},\"floor_z\":{F(f.z)},\"floor_hit\":{Q(f.n)},\"height\":{F(top.ok ? top.p.y - f.z : float.NaN)}";
            }
            float x = pr.scan[0], y = pr.scan[1];
            var d = (Ax("x") * pr.dir[0] + Ax("y") * pr.dir[1]).normalized;
            var fl = Floor(x, y, pr.z);
            if (float.IsNaN(fl.z)) return "\"error\":\"no floor\"";
            var o = B(x, y, fl.z + 0.3f); var h = Cast(o, d, 30f);
            if (!h.ok) return $"\"floor_z\":{F(fl.z)},\"error\":\"no barrier collider within 30 m\"";
            var hp = h.p + d * 0.03f;
            var t = Cast(new Vector3(hp.x, fl.z + 4f, hp.z), Vector3.down, 8f);
            var near = h.p - d * 0.25f;
            var nz = Cast(new Vector3(near.x, fl.z + 1.2f, near.z), Vector3.down, 3.5f);
            return $"\"scan_floor_z\":{F(fl.z)},\"barrier_dist\":{F(h.d)},\"barrier_hit\":{Q(h.n)},\"top_z\":{F(t.ok ? t.p.y : float.NaN)},\"top_hit\":{Q(t.n)}," +
                   $"\"floor_z_at_barrier\":{F(nz.ok ? nz.p.y : float.NaN)},\"height\":{F(t.ok && nz.ok ? t.p.y - nz.p.y : float.NaN)}";
        }

        string MLevels(string line)
        {
            var pts = Regex.Matches(line, "\\[\"(\\w+)\", ([-\\d.]+), ([-\\d.]+), ([-\\d.]+)\\]");
            var zs = new List<(string n, float z)>(); var sb = new StringBuilder("\"points\":[");
            foreach (Match m in pts)
            {
                float x = float.Parse(m.Groups[2].Value, I), y = float.Parse(m.Groups[3].Value, I), zg = float.Parse(m.Groups[4].Value, I);
                var f = Floor(x, y, zg); zs.Add((m.Groups[1].Value, f.z));
                sb.Append((zs.Count > 1 ? "," : "") + $"{{\"name\":{Q(m.Groups[1].Value)},\"p\":[{F(x)},{F(y)}],\"z\":{F(f.z)},\"hit\":{Q(f.n)}}}");
            }
            sb.Append("],\"steps\":[");
            for (int k = 1; k < zs.Count; k++) sb.Append((k > 1 ? "," : "") + $"{{\"from\":{Q(zs[k - 1].n)},\"to\":{Q(zs[k].n)},\"delta\":{F(zs[k].z - zs[k - 1].z)}}}");
            return sb.Append("]").ToString();
        }

        // ---------------------------------------------------------------- reference captures (Blender coordinates)
        class Shot { public string id, label; public float fx, fy, fz, hx, hy, fov; public Vector3 cam, look; public string[] marks; }
        static Shot S(string id, string label, float fx, float fy, float fz, float hx, float hy, float cx, float cy, float cz, float lx, float ly, float lz, float fov, params string[] marks) =>
            new Shot { id = id, label = label, fx = fx, fy = fy, fz = fz, hx = hx, hy = hy, cam = new Vector3(cx, cy, cz), look = new Vector3(lx, ly, lz), fov = fov, marks = marks };
        // marks:  V|label|x|y|zg            floor -> first collider above (clear height)
        //         H|label|x|y|zg|axis|h     clear width along the axis, h above the floor
        //         Z|label|x|y|z0|z1         fixed vertical segment (Blender-measured value, drawn for reference)
        static List<Shot> Shots() => new List<Shot>
        {
            S("C01_mercadinho_entrance", "Mercadinho shopfront entrance from Rua Principal", 42.9f, 12.9f, 1.05f, 0f, 1f, 42.9f, 8.3f, 2.30f, 42.9f, 13.0f, 2.0f, 62f,
              "H|shopfront clear width|42.9|12.55|1.05|x|1.0", "V|shopfront clear height|41.2|12.55|1.05"),
            S("C02_mercadinho_aisle", "Mercadinho aisle between shelf run 1 and the stockroom partition (looking east along the aisle)", 44.2f, 16.8f, 1.05f, 1f, 0f, 41.0f, 16.75f, 2.70f, 46.5f, 16.8f, 1.6f, 75f,
              "H|aisle (shelf 1 to partition)|45.3|16.8|1.05|y|1.0", "V|stockroom door clear height|44.65|17.60|1.05", "V|ceiling|42.6|16.4|1.05"),
            S("C03_mercadinho_counter", "Mercadinho counter zone (counter to shelf run 1)", 41.0f, 15.2f, 1.05f, 0f, -1f, 47.2f, 13.3f, 2.60f, 41.0f, 15.6f, 1.8f, 70f,
              "H|counter to shelf run 1|41.5|15.85|1.05|x|1.0", "V|ceiling|42.0|14.0|1.05"),
            S("C04_home_bathroom_doorway", "Home ground floor: bathroom doorway (D06)", 28.05f, 19.6f, 2.42f, 1f, 0f, 25.6f, 19.9f, 4.0f, 28.46f, 19.6f, 3.5f, 70f,
              "H|door clear width|28.46|19.6|2.42|y|1.0", "V|door clear height|28.46|19.75|2.42"),
            S("C05_home_upper_room_doorway", "Home upper floor: corridor and north-west room doorway (D09)", 24.2f, 20.85f, 5.5f, 0f, 1f, 27.8f, 20.8f, 7.1f, 24.2f, 21.2f, 6.6f, 70f,
              "H|door clear width|24.2|21.44|5.5|x|1.0", "V|door clear height|24.4|21.44|5.5", "H|corridor width|25.2|20.81|5.5|y|1.0"),
            S("C06_home_ground_window", "Home ground floor: west window sill and head vs eye line (mannequin beside the window)", 23.1f, 20.6f, 2.42f, -1f, 0f, 25.7f, 19.6f, 3.95f, 22.7f, 20.0f, 3.6f, 70f,
              "Z|sill 1.04 (Blender)|22.75|19.35|2.42|3.46", "Z|head 2.02 (Blender)|22.75|19.85|2.42|4.44", "V|ceiling|23.3|21.0|2.42"),
            S("C07_home_upper_window", "Home upper floor: south bedroom west window sill and head vs eye line (mannequin beside the window)", 23.1f, 19.95f, 5.5f, -1f, 0f, 25.5f, 18.6f, 6.95f, 22.7f, 19.4f, 6.6f, 75f,
              "Z|sill 0.86 (Blender)|22.75|18.9|5.5|6.36", "Z|head 1.74 (Blender)|22.75|19.3|5.5|7.24", "V|ceiling|23.3|18.4|5.5"),
            S("C08_home_interior_stair_headroom", "Home interior stair (T01) mid-flight headroom and width", 29.33f, 22.7f, 4.0f, 0f, -1f, 29.33f, 24.55f, 4.75f, 29.33f, 21.8f, 5.6f, 75f,
              "V|stairwell headroom|29.05|22.3|4.3", "H|stair width|29.33|21.9|4.5|x|1.0"),
            S("C09_home_ground_ceiling", "Home ground floor open-plan room: ceiling height", 25.5f, 21.5f, 2.42f, 1f, 1f, 23.3f, 18.3f, 3.9f, 26.0f, 22.0f, 3.6f, 70f,
              "V|ceiling|25.0|20.9|2.42"),
            S("C10_side_passage_tightest", "Side passage between the home exterior stair and house 2 (tightest public passage)", 31.65f, 21.5f, 2.42f, 0f, 1f, 31.65f, 18.3f, 4.0f, 31.65f, 22.5f, 3.3f, 62f,
              "H|passage width|31.65|22.0|2.42|x|1.0"),
            S("C12_home_balcony_railing", "Home upper balcony railing vs mannequin", 28.4f, 17.15f, 5.5f, 0f, -1f, 26.3f, 15.4f, 6.6f, 28.4f, 17.0f, 6.3f, 62f,
              "Z|rail top 1.03 (Blender)|27.8|16.725|5.5|6.525"),
        };

        Vector3 Px(Vector3 w) { var v = ucam.WorldToViewportPoint(w); return new Vector3(v.x * W, (1f - v.y) * HGT, v.z); }
        string PJ(Vector3 p) => $"[{F(p.x)},{F(p.y)},{F(p.z)}]";

        string Mark(string def)
        {
            var t = def.Split('|'); float x = float.Parse(t[2], I), y = float.Parse(t[3], I);
            Vector3 a, b; float val; string note = "";
            if (t[0] == "Z") { a = B(x, y, float.Parse(t[4], I)); b = B(x, y, float.Parse(t[5], I)); val = b.y - a.y; note = "fixed (Blender value)"; }
            else
            {
                var f = Floor(x, y, float.Parse(t[4], I));
                if (float.IsNaN(f.z)) return $"{{\"kind\":\"{t[0]}\",\"label\":{Q(t[1])},\"error\":\"no floor\"}}";
                if (t[0] == "V") { var u = Up(x, y, f.z); a = B(x, y, f.z); b = B(x, y, f.z + (float.IsNaN(u.d) ? 3f : u.d)); val = u.d; note = "Unity colliders: " + f.n + " -> " + u.n; }
                else
                {
                    float hh = float.Parse(t[6], I); var w = Width(x, y, f.z + hh, t[5]); var o = B(x, y, f.z + hh); var ax = Ax(t[5]);
                    a = o - ax * (float.IsNaN(w.m) ? 0f : w.m); b = o + ax * (float.IsNaN(w.p) ? 0f : w.p); val = w.w; note = "Unity colliders: " + w.mn + " | " + w.pn;
                }
            }
            return $"{{\"kind\":\"{t[0]}\",\"label\":{Q(t[1])},\"value\":{F(val)},\"a\":{PJ(Px(a))},\"b\":{PJ(Px(b))},\"note\":{Q(note)}}}";
        }

        void Render(string path)
        {
            var rt = new RenderTexture(W, HGT, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 };
            rt.Create();
            for (int pass = 0; pass < 2; pass++)
            {
                var req = new RenderPipeline.StandardRequest { destination = rt };
                if (RenderPipeline.SupportsRenderRequest(ucam, req)) RenderPipeline.SubmitRenderRequest(ucam, req);
                else { ucam.targetTexture = rt; ucam.Render(); ucam.targetTexture = null; }
            }
            var prev = RenderTexture.active; RenderTexture.active = rt;
            var tex = new Texture2D(W, HGT, TextureFormat.RGBA32, false);
            tex.ReadPixels(new Rect(0, 0, W, HGT), 0, 0); tex.Apply(); RenderTexture.active = prev;
            File.WriteAllBytes(path, tex.EncodeToPNG());
            rt.Release(); Destroy(rt); Destroy(tex);
        }

        // ---------------------------------------------------------------- main
        IEnumerator Run()
        {
            yield return null;
            Physics.queriesHitBackfaces = true;
            var cc = player.GetComponent<CharacterController>();
            log.Add($"scene {UnityEngine.SceneManagement.SceneManager.GetActiveScene().path}; unity {Application.unityVersion}; queriesHitBackfaces=true");
            log.Add($"player CharacterController height={cc.height} radius={cc.radius} stepOffset={cc.stepOffset} slopeLimit={cc.slopeLimit} skin={cc.skinWidth}");
            foreach (var d in pc.doors) if (d != null) { d.SetOpen(true, true); log.Add($"door opened: {d.name}"); }
            yield return null;
            Physics.SyncTransforms();
            int colliders = FindObjectsByType<Collider>(FindObjectsSortMode.None).Count(c => c.enabled && !c.isTrigger);
            log.Add($"enabled non-trigger colliders in scene: {colliders}");

            // 1. measurements
            var lines = File.ReadAllLines(probePath).Where(l => l.TrimStart().StartsWith("{\"id\"")).ToList();
            var outp = new StringBuilder("{\n \"source\": \"Unity physics colliders, FavelaCompositionV2IntegratedR2_CameraR1, all DoorLeaf open and skipped\",\n \"probes\": {\n");
            int k = 0;
            foreach (var raw in lines)
            {
                string line = raw.Trim().TrimEnd(',');
                var pr = JsonUtility.FromJson<Probe>(line);
                string body;
                try
                {
                    switch (pr.type)
                    {
                        case "opening": case "width": body = MWidth(pr, out _); break;
                        case "walk": body = MWalk(pr); break;
                        case "stair": body = MStair(pr); break;
                        case "rail": body = MRail(pr); break;
                        default: body = MLevels(line); break;
                    }
                }
                catch (Exception e) { body = $"\"error\":{Q(e.GetType().Name + ": " + e.Message)}"; }
                outp.Append((k++ > 0 ? ",\n" : "") + $"  {Q(pr.id)}: {{\"cat\":{Q(pr.cat)},\"label\":{Q(pr.label)},\"type\":{Q(pr.type)},{body}}}");
            }
            outp.Append("\n }\n}\n");
            File.WriteAllText(Path.Combine(outDir, "measurements_unity.json"), outp.ToString());
            log.Add($"probes measured: {k}");

            // 2. captures: gameplay components off; mannequin placed directly; fixed camera pose
            pc.enabled = false; cc.enabled = false;
            var rig = pc.cameraRig; ucam = rig.GetComponent<Camera>(); rig.enabled = false;
            foreach (var r in pc.bodyRenderers) if (r != null) r.enabled = true;
            ucam.aspect = (float)W / HGT;
            log.Add($"capture camera {ucam.name}: scene fov {ucam.fieldOfView} near {ucam.nearClipPlane}; HybridCameraV2 disabled for fixed poses");
            string rawDir = Path.Combine(outDir, "raw"); Directory.CreateDirectory(rawDir);
            var meta = new StringBuilder("{\n \"resolution\": [1280, 720],\n \"shots\": [\n");
            int s = 0;
            foreach (var sh in Shots())
            {
                var f = Floor(sh.fx, sh.fy, sh.fz);
                float feetZ = float.IsNaN(f.z) ? sh.fz : f.z;
                Vector3 feet = B(sh.fx, sh.fy, feetZ);
                float yaw = Mathf.Atan2(-sh.hx, -sh.hy) * Mathf.Rad2Deg;
                player.SetPositionAndRotation(feet, Quaternion.Euler(0f, yaw, 0f));
                var cam = B(sh.cam.x, sh.cam.y, sh.cam.z); var look = B(sh.look.x, sh.look.y, sh.look.z);
                ucam.transform.SetPositionAndRotation(cam, Quaternion.LookRotation(look - cam, Vector3.up));
                ucam.fieldOfView = sh.fov;
                Physics.SyncTransforms();
                yield return null; yield return null;
                Render(Path.Combine(rawDir, sh.id + ".png"));
                var right = ucam.transform.right; right.y = 0f; right.Normalize();
                string marks = string.Join(",", sh.marks.Select(Mark));
                meta.Append((s++ > 0 ? ",\n" : "") +
                    $"  {{\"id\":{Q(sh.id)},\"label\":{Q(sh.label)},\"mannequin_feet_blender\":[{F(sh.fx)},{F(sh.fy)},{F(feetZ)}],\"mannequin_feet_unity\":[{F(feet.x)},{F(feet.y)},{F(feet.z)}]," +
                    $"\"floor_hit\":{Q(f.n)},\"camera_blender\":[{F(sh.cam.x)},{F(sh.cam.y)},{F(sh.cam.z)}],\"look_at_blender\":[{F(sh.look.x)},{F(sh.look.y)},{F(sh.look.z)}],\"fov_v\":{F(sh.fov)}," +
                    $"\"eye_a\":{PJ(Px(feet + Vector3.up * EYE - right * 0.4f))},\"eye_b\":{PJ(Px(feet + Vector3.up * EYE + right * 0.4f))},\"head\":{PJ(Px(feet + Vector3.up * H))},\"feet\":{PJ(Px(feet))},\"marks\":[{marks}]}}");
            }
            meta.Append("\n ]\n}\n");
            File.WriteAllText(Path.Combine(outDir, "shots_unity.json"), meta.ToString());
            File.WriteAllLines(Path.Combine(outDir, "setup_unity.txt"), log);
            Debug.Log($"SCALEVAL_DONE probes={k} shots={s} -> {outDir}");
#if UNITY_EDITOR
            UnityEditor.EditorApplication.Exit(0);
#else
            Application.Quit(0);
#endif
        }
    }
}
