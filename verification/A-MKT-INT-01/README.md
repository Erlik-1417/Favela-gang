# A-MKT-INT-01 — Objective 2: Mercadinho Interior V2 (Alternative A)

This record holds the approved task specification for Stage A Roadmap **Objective 2: Mercadinho Interior V2**, implementing the Owner-approved **Alternative A (Classic Brazilian Neighborhood Grocery)** layout. Execution checkpoints, pre-export checks, captures, and independent review findings will be appended to this file.

## Task specification (brief)

```text
Task ID: A-MKT-INT-01 (Objective 2: Mercadinho Interior V2 — Alternative A)
Developer role: Developer A (Codex A plans and independently reviews read-only; Claude Opus implements in Blender and integrates into a versioned Unity review scene)
Branch and workspace: env/a-mkt-int-01 from latest main (post-PR #10) in dedicated worktree C:\Users\erlik\Desktop\Favela-gang-a-mkt-int-01 (use disposable Unity copy outside the repo for batchmode builds/tests)
Task scope:
  Redesign and implement the Mercadinho interior using Owner-approved Alternative A (Classic Brazilian Neighborhood Grocery) inside the existing 8.90 x 7.00 m interior shell (front sales room 8.90 x 4.80 m, partition at y = 17.50–17.70 with 0.90 m stockroom doorway at x = 44.20–45.10, stockroom 8.90 x 2.00 m, ceiling 2.50 m), while strictly preserving the approved exterior shell, footprint (9.70 x 7.70 m), 5.20 x 2.02 m shopfront opening, flush threshold (+0.024 m), exterior signage, C1 corrected east door panel, and exterior roof stair (Escada Leste).

  Approved Alternative A layout requirements:
  1. Resolve all A-SCALE-VAL-01 Mercadinho clashes (F2, F3, F4):
     - Stockroom doorway (x = 44.20–45.10, width 0.90 m, clear height >= 2.00 m) completely unobstructed so the 0.30 m radius / 1.80 m tall CharacterController capsule passes cleanly into the stockroom.
     - Zero overlap/interpenetration between fixtures, partition, coolers, counter, and walls (verified deterministically in Blender).
  2. West wall — L-shaped checkout counter (balcao / caixa):
     - ~1.00 m counter height, ~0.65–0.70 m depth, clearly separated from the partition wall (resolves F4), oriented so the shopkeeper faces both the 5.20 m street opening and the sales floor.
     - Include readable neighborhood counter blockout details (low glass display/bread case, cash register / scale blockout, compact behind-counter wall shelving).
  3. Center sales floor — Two low-to-mid island gondolas (gondolas):
     - Replace the monolithic 6.0 m x 1.80 m shelf wall with two shorter, lower island gondolas (~1.40–1.45 m tall, ~2.20 m long, ~0.55–0.65 m deep, multi-tier shelves with simple stocked-goods blockout silhouettes).
     - Height <= 1.45 m keeps the 1.675 m eye line and third-person HybridCameraV2 open across the room.
     - Maintain >= 1.40 m clear aisles around the gondolas and a direct >= 1.50 m circulation path toward the stockroom doorway.
  4. East wall — Upright beverage coolers (geladeiras) + wall shelving:
     - 2–3 glass-front upright beverage coolers (~1.90 m tall, ~0.65–0.70 m deep) along the east wall, visually readable from Rua Principal ("Agua gelada"), with clean separation from gondolas (resolves F3) and zero interference with the C1 exterior east door panel.
  5. SE entrance zone — Angled wooden produce stand (hortifruti / sacolao):
     - Low tiered wooden produce crates (~0.85–1.05 m tall) near the SE front corner, keeping the 5.20 m shopfront entrance wide and unobstructed.
  6. Stockroom (8.90 x 2.00 m):
     - Single rear-wall storage shelving run along the north wall + stacked supply crates/boxes clear of the doorway, keeping a >= 1.20 m walkable interior aisle.

  Versioned outputs & pipeline hygiene:
  - Derive new Blender file from blend/active/favela_neighborhood_composition_v2_integrated_r2.blend -> blend/active/favela_neighborhood_composition_v2_integrated_r3_mkt_v2.blend (LFS-tracked). Do NOT modify IntegratedR2 blend or any non-Mercadinho building/terrain/road geometry.
  - Run a deterministic pre-export coplanar z-fighting and fixture-overlap check on the Mercadinho meshes before exporting FBX.
  - Export versioned FBX + JSON -> export/favela_composition_v2_integrated_r3_mkt_v2.fbx (+ .json) and import into Unity under Assets/Favela/Models/CompositionV2IntegratedR3MktV2/.
  - Build versioned Unity review scene Assets/Favela/Scenes/FavelaCompositionV2IntegratedR3_MktV2.unity derived from FavelaCompositionV2IntegratedR2_CameraR1.unity (preserving HybridCameraV2, 1.80 m matte gray PlayerMannequin_180cm.prefab, CharacterController 1.80/0.30, all 3 DoorLeafs, lighting, and all IntegratedR2 non-Mercadinho meshes/fixes).
Relevant skills: favela-world-review (Codex), favela-environment-build, favela-unity-pipeline (Claude)
Writable paths:
  - blend/active/favela_neighborhood_composition_v2_integrated_r3_mkt_v2.blend
  - export/favela_composition_v2_integrated_r3_mkt_v2.fbx (+ .json)
  - unity/FavelaURPTest/Assets/Favela/Models/CompositionV2IntegratedR3MktV2/**
  - unity/FavelaURPTest/Assets/Favela/Scenes/FavelaCompositionV2IntegratedR3_MktV2.unity (+ .meta)
  - unity/FavelaURPTest/Assets/Favela/Materials/** (ONLY new Mercadinho-specific materials if needed; do NOT modify shared materials)
  - verification/A-MKT-INT-01/**
Protected inputs:
  - blend/approved/**, blend/prototypes/**, blend/active/favela_neighborhood_composition_v2_integrated_r1.blend, blend/active/favela_neighborhood_composition_v2_integrated_r2.blend
  - All existing Unity scenes (FavelaCompositionV2IntegratedR2.unity, FavelaCompositionV2IntegratedR2_CameraR1.unity, Sandbox_Gameplay*, PlayableR1, IntegratedR1, HomeV10)
  - All existing models/GUIDs under Assets/Favela/Models/CompositionV2IntegratedR2/**
  - All scripts, prefabs, ProjectSettings/**, Packages/**
Acceptance criteria:
  - Zero fixture/partition/wall overlaps (F2, F3, F4 resolved) and 0 pre-export coplanar z-fighting pairs on Mercadinho meshes; all IntegratedR2 exterior fixes (C1 Mercadinho door panel, Home front/rear facades) preserved.
  - Stockroom doorway clear >= 0.90 x 2.00 m; Unity OverlapCapsule (r=0.30, h=1.80) passes through shopfront, all aisles, counter zone, and into stockroom.
  - Existing 39/39 route self-test PASS on FavelaCompositionV2IntegratedR3_MktV2.unity; targeted Mercadinho interior traversal + camera check reports 0 wall clipping and 0 occluded frames.
  - Compact visual evidence (< ~15 MB total in verification/A-MKT-INT-01/): Blender top-down layout plan + Unity 1280x720 captures with the 1.80 m mannequin (street view looking in, entrance overview, checkout counter, gondola aisles, coolers/produce, stockroom entry).
  - Explicit separation of automated Blender/Unity validation vs pending Owner manual Play Mode walkthrough.
Approval requirements:
  - STOP after writing the implementation report and captures to verification/A-MKT-INT-01/README.md.
  - Codex A independent review + Owner manual Play Mode approval required before committing, pushing, merging into main, or advancing to Objective 3.
```
