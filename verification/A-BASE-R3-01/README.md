# A-BASE-R3-01 — Objective 3: Integrated Environment Baseline Approval

This record closes Stage A Roadmap **Objective 3: Integrated Environment Baseline Approval** by promoting `FavelaCompositionV2IntegratedR3_MktV2.unity` (`main` @ `6139dac`) to the approved playable environment baseline, reusing all verified automated evidence without redundant reruns.

## Approved baseline identity

- **Repository commit:** `main` @ `6139dac` (PR #11 merging `A-MKT-INT-01` on top of `26fd223` `A-SCALE-VAL-01`, `2834140` `A-TEMP-CAMERA-01`, and `6dd1353` `A-R1-INTEGRATE-02`).
- **Approved Unity baseline scene:** `unity/FavelaURPTest/Assets/Favela/Scenes/FavelaCompositionV2IntegratedR3_MktV2.unity` (GUID `a1a7b59b15c17214c9d0e0d44a36f57d`).
- **Approved Blender source & FBX:**
  - `blend/active/favela_neighborhood_composition_v2_integrated_r3_mkt_v2.blend`
  - `export/favela_composition_v2_integrated_r3_mkt_v2.fbx` (+ `.json`)
  - `unity/FavelaURPTest/Assets/Favela/Models/CompositionV2IntegratedR3MktV2/`
- **Approved player & camera baseline:** `HybridCameraV2.cs` (self-collision fix from `A-TEMP-CAMERA-01`), `PlayerMannequin_180cm.prefab` (1.80 m matte gray, 0 colliders, 27 renderers wired), `CharacterController` (1.80 m height, 0.30 m radius, (0, 0.90, 0) center, 0.02 m skin, 0.30 m stepOffset, 50° slopeLimit).

## Reused automated validation evidence

| Baseline criterion | Evidence record | Result |
| --- | --- | --- |
| Surface stability & preservation of approved fixes (C1 Mercadinho door, Home front/rear facades, NW/NE columns) | `verification/A-R1-INTEGRATE-02/README.md`, `verification/A-MKT-INT-01/data/precheck_r3.json`, `signature_r2_vs_r3_non_mercadinho.txt`, `unity_verify_report.json` | **PASS** — 23/23 Blender precheck (0 new coplanar z-fighting, 0 overlaps), 207/207 non-Mercadinho Blender objects identical, 154/154 non-Mercadinho Unity meshes identical |
| Player movement, 3 door interactions, stairs, slopes, narrow passages, collision integrity | `verification/A-MKT-INT-01/data/route_selftest_r3_mktv2.json` | **PASS** — 39/39 route self-test on `FavelaCompositionV2IntegratedR3_MktV2.unity` (0 sink frames, 0 camera-in-geometry, 0 view-blocked frames) |
| Stabilized camera behavior & human mannequin | `verification/A-TEMP-CAMERA-01/README.md`, `verification/A-MKT-INT-01/data/mkt_probe_result.json` | **PASS** — 89/89 real-environment camera checks + 0/3396 Mercadinho interior clip/occlusion frames |
| Human-scale consistency | `verification/A-SCALE-VAL-01/README.md` | **PASS** — 64 dual-source Blender/Unity probes (≤ 0.005 m agreement); F1 & F5 deferred by Owner, F2–F4 resolved in `A-MKT-INT-01` |
| Mercadinho Interior V2 (Alternative A + Rev 1) | `verification/A-MKT-INT-01/README.md` | **PASS** — 438/438 capsule sweep samples free (including 0.90 × 2.10 m stockroom doorway), Owner Play Mode PASS (Stage B polish note: produce stand size) |

## Manual Play Mode approval & checkpoint

```text
Task ID:              A-BASE-R3-01 (Objective 3: Integrated Environment Baseline Approval)
Developer role:       Developer A (Codex A verification & milestone closure; Owner manual Play Mode sign-off)
Branch and workspace: main @ 6139dac, C:\Users\erlik\Desktop\Favela-gang
Modified files:       verification/A-BASE-R3-01/README.md, docs/PROJECT_STATUS.md
Output assets:        Promoted existing FavelaCompositionV2IntegratedR3_MktV2.unity (no binary/scene edits)
Visual evidence paths: Reused A-R1-INTEGRATE-02, A-TEMP-CAMERA-01, A-SCALE-VAL-01, and A-MKT-INT-01 captures
Validation results:   All reused automated gates PASS; Owner manual Play Mode PASS ("tamamen onaylıyorum sorunsuz şu an her şey çalışıyor")
Unperformed checks:   Performance profiling, player build, NavMesh (out of Stage A scope)
Known limitations:    Deferred items from earlier reviews remain logged: Developer B tight interior framing (A-TEMP-CAMERA-01 open item #1), deferred F1/F5 (A-SCALE-VAL-01), Stage B produce stand sizing (A-MKT-INT-01)
Approval requirements: APPROVED and CLOSED by Owner on 2026-12-05. Ready to proceed to Objective 4 (CL08 Residential Architecture Pilot).
```
