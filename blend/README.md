# Blender sources

| Folder | Use |
| --- | --- |
| `active/` | New, versioned working files. Keep each generated report beside its source. |
| `approved/` | Read-only V10.1/H2–H4, Stage A v3 circulation and Mercadinho, Composition V2, and Street Edge R2. |
| `prototypes/` | Residential Archetypes v1 and its review report. |
| `archive/` | Frozen neighborhood versions, earlier Stage 1 and home versions, Composition V1 and repro R1, and Street Edge R1. |

The 29 PNGs in each of `approved/textures/` and `archive/textures/` are frozen snapshots of the original texture set. Git stores identical file contents once and checks them out at both paths. Blender resolves its existing `//textures/…` references on a normal LFS checkout. The root `textures/` remains the source for Unity export and texture development. Preserve the snapshots with their scenes. For new scenes, use a relative path to the intended tracked textures, and verify it after saving.

For historical tools (old Stage A and Stage 1 builders, V6–V9 runners, and old plot or prototype tools), use a separate detached checkout with the original directory layout:

```powershell
git worktree add --detach ../Favela-baseline 7acd8eabc6b5ce9ff93313b6f18644c4fec9e7c7
git -C ../Favela-baseline lfs pull
```

Use a disposable Unity project for any historical runner that writes assets. The pre-Git backup has the original layout and local backups, including the separate Street Edge R2 revision that Blender saved as `.blend1`. The current R1 and V10 runners are `tools/run_unity_comp_v2_r1.sh` and `tools/run_unity_home_v10_test.sh`. They target Windows Git Bash. Run them from an isolated checkout and Unity copy when validating a maintenance change, as they write exports and build evidence. For macOS gameplay setup, use the tracked Unity scenes and imports via the [root README](../README.md). Historical report fields retain the paths recorded at production time.
