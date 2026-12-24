// A-SCENE1-MOCKUP-03: dumps scene geometry (Blender frame) for offline analysis. Read-only.
using System; using System.IO; using System.Linq; using System.Text;
using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine;
public static class S1Dump
{
    static string Arg(string n){var a=Environment.GetCommandLineArgs();int i=Array.IndexOf(a,n);return i>=0?a[i+1]:null;}
    static string PathOf(Transform t){return t.parent==null?t.name:PathOf(t.parent)+"/"+t.name;}
    public static void Run()
    {
        var sc=EditorSceneManager.OpenScene(Arg("-s1Scene")); var dir=Arg("-s1Out"); Directory.CreateDirectory(dir);
        using(var bw=new BinaryWriter(File.Create(dir+"/tris.bin")))
        using(var sw=new StreamWriter(dir+"/objects.tsv"))
        {
            long off=0;
            foreach(var root in sc.GetRootGameObjects()) foreach(var t in root.GetComponentsInChildren<Transform>(true))
            {
                var mf=t.GetComponent<MeshFilter>(); var mr=t.GetComponent<Renderer>(); var col=t.GetComponents<Collider>();
                var comps=string.Join(",",t.GetComponents<Component>().Where(c=>c!=null&&!(c is Transform)).Select(c=>c.GetType().Name));
                int n=0; string subs="";
                if(mf!=null&&mf.sharedMesh!=null)
                {
                    var m=mf.sharedMesh; var v=m.vertices;
                    for(int i=0;i<v.Length;i++) v[i]=t.TransformPoint(v[i]);
                    for(int s=0;s<m.subMeshCount;s++){ var tr=m.GetTriangles(s); subs+=(tr.Length/3)+":"+(mr!=null&&s<mr.sharedMaterials.Length&&mr.sharedMaterials[s]!=null?mr.sharedMaterials[s].name:"-")+";";
                        foreach(var k in tr){bw.Write(-v[k].x);bw.Write(-v[k].z);bw.Write(v[k].y);} n+=tr.Length/3; }
                }
                string cs=string.Join(";",col.Select(c=>c.GetType().Name+(c.enabled?"":"(off)")+(c.isTrigger?"(trig)":"")+(c is MeshCollider mc&&mf!=null&&mc.sharedMesh!=mf.sharedMesh?"(othermesh)":"")));
                sw.WriteLine(string.Join("\t",PathOf(t),t.gameObject.activeInHierarchy?1:0,comps,off,n,cs,subs,mf!=null&&mf.sharedMesh!=null?mf.sharedMesh.vertexCount:0,mr!=null&&mr.enabled?1:0,t.position.x,t.position.y,t.position.z,t.lossyScale));
                off+=n;
            }
        }
        foreach(var mb in UnityEngine.Object.FindObjectsByType<MonoBehaviour>(FindObjectsInactive.Include,FindObjectsSortMode.None)) if(mb!=null&&mb.GetType().Namespace=="Favela"&&!(mb is Favela.DoorLeaf)) File.AppendAllText(dir+"/components.txt",mb.name+" "+mb.GetType().Name+" enabled="+mb.enabled+"\n"+EditorJsonUtility.ToJson(mb,true)+"\n");
        foreach(var cc in UnityEngine.Object.FindObjectsByType<CharacterController>(FindObjectsInactive.Include,FindObjectsSortMode.None)) File.AppendAllText(dir+"/components.txt",cc.name+" "+EditorJsonUtility.ToJson(cc,true)+"\n");
        Debug.Log("S1DUMP_OK");
    }
}
