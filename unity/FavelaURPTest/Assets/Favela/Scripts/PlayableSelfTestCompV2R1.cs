using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.Rendering;

namespace Favela
{
    /// <summary>Creates the R1 route test only when Unity is started with -favelaCompV2R1SelfTest (the playable scene itself stays clean).</summary>
    public static class PlayableSelfTestCompV2R1Bootstrap
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Init()
        {
            if (Array.IndexOf(Environment.GetCommandLineArgs(), "-favelaCompV2R1SelfTest") < 0) return;
            var pc = UnityEngine.Object.FindFirstObjectByType<PlayableController>();
            if (pc == null) return;
            new GameObject("PlayableSelfTestCompV2R1").AddComponent<PlayableSelfTestCompV2R1>().Begin(pc);
        }
    }

    [Serializable]
    public class CompV2R1Result
    {
        public bool passed;
        public string unityVersion, scene, firstCameraViolation, firstSinkEvent;
        public float walkSpeed, runSpeed, cameraInsideMarketAvg, cameraAfterLeavingMarket, outdoorCameraAvg, minCameraDistance;
        public float maxCameraOutwardStepPerFrame, lowestFeetY, worstSinkBelowGround, worstGroundedHover;
        public int cameraFrames, cameraInsideGeometry, cameraViewBlocked, groundFrames, sinkFrames, cameraSnaps, constrainedFrames;
        public List<PlayableCheck> checks = new List<PlayableCheck>();
        public List<string> notVerified = new List<string>(), screenshots = new List<string>(), routeLog = new List<string>();
    }

    /// <summary>
    /// Scripted Play Mode route test of the Composition V2 playable slice R1. Input is injected through PlayableController.inputOverride, so
    /// movement, run, gravity, CharacterController collision, door interaction and HybridCameraV2 logic run for real; the physical
    /// keyboard/mouse reads (PlayableController.ReadDevices) are NOT exercised and this is not a manual test.
    /// Route: inside the V10.1 home -> front door -> Stage-1 alley -> slope at the west end of the alley -> Rua Principal -> Mercadinho shop
    /// front (enter) -> ring lane -> Mercadinho roof stair (the only exterior stair near the route) up and down.
    /// </summary>
    public class PlayableSelfTestCompV2R1 : MonoBehaviour
    {
        const float Frame = 0.02f;
        PlayableController pc;
        HybridCamera cam;
        HybridCameraV2 cam2;
        ControlsHud hud;
        CharacterController cc;
        PlayerInput cur;
        readonly CompV2R1Result r = new CompV2R1Result();
        readonly List<float> outdoorDist = new List<float>();
        float lastDistance = -1f;
        bool sampling, lastOk;
        string phase = "";

        public void Begin(PlayableController controller)
        {
            pc = controller;
            pc.inputOverride = () => { var f = cur; cur.interactPressed = false; return f; };
            StartCoroutine(Run());
        }

        // Blender world metres -> Unity world (verified by the builder's axis probes: x -> -x, y -> -z, z -> y)
        static Vector3 B(float x, float y, float z = 0f) => new Vector3(-x, z, -y);
        static float BX(Vector3 p) => -p.x;
        static float BY(Vector3 p) => -p.z;
        static float YawB(float dx, float dy) => Mathf.Atan2(-dx, -dy) * Mathf.Rad2Deg;   // Unity yaw that looks along Blender direction (dx, dy)
        string Where() { var p = pc.transform.position; return $"Blender ({BX(p):0.00}, {BY(p):0.00}), feet z {p.y:0.00}"; }

        void Check(string name, bool pass, string detail) { r.checks.Add(new PlayableCheck { name = name, pass = pass, detail = detail }); Debug.Log($"[R1] {(pass ? "PASS" : "FAIL")} {name}: {detail}"); }

        IEnumerator Frames(float seconds) { for (int i = 0, n = Mathf.RoundToInt(seconds / Frame); i < n; i++) { Sample(); yield return null; } }

        IEnumerator Hold(Vector2 move, bool run, float seconds)
        {
            cur.move = move; cur.run = run;
            yield return Frames(seconds);
            cur.move = Vector2.zero; cur.run = false;
        }

        IEnumerator Press() { cur.interactPressed = true; yield return null; yield return null; }

        void Teleport(Vector3 p, float yaw)
        {
            cur = default;
            cc.enabled = false; pc.transform.position = p; cc.enabled = true;
            cam.yaw = yaw; pc.ResetMotion(); Physics.SyncTransforms();
        }

        void Sample()
        {
            if (!sampling) return;
            r.cameraFrames++;
            Vector3 cp = cam.transform.position, pivot = pc.transform.position + Vector3.up * cam.pivotHeight;
            foreach (var c in Physics.OverlapSphere(cp, 0.1f, ~0, QueryTriggerInteraction.Ignore))
                if (c != cc)
                {
                    if (r.cameraInsideGeometry++ == 0)
                        r.firstCameraViolation = $"{c.name} at frame {r.cameraFrames}, camera Blender ({-cp.x:0.00}, {-cp.z:0.00}, {cp.y:0.00}), player {Where()}, distance {cam.Distance:0.00}, phase {phase}";
                    break;
                }
            if (Physics.Linecast(pivot, cp, out var hit, ~0, QueryTriggerInteraction.Ignore) && hit.collider != cc) r.cameraViewBlocked++;
            if (lastDistance >= 0f) r.maxCameraOutwardStepPerFrame = Mathf.Max(r.maxCameraOutwardStepPerFrame, cam.Distance - lastDistance);
            lastDistance = cam.Distance;
            r.minCameraDistance = r.cameraFrames == 1 ? cam.Distance : Mathf.Min(r.minCameraDistance, cam.Distance);
            if (cam.Openness > 0.5f) outdoorDist.Add(cam.Distance);
            if (cam2 != null && cam2.Constrained) r.constrainedFrames++;
            // terrain / floor contact: feet never below the surface under the player, never hovering while grounded
            Vector3 feet = pc.transform.position;
            r.lowestFeetY = r.groundFrames == 0 ? feet.y : Mathf.Min(r.lowestFeetY, feet.y);
            if (Physics.Raycast(feet + Vector3.up * 0.6f, Vector3.down, out var g, 3f, ~0, QueryTriggerInteraction.Ignore) && g.collider != cc)
            {
                r.groundFrames++;
                float gap = feet.y - g.point.y;
                if (gap < -0.05f) { if (r.sinkFrames++ == 0) r.firstSinkEvent = $"{g.collider.name}: feet {gap:0.000} m below surface at {Where()}, phase {phase}"; }
                r.worstSinkBelowGround = Mathf.Min(r.worstSinkBelowGround, gap);
            }
            // hover while grounded: sphere of (almost) the capsule radius, i.e. the support area the CharacterController actually stands on
            float rad = cc.radius * 0.9f;
            if (pc.Grounded && Physics.SphereCast(feet + Vector3.up * (rad + 0.6f), rad, Vector3.down, out var s, 3f, ~0, QueryTriggerInteraction.Ignore) && s.collider != cc)
                r.worstGroundedHover = Mathf.Max(r.worstGroundedHover, feet.y - s.point.y);
        }

        IEnumerator Steer(Vector3 target, bool run, float arrive, float timeout = 20f)
        {
            float t = 0f, lastCheck = 0f; Vector3 lastPos = pc.transform.position;
            while (t < timeout)
            {
                Vector3 flat = target - pc.transform.position; flat.y = 0f;
                if (flat.magnitude < arrive) break;
                cam.yaw = Mathf.Atan2(flat.x, flat.z) * Mathf.Rad2Deg;
                cur.move = Vector2.up; cur.run = run;
                Sample(); yield return null; t += Frame;
                if (t - lastCheck >= 1.5f) { if ((pc.transform.position - lastPos).magnitude < 0.05f) break; lastPos = pc.transform.position; lastCheck = t; }
            }
            cur.move = Vector2.zero; cur.run = false;
        }

        bool Reached(Vector3 target, float tol) { Vector3 f = target - pc.transform.position; f.y = 0; return f.magnitude <= tol; }

        /// <summary>Walks a route segment through waypoints (Blender x, y, arrival tolerance). On failure the player is placed at the segment end
        /// (logged) so the remaining segments are still measured; the failed segment stays failed.</summary>
        IEnumerator Visit(string name, (float x, float y, float tol)[] path, float zMin, float zMax, bool run = false)
        {
            phase = name;
            lastOk = true; string where = "";
            foreach (var w in path)
            {
                yield return Steer(B(w.x, w.y), run, w.tol);
                if (!Reached(B(w.x, w.y), w.tol + 0.06f)) { lastOk = false; where = $"stuck before Blender ({w.x:0.00}, {w.y:0.00}) at {Where()}"; break; }
            }
            yield return Frames(0.2f);
            float fz = pc.transform.position.y;
            bool inRange = fz >= zMin && fz <= zMax;
            Check($"route_{name}", lastOk && inRange, lastOk ? $"reached, feet z {fz:0.00} (expected {zMin:0.00}..{zMax:0.00})" : where);
            r.routeLog.Add($"{name}: {(lastOk && inRange ? "ok" : "FAILED")} at {Where()}");
            if (!lastOk)
            {
                var end = path[path.Length - 1];
                Teleport(B(end.x, end.y, zMax + 0.3f), cam.yaw);
                yield return Frames(0.5f);
                r.routeLog.Add($"{name}: teleported to segment end {Where()} to continue the test");
            }
            lastOk = lastOk && inRange;
        }

        IEnumerator Look(float yaw, float seconds = 1.2f) { cam.yaw = yaw; yield return Frames(seconds); }

        IEnumerator Run()
        {
            Time.captureFramerate = 50;
#if UNITY_EDITOR
            UnityEditor.ShaderUtil.allowAsyncCompilation = false;
#endif
            yield return null; yield return null;
            cam = pc.cameraRig; cam2 = cam as HybridCameraV2; hud = UnityEngine.Object.FindFirstObjectByType<ControlsHud>(); cc = pc.GetComponent<CharacterController>();
            r.unityVersion = Application.unityVersion; r.scene = gameObject.scene.name;
            r.notVerified.Add("physical keyboard and mouse reads (PlayableController.ReadDevices): not exercised, input is injected");
            r.notVerified.Add("on-screen HUD pixels: OnGUI is not executed in batch mode");
            r.notVerified.Add("frame rate / performance: Time.captureFramerate fixes the frame step, so timings are not meaningful");
            DoorLeaf front = null;
            foreach (var d in pc.doors) if (d != null && d.name.EndsWith("Door_Front")) front = d;
            Check("scene_wiring", cam2 != null && hud != null && front != null && pc.doors.Length == 3 && cam.target == pc.transform,
                  $"HybridCameraV2={(cam2 != null)}, hud={(hud != null)}, doors={pc.doors.Length}, camera target is the player={(cam.target == pc.transform)}");
            float frontInward = Mathf.Sign(front.openAngle);
            sampling = true;

            // ---------------------------------------------------------------- 1. inside the home, front door
            phase = "home interior";
            Teleport(B(25.45f, 19.2f, 2.46f), 0f);   // yaw 0 = Blender -y = toward the front door
            yield return Frames(0.6f);
            float z0 = pc.transform.position.y;
            Check("start_inside_home_on_floor", pc.Grounded && z0 > 2.38f && z0 < 2.5f, $"grounded={pc.Grounded}, {Where()}");
            phase = "front door";
            yield return Hold(Vector2.up, false, 2.5f);
            Check("closed_front_door_blocks_from_inside", BY(pc.transform.position) > 17.85f, $"stopped at {Where()}");
            Check("prompt_open_front_door", pc.NearbyDoor == front && pc.Prompt.Contains("Open"), $"prompt '{pc.Prompt}'");
            Quaternion closed = front.transform.rotation;
            yield return Press(); yield return Frames(0.6f);
            float ang = Quaternion.Angle(closed, front.transform.rotation);
            Check("E_opens_front_door_away_from_player", front.IsOpen && Mathf.Abs(ang - 90f) < 2f && Mathf.Sign(front.openAngle) == -frontInward, $"IsOpen={front.IsOpen}, swung {ang:0.0} deg, openAngle {front.openAngle}");
            yield return Hold(Vector2.up, false, 1.0f);
            Check("threshold_walk_out_of_home", BY(pc.transform.position) < 17.3f && pc.transform.position.y > 2.3f && pc.transform.position.y < 2.5f, $"{Where()}");
            yield return Look(180f, 0.3f);   // turn back to the door
            Check("prompt_close_front_door_from_alley", pc.NearbyDoor == front && pc.Prompt.Contains("Close"), $"prompt '{pc.Prompt}'");
            yield return Press(); yield return Frames(0.6f);
            Check("E_closes_front_door", !front.IsOpen && Quaternion.Angle(closed, front.transform.rotation) < 2f, $"IsOpen={front.IsOpen}");
            yield return Hold(Vector2.up, false, 1.5f);
            Check("closed_front_door_blocks_from_alley", BY(pc.transform.position) < 17.55f, $"stopped at {Where()}");
            yield return Press(); yield return Frames(0.6f);
            Check("door_opens_inward_from_alley", front.IsOpen && Mathf.Sign(front.openAngle) == frontInward, $"openAngle {front.openAngle}");
            yield return Hold(Vector2.up, false, 1.4f);
            Check("threshold_walk_back_in", BY(pc.transform.position) > 18.1f, $"{Where()}");
            cam.yaw = 0f;
            yield return Hold(Vector2.up, false, 2.0f);
            Check("threshold_walk_out_again", BY(pc.transform.position) < 17.3f, $"{Where()}");

            // ---------------------------------------------------------------- 2. home frontage, collision with retaining wall and house wall
            phase = "alley";
            yield return Steer(B(27.6f, 16.3f), false, 0.15f);
            yield return Look(YawB(-1f, 0.55f), 1.5f);   // west-north-west along the alley: facade + door, camera stays in the alley (not over the wall)
            yield return Shot("01_home_frontage");
            yield return Steer(B(28.5f, 16.3f), false, 0.15f);
            cam.yaw = 0f; yield return Frames(0.3f);
            yield return Hold(Vector2.up, false, 1.5f);   // south, into the Stage-1 retaining wall (top 1.5 m above the alley)
            Check("retaining_wall_blocks", BY(pc.transform.position) > 15.7f && pc.transform.position.y < 2.6f, $"stopped at {Where()} (wall face ~15.5)");
            yield return Steer(B(23.4f, 16.3f), false, 0.15f);
            yield return Look(YawB(1f, 0.05f), 1.5f);
            yield return Shot("02_alley_towards_armarinho");

            // ---------------------------------------------------------------- 3. alley -> slope -> Rua Principal
            yield return Visit("alley_to_west_end", new[] { (22.6f, 16.3f, 0.25f), (21.45f, 16.0f, 0.25f) }, 2.2f, 2.5f);
            yield return Visit("slope_down_to_rua_principal", new[] { (21.45f, 13.5f, 0.3f), (21.5f, 10.6f, 0.3f) }, 0.6f, 1.3f);
            yield return Look(YawB(-0.45f, -1f), 1.5f);
            yield return Shot("03_rua_principal_south_cluster");

            // walk / run speeds and directions on Rua Principal (heading east)
            phase = "speeds";
            float east = YawB(1f, 0f);
            cam.yaw = east; cur.move = Vector2.up; yield return Frames(1.2f);
            Vector3 p0 = pc.transform.position; yield return Frames(0.6f);
            Vector3 dw = pc.transform.position - p0; dw.y = 0f; r.walkSpeed = dw.magnitude / 0.6f;
            cur.run = true; yield return Frames(1.2f);
            p0 = pc.transform.position; yield return Frames(0.6f);
            Vector3 dr = pc.transform.position - p0; dr.y = 0f; r.runSpeed = dr.magnitude / 0.6f;
            cur.move = Vector2.zero; cur.run = false; yield return Frames(0.5f);
            Check("walk_speed", Mathf.Abs(r.walkSpeed - pc.walkSpeed) < 0.15f, $"{r.walkSpeed:0.00} m/s (set {pc.walkSpeed}) on Rua Principal");
            Check("shift_runs", Mathf.Abs(r.runSpeed - pc.runSpeed) < 0.3f && r.runSpeed > r.walkSpeed * 1.8f, $"{r.runSpeed:0.00} m/s (set {pc.runSpeed})");
            var dirs = new (string name, Vector2 input, Vector3 expect)[] { ("W_forward", Vector2.up, Vector3.forward), ("S_back", Vector2.down, Vector3.back), ("D_right", Vector2.right, Vector3.right), ("A_left", Vector2.left, Vector3.left) };
            foreach (var d in dirs)
            {
                cam.yaw = east; yield return Frames(0.2f);
                Vector3 a = pc.transform.position;
                yield return Hold(d.input, false, 0.5f);
                Vector3 moved = pc.transform.position - a; moved.y = 0f;
                Vector3 expect = Quaternion.Euler(0f, east, 0f) * d.expect;
                float dot = moved.magnitude > 0.1f ? Vector3.Dot(moved.normalized, expect) : -1f;
                Check($"direction_{d.name}", dot > 0.95f, $"moved {moved.magnitude:0.00} m, alignment {dot:0.00}");
            }

            // ---------------------------------------------------------------- 4. Rua Principal -> Mercadinho (enter through the open shop front)
            yield return Visit("rua_principal_to_mercadinho", new[] { (34.0f, 10.4f, 0.3f), (39.5f, 10.6f, 0.3f), (42.9f, 10.6f, 0.2f) }, 0.75f, 1.15f);
            yield return Look(180f, 1.5f);   // north: the shop front
            yield return Shot("04_mercadinho_approach");
            yield return Visit("mercadinho_threshold", new[] { (42.9f, 12.15f, 0.12f) }, 0.95f, 1.12f);
            yield return Visit("inside_mercadinho", new[] { (42.9f, 13.4f, 0.2f), (41.6f, 13.9f, 0.2f) }, 1.0f, 1.12f);
            cam.yaw = 180f;
            yield return Frames(1.5f);
            float sum = 0f; int n = 0;
            for (int i = 0; i < 25; i++) { sum += cam.Distance; n++; Sample(); yield return null; }
            r.cameraInsideMarketAvg = sum / n;
            yield return Shot("05_mercadinho_interior");
            yield return Visit("leave_mercadinho", new[] { (42.9f, 12.4f, 0.2f), (42.9f, 10.5f, 0.2f) }, 0.75f, 1.12f);
            yield return Look(east, 2.5f);   // open street behind the camera: the camera must ease back out
            r.cameraAfterLeavingMarket = cam.Distance;
            Check("camera_closes_in_indoors_and_recovers_outdoors", r.cameraAfterLeavingMarket > r.cameraInsideMarketAvg + 0.6f && r.cameraAfterLeavingMarket > 2.5f,
                  $"inside the Mercadinho {r.cameraInsideMarketAvg:0.00} m, 2.5 s after stepping out {r.cameraAfterLeavingMarket:0.00} m (outdoor setting {cam.outdoorDistance})");

            // building wall collision: the solid part of the Mercadinho south wall (shop front opening is x 40.3-45.5)
            phase = "building wall";
            yield return Steer(B(47.2f, 10.9f), false, 0.15f);
            cam.yaw = 180f; yield return Frames(0.3f);
            yield return Hold(Vector2.up, false, 2.0f);   // north, into the wall at y 12.4
            Check("building_wall_blocks", BY(pc.transform.position) < 12.2f && BY(pc.transform.position) > 11.6f && pc.transform.position.y < 1.2f, $"stopped at {Where()} (wall face 12.4)");

            // ---------------------------------------------------------------- 5. exterior stair: Mercadinho roof stair (ring lane -> roof walkway), up and down
            yield return Visit("to_roof_stair_foot", new[] { (48.5f, 11.0f, 0.3f), (53.6f, 12.6f, 0.3f), (53.9f, 16.0f, 0.3f), (53.9f, 18.2f, 0.2f) }, 0.9f, 1.6f);
            yield return Look(90f, 1.5f);   // west: up the stair
            yield return Shot("06_exterior_stair_foot");
            yield return Visit("stair_up_to_market_roof", new[] { (52.0f, 18.2f, 0.2f), (49.6f, 18.2f, 0.2f), (48.0f, 18.2f, 0.25f) }, 3.68f, 3.86f);
            yield return Look(YawB(-1f, -0.6f), 1.5f);
            yield return Shot("07_market_roof_view");
            yield return Visit("stair_down_running", new[] { (50.5f, 18.2f, 0.2f), (53.9f, 18.2f, 0.25f) }, 0.9f, 1.6f, true);
            yield return Visit("stair_up_running", new[] { (51.0f, 18.2f, 0.2f), (48.6f, 18.2f, 0.25f) }, 3.68f, 3.86f, true);
            yield return Visit("stair_down_walking", new[] { (50.5f, 18.2f, 0.2f), (53.9f, 18.2f, 0.25f) }, 0.9f, 1.6f);
            sampling = false;

            // ---------------------------------------------------------------- summary
            r.outdoorCameraAvg = Avg(outdoorDist);
            r.cameraSnaps = cam2 != null ? cam2.SnapLog.Count : -1;
            Check("camera_never_inside_geometry", r.cameraInsideGeometry == 0, $"{r.cameraFrames} frames, inside geometry {r.cameraInsideGeometry}; first: {r.firstCameraViolation}");
            Check("camera_view_to_player_never_blocked", r.cameraViewBlocked == 0, $"{r.cameraViewBlocked} of {r.cameraFrames} frames with a collider between pivot and camera");
            Check("camera_eases_outward", r.maxCameraOutwardStepPerFrame < 0.3f, $"max outward step {r.maxCameraOutwardStepPerFrame:0.000} m per 20 ms frame; min distance {r.minCameraDistance:0.00} m; outdoor avg {r.outdoorCameraAvg:0.00} m; constrained frames {r.constrainedFrames}; snaps > 0.12 m {r.cameraSnaps}");
            Check("feet_never_sink_into_terrain_or_floors", r.sinkFrames == 0 && r.groundFrames > 1000, $"{r.groundFrames} frames sampled, {r.sinkFrames} below surface (worst {r.worstSinkBelowGround:0.000} m); first: {r.firstSinkEvent}");
            Check("no_fall_through_world", r.lowestFeetY > 0.0f, $"lowest feet z {r.lowestFeetY:0.00} m (lowest route ground ~0.5 m)");
            Check("grounded_contact_tight", r.worstGroundedHover < 0.12f, $"worst grounded gap above surface {r.worstGroundedHover:0.000} m (skin width 0.02, edge of steps can read higher)");
            yield return null;
            Check("hud_text_defined", !string.IsNullOrEmpty(ControlsHud.Instructions), ControlsHud.Instructions.Replace("\n", " | "));
            Finish();
        }

        static float Avg(List<float> l) { if (l.Count == 0) return 0f; float s = 0; foreach (var v in l) s += v; return s / l.Count; }

        IEnumerator Shot(string label)
        {
            var camera = cam.GetComponent<Camera>();
            const int w = 1600, h = 900;
            var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 };
            rt.Create();
            for (int pass = 0; pass < 2; pass++)
            {
                var req = new RenderPipeline.StandardRequest { destination = rt };
                if (RenderPipeline.SupportsRenderRequest(camera, req)) RenderPipeline.SubmitRenderRequest(camera, req);
                else { camera.targetTexture = rt; camera.Render(); camera.targetTexture = null; }
            }
            var prev = RenderTexture.active; RenderTexture.active = rt;
            var tex = new Texture2D(w, h, TextureFormat.RGBA32, false);
            tex.ReadPixels(new Rect(0, 0, w, h), 0, 0); tex.Apply(); RenderTexture.active = prev;
            string dir = Path.Combine(Directory.GetParent(Application.dataPath).FullName, "Screenshots");
            Directory.CreateDirectory(dir);
            string file = Path.Combine(dir, $"compv2r1_{label}.png");
            File.WriteAllBytes(file, tex.EncodeToPNG());
            r.screenshots.Add($"{file} | player {Where()}, camera distance {cam.Distance:0.00} m, yaw {cam.yaw:0}");
            DestroyImmediate(tex); rt.Release();
            yield return null;
        }

        void Finish()
        {
            r.passed = r.checks.TrueForAll(c => c.pass);
            string path = Path.Combine(Directory.GetParent(Application.dataPath).FullName, "FavelaCompV2R1PlayResult.json");
            File.WriteAllText(path, JsonUtility.ToJson(r, true));
            Debug.Log($"FAVELA_COMPV2_R1_PLAY passed={r.passed} checks={r.checks.FindAll(c => c.pass).Count}/{r.checks.Count} -> {path}");
#if UNITY_EDITOR
            UnityEditor.EditorApplication.Exit(r.passed ? 0 : 2);
#else
            Application.Quit(r.passed ? 0 : 2);
#endif
        }
    }
}
