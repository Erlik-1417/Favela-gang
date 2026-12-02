# Favela

Favela is a third-person narrative game set in a Brazilian favela. Developer A owns world and art production. Developer B owns gameplay. Both use the same Unity project and [shared workflow](docs/DEVELOPMENT_WORKFLOW.md).

## Clone and open on Windows

1. Accept the private GitHub repository invite. Install [Git for Windows](https://git-scm.com/install/win) with [Git LFS](https://git-lfs.com/). The reference versions are Git 2.56.1.windows.1 and LFS 3.8.1.
2. Install [Unity 6000.3.12f1](https://unity.com/releases/editor/whats-new/6000.3.12f1) through Unity Hub and activate a valid Editor license.
3. From the folder where you keep projects, run:

   ```powershell
   git lfs install
   git clone https://github.com/Erlik-1417/Favela-gang.git
   Set-Location Favela-gang
   git lfs pull
   powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File tools/check_setup.ps1 -Role B
   ```

4. In Hub, add `unity/FavelaURPTest/` from the clone. It pins URP 17.3.0. Developer B opens [Sandbox_Gameplay](unity/FavelaURPTest/Assets/Favela/Scenes/Sandbox_Gameplay.unity). Developer A uses [Sandbox_Environment](unity/FavelaURPTest/Assets/Favela/Scenes/Sandbox_Environment.unity).

Developer A's Blender work uses [Blender 5.3.0](https://www.blender.org/download/). Developer B can start Unity work without it. Use `-Role A` for environment setup and `-UnityExe` or `-BlenderExe` for custom install paths.

Continue with [Developer B onboarding](docs/DEVELOPMENT_WORKFLOW.md#developer-b-onboarding), [current project state](docs/PROJECT_STATUS.md#current-state), or [Blender source locations](blend/README.md).
