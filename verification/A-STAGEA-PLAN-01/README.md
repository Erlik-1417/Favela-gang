# A-STAGEA-PLAN-01 — Objective 5 (Phase 5-Plan): Remaining 20-Plot Site Audit & Batch 5A–5C Blueprint

This record holds the approved task specification for **Objective 5 — Phase 5-Plan (`A-STAGEA-PLAN-01`)**: a 100% read-only deterministic site, elevation, riser, wedge, landmark sightline, and architectural variation audit across all 20 remaining Plot Plan R2 plots (`B01–B04`, `C01–C04`, `D05–D06`, `E01–E03`, `F01–F02`, and kiosks `A01–A05`), establishing a clean Batch 5A / 5B / 5C construction blueprint before any Objective 5 production geometry is built.

## Task specification (brief)

```text
Task ID: A-STAGEA-PLAN-01 (Objective 5, Phase 5-Plan: Full Remaining 20-Plot Site Audit & Batch 5A–5C Blueprint — read-only / planning only)
Developer role: Developer A (Codex A plans and independently reviews read-only; Claude Opus executes deterministic Blender/JSON site audit and lightweight massing/plan previews)
Branch and workspace: env/a-stagea-plan-01 from latest main in dedicated worktree C:\Users\erlik\Desktop\archer\Favela-gang-a-stagea-plan-01 (confirm git status --short --branch and git lfs pull before starting)
Task scope:
  Audit ALL 20 remaining Plot Plan R2 plots (15 residential homes: B01, B02, B03, B04, C01, C02, C03, C04, D05, D06, E01, E02, E03, F01, F02; plus 5 street kiosks: A01, A02, A03, A04, A05) against the actual R4 Blender terrain and built neighborhood (blend/active/favela_neighborhood_composition_v2_integrated_r4_cl08.blend, strictly READ-ONLY, never saved), applying the exact lessons learned in Objective 4 (CL08):

  1. Deterministic per-plot terrain & elevation audit (all 20 plots + annexes):
     - Measure actual R4 terrain Z at every building corner, annex corner, and door point; verify against Plot Plan R2 FFLs.
     - Compute exact plinth depth (min/max), terrain cuts (if any rear corner sits above FFL like D03), entrance rise, required riser count (<= 0.18 m max), and whether standard 0.30 m/riser outward steps intrude into any adjacent street/alley (flag every plot needing recessed entrances like D02/D04!).
     - Audit the 5 steep/special plots explicitly called out in Plot Plan R2 §8: B02 & F02 (4.6 m through-block), D06 (4.6 x 5.6 m), C03 & E01 (wide-shallow), A01 (3.0 m kiosk with ~1.03 m terrain drop), and 3-riser plots (C03, C04, D05, F01, A01).
  2. Party-wall seams, wedges, clearances, and route-test safety:
     - Measure true polygon contact vs point-contact/sliver wedges for the remaining attached clusters (CL01 [B01–B02], CL03 [B03–B04], CL10 [D05–D06]) and any V2 party-wall contacts (verify in R4 Blender whether V2 party walls are actually blank as Plot Plan R2 §6 noted as unchecked!).
     - Measure clearances to all existing R4 buildings (including CL08 and Mercadinho V2), stairs, retaining walls, electrical cables (CURVE objects), streets, connections, and the 39-check Unity route self-test waypoints (so no Batch 5A–5C plot or kiosk blocks the existing route self-test!).
  3. Landmark key-view ray-cast checks (BOTH Plot Plan R2 key views):
     - Plaza -> landmark (already tested for D03; verify none of the 20 remaining plots infringe it).
     - Rua do Alto -> landmark (specifically test E03 and nearby E02/C-plots with the same 18 m landmark proxy ray-cast method used in Phase 4A; recommend rear-set terrace or height adjustment if plain 2F infringes it!).
  4. Architectural variation & Street Edge R2 rollout plan across 3 controlled batches:
     - Batch 5A (Attached clusters): CL01 (B01–B02), CL03 (B03–B04), CL10 (D05–D06) — 6 homes + B02 annex.
     - Batch 5B (Upper/mid isolated homes): C01–C04, E01–E03, F01–F02 — 9 homes + C01/C02 annexes.
     - Batch 5C (Street kiosks & Street Edge rollout): A01–A05 (5 kiosks) + full Stage A Street Edge local corrections & final Unity baseline integration.
     - Specify per-building roof typology, facade palette (reusing existing R4/V2 materials with 0 new Unity materials), window/terrace/recessed-entry variation, and reuse of src/favela_res/ (unit.py, annex.py, zfix.py) so silhouettes stay organic and non-repetitive.
  5. Lightweight visual previews ONLY (unsaved throwaway Blender massing scene, kept lean < ~6 MB total under verification/A-STAGEA-PLAN-01/captures/):
     - 1 full 60 x 60 m top-down Stage A master plan (color-coded by Existing R4 / Batch 5A / Batch 5B / Batch 5C, flagging recessed entries, terrain cuts, wedges, key views, and route waypoints).
     - 3–4 eye-level (1.675 m) massing/skyline previews from key vantage points (e.g., Rua Principal looking at CL03 + kiosks, Rua S4/S10 looking at CL10 + E01–E03, Rua do Alto -> landmark key view past E03, and an elevated overview of the full 60 x 60 m neighborhood).
  6. Planning & audit ONLY: do NOT modify any Blender files, FBX exports, Unity scenes, src/ files, materials, or protected assets. Do NOT launch Unity.
Relevant skills: favela-world-review (Codex), favela-environment-build (Claude)
Writable paths:
  - verification/A-STAGEA-PLAN-01/** only
Protected inputs:
  - All blend/**, export/**, src/**, plans/**, unity/FavelaURPTest/**, ProjectSettings/**, Packages/**, and existing verification/** records.
Acceptance criteria:
  - Deterministic audit JSON + CSV + Markdown summary covering all 20 remaining plots (exact corner Z, plinth, cuts, risers, street-step intrusion flags, party-wall/wedge diagnosis, V2 party-wall blank check, route-waypoint clearance, and both landmark ray-cast sightlines).
  - Clear decision list for Owner approval before Batch 5A starts (recessed entrances, wedge closures, E03 sightline variant, A01 steep-kiosk base, any route-waypoint conflicts).
  - 4–5 lean preview renders (< ~6 MB total) under verification/A-STAGEA-PLAN-01/captures/.
  - Append the full report and checkpoint fields to verification/A-STAGEA-PLAN-01/README.md (preserving this brief at the top).
Approval requirements:
  - STOP after writing the audit report and previews in verification/A-STAGEA-PLAN-01/.
  - Codex A independent review + Owner approval of the site audit and decisions required before committing or starting Batch 5A production.
  - Do NOT commit, push, merge into main, edit any production files, or delete any worktrees without explicit Owner approval.
```
