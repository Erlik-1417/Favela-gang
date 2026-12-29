using System.Collections.Generic; using Favela; using UnityEngine;
namespace Scene1Mockup
{
    /// <summary>Player presets, gate, roadworks state, reset, on-screen label. Child values are assumptions for this mockup only; they are not agreed with Developer B.</summary>
    [DefaultExecutionOrder(-50)]
    public class S1Mockup : MonoBehaviour
    {
        public PlayableController player; public HybridCameraV2 rig; public Transform body; public TextAsset layout;
        public Transform gateLeaf, gateCentre; public Collider gateCollider; public GameObject age3, later; public float gateOpenAngle = 77f;
        public int Preset { get; private set; }
        public bool GateOpen { get; private set; }
        public bool Later { get; private set; }
        public float BaseWalk { get; private set; }
        public float BaseRun { get; private set; }
        public S1FatherCall Call { get; private set; }
        public float Walked { get; private set; }
        public float Elapsed { get; private set; }
        public S1Data Data { get { if (data == null) { data = new S1Data(layout.text); data.BuildRegion(); } return data; } }
        S1Data data; CharacterController cc; Camera cam;
        float aHeight, aRadius, aStep, aWalk, aRun, aPivot, aOut, aFov; Vector3 aCenter, aScale, last; Quaternion gateClosed; bool started; bool[] shown;
        GUIStyle style; Texture2D shade;
        public const float EyeHeight = 1.0f, EyeFov = 60f;

        void Awake()
        {
            Call = GetComponent<S1FatherCall>(); cc = player.GetComponent<CharacterController>(); cam = rig.GetComponent<Camera>();
            aHeight = cc.height; aRadius = cc.radius; aStep = cc.stepOffset; aCenter = cc.center; aWalk = player.walkSpeed; aRun = player.runSpeed;
            aPivot = rig.pivotHeight; aOut = rig.outdoorDistance; aFov = cam.fieldOfView; aScale = body.localScale; gateClosed = gateLeaf.rotation;
        }
        void Start() { SetPreset(1); ResetPlayer(); }

        public void SetPreset(int p)
        {
            bool child = p != 2, eye = p == 3; Preset = p;
            cc.stepOffset = 0.05f;                       // step offset may never exceed the capsule, also halfway through this change
            cc.height = child ? 0.95f : aHeight; cc.radius = child ? 0.18f : aRadius; cc.center = child ? new Vector3(0, 0.475f, 0) : aCenter; cc.stepOffset = child ? 0.20f : aStep;
            player.walkSpeed = BaseWalk = child ? 1.0f : aWalk; player.runSpeed = BaseRun = child ? 1.6f : aRun;
            body.localScale = child ? aScale * (0.95f / 1.8f) : aScale;
            rig.pivotHeight = child ? 0.90f : aPivot; rig.outdoorDistance = child ? 2.4f : aOut;
            rig.enabled = !eye;
            foreach (var r in player.bodyRenderers) if (r != null) r.enabled = !eye;
            if (eye) { cam.fieldOfView = EyeFov; if (rig.pitch > 10f) rig.pitch = 0f; } else { cam.fieldOfView = aFov; if (Mathf.Abs(rig.pitch) < 0.01f) rig.pitch = 14f; }
        }
        public void SetGate(bool open)
        {
            if (!open && GateOpen)
            {   // never close the gate on the player
                Vector3 c = player.transform.position - gateCentre.position; c.y = 0;
                if (c.magnitude < 1.1f) return;
            }
            GateOpen = open; gateCollider.enabled = !open;
            gateLeaf.rotation = open ? Quaternion.AngleAxis(gateOpenAngle, Vector3.up) * gateClosed : gateClosed;
            Physics.SyncTransforms();
        }
        /// <summary>K: roadworks open (age 3) or street finished (later). A player who stands where the other state has no floor starts again at the door.</summary>
        public void SetLater(bool on)
        {
            if (on == Later) return; Call.Cancel(); Later = on; Data.State = on ? 1 : 0; age3.SetActive(!on); later.SetActive(on); Physics.SyncTransforms();
            Vector3 b = S1Data.B(player.transform.position); if (Data.ReachDistance(new Vector2(b.x, b.y), Preset, out float z) > .15f || Mathf.Abs(z - b.z) > .4f) ResetPlayer();
        }
        public void Teleport(Vector3 unityPos, float yaw)
        {
            cc.enabled = false; player.transform.SetPositionAndRotation(unityPos, Quaternion.Euler(0, yaw, 0)); cc.enabled = true; player.ResetMotion();
            rig.yaw = yaw; last = unityPos; Physics.SyncTransforms();
        }
        public void ResetPlayer() { var s = Data.One("spawn").v; Call.Cancel(); SetGate(false); Teleport(S1Data.U(s[0], s[1], s[2] + 0.03f), S1Data.Yaw(s[3])); rig.pitch = Preset == 3 ? 0f : 14f; Walked = Elapsed = 0; started = false; }

