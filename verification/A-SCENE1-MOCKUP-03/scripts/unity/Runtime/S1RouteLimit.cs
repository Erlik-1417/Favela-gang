using UnityEngine;
namespace Scene1Mockup
{
    /// <summary>Safety net only: catches a player who got past a real wall. No collider, so it never touches the camera.
    /// Exception from the brief: the adult can step on the terrace curb (0.28 m), so preset 2 is held on top of the curb.</summary>
    [DefaultExecutionOrder(100)]
    public class S1RouteLimit : MonoBehaviour
    {
        public S1Mockup mockup; public int Corrections { get; private set; } public int CurbHolds { get; private set; }
        public const float CurbHold = 14.85f; CharacterController cc;
        void Update()
        {
            if (cc == null) cc = mockup.player.GetComponent<CharacterController>();
            var t = mockup.player.transform; Vector3 b = S1Data.B(t.position); Vector2 p = new Vector2(b.x, b.y), q = mockup.Data.Clamp(p);
            if (mockup.Preset == 2 && p.x > 20f && p.x < 30f && p.y < CurbHold && p.y > 13f) { CurbHolds++; cc.Move(new Vector3(0, -0.02f, -(CurbHold - p.y))); return; }
            if ((q - p).sqrMagnitude < 1e-8f) return;
            Corrections++; cc.Move(new Vector3(-(q.x - p.x), -0.02f, -(q.y - p.y)));
        }
    }
}
