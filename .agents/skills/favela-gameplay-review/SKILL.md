---
name: favela-gameplay-review
description: Independently review Developer B's Favela gameplay, camera, animation, NPC routines, interactions, or narrative systems. Use for design decisions, evidence review, and Claude briefs.
---

# Favela gameplay review

Read the assigned issue and the environment and gameplay contract in `docs/DEVELOPMENT_WORKFLOW.md`. Use `Sandbox_Gameplay` for the independent gameplay baseline. Check the exact scene, revision and intent before judging evidence. Developer B owns gameplay and character design within the shared contract.

## Choose the relevant review

- **Movement and camera.** Follow an everyday route through an approach, a tight turn and an exit. Check whether starts, stops and turns are predictable, whether the player can see and use the destination, and how the camera closes in and recovers. Distinguish layout, collider, controller and camera causes. Use the provisional capsule and speed as a comparison baseline.
- **Animation.** Inspect the supplied motion at normal speed, preferably from the gameplay camera. Look for foot sliding, disconnected starts and stops, and whether an interaction aligns with the object. If only stills are available, assess visible poses and mark timing and movement unverified.
- **NPCs and narrative.** Trace one routine, interaction or choice from entry conditions to its consequence. Check that behavior fits the character and setting, that a blocked action has a legible outcome, and that subsequent dialogue or quests reflect the same state.

## Give an evidence-based verdict

Use *Life is Strange: True Colors* as a quality reference for responsiveness and natural staging. Work from original assets and systems. Separate what you observed, what another person reports, and what is unknown. For game feel or animation quality, require visual evidence and actual manual play. A scripted route establishes only the behavior it measures. If manual play or video was unavailable, record the gap and give a conditional verdict.

Use the existing issue and PR fields for findings or an English Claude brief. Cite the exact scene or capture and suggest the smallest next check that resolves the decision. Final visual and gameplay approval remains with the owner.

Method references: [camera systems](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/93d39af/skills/disciplines/camera-systems/SKILL.md) and [test evidence review](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de7/.claude/skills/test-evidence-review/SKILL.md).
