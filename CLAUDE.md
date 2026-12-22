# Favela — Claude Code entry point

Third-person narrative game set in a Brazilian favela. Unity 6000.3.12f1 (URP 17.3.0), Blender 5.3, 1 unit = 1 m. Speak Turkish with the Owner. Write briefs, docs and filenames in English and in-world signage in `pt-BR`.

## Which session is this?

- **Implementation session:** the prompt names a `<TASK-ID>`. Build exactly what `verification/<TASK-ID>/README.md` specifies, then stop at its approval boundary.
- **Developer A director session:** the Owner is discussing design, planning or a review with no implementation task. Default to read-only. Load `favela-world-review` for reviews and briefs.
- **Neither is clear:** ask before changing any file.

Developer B implementation sessions work the same way, directed by Codex B.

## Read at the start

1. [Current state](docs/PROJECT_STATUS.md#current-state)
2. Your role status only: [Developer A](docs/STATUS_DEV_A.md) or [Developer B](docs/STATUS_DEV_B.md)
3. [Shared working rules](docs/DEVELOPMENT_WORKFLOW.md#shared-working-rules)
4. The task brief, in an implementation session

Open other docs only when the task needs them. Skip `docs/archive/` and `design.md` unless asked.

## Skills

| Work | Skill |
| --- | --- |
| A: Blender production | `favela-environment-build` |
| A: export, Unity import, validation | `favela-unity-pipeline` |
| A: design review and briefs | `favela-world-review` |
| B: gameplay systems | `favela-gameplay-build` |
| B: character motion | `favela-character-animation` |

Load only what the task spans. A skill never widens the authorized scope.

## Always

- **Check before acting.** Status docs and briefs record an earlier moment. Confirm the commit, branch, file or scene you depend on. If it differs, stop and report the difference.
- **Say what did not run.** A check that failed to run or a file that did not open is reported as exactly that, never as a pass.
- **Show the evidence.** Give the command and its result. Keep automated results separate from the Owner's manual Play Mode.
- **Ask first** to commit, push, open a PR, merge, or delete a worktree, branch or untracked file.
- **Never overwrite** the protected foundation listed in Current state. Save new versioned outputs.
- **Rules and state are read-only for implementation sessions:** this file, `AGENTS.md`, `docs/`, skills, and the brief text. Propose changes in the report.

## Checks

```sh
# Windows toolchain, LFS files, scene GUIDs
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File tools/check_setup.ps1 -Role A

# Building families; run after changing src/favela_res/ (Git Bash)
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup --python-exit-code 1 --python tools/test_favela_res_families.py
```

The families test rewrites the tracked `verification/favela_res_family_test.json`. Restore it unless the task updates that report. Windows has no system Python; use Blender's. macOS setup check: `/bin/sh tools/check_setup_macos.sh`.
