using System; using System.Collections.Generic; using System.Linq; using Favela; using UnityEngine;
namespace Scene1Mockup
{
    /// <summary>The father calls the child back (mockup only; texts are placeholders). One component for all places: first line = text and 60 % speed,
    /// turn line = next text and the child walks back by itself. It only feeds input to the existing PlayableController: no teleport, collider, fade or camera change.</summary>
    [DefaultExecutionOrder(-40)]
    public class S1FatherCall : MonoBehaviour
    {
        public const float TextTime = 2.5f, SlowFactor = .6f, MaxTime = 3f, Rearm = 4f, Zone = 1.2f, Pause = .3f;
        public S1Mockup mockup;
        public class Place { public string id; public Vector2[] first, turn; public float back; public string[] texts; public int next; public bool beyond, held; public float inside = 1e9f; }
        public List<Place> Places { get; private set; }
        public bool Active { get; private set; }
        public Place Current { get; private set; }
        public string Text => textLeft > 0 ? text : "";
        public int FirstCalls { get; private set; } public int Turns { get; private set; } public int TextCount { get; private set; } public int Blocked { get; private set; }
        public float Timer { get; private set; }
        string text = ""; float textLeft, pause, still; Vector2 lastPos; bool around; Func<PlayerInput> inner; CharacterController cc; TextMesh[] mesh; Camera cam;

        void Awake()
        {
            cc = mockup.player.GetComponent<CharacterController>(); cam = mockup.rig.GetComponent<Camera>(); var d = mockup.Data; Places = new List<Place>();
            foreach (var r in d.All("first"))
            {
                var p = new Place { id = r.id, first = S1Data.Poly(r.v), turn = S1Data.Poly(d.All("turn").First(q => q.id == r.id).v), back = d.All("back").First(q => q.id == r.id).v[0] };
                p.texts = d.rows.Where(q => q.key.StartsWith("text_" + r.id + "_")).OrderBy(q => q.key).Select(q => q.id).ToArray(); Places.Add(p);
            }
            var font = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf"); mesh = new TextMesh[5];
            for (int i = 0; i < 5; i++) { var g = new GameObject("S1_CallText_" + i); g.transform.SetParent(cam.transform, false); var t = g.AddComponent<TextMesh>(); t.font = font; t.fontSize = 96; t.fontStyle = FontStyle.Bold; t.anchor = TextAnchor.MiddleCenter; t.alignment = TextAlignment.Center; t.color = i == 4 ? Color.white : new Color(0, 0, 0, .85f); var r = g.GetComponent<MeshRenderer>(); r.sharedMaterial = font.material; r.sortingOrder = i == 4 ? 101 : 100; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; r.enabled = false; mesh[i] = t; }
        }
        /// <summary>How far p lies beyond each segment of a line; the first line's middle is always inside.</summary>
        static float Beyond(Vector2 p, Vector2[] l, Vector2 inside, List<(Vector2 n, float d)> parts = null)
        {
            float m = -1e9f; for (int i = 0; i + 1 < l.Length; i++) { var d = (l[i + 1] - l[i]).normalized; var n = new Vector2(-d.y, d.x); if (Vector2.Dot(inside - l[i], n) > 0) n = -n; float b = Vector2.Dot(p - l[i], n); parts?.Add((n, b)); m = Mathf.Max(m, b); } return m;
        }
        static bool InZone(Vector2 p, Vector2[] a, Vector2[] b) { var l = a.Concat(b).ToArray(); return p.x > l.Min(q => q.x) - Zone && p.x < l.Max(q => q.x) + Zone && p.y > l.Min(q => q.y) - Zone && p.y < l.Max(q => q.y) + Zone; }
        /// <summary>Metres past the first and the turn line of a place; negative = inside. False when p is nowhere near it.</summary>
        public bool Depth(Place pl, Vector2 p, out float first, out float turn, List<(Vector2 n, float d)> parts = null)
        {
            first = turn = -99; if (!InZone(p, pl.first, pl.turn) || pl.id == "cadde" && mockup.Data.OnTerrace(p)) return false; var f = pl.first; var t = pl.turn; var mid = (f[0] + f[1]) / 2; var tm = (t[0] + t[1]) / 2; first = Beyond(p, f, mid + (mid - tm)); turn = Beyond(p, t, mid, parts); return true;
        }
        void Say(Place p) { text = p.texts[p.next]; p.next = (p.next + 1) % p.texts.Length; textLeft = TextTime; TextCount++; }
        public void Cancel() { if (Active) Stop(); textLeft = 0; pause = 0; foreach (var p in Places) { p.beyond = p.held = false; p.inside = 1e9f; } }
        void Stop() { Active = false; Current = null; mockup.player.inputOverride = inner; inner = null; pause = Pause; }

