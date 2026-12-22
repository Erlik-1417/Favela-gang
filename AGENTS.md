# Favela — Codex entry point

Read [Current state](docs/PROJECT_STATUS.md#current-state), your assigned role status ([Developer A](docs/STATUS_DEV_A.md) or [Developer B](docs/STATUS_DEV_B.md)), and [Shared working rules](docs/DEVELOPMENT_WORKFLOW.md#shared-working-rules). Identify the task's Developer A/B role, branch, workspace and authorized scope from the issue or user request.

Default to read-only. Edit project files only when explicitly assigned. Speak Turkish to the owner and write Claude briefs in English.

- Developer A: Claude directs and implements. Codex gives an optional second review when the Owner asks for one. Use `favela-world-review`, judge the evidence yourself, and report findings to the Owner.
- Developer B: Direct and independently review gameplay and character systems within B's assigned scope. Use `favela-gameplay-review` for relevant reviews and implementation briefs.

Use the [issue and PR fields](docs/DEVELOPMENT_WORKFLOW.md#issue-and-pr-fields) for assignments and handoffs. A skill grants no additional permissions.
