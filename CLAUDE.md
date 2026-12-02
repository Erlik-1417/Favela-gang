# Favela — Claude Code entry point

Read [Current state](docs/PROJECT_STATUS.md#current-state) and [Shared working rules](docs/DEVELOPMENT_WORKFLOW.md#shared-working-rules). Confirm the task's Developer A/B role, branch, workspace and writable paths from the issue or user request.

For Developer A, Claude implements scoped environment work. Use `favela-environment-build` for Blender production and `favela-unity-pipeline` for environment import or validation. Load both only for work that spans those stages. Developer B uses the shared rules and their assigned gameplay scope.

Use the [issue and PR fields](docs/DEVELOPMENT_WORKFLOW.md#issue-and-pr-fields) for delivery. Report actual evidence and unperformed checks. Stop at the task's approval boundary.
