using System; using UnityEditor; using UnityEditor.SceneManagement;
/// <summary>A-SCENE1-MOCKUP-03: opens the mockup and enters Play Mode; S1SelfTest does the work and exits the Editor.</summary>
public static class S1Test { public static void Run() { EditorSceneManager.OpenScene("Assets/Scene1Mockup/Scene1_Mockup_R3.unity"); EditorApplication.EnterPlaymode(); } }
