# A-SCALE-VAL-01 — Objective 1: Human Scale and Spatial Validation

This record holds the approved task specification for Stage A Roadmap **Objective 1: Human Scale and Spatial Validation**. Execution checkpoints, measurements, captures, and independent review findings will be appended to this file.

## Task specification (brief)

```text
Task ID: A-SCALE-VAL-01 (Objective 1: Human Scale and Spatial Validation — evaluation only)
Developer role: Developer A (Codex A plans and independently reviews read-only; Claude Opus executes deterministic Blender/Unity measurements and targeted captures)
Branch and workspace: env/a-scale-val-01 from main @ 2834140 (or latest docs-synced main) in a dedicated worktree (use disposable Unity copy outside the repo for any Unity batchmode captures)
Task scope:
  Evaluate the existing IntegratedR2 environment at human scale using the stabilized HybridCameraV2 and 1.80 m matte gray mannequin (0.45 m shoulder span, 0.30 m CharacterController radius, 1.675 m eye height).
  Measure and audit six spatial categories from both the R2 Blender source (blend/active/favela_neighborhood_composition_v2_integrated_r2.blend) and Unity scene (FavelaCompositionV2IntegratedR2_CameraR1.unity):
    1. Door widths and lintel heights (Door_Front, Door_East, Gate_Balcony, Mercadinho entrance, interior doorways).
    2. Street and alley widths (Rua Principal, east alley, side passages, Mercadinho SE corner).
    3. Interior circulation (home ground room, upper corridor, room clearances, ceiling heights).
    4. Stair dimensions and accessibility (Mercadinho exterior roof stair vs home interior stairwell: riser, tread, width, headroom).
    5. Furniture and architectural proportions (window sill heights vs 1.675 m eye line, railings, steps, counters/thresholds).
    6. Mercadinho spatial comfort (footprint, entry clearance, ceiling height, existing interior proportions — feeding directly into Objective 2).
  Reuse existing A-TEMP-CAMERA-01 Phase 3 captures where already sufficient; capture only a compact, bounded set of missing 1.80 m mannequin reference views (e.g., Mercadinho interior, interior doorways, window sill/ceiling proportions, stair headroom).
  Classify every finding cleanly into:
    (a) True geometric/spatial problem (candidate for minimal local correction — NO global resizing of buildings or streets),
    (b) Camera/framing issue (Developer B scope, e.g., interior stairwell framing already logged in A-TEMP-CAMERA-01), or
    (c) Acceptable favela tightness / visual perception (keep as-is).
  Evaluation and diagnosis ONLY: do NOT modify any Blender assets, FBX exports, Unity scenes, materials, prefabs, or gameplay scripts in this task.
Relevant skills: favela-world-review (Codex), favela-environment-build, favela-unity-pipeline (Claude)
Writable paths:
  - verification/A-SCALE-VAL-01/** only
Protected inputs:
  - All blend/approved/**, blend/active/**, blend/prototypes/**
  - All unity/FavelaURPTest/Assets/**, ProjectSettings/**, Packages/**
  - All existing verification/** records
Acceptance criteria:
  - Deterministic measurement table (exact meters) covering all 6 spatial categories, cross-checked against the 1.80 m mannequin / 0.30 m capsule baseline.
  - Compact visual capture set (1280x720, kept lean under ~15 MB total) covering views not already shown in A-TEMP-CAMERA-01 Phase 3 captures, with explicit scene/position metadata.
  - Clear 3-way classification of every finding (geometric/spatial vs camera/framing vs acceptable favela tightness) and a minimal, justified list of proposed local corrections (or explicit "no local geometric correction required").
  - Explicit separation of automated Blender/Unity measurements vs pending Owner manual Play Mode walkthrough observations.
Approval requirements:
  - STOP after appending the evaluation report and captures to verification/A-SCALE-VAL-01/README.md.
  - Codex A independent review + Owner approval of the evaluation and any proposed local corrections before any geometry edits or advancing to Objective 2.
  - Do not commit, push, merge into main, or delete any worktrees without explicit Owner approval.
```
