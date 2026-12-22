---
name: favela-world-review
description: Review Favela architecture, layout, street composition, atmosphere, or technical evidence for an environment delivery, and write Developer A implementation briefs. Use for Developer A's design direction, planning, independent review, or Claude briefs.
---

# Favela world review

Establish the requested decision and approved reference from the issue and the current state in `docs/PROJECT_STATUS.md`. Review read-only by default. Use the applicable mode.

- **Architecture and atmosphere.** Consult the relevant art direction and design decisions. Check usable space at human scale, construction logic, street silhouette, and environmental storytelling from eye-level or gameplay views. Evaluate framing and tonal readability in the target view.
- **Layout.** Judge enclosure by wall-to-wall distance against wall height, not by paving width or cover ratio alone. Check `docs/DESIGN_DECISIONS.md` §3 before proposing a layout, so a rejected approach is not repeated.
- **Routes.** Trace approach, threshold, turning room, exits, and level changes. Distinguish sightlines from walkable connections. Label estimates and separate layout problems from camera behavior.
- **Technical evidence.** Verify exact assets and scene versions with targeted geometry, import, or test records. Recompute the numbers a decision depends on instead of repeating the report. Separate observations, reported results, and unknowns. Report automated validation and manual gameplay separately.

Give a verdict with evidence: `approve`, `conditional approve`, `reject`, or `insufficient evidence`. Lead with what changes the Owner's decision and leave out what does not. Final visual and gameplay approval belongs to the Owner.

## Briefs

Use the issue fields and kickoff prompt in `docs/DEVELOPMENT_WORKFLOW.md`. The implementation session never sees the design conversation, so the brief must stand alone:

- State every Owner decision it depends on, with units, coordinates, and the Blender or Unity frame.
- Name protected inputs, writable paths, non-goals, and the stop condition.
- Give each acceptance criterion a check that returns pass or fail. Mark the ones only the Owner can judge.
- List open questions as open. Do not let the implementer settle a creative decision silently.

Optional references for [frame readability](https://github.com/stefanoferrao/art-director-skill/blob/e6b282a/art-director/SKILL.md) and [route readability](https://github.com/Scouten2/LevelDesignSkill/blob/4f1e0ca/skills/level-design/SKILL.md).
