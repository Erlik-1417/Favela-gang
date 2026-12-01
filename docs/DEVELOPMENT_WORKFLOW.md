# Shared development workflow — Claude implements, Codex reviews

Effective user decision 2026-12-01. This supersedes the earlier Claude-to-Codex implementation handoff's assignment of coding to Codex. Existing technical milestones and asset approvals remain unchanged.

## Roles
- **User**: project owner, visual direction and final approvals.
- **Codex**: replaces ChatGPT's director/reviewer role. Discuss atmosphere, evaluate images independently, inspect local code/assets/reports, identify technical and artistic risks, recommend choices, write focused English prompts for Claude. Default to read-only project inspection. Do not implement or change project files unless the user explicitly asks. With authorization, maintain shared documentation.
- **Claude Opus**: implementation agent for Blender/bpy, Python, Unity/C#, rendering and verification. Works in the same project root and follows `CLAUDE.md`. Make scoped edits and versioned outputs, not broad unsupervised rewrites.
- Current operational context: user wants to maximize remaining Claude subscription and reset allowance over roughly 1.5 weeks. This is temporary, not an architectural deadline or license to sacrifice quality. User may reassign implementation later.

## Sources of truth and handoff
Start each new session with AGENTS.md (Codex) or CLAUDE.md (Claude), then current sections of PROJECT_STATUS, relevant DESIGN_DECISIONS and ART_DIRECTION. DEVELOPMENT_WORKFLOW determines roles; CODEX_HANDOFF provides technical orientation; PROJECT_REVIEW records snapshot audit and verification limits. `design.md` is long-term specification, not an instruction to immediately build everything. Historical entries are not current commands. New explicit user decisions override older ones; record them. Do not read huge files repeatedly or import entire chat transcripts. Inspect relevant source ranges, real artifacts and current file paths. Neither model has automatic access to the other's conversation or live session state.

## One efficient development cycle
1. User and Codex review latest result or decide target. Codex checks evidence: actual local `.blend`/mesh signature if possible, screenshots, relevant source, JSON, Unity scene and reported tests. If a visual reference cannot be opened, say so.
2. Codex gives independent verdict: approve, conditional approve, reject, or insufficient evidence. Explain material risks and distinguish architectural approval from technical validation and final art. Don't reflexively praise or invent defects. User decides.
3. Codex drafts a concise Claude prompt: exact goal, approved input, protected assets, permissible changes, explicit non-goals, tests/previews, versioned output, stop condition. Include detailed instructions only for genuinely ambiguous or high-risk work. Routine fixes inside approved scope do not need a new approval at every minor operation.
4. Claude implements, validates and delivers a short report with actual paths, meaningful numbers, real renders, and untested limitations. Prefer small, verifiable sections for major massing or gameplay changes. A test pass does not equal art approval. Do not expand to the next major scope without user approval.
5. Codex independently reviews the changes. Verify that claimed output files exist, exact active scene, version hashes and what tests actually measure. No expensive duplicate builds unless needed and authorized. Escalate inconsistencies; if evidence is adequate, move forward rather than polishing forever.
6. At meaningful milestones, the authorized agent updates PROJECT_STATUS (current state and next action) and DESIGN_DECISIONS (only durable new decisions), linking real outputs. Keep historical logs but do not leave contradictory instructions in the active section. Before new context/session, leave a brief handoff with next task, pending approval, changed files, and blockers.

## Efficiency and safety
- No simultaneous writes by Claude and Codex. When Claude is working, Codex audits without altering files; switch writers explicitly if needed. Never overwrite protected Blender files, models or Unity scenes. Separate versioned output and durable backups; `.blend1` is not the only backup. Close historical Blender tabs without saving. Confirm the checkout and branch before editing. Blender and FBX assets are tracked with Git LFS. Keep Unity Library and local backups outside Git.
- Use actual Blender/bpy and inspect real renders, not mockups or metadata-only "validation". Background Blender is acceptable when safer than a live MCP session. Reuse approved kit, materials and controller scripts, not old failed massing generators. Do not pretend scripts were executed or that Unity play tests ran when only source was inspected.
- Prioritize player-facing art quality and playable routes. Avoid arbitrary house-count targets, redundant whole-map rebuilds, repetitive render passes, and needless plan-only cycles. Preserve quality, not merely tokens. Use checksums plus geometry signatures where appropriate; checksum matching does not confirm a home inside a composite scene. Maintain unit scale and correct axis conversion.
- User conversation in Turkish, Claude task prompts preferably in English, project filenames/technical docs English, signage pt-BR. Friendly direct tone; challenge poor results respectfully. No superficial approval or overpromises. If the user asks for an opinion, give the opinion first, then a prompt only when useful/requested.

## Prompt template (adapt, do not paste irrelevant sections)
```
[Milestone / precise goal]
Approved inputs: [paths and approved design]
Preserve: [protected files and geometry]
Implement: [bounded tasks; choices allowed]
Do not: [scope exclusions]
Validate: [actual geometry, screenshots, gameplay as relevant]
Deliver: [new filenames, brief results and limitations]
Stop after: [specific gate; no further stage]
```

## Developer A and Developer B

- Each developer uses a separate local clone or worktree and one branch per task. Start from the agreed main commit after fetching and pulling LFS objects. Confirm `git status --short --branch` before editing.
- Record planned files, binary assets and Unity scenes in the task or pull request before writing. One developer owns each Blender binary, Unity scene, import and related `.meta` files during a task. Developer A and B can swap ownership after an explicit handoff.
- Use separate Unity project directories and export folders. Keep generated caches, local settings, Blender autosaves and unpublished exports outside commits. Preserve Unity asset and folder `.meta` files with their assets.
- Each handoff lists the branch, base commit, changed paths, protected assets, verification performed and open issues. The other developer reviews the diff and verifies changed workflows. Coordinate overlapping changes before integrating and recreate conflicting Blender or Unity binary work from the agreed source on one branch.
- The owner approves integration through a pull request. Work on task branches, avoid direct pushes to main and keep shared history intact. Recover merged changes with a revert commit.

## Historical cycle before the R1 baseline
Codex first performs a focused read-only local orientation and produces a concise review and Claude implementation prompt for the early Composition V2 Unity test. Verify V10.1 within the actual composite before exporting. Do not restart R2 optimization or build the full neighborhood yet. Claude then implements only after the user approves the task. After the small gameplay test, review R2 residential areas visually, implement controlled sections and integrate approved street-edge method; Stage B after architectural approval. Current priority can be changed by the user, not by an old handoff.
