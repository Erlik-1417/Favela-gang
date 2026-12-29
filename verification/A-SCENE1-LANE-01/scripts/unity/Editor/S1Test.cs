using System; using UnityEditor; using UnityEditor.SceneManagement;
/// <summary>A-SCENE1-CORNER-01: opens the mockup and enters Play Mode; S1SelfTest does the work and exits the Editor.</summary>
public static class S1Test { public static void Run() { EditorSceneManager.OpenScene(Environment.GetCommandLineArgs()[Array.IndexOf(Environment.GetCommandLineArgs(), "-s1Scene") + 1]); EditorApplication.EnterPlaymode(); } }
