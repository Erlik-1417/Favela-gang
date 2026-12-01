# Technical review — uploaded project snapshot, 2026-12-01

Prepared by ChatGPT from the supplied `chatgpt.zip`, `favela_street_edge_prototype_r2.blend`, `Assets.zip`, `Packages.zip` and `ProjectSettings.zip`, and the user-approved design discussions. This is not a live inspection of the user's Windows disk. Codex must reconcile the local project with this snapshot. Do not interpret historical report counts as new execution results.

## 1. Directly verified in the supplied archive
- All 80 `.py` entries in `chatgpt.zip` parsed successfully with Python AST (syntax only, not runtime correctness).
- MD5 of supplied approved home: `e4e82b802c729d761a9648562bb64483` (matches handoff).
- MD5 of supplied Stage A v3: `dc38fc368944d849c5a61ab3476ecd3a` (matches handoff).
- MD5 of supplied Composition V2: `dbbc540cbca4bdfcd4ea0281bcef0492` (matches handoff).
- Additional supplied street-edge r2 file: `561dd13720894056d21f9dab69e3a108` (snapshot identifier; not an independent geometry validation). The first ZIP included r1 rather than r2.
- `Packages/manifest.json` declares URP 17.3.0. Unity source archive includes 24 C# scripts and nine `.unity` scenes. V10 home builder and playable scene, player controller, camera, doors and automated test scripts exist. No Composition V2 playable scene in the provided snapshot.
- Relevant package files exist under `src/favela_res/`: `core`, `materials`, `parts`, `unit`, `site`, `services`, `checks`, `render`, `compose`, `families`, `parcels`, `parcels_r2`, `street_surface` and composition data. Archived signature comparisons and family-test JSON exist under `verification/`.
- `src/export_unity_test.py` supports scopes `hero`, `full`, `home` and a versioned `--fbx-name`; no dedicated Composition V2 neighborhood scope was found in the inspected scope declaration. It deletes stale `*.fbx` in the selected output directory: use a fresh isolated export directory, not a historical export directory.
- `PlayableController.cs` uses CharacterController and legacy Input Manager, WASD/camera-relative axes, Shift run, E for door interaction, and a test input override. `HybridCameraV2.cs` is a collision-aware adaptive camera. `FavelaHomeV10Builder.cs` has hard-coded V10 scene/data paths and expected door/collider counts. **Do not invoke this builder unchanged to create a new neighborhood scene.** Reuse components and design a separate versioned scene builder/export/data workflow.

## 2. Reported results, not newly executed here
- Home restoration: V10.1 byte-identical backup, 124 objects identical, validator 60/60; previous Unity V10 build 17/17 and Play Mode 64/64 (Claude report).
- Composition V2: 50 automated checks, protected core checks reported; new modular reproduction 208/208 objects and 96/96 materials, render differences <= 1/255, 253 family test verdicts as expected. These results do not approve each generated family visually.
- Street-edge r2: 17/17 checks, two test sections, small positional deviations, unchanged heights within measurement tolerance, thin triangles reduced. Full map not converted; not equivalent to collision/gameplay validation.
- R2 parcels: 12/12 checks; 19 residential buildings / 26 units / 5 kiosks / 6 annexes; 9 isolated houses. R2 data is a plan, not a constructed scene. Access checks are not CharacterController gameplay.

## 3. Risks and audit priorities for Codex
| Priority | Issue | Review / action to ask Claude for |
|---|---|---|
| Critical | Composition V2 home identity | Compare real embedded house geometry and material/local transforms to restored V10.1 (allow known block parent offset). Check service-wall alignment and door casing, not file timestamps alone. If wrong, new versioned composition, never overwrite V2. |
| Critical | Historical file safety | v3/v6 historically not reproducible, v2–v6 pre-alignment home. Reuse frozen approved v3 circulation geometry, not old residential patch chain. Verify current hashes and do not blindly restore unknown edits. |
| High | Exporter and builder scope | Inspect object-selection, coordinate transforms, curves/text and materials, collision roles, output cleanup. New export folder, FBX/data names, scene and builder. Reuse validated gameplay scripts; keep historical scene GUIDs/asset paths. |
| High | Terrain and collision | r2 method proven on two sections only, final geometry and collision not tested map-wide. Early Unity test can use existing v3 geometry with known visual limitation or approved locally corrected surface as a separately approved choice. Verify ramps, staircase treads, headroom, gaps, walls and doorway clearance; render shading does not change physical geometry. |
| High | Narrow houses and party walls | Verify real blank walls in V2 before attaching new homes; access for upper floors and roof terraces, narrow/shallow plot stair logic not yet resolved. Avoid invented interiors for background homes, but establish plausible access. |
| High | Procedural appearance | New family outputs not all visually reviewed. R2 clustering still sparse, five isolated houses may gain neighbors in later expansion. Do not reopen protected walls or rerun optimizer without approval. Build/inspect representative sections instead. |
| Medium | Material translation | Blender-only brick patterns and shader nodes do not automatically export to URP. For early test use temporary compatible materials and existing texture library; final Stage B baking, PBR, UVs, decals, performance pending. |
| Medium | Version/reproducibility | Frozen original scripts, separate new generator, verify caches and inputs. No git repo reported; backup discipline needed. Old 15×15 Claude skill remains historical/outdated. |
| Medium | Documentation | Old handoff assigns coding to Codex; new DEVELOPMENT_WORKFLOW supersedes. R2 report header may still say review pending although plan accepted provisionally. Old milestone sections must not drive current tasks. |

## 4. Early Unity test acceptance checklist (proposed, not executed)
- New `FavelaCompositionV2Playable.unity` or other clearly versioned new scene; exact scene opened and named in report. Protected source assets and existing Unity scenes intact.
- Real V10.1 house and functional doors, H2–H4, Mercadinho and approved nearby residential composition, matching scale/axis transforms; do not pretend every background building is enterable.
- CharacterController movement, camera, basic access to player home/market, alleys, stairs and elevation; solid building shells, no clipping through walls, no falling through terrain. Verify walk and run, step handling, camera obstruction, interaction. Manual keyboard/mouse play review is separate from scripted path tests.
- URP material placeholders acceptable; preserve material mapping and visible geometry, report unsupported shaders or missing textures. No final Stage B requirement.
- Use actual local Blender/Unity version and non-destructive validation; if editor is locked, use isolated project copy. Provide source paths, build/test outputs, screenshots, known failures and how the user opens the new scene. No claim of FPS without measured hardware/test conditions.

## 5. Audit boundaries
No Blender executable was available in this review runtime; Blender scene geometry, Unity compilation/Play Mode, actual input feel, performance, and local Windows paths were not executed or verified here. MD5 comparison and syntax parsing are direct checks; everything else is documented evidence or recommended review. Snapshot lacked some live project artifacts and cannot guarantee latest on-disk state. Original archives and protected files have not been edited. This review supersedes any earlier casual claim of complete technical verification.
