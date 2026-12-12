# Favela — Claude Code entry point

Read [Current state](docs/PROJECT_STATUS.md#current-state), your assigned role status ([Developer A](docs/STATUS_DEV_A.md) or [Developer B](docs/STATUS_DEV_B.md)), and [Shared working rules](docs/DEVELOPMENT_WORKFLOW.md#shared-working-rules). Confirm the task's Developer A/B role, branch, workspace and writable paths from the issue or user request.

- Developer A: Implement scoped environment work. Use `favela-environment-build` for Blender production and `favela-unity-pipeline` for environment import or validation.
- Developer B: Implement scoped gameplay work. Use `favela-gameplay-build` for systems and `favela-character-animation` for character motion or Animator assets.

Load both skills for a role only when the assigned work spans both.

Use the [issue and PR fields](docs/DEVELOPMENT_WORKFLOW.md#issue-and-pr-fields) for delivery. Report actual evidence and unperformed checks. Stop at the task's approval boundary.
