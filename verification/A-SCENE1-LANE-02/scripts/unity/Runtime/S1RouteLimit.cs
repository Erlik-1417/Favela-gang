using UnityEngine;
namespace Scene1Mockup
{
    /// <summary>Safety net only: catches a player who got past a real wall. No collider, so it never touches the camera.</summary>
    [DefaultExecutionOrder(100)]
    public class S1RouteLimit : MonoBehaviour
    {
        public S1Mockup mockup; public int Corrections { get; private set; } CharacterController cc;
        void Update()
        {
            if (cc == null) cc = mockup.player.GetComponent<CharacterController>();
            Vector3 b = S1Data.B(mockup.player.transform.position); Vector2 p = new Vector2(b.x, b.y), q = mockup.Data.Clamp(p); if ((q - p).sqrMagnitude < 1e-8f) return;
            Corrections++; cc.Move(new Vector3(-(q.x - p.x), -0.02f, -(q.y - p.y)));
        }
    }
}
