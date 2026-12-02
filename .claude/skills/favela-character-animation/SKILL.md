---
name: favela-character-animation
description: Implement Developer B's authorized Favela character animation work involving clips, avatars, Animator transitions, retargeting, or locomotion blends.
---

# Favela character animation

Read the assigned issue and the environment and gameplay contract in `docs/DEVELOPMENT_WORKFLOW.md`. Confirm the authorized character, rig, clips, and writable paths. Use `Sandbox_Gameplay` to evaluate the result at player scale.

## Establish motion ownership

- Keep the existing controller as the initial movement authority. Start with in-place clips driven by actual planar displacement after collision. The controller's exposed velocity is pre-collision. Keep gameplay state with its existing owner. Changing movement authority or adopting root motion requires a separate approved task. Flipping `applyRootMotion` at runtime reinitializes the Animator.
- Inspect scale, avatar mapping, clip loop boundaries and foot contact before tuning a blend. Measure stride and timing against observed movement, using provisional speeds only for comparison. Use a small start, walk, run and stop set when relevant. Add turns, masks, IK or extra layers when a specific acceptance criterion needs them.
- For an interaction, inspect approach, alignment, contact, and release in the actual scene. Keep the gameplay outcome observable when animation is interrupted. Treat *Life is Strange: True Colors* as a reference for natural transitions and grounded performances. Use original or appropriately licensed assets.

## Verify motion in context

Check that clip references, parameters and transitions resolve on the assigned character. Validate timing, foot sliding, pose pops and camera readability through actual manual play and a short gameplay-camera capture. Include direction changes and stair transitions when relevant. Still images can support pose observations. Report timing or transitions as unverified when motion evidence was unavailable. Record automated checks, observed visuals and manual results separately in the existing PR fields.

Keep MotionBricks in the optional research issue. A macOS workflow can assess offline clip import from supported hardware without adding a runtime dependency.

Method references: [Scenario animation](https://github.com/scenario-labs/skills/blob/90a863e/skills/game-engines/unity/scenario-unity-animation/SKILL.md), [Unity 1D blends](https://docs.unity3d.com/6000.3/Documentation/Manual/BlendTree-1DBlending.html) and [root motion API](https://docs.unity3d.com/6000.3/Documentation/ScriptReference/Animator-applyRootMotion.html).
