# Shared development workflow — Claude implements, Codex reviews

Effective user decision 2026-12-01. This supersedes the earlier Claude-to-Codex implementation handoff's assignment of coding to Codex. Existing technical milestones and asset approvals remain unchanged.

## Shared working rules

- **Developer A** owns architecture, environment, world and art direction, Blender production, and Unity environment integration. Codex A directs, plans, and reviews independently. It defaults to read-only and edits only when explicitly assigned. Claude A implements the approved environment task.
- **Developer B** owns gameplay, player and camera systems, NPCs, animation, interactions, dialogue, and quests. B's agents follow the assigned task scope. Both developers participate in creative decisions, with final approvals from the owner.
- The issue or explicit user request defines authorization. A skill never expands it. One writer owns each shared file for the task. Work on a task branch. AI agents require explicit user approval to push to or merge into `main`.
- Preserve the approved assets, the frozen historical Stage A generators, and the R1/V10 reference scenes and imports. The current state and preservation list identify these inputs. Active generators and tooling may be edited within authorized writable paths. Keep versioned outputs and preserve Unity asset and folder `.meta` GUIDs.

## Sources of truth and handoff
Start with AGENTS.md or CLAUDE.md, the current state at the top of PROJECT_STATUS, and the assigned issue. Open only task-relevant sections of DESIGN_DECISIONS for decisions, ART_DIRECTION for visual criteria, and `blend/README.md` for Blender sources. CODEX_HANDOFF, PROJECT_REVIEW, and the [retired pilot](archive/agent-skills/favela-stage1.md) and [first import](archive/agent-skills/unity-import.md) are historical references. Read `design.md` for relevant long-term requirements. Record new decisions in the shared files. Each agent starts from the issue or PR checkpoint and the current checkout.

## Developer A review and implementation cycle
1. User and Codex review latest result or decide target. Codex checks evidence: actual local `.blend`/mesh signature if possible, screenshots, relevant source, JSON, Unity scene and reported tests. If a visual reference cannot be opened, say so.
2. Codex gives independent verdict: approve, conditional approve, reject, or insufficient evidence. Explain material risks and distinguish architectural approval from technical validation and final art. Don't reflexively praise or invent defects. User decides.
3. Codex drafts a concise Claude prompt: exact goal, approved input, protected assets, permissible changes, explicit non-goals, tests/previews, versioned output, stop condition. Include detailed instructions only for genuinely ambiguous or high-risk work. Routine fixes inside approved scope do not need a new approval at every minor operation.
4. Claude implements, validates and delivers a short report with actual paths, meaningful numbers, real renders, and untested limitations. Prefer small, verifiable sections for major massing or gameplay changes. A test pass does not equal art approval. Do not expand to the next major scope without user approval.
5. Codex independently reviews the changes. Verify that claimed output files exist, exact active scene, version hashes and what tests actually measure. No expensive duplicate builds unless needed and authorized. Escalate inconsistencies; if evidence is adequate, move forward rather than polishing forever.
6. At meaningful milestones, the authorized agent updates PROJECT_STATUS (current state and next action) and DESIGN_DECISIONS (only durable new decisions), linking real outputs. Keep historical logs but do not leave contradictory instructions in the active section. Before new context/session, leave a brief handoff with next task, pending approval, changed files, and blockers.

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

- Use Blender 5.3, Unity 6000.3.12f1, and URP 17.3.0 for the current reference. World scale is 1 unit per meter. The current importer maps Blender +X/+Y/+Z to Unity −X/−Z/+Y.
- A provides the versioned FBX/JSON pair, walkable surfaces, thresholds, stairs, collision roles, and door openings and hinge pivots. B provides player footprint and height, movement limits, camera and interaction requirements, and test player behavior. R1's 1.8 m capsule is a reference placeholder.
- Agree on spawn and entry points, layers, tags, and interaction bindings before changing them. Put an owner on any shared scene, prefab, or project setting. A can test with the reference player and B can use equivalent test geometry while the environment evolves.

### Developer B onboarding

Use your own checkout with Git LFS and the agreed baseline commit. Open `unity/FavelaURPTest/` in the pinned Editor and verify the R1 reference scene listed in PROJECT_STATUS. Start from an assigned gameplay issue on its task branch and use that issue's sandbox and writable paths. Open only the shared instructions and task dependencies. Report missing references, compile errors, and automated or manual results using the PR fields above.

## Historical cycle before the R1 baseline
Codex first performs a focused read-only local orientation and produces a concise review and Claude implementation prompt for the early Composition V2 Unity test. Verify V10.1 within the actual composite before exporting. Do not restart R2 optimization or build the full neighborhood yet. Claude then implements only after the user approves the task. After the small gameplay test, review R2 residential areas visually, implement controlled sections and integrate approved street-edge method; Stage B after architectural approval. Current priority can be changed by the user, not by an old handoff.
