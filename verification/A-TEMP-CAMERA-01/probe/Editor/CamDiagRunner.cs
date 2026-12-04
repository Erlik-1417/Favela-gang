// A-TEMP-CAMERA-01: disposable-copy only. Opens Sandbox_Gameplay (never saved) and enters Play Mode; CamDiagBootstrap takes over.
//   Unity.exe -batchmode -projectPath <copy> -executeMethod CamDiagRunner.Run -camDiagVariant A -camDiagOut <dir> -logFile <log>
using UnityEditor;
using UnityEditor.SceneManagement;

public static class CamDiagRunner
{
    public static void Run()
    {
        EditorSceneManager.OpenScene("Assets/Favela/Scenes/Sandbox_Gameplay.unity", OpenSceneMode.Single);
        EditorApplication.EnterPlaymode();
    }
}
