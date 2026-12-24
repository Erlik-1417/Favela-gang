using UnityEngine;
namespace Scene1Mockup
{
    /// <summary>Keeps the player's position inside the planned route without any collider, so the camera is never touched by it.</summary>
    [DefaultExecutionOrder(100)]
    public class S1RouteLimit : MonoBehaviour
    {
        public S1Mockup mockup; public int Corrections { get; private set; }
        CharacterController cc;
        void Update()
        {
            if (cc == null) cc = mockup.player.GetComponent<CharacterController>();
            var t = mockup.player.transform; Vector3 b = S1Data.B(t.position); Vector2 p = new Vector2(b.x, b.y), q = mockup.Data.Clamp(p);
            if ((q - p).sqrMagnitude < 1e-8f) return;
            Corrections++; cc.Move(new Vector3(-(q.x - p.x), -0.02f, -(q.y - p.y)));
        }
    }
}