        void Update()
        {
            float dt = Time.deltaTime; textLeft -= dt; pause -= dt; Vector3 b3 = S1Data.B(mockup.player.transform.position); var b = new Vector2(b3.x, b3.y); bool slow = false;
            foreach (var p in Places)
            {
                bool near = Depth(p, b, out float f, out float t); bool beyond = near && f > 0;
                if (beyond && !p.beyond && p.inside >= Rearm && !Active) { Say(p); FirstCalls++; }
                p.inside = beyond ? 0 : p.inside + dt; p.beyond = beyond; slow |= beyond;
                if (!near || t < 0) p.held = false; Vector3 v3 = mockup.player.Velocity; bool walking = new Vector2(v3.x, v3.z).magnitude > .2f;
                // after a blocked walk back that ended beyond the line, only a player who keeps walking is called again: no loop
                if (near && !Active && t >= 0 && pause <= 0 && (!p.held || walking)) { Say(p); Turns++; Active = true; Current = p; Timer = 0; still = 0; lastPos = b; around = false; p.held = false; inner = mockup.player.inputOverride; mockup.player.inputOverride = Back; }
            }
            if (Active)
            {   // something in the way: no movement for 0.15 s ends the walk back at once
                Timer += dt; still = (b - lastPos).magnitude < .1f * dt ? still + dt : 0; lastPos = b; bool near = Depth(Current, b, out _, out float t), blocked = still >= .15f;
                if (!near || t <= -Current.back || blocked || Timer >= MaxTime - .02f) { if (blocked) Blocked++; var p = Current; Stop(); p.held = near && t >= 0; }
            }
            mockup.player.walkSpeed = mockup.BaseWalk * (slow && !Active ? SlowFactor : 1); mockup.player.runSpeed = mockup.BaseRun * (slow ? SlowFactor : 1);
        }
        /// <summary>Input while the child walks back: straight in from the turn line; round a house corner when a wall is in the way. The mouse keeps turning the camera.</summary>
        PlayerInput Back()
        {
            Vector2 look; if (inner != null) look = inner().look;
            else { if (Input.GetKeyDown(KeyCode.Escape)) { Cursor.lockState = CursorLockMode.None; Cursor.visible = true; } look = Cursor.lockState == CursorLockMode.Locked ? new Vector2(Input.GetAxis("Mouse X"), Input.GetAxis("Mouse Y")) : Vector2.zero; }
            Vector3 b3 = S1Data.B(mockup.player.transform.position); var b = new Vector2(b3.x, b3.y); var parts = new List<(Vector2 n, float d)>(); Depth(Current, b, out _, out _, parts); Vector2 dir = Vector2.zero; foreach (var (n, d) in parts) if (d > -Current.back) dir -= n;
            if (dir.sqrMagnitude < 1e-6f) return new PlayerInput { look = look }; dir.Normalize(); var f = Current.first;
            if (!around && Current.id == "ust")   // the upper street is unchanged; elsewhere a wall in the way ends the walk
            {
                Vector3 c = mockup.player.transform.TransformPoint(cc.center), h = Vector3.up * (cc.height / 2 - cc.radius - .02f), w = S1Data.U(dir.x, dir.y, 0);
                foreach (var hit in Physics.CapsuleCastAll(c - h + Vector3.up * cc.stepOffset, c + h, cc.radius * .9f, w, .4f, ~0, QueryTriggerInteraction.Ignore)) if (!hit.collider.transform.IsChildOf(mockup.player.transform) && hit.distance > 0 && Mathf.Abs(hit.normal.y) < .5f && Vector3.Dot(hit.normal, w) < -.5f) around = true;
            }
            if (around) dir = ((f[0] + f[1]) / 2 - b).normalized;
            Vector3 local = Quaternion.Inverse(Quaternion.Euler(0, mockup.rig.yaw, 0)) * S1Data.U(dir.x, dir.y, 0); return new PlayerInput { move = new Vector2(local.x, local.z), look = look };
        }
        [DefaultExecutionOrder(200)] class Sizer : MonoBehaviour { public S1FatherCall call; void LateUpdate() => call.Place3D(); }
        void Start() { gameObject.AddComponent<Sizer>().call = this; }
        void Place3D()
        {   // large, centred in the lower third of the picture, whatever the field of view is
            bool on = textLeft > 0; float z = Mathf.Max(.35f, cam.nearClipPlane * 1.5f), half = Mathf.Tan(cam.fieldOfView * Mathf.Deg2Rad / 2) * z;
            for (int i = 0; i < 5; i++) { mesh[i].GetComponent<MeshRenderer>().enabled = on; if (!on) continue; mesh[i].text = text; mesh[i].characterSize = half * .0175f; float o = half * .006f; mesh[i].transform.localPosition = new Vector3(i == 4 ? 0 : (i % 2 * 2 - 1) * o, -half * 2 / 3 + (i == 4 ? 0 : (i / 2 * 2 - 1) * o), z); }
        }
    }
}
