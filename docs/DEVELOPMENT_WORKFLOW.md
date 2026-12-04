# Shared development workflow — Claude implements, Codex reviews

Effective user decision 2026-12-01. This supersedes the earlier Claude-to-Codex implementation handoff's assignment of coding to Codex. Existing technical milestones and asset approvals remain unchanged.

## Shared working rules

- Once the developer approves a task, Codex must provide a standalone, copy-ready English implementation prompt for the assigned Claude agent using the existing issue fields and stating the approved stop condition.
- **Developer A** owns architecture, environment, world and art direction, Blender production, and Unity environment integration. Codex A directs, plans, and reviews independently. It defaults to read-only and edits only when explicitly assigned. Claude A implements the approved environment task.
- **Developer B** owns gameplay, player and camera systems, NPCs, animation, interactions, dialogue, and quests. B's agents follow the assigned task scope. Both developers participate in creative decisions, with final approvals from the owner.
- The issue or explicit user request defines authorization. A skill never expands it. One writer owns each shared file for the task. Work on a task branch. AI agents require explicit user approval to push to or merge into `main`.
- Preserve the approved assets, the frozen historical Stage A generators, and the R1/V10 reference scenes and imports. The current state and preservation list identify these inputs. Active generators and tooling may be edited within authorized writable paths. Keep versioned outputs and preserve Unity asset and folder `.meta` GUIDs.

### Context and tool efficiency

Developer A, Developer B, Codex and Claude follow these rules in every task and session.

