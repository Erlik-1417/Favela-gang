// A-R1-INTEGRATE-01 disposable-project helper: force-import the gameplay scripts so they are MonoScript assets with their tracked GUIDs
// (a Library copied from another project path did not register them). Never used in the repository project.
//   Unity.exe -batchmode -projectPath <copy> -executeMethod IntDisposableReimport.Run -logFile <log>
using UnityEditor;
using UnityEngine;

public static class IntDisposableReimport
{
    public static void Run()
    {
        AssetDatabase.ImportAsset("Assets/Favela/Scripts", ImportAssetOptions.ImportRecursive | ImportAssetOptions.ForceUpdate | ImportAssetOptions.ForceSynchronousImport);
        AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
        var pc = AssetDatabase.LoadAssetAtPath<MonoScript>("Assets/Favela/Scripts/PlayableController.cs");
        Debug.Log($"[intreimport] PlayableController MonoScript={(pc != null)} class={(pc != null ? pc.GetClass()?.FullName : "-")} guid={AssetDatabase.AssetPathToGUID("Assets/Favela/Scripts/PlayableController.cs")}");
        EditorApplication.Exit(pc != null && pc.GetClass() != null ? 0 : 1);
    }
}
