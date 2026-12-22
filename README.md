# Favela

Favela is a third-person narrative game set in a Brazilian favela. Developer A owns world and art production. Developer B owns gameplay. Both use the same Unity project and [shared workflow](docs/DEVELOPMENT_WORKFLOW.md).

## Install and clone

Accept the private GitHub invite. Install [Unity Hub](https://docs.unity.com/en-us/hub/install-hub-win-mac) and [Unity 6000.3.12f1](https://unity.com/releases/editor/whats-new/6000.3.12f1), then activate an Editor license in Hub.

| Platform | Install Git and the native Editor |
| --- | --- |
| **Windows (A)** | Install [Git for Windows](https://git-scm.com/install/win) with [Git LFS](https://git-lfs.com/). The tested versions are Git 2.56.1.windows.1 and LFS 3.8.1. Use the Windows Editor and [Blender 5.3.0](https://www.blender.org/download/) for environment production. |
| **macOS (B)** | In Terminal, run `git --version`. If Git is unavailable, run `xcode-select --install`. In About This Mac, check **Chip** or **Processor**. Choose ARM64 for Apple Silicon or Intel/x86_64 for Intel in Unity Hub. See the [Unity 6.3 requirements](https://docs.unity.com/en-us/engine/6000.3/manual/get-started/install-and-upgrade/getting-started-installing-unity/system-requirements) for macOS and Rosetta 2. Blender is optional. |

On macOS, use `brew install git-lfs` if you already use Homebrew. Otherwise unpack the [Git LFS 3.8.1](https://github.com/git-lfs/git-lfs/releases/tag/v3.8.1) Darwin archive for your chip (`arm64` or `amd64`) and run its bundled `./install.sh`. Verify with `git lfs version`.

From the folder where you keep projects, run in Terminal or PowerShell:

```sh
git lfs install
git clone https://github.com/Erlik-1417/Favela-gang.git
cd Favela-gang
git lfs pull
```

## Check and open

- **Windows:** `powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File tools/check_setup.ps1 -Role A`. Use `-UnityExe` or `-BlenderExe` for custom installs.
- **macOS:** `/bin/sh tools/check_setup_macos.sh`. For a custom Hub location, run `UNITY_APP="/path/to/Unity.app" /bin/sh tools/check_setup_macos.sh`.

Developer A also needs [Claude Code](https://code.claude.com/docs/en/setup) in the terminal for implementation tasks. Start `claude` in the clone root with the kickoff prompt for the task.

In Unity Hub, add the clone's `unity/FavelaURPTest/` folder and open it with the pinned Editor. The project uses URP 17.3.0. Developer B opens [Sandbox_Gameplay](unity/FavelaURPTest/Assets/Favela/Scenes/Sandbox_Gameplay.unity). Developer A uses [Sandbox_Environment](unity/FavelaURPTest/Assets/Favela/Scenes/Sandbox_Environment.unity); the latest full neighborhood scene is listed in [current project state](docs/PROJECT_STATUS.md#current-state).

Continue with [Developer B onboarding](docs/DEVELOPMENT_WORKFLOW.md#developer-b-onboarding), [current project state](docs/PROJECT_STATUS.md#current-state), or [Blender source locations](blend/README.md).