- Read only the relevant sections of large files. Reuse earlier findings while the underlying files are unchanged.
- Process Blender mesh data, Unity YAML, FBX metadata and diagnostic logs programmatically. Prefer a deterministic script when the same inspection would take repeated exploratory tool calls.
- Save full diagnostic output to task evidence files within the authorized scope. In conversation, link the evidence and include only the relevant summary and short excerpts.
- Limit screenshots and renders to what the acceptance criteria require. Reuse valid test results and retry when a changed input, a transient failure or a specific diagnostic question justifies another run. Preserve diagnostic accuracy and evidence quality.
- At a natural task boundary before context compaction or session replacement, use the [session checkpoint fields](#pr-or-session-checkpoint) for a concise handoff covering findings, evidence, changed files, blockers, pending approvals and the next action.

## Sources of truth and handoff
Start with AGENTS.md or CLAUDE.md, the current state at the top of PROJECT_STATUS, and the assigned issue. Open only task-relevant sections of DESIGN_DECISIONS for decisions, ART_DIRECTION for visual criteria, and `blend/README.md` for Blender sources. CODEX_HANDOFF, PROJECT_REVIEW, and the [retired pilot](archive/agent-skills/favela-stage1.md) and [first import](archive/agent-skills/unity-import.md) are historical references. Read `design.md` for relevant long-term requirements. Record new decisions in the shared files. Each agent starts from the issue or PR checkpoint and the current checkout.

## Developer A review and implementation cycle
1. User and Codex review latest result or decide target. Codex checks evidence: actual local `.blend`/mesh signature if possible, screenshots, relevant source, JSON, Unity scene and reported tests. If a visual reference cannot be opened, say so.
2. Codex gives independent verdict: approve, conditional approve, reject, or insufficient evidence. Explain material risks and distinguish architectural approval from technical validation and final art. Don't reflexively praise or invent defects. User decides.
3. Codex drafts a concise Claude prompt: exact goal, approved input, protected assets, permissible changes, explicit non-goals, tests/previews, versioned output, stop condition. Include detailed instructions only for genuinely ambiguous or high-risk work. Routine fixes inside approved scope do not need a new approval at every minor operation.
4. Claude implements, validates and delivers a short report with actual paths, meaningful numbers, real renders, and untested limitations. Prefer small, verifiable sections for major massing or gameplay changes. A test pass does not equal art approval. Do not expand to the next major scope without user approval.
5. Codex independently reviews the changes. Verify that claimed output files exist, exact active scene, version hashes and what tests actually measure. No expensive duplicate builds unless needed and authorized. Escalate inconsistencies; if evidence is adequate, move forward rather than polishing forever.
6. At meaningful milestones, the authorized agent updates PROJECT_STATUS (current state and next action) and DESIGN_DECISIONS (only durable new decisions), linking real outputs. Keep historical logs but do not leave contradictory instructions in the active section.

## Efficiency and safety
- Agents can work in parallel on separate branches and workspaces with disjoint writable paths. A reviewer reads a live task's files until an explicit writer handoff. Preserve protected Blender files, models, and Unity scenes. Use versioned outputs and durable backups. Close historical Blender tabs without saving. Track Blender and FBX assets with Git LFS. Keep Unity Library and local backups outside Git.
- Use actual Blender/bpy and inspect real renders, not mockups or metadata-only "validation". Background Blender is acceptable when safer than a live MCP session. Reuse approved kit, materials and controller scripts, not old failed massing generators. Do not pretend scripts were executed or that Unity play tests ran when only source was inspected.
- Prioritize player-facing art quality and playable routes. Avoid arbitrary house-count targets, redundant whole-map rebuilds, repetitive render passes, and needless plan-only cycles. Preserve quality, not merely tokens. Use checksums plus geometry signatures where appropriate; checksum matching does not confirm a home inside a composite scene. Maintain unit scale and correct axis conversion.
- User conversation in Turkish, Claude task prompts preferably in English, project filenames/technical docs English, signage pt-BR. Friendly direct tone; challenge poor results respectfully. No superficial approval or overpromises. If the user asks for an opinion, give the opinion first, then a prompt only when useful/requested.

## Issue and PR fields

Use these labels in the existing issue, implementation brief, or PR. Reuse the task ID across handoffs. Use repository-relative paths for artifacts and write `None` or `Not run` where applicable.

### Issue or implementation brief
```
Task ID:
Developer role:
Branch and workspace:
Task scope:
Relevant skills:
Writable paths:
Protected inputs:
Acceptance criteria:
Approval requirements:
```

### PR or session checkpoint
```
Task ID:
Developer role:
Branch and workspace:
Modified files:
Output assets:
Visual evidence paths:
Validation results:
Unperformed checks:
Known limitations:
Approval requirements:
```

For Unity, separate automated build and scripted traversal from actual manual gameplay. Include the base commit in the branch and workspace field when it affects reproduction.

## Developer A and Developer B

- Each developer uses a separate local clone or worktree and one branch per task. Start from the agreed main commit after fetching and pulling LFS objects. Confirm `git status --short --branch` before editing.
- Record planned files, binary assets and Unity scenes in the task or pull request before writing. One developer owns each Blender binary, Unity scene, import and related `.meta` files during a task. Developer A and B can swap ownership after an explicit handoff.
- Use separate Unity project directories and export folders. Keep generated caches, local settings, Blender autosaves and unpublished exports outside commits. Preserve Unity asset and folder `.meta` files with their assets.
- Use the issue and PR fields for each handoff. The other developer reviews the diff and verifies changed workflows. Coordinate overlapping changes before integrating and recreate conflicting Blender or Unity binary work from the agreed source on one branch.
- The owner approves integration through a pull request. Work on task branches, avoid direct pushes to main and keep shared history intact. Recover merged changes with a revert commit.

### Environment and gameplay contract

Unity 6000.3.12f1, URP 17.3.0, and Blender 5.3.0 are the current toolchain. World scale is 1 unit per meter. The importer maps Blender +X/+Y/+Z to Unity −X/−Z/+Y.

| R1 reference | Observed values and behavior |
| --- | --- |
| Player capsule | 1.80 m height, 0.30 m radius, 0.90 m center height, 0.02 m skin width |
| Traversal | 1.60 m/s walk, 3.40 m/s run, 0.30 m step offset and 50° slope limit. The Mercadinho roof stair has 14 risers, about 0.174 m rise, 0.275 m tread and 1.60 m width. |
| Door and interaction | Pivot at the hinge. R1 moving leaves use convex colliders and kinematic rigidbodies. Legacy Input Manager uses E to toggle the nearest eligible authored DoorLeaf within 1.80 m horizontally and 2.00 m vertically, with a facing check beyond 0.60 m. The gameplay sandbox uses the same DoorLeaf with an offset box collider and a fixed swing direction. |
| Collision and navigation | Default layers and scene-authored collision roles. Camera queries all layers and ignores triggers. R1 wires spawn and door references in the scene and uses player-controlled traversal. It has no baked NavMesh or AI Navigation package. |

These are provisional reference measurements. Controller limits do not establish comfortable design targets. Final character and camera dimensions, clearances, NPC navigation, dedicated layers, and spawn and interaction-point conventions remain open.

A provides the versioned FBX/JSON pair, walkable surfaces, thresholds, stairs, collision roles, openings and hinge pivots. B supplies player dimensions, movement limits, camera and interaction needs. Agree on spawn/entry points, layers, tags, and bindings before changing them. Editing a separate sandbox grants no ownership of shared materials, models, scripts, or settings.

### Developer B onboarding

1. Accept the private repo invite with your own GitHub account. Follow the macOS steps in the [root README](../README.md) in a new directory. Select the Editor and Git LFS for your actual chip. In Terminal at the clone root, confirm the agreed commit with `git rev-parse --short HEAD` and run `/bin/sh tools/check_setup_macos.sh`. Exit 0 means the required checks passed, possibly with a Hub version warning. Exit 1 means a required check failed. Exit 2 means the platform, Git, or checkout could not be established. Resolve LFS failures before opening Unity.
2. In Unity Hub, use Projects > Add to add the local `unity/FavelaURPTest/` folder. Confirm `6000.3.12f1` in Hub and let Unity import packages and assets. Open the R1 reference from [Current state](PROJECT_STATUS.md#current-state), then open each sandbox under `Assets/Favela/Scenes/` separately. Check the Console, reference resolution and material appearance on this Mac.
3. In `Sandbox_Gameplay`, enter Play Mode and click the Game view. Use WASD and mouse, then Shift to run. Walk toward the door, press E in reach, cross it, and continue over the stairs. Test the camera around the corner and the ramp to the right of the stair lane. Exit Play Mode without saving reference scenes. Record actual keyboard-and-mouse results separately.
4. Verify `git status --short` stays clean after acceptance. Open the assigned task branch and start Claude Code or Codex at the clone root. Supply the assigned issue with the relevant prompt below.

The R1 and V10 export/batch runners use Windows Git Bash and are Developer A tooling. B opens the tracked scenes and imports through Hub. Repository paths and asset names must match their tracked case. The macOS check has not yet been run on a Mac, and first import and Play Mode on B's Mac are acceptance steps.

The manifest and lock use Unity packages, and the checkout has no custom native Unity plugins. The current package and path review found no obvious blocker for macOS Editor work. It does not establish macOS player build support.

**Windows validation note.** Unity Search raised an `ArgumentOutOfRangeException` during startup indexing in the isolated sandbox runs. Both Play Mode tests then passed and exited 0. Treat it as a non-blocking Editor diagnostic for those runs. Investigate if it recurs on B's clean import or affects search, import, or Play Mode. Keep the first stack trace in the issue if it recurs.
**Claude B**

> Read `CLAUDE.md`. I am Developer B. Use the assigned issue for scope, branch, writable paths, and approvals. Work in `Sandbox_Gameplay` when relevant. Load `favela-gameplay-build` for systems or `favela-character-animation` for character motion. Use the existing PR fields for validation and handoff.

**Codex B**

> Read `AGENTS.md`. I am Developer B. Use `favela-gameplay-review` to review the assigned issue and its evidence against the shared contract. Verify the branch and scope. Review read-only unless assigned an edit. Use the existing PR fields for findings and unperformed checks.

### Initial issue drafts

Use the [issue fields](#issue-and-pr-fields) when publishing these drafts. Set each workspace to the developer's own clone and start from the agreed readiness commit. Shared assets and protected references remain subject to owner approval.

| Task ID and role | Scope and writable paths | Acceptance and approval |
| --- | --- | --- |
| **A-READY-01 · A** | Review the home front threshold and west alley slope in `Sandbox_Environment.unity` on `env/a-ready-01`. Use `favela-world-review`. Initial review is read-only. | Report approach, clearance and camera evidence. Any fixture or protected geometry change requires a scoped assignment. |
| **B-READY-01 · B** | Complete clean-clone acceptance on `gameplay/b-ready-01`. Widen the corner-wall gap by 0.25 m to compare camera clearance. Write only `Sandbox_Gameplay.unity` and its own meta. No A-specific skill needed. | Both sandboxes open independently. Record the manual route and the corner comparison, then submit only the permitted diff. Shared settings and scripts need separate ownership and approval. |
| **B-RND-01 · B, optional** | Research [NVIDIA MotionBricks](https://github.com/NVlabs/motionbricks) separately. Read-only and no dependencies. | Report code/model licenses and expected animation benefit. Check CUDA/TensorRT requirements against the [NVIDIA support matrix](https://docs.nvidia.com/deeplearning/tensorrt/latest/getting-started/support-matrix.html). If the runtime is unsupported on macOS, assess an offline animation export from a supported NVIDIA workstation for Unity 6000.3.12f1. Installation or integration needs separate approval. |

## Historical cycle before the R1 baseline
Codex first performs a focused read-only local orientation and produces a concise review and Claude implementation prompt for the early Composition V2 Unity test. Verify V10.1 within the actual composite before exporting. Do not restart R2 optimization or build the full neighborhood yet. Claude then implements only after the user approves the task. After the small gameplay test, review R2 residential areas visually, implement controlled sections and integrate approved street-edge method; Stage B after architectural approval. Current priority can be changed by the user, not by an old handoff.
