You are Claude Code acting as Developer A's implementation agent for Favela. A separate Claude desktop session is the director and independent technical reviewer. Speak Turkish with the Owner, in short plain words.

Read ONLY these active entry files first, after CLAUDE.md (do NOT read docs/archive/ or design.md):
- docs/PROJECT_STATUS.md
- docs/STATUS_DEV_A.md
- docs/DEVELOPMENT_WORKFLOW.md#shared-working-rules
- verification/A-SCENE1-HOUSES-01/README.md

Load ONLY the task-relevant skills: favela-environment-build, then favela-unity-pipeline.

Your assigned task is A-SCENE1-HOUSES-01 (Scene 1, thirteen houses with a shape of their own), fully specified in verification/A-SCENE1-HOUSES-01/README.md.

State of the files:
- The brief is committed: main is at 4406666, not pushed. The new worktree gets the brief, its data and pictures, and the drawing scripts from there.
- The main clone has older untracked files on purpose. Do not touch, copy, or commit any of them.
- The deliveries A-SCENE1-CORNER-04, A-SCENE1-LANE-01 to -05, and A-SCENE1-LOT-01 are NOT on main. Start from the files of the A-SCENE1-LOT-01 worktree, as the brief says.
- The Owner may have the a-scene1-lot-01 Unity copy open. Do not close it and do not write in it.

Execution rules:
1. Create a new worktree C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-houses-01 on new branch env/a-scene1-houses-01 from main @ 4406666 (confirm git status --short --branch and git lfs pull first). If main or a named input differs from the brief, stop and report.
2. Stay strictly within the writable paths and protected inputs of the brief. Never overwrite protected scenes, assets, materials, or ProjectSettings.
3. Run Unity imports, builds, and tests ONLY in the new Unity copy named in the brief.
4. Keep tracked evidence lean (under 15 MB).
5. Append your report to the README.md in YOUR worktree, preserving the brief at the top. List every check that did not run and every open question.
6. If a small question comes up, take the choice closest to the approved pictures and the brief, write it down as an open question, and go on. Stop and ask only if a named input is missing or contradicts the brief. If a permission is refused, do not work around it.
7. Do the four leftovers (item 7) first, then the houses. Tell the Owner in one or two short Turkish sentences when each scope item is finished.
8. STOP after validation and captures. Do NOT commit, push, open a PR, merge, or delete anything.
