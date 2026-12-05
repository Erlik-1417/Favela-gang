# A-CL08-PILOT-01 — Objective 4: CL08 Residential Architecture Pilot (D01–D04)

This record holds the approved task specification for Stage A Roadmap **Objective 4: CL08 Residential Architecture Pilot**, split into two gates to protect visual review quality and session efficiency:
- **Phase 4A (`A-CL08-PILOT-01A`):** Site, terrain elevation, access, party-wall, sightline, and architectural composition review (read-only on production assets; NO Blender/Unity production edits).
- **Phase 4B (`A-CL08-PILOT-01B`, pending 4A approval):** 4-building Blender pilot build (`favela_neighborhood_composition_v2_integrated_r4_cl08.blend`), pre-export quality gate, versioned FBX export, and Unity integration (`FavelaCompositionV2IntegratedR4_CL08.unity`).

## Phase 4A Task specification (brief)

```text
Task ID: A-CL08-PILOT-01A (Objective 4, Phase 4A: CL08 D01–D04 Site, Elevation, Access & Composition Review — planning/preview only)
Developer role: Developer A (Codex A plans and independently reviews read-only; Claude Opus executes deterministic Blender/JSON site audit and lightweight visual composition previews)
Branch and workspace: env/a-cl08-pilot-01 from latest main in dedicated worktree C:\Users\erlik\Desktop\archer\Favela-gang-a-cl08-pilot-01 (confirm git status --short --branch and git lfs pull before starting)
Task scope:
  Recover and verify exact site conditions and architectural composition for the 4-building attached residential cluster CL08 (plots D01, D02, D03, D04) around the Rua S3 / S1 bend before any production geometry is built:
  1. Recover exact Plot Plan R2 data for D01–D04 from plans/stageA_plot_plan_r2.json and docs/STAGE_A_PLOT_PLAN_R2.md (footprints, rotations, door points, party walls, annexes, FFLs, storeys, units, key view cap on D03), and inspect existing reusable generation modules under src/favela_res/ and blend/prototypes/favela_residential_archetypes_v1.blend (read-only).
  2. Measure exact ground terrain elevations in blend/active/favela_neighborhood_composition_v2_integrated_r3_mkt_v2.blend (read-only, never save) at every corner, doorway, annex corner, and party-wall seam of D01–D04:
     - Report min/max terrain Z, plinth/subasman depth needed so zero walls float, entrance riser count/height from street to FFL, and clearance to nearby existing R3 buildings, roads, stairs, and retaining walls.
     - Verify whether any street, connection, or Plaza->landmark key view sightline (D03 2-storey cap) is infringed.
  3. Propose a concrete, human-scale 4-building architectural composition for D01–D04 aligned with docs/ART_DIRECTION.md and the approved Composition V2 / V10.1 language:
     - Organic attached favela residential architecture with incremental construction logic.
     - Irregular 2- and 3-storey silhouettes (D01 3 storeys; D02 2 storeys; D03 2 storeys capped for landmark sightline + side & rear annexes; D04 2 storeys wide-shallow D_sheet).
     - Flat concrete roofs (lajes) and usable terraces/parapets, staggered front setbacks, entrances at different elevations, varied window/balcony/material rhythms.
     - Explicitly avoid suburban housing, miniature proportions, repetitive silhouettes, and wedding-cake-like massing.
     - Specify how src/favela_res/ will be reused or minimally adapted for Phase 4B.
  4. Lightweight visual preview renders ONLY (in Blender on a throwaway/unsaved scene, kept lean < ~5 MB total in verification/A-CL08-PILOT-01/phase4a/captures/):
     - 1 top-down CL08 site & elevation plan (D01–D04 footprints, annexes, door arrows, corner Z, FFL, party walls, street/connection clearances).
     - 2–3 street eye-level (1.675 m) massing/silhouette preview renders from Rua S3, Rua S1, and the Plaza->landmark sightline showing D01–D04 in context beside existing R3 buildings (using temporary unsaved massing blocks only — NEVER save over R3 .blend).
  5. Planning & preview ONLY: do NOT modify any Blender files, FBX exports, Unity scenes, materials, scripts under src/, or protected assets in Phase 4A.
Relevant skills: favela-world-review (Codex), favela-environment-build (Claude)
Writable paths:
  - verification/A-CL08-PILOT-01/** only
Protected inputs:
  - All blend/**, export/**, src/**, plans/**, unity/FavelaURPTest/**, ProjectSettings/**, Packages/**, and existing verification/** records.
Acceptance criteria:
  - Deterministic CL08 site & elevation audit JSON/Markdown table (exact corner Z, slope, plinth depth, FFL, door risers, party-wall seams, street/neighbor/key-view clearances) verified against R3 blend.
  - Concrete per-building architectural composition spec for D01, D02, D03, and D04 + clear reuse plan for src/favela_res/ in Phase 4B.
  - 3–4 lean preview renders (< ~5 MB total) showing top-down layout and street-level sightlines/silhouettes in context.
  - Append the Phase 4A report and checkpoint fields to verification/A-CL08-PILOT-01/README.md (preserving this brief at the top).
Approval requirements:
  - STOP after Phase 4A report and previews.
  - Codex A independent review + Owner approval of CL08 site data and architectural composition required before authorizing Phase 4B production build.
  - Do NOT commit, push, merge into main, or edit any production files without explicit Owner approval.
```
