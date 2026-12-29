You are Claude Code acting as Developer A's implementation agent for Favela. A separate Claude desktop session is the director and independent technical reviewer. The Owner asked the director to start you and is away from the computer.

Read ONLY these active entry files first, after CLAUDE.md (do NOT read docs/archive/ or design.md):
- docs/PROJECT_STATUS.md
- docs/STATUS_DEV_A.md
- docs/DEVELOPMENT_WORKFLOW.md#shared-working-rules
- verification/A-SCENE1-LANE-04/README.md

Load ONLY the task-relevant skills: favela-environment-build, then favela-unity-pipeline.

Your assigned task is A-SCENE1-LANE-04 (Scene 1, upper part of the narrow lane), fully specified in verification/A-SCENE1-LANE-04/README.md.

State of the files:
- The brief is NOT committed yet. main is at fc4c76d. In the main clone these are uncommitted on purpose: docs/PROJECT_STATUS.md, docs/STATUS_DEV_A.md, verification/A-SCENE1-LANE-04/, verification/A-SCENE1-ROUTES-01/scripts/look_lane_up/, and older untracked files. Do not touch any of them.
- After creating the worktree, copy verification/A-SCENE1-LANE-04/ (README.md, data/, reference/) from the main clone into it. Read look_lane_up/ from the main clone; do not copy it.
- A-SCENE1-CORNER-04, -LANE-01, -LANE-02 and -LANE-03 are not on main. Start from the files of the A-SCENE1-LANE-03 worktree, as the brief says.

Execution rules:
1. Create a new worktree C:\Users\erlik\Desktop\archer\Favela-gang-a-scene1-lane-04 on new branch env/a-scene1-lane-04 from main @ fc4c76d (confirm git status --short --branch and git lfs pull first). If main or a named input differs from the brief, stop and report.
2. Stay strictly within the writable paths and protected inputs of the brief. Never overwrite protected scenes, assets, materials, or ProjectSettings.
3. Run Unity imports, builds, and tests ONLY in the new Unity copy named in the brief.
4. Keep tracked evidence lean (under 15 MB).
5. Append your report to the README.md in YOUR worktree, preserving the brief at the top. List every check that did not run and every open question.
6. The Owner cannot answer for some hours. If a small question comes up, take the choice closest to the approved pictures, write it down as an open question, and go on. If a permission is refused, do not work around it: note it and go on with what does not need it. Stop only if a named input is missing or contradicts the brief.
7. STOP after validation and captures. Do NOT commit, push, open a PR, merge, or delete anything except the six files the brief names.