        /// <summary>L: start at the edge of the lot, looking east-northeast.</summary>
        public void ToLot() { Call.Cancel(); Data.ReachDistance(LotStart, Preset, out float z); if (float.IsNaN(z)) return; Teleport(S1Data.U(LotStart.x, LotStart.y, z + 0.03f), S1Data.Yaw(22.5f)); rig.pitch = Preset == 3 ? 0f : 14f; Walked = Elapsed = 0; started = false; }
        static readonly Vector2 LotStart = new Vector2(33.2f, 35.8f);

        void Update()
        {
            if (player.inputOverride != null && !Call.Active) return;     // automated run
            if (Input.GetKeyDown(KeyCode.Alpha1) || Input.GetKeyDown(KeyCode.Keypad1)) SetPreset(1);
            if (Input.GetKeyDown(KeyCode.Alpha2) || Input.GetKeyDown(KeyCode.Keypad2)) SetPreset(2);
            if (Input.GetKeyDown(KeyCode.Alpha3) || Input.GetKeyDown(KeyCode.Keypad3)) SetPreset(3);
            if (Input.GetKeyDown(KeyCode.G)) SetGate(!GateOpen);
            if (Input.GetKeyDown(KeyCode.K)) SetLater(!Later);
            if (Input.GetKeyDown(KeyCode.L)) ToLot();
            if (Input.GetKeyDown(KeyCode.R)) ResetPlayer();
        }
        void LateUpdate()
        {
            Vector3 d = player.transform.position - last; d.y = 0; last = player.transform.position;
            if (d.magnitude > 0.0005f) { started = true; Walked += d.magnitude; }
            if (started) Elapsed += Time.deltaTime;
            if (Preset != 3) return;
            Vector2 look = player.Frame.look; rig.yaw += look.x * rig.lookSensitivity; rig.pitch = Mathf.Clamp(rig.pitch - look.y * rig.lookSensitivity, -70f, 70f);
            rig.transform.SetPositionAndRotation(player.transform.position + Vector3.up * EyeHeight, Quaternion.Euler(rig.pitch, rig.yaw, 0)); cam.fieldOfView = EyeFov;
        }
        void OnGUI()
        {
            if (style == null) { style = new GUIStyle(GUI.skin.label) { alignment = TextAnchor.UpperLeft }; style.normal.textColor = Color.white; shade = new Texture2D(1, 1); shade.SetPixel(0, 0, new Color(0, 0, 0, .55f)); shade.Apply(); }
            int s = Mathf.Max(12, Screen.height / 48); style.fontSize = s;
            string mode = Preset == 1 ? "1 - Çocuk" : Preset == 2 ? "2 - Yetişkin (karşılaştırma)" : "3 - Göz hizası (çocuk, 1,0 m)";
            string t = $"Mod: {mode}\nYürünen: {Walked:0.0} m    Süre: {(int)Elapsed / 60}:{(int)Elapsed % 60:00}\nGeçit kapısı: {(GateOpen ? "açık" : "kapalı")}\nEvin yanındaki yol: {(Later ? "bitmiş (kısa yol açık)" : "kazı var (3 yaş)")}\n" +
                       "1 / 2 / 3  mod değiştir\nW A S D  yürü,  Shift  koş,  fare  bak\nG  geçit kapısını aç / kapat\nK  kazı var / yol bitmiş\nL  arsanın kenarına git\nR  başa dön\nEsc  fareyi bırak";
            var r = new Rect(12, 12, s * 21f, s * 15.4f); GUI.DrawTexture(r, shade); GUI.Label(new Rect(22, 18, r.width - 16, r.height - 8), t, style);
        }
    }
}
