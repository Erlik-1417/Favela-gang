// A-TEMP-CAMERA-01C: disposable-copy only. Opens the scene given by -camDiagScene (default FavelaCompositionV2IntegratedR2_CameraR1),
// never saves it, and enters Play Mode; CamDiagBootstrap takes over.
//   Unity.exe -batchmode -projectPath <copy> -executeMethod CamDiagRunner.Run -camDiagVariant P3 -camDiagSettle 4 -camDiagOut <dir> -logFile <log>
using System;
using UnityEditor;
using UnityEditor.SceneManagement;

public static class CamDiagRunner
{
    public static void Run()
    {
        var args = Environment.GetCommandLineArgs();
        int i = Array.IndexOf(args, "-camDiagScene");
        string scene = i >= 0 && i + 1 < args.Length ? args[i + 1] : "Assets/Favela/Scenes/FavelaCompositionV2IntegratedR2_CameraR1.unity";
        EditorSceneManager.OpenScene(scene, OpenSceneMode.Single);
        EditorApplication.EnterPlaymode();
    }
}
