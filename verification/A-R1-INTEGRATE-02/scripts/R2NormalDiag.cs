// A-R1-INTEGRATE-02 diagnostic (disposable copy only): lists imported vertex normals that differ > 1e-4 between IntegratedR1 and IntegratedR2.
//   Unity.exe -batchmode -projectPath <copy> -executeMethod R2NormalDiag.Run -diagOut <txt> -logFile <log>
using System; using System.IO; using System.Linq; using System.Text; using UnityEditor; using UnityEngine;
public static class R2NormalDiag
{
    public static void Run()
    {
        System.Threading.Thread.CurrentThread.CurrentCulture = System.Globalization.CultureInfo.InvariantCulture;
        var a = Environment.GetCommandLineArgs(); string outp = a[Array.IndexOf(a, "-diagOut") + 1];
        var A = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Favela/Models/CompositionV2IntegratedR1/Favela_CompositionV2_IntegratedR1.fbx").GetComponentsInChildren<MeshFilter>(true).ToDictionary(f => f.name);
        var B = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Favela/Models/CompositionV2IntegratedR2/Favela_CompositionV2_IntegratedR2.fbx").GetComponentsInChildren<MeshFilter>(true).ToDictionary(f => f.name);
        var sb = new StringBuilder();
        foreach (var n in A.Keys.Intersect(B.Keys).OrderBy(x => x))
        {
            Mesh ma = A[n].sharedMesh, mb = B[n].sharedMesh; if (ma.vertexCount != mb.vertexCount) continue;
            var na = ma.normals; var nb = mb.normals; var va = ma.vertices; var vb = mb.vertices; var w = B[n].transform.localToWorldMatrix; int c = 0; float mx = 0;
            for (int i = 0; i < na.Length; i++)
            {
                float d = (na[i] - nb[i]).magnitude; if (d <= 1e-4f) continue; c++; mx = Mathf.Max(mx, d);
                var p = w.MultiplyPoint3x4(vb[i]); var pb = new Vector3(-p.x, -p.z, p.y);
                sb.AppendLine($"{n} v{i} moved={(va[i] != vb[i])} blender=({pb.x:F4},{pb.y:F4},{pb.z:F4}) nA=({na[i].x:F6},{na[i].y:F6},{na[i].z:F6}) nB=({nb[i].x:F6},{nb[i].y:F6},{nb[i].z:F6}) d={d:E3}");
            }
            if (c > 0) sb.Insert(0, $"SUMMARY {n} count={c} max={mx:E3}\n");
        }
        File.WriteAllText(outp, sb.ToString()); EditorApplication.Exit(0);
    }
}
