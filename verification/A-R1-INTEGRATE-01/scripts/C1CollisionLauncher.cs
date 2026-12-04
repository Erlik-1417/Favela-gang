// A-R1-C1-FIX-01 disposable-project editor launcher for C1CollisionProbe (Editor folder of the disposable copy only).
//   Unity.exe -batchmode -projectPath <copy> -executeMethod C1CollisionLauncher.Run -c1Scene <scene path> -c1CollisionProbe -logFile <log>
using System;
using UnityEditor;
using UnityEditor.SceneManagement;

public static class C1CollisionLauncher
{
    public static void Run()
    {
        var a = Environment.GetCommandLineArgs(); int i = Array.IndexOf(a, "-c1Scene");
        EditorSceneManager.OpenScene(a[i + 1], OpenSceneMode.Single);
        EditorApplication.EnterPlaymode();
    }
}
