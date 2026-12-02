---
name: favela-gameplay-build
description: Implement Developer B's authorized Favela gameplay work in Sandbox_Gameplay, including movement, camera, NPC routines, interactions, dialogue, or quests.
---

# Favela gameplay build

Read the assigned issue and the environment and gameplay contract in `docs/DEVELOPMENT_WORKFLOW.md`. Start from `Sandbox_Gameplay` and the relevant part of the existing Unity code. Scope the change to the issue's writable paths. Keep B's sandbox independent of A's environment production.

## Choose the smallest implementation

- **Movement, camera and interactions.** Reuse `PlayableController`, `HybridCameraV2`, `DoorLeaf` and the Legacy Input Manager where relevant. Keep the current controller in charge of movement. Follow the existing route and diagnose the affected layer before changing collision, camera or input. Compare against the shared provisional measurements. Bring clearance or shared collider changes to A.
- **NPC routines and narrative state.** Start with one everyday activity and name its entry, exit and blocked conditions. Give each mutable state one owner. Keep presentation separate from quest and dialogue conditions. Follow a meaningful choice through to its consequence. When save or navigation is in scope, start from the preservation or traversal behavior specified in the issue.
- **Animation handoff.** Load `favela-character-animation` when the task changes clips, avatars, blends or character motion. Keep an explicit boundary between presentation and gameplay state.

Use the pinned Editor from the checkout on macOS. Make scene and asset changes through existing workflows and keep serialized references intact. New packages, input systems or shared architecture changes require separate approval under the workflow.

## Validate and hand off

Confirm the affected scripts compile and the assigned scene has the expected wiring. Reuse targeted automated checks for deterministic behavior. For subjective quality, capture the relevant route or interaction and record actual manual play separately. Include the scene, artifact paths, failed or unperformed checks and known limitations in the existing PR fields. A reported result is distinct from an observed one.

Method references: [Unity C#](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/93d39af/skills/unity/unity-csharp-scripting/SKILL.md) and [state machines](https://github.com/Nice-Wolf-Studio/unity-claude-skills/blob/a149d3e/skills/unity-state-machines/SKILL.md).
