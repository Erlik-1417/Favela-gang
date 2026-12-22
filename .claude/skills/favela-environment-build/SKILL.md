---
name: favela-environment-build
description: Implement scoped Favela Blender 5.3 environment work, including residential geometry, streets, terrain, modular assets, and environment lookdev. Use for Developer A's authorized Blender production tasks.
---

# Favela environment build

Find the approved source in `blend/README.md`. Read the relevant sections of `docs/DESIGN_DECISIONS.md` and `docs/ART_DIRECTION.md`.

- Reuse `src/favela_res/` and the applicable generator. Edit active code within assigned writable paths. Preserve frozen inputs and dependencies. Save new versioned Blender outputs under `blend/active/`.
- Check modular joins, human scale, believable construction, level changes, and entrance access. Use a representative section for uncertain decisions.
- Use Blender 5.3 and the existing `bpy` entry point. Verify that `//` texture paths resolve from the saved file. For lookdev, check UV scale and BaseColor versus data-map color spaces. Bake when the target workflow needs it.
- After changing `src/favela_res/`, run the families test in `CLAUDE.md`. Reuse the closest task's `precheck_*.py` under `verification/` for z-fighting, openings, and clearances. Run the other checks relevant to the change and capture representative eye-level views. Report actual outputs, observations, and limitations using the PR fields.

Load `favela-unity-pipeline` when the task reaches Unity import. Optional reference for [Blender 5.3 API troubleshooting](https://github.com/EL4CTEO/blender-skills/blob/e21818b/skills/blender-core/SKILL.md).
