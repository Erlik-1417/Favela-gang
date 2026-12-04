// A-SCALE-VAL-01: disposable-copy only. Opens FavelaCompositionV2IntegratedR2_CameraR1 (never saves it) and enters Play Mode;
// ScaleValBootstrap takes over when -scaleValProbes and -scaleValOut are given.
//   Unity.exe -batchmode -projectPath <copy> -executeMethod ScaleValRunner.Run -scaleValProbes <probes.json> -scaleValOut <dir> -logFile <log>
using UnityEditor;
using UnityEditor.SceneManagement;

public static class ScaleValRunner
{
    public static void Run()
    {
        EditorSceneManager.OpenScene("Assets/Favela/Scenes/FavelaCompositionV2IntegratedR2_CameraR1.unity", OpenSceneMode.Single);
        EditorApplication.EnterPlaymode();
    }
}
