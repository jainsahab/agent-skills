# Agent Skills

Personal collection of reusable Antigravity / AI agent skills.

## Available Skills

| Skill | Description |
|---|---|
| [`cc-reconciliation`](./skills/cc-reconciliation/SKILL.md) | Reconcile monthly password-protected credit card PDF statements against an Excel expense sheet, verify final payable amounts, flag missing/misattributed entries, and report statement-end markers. |

## Install Locally (Windows)

Run the install script to sync all skills in `skills/` into Antigravity's global discovery directory (`~/.gemini/config/skills/`):

```powershell
.\install.ps1
```

Once installed, Antigravity will automatically discover these skills from any workspace.

## Adding a New Skill

1. Create a new directory under `skills/<skill-name>/` with a `SKILL.md` file (including YAML `name` and `description` frontmatter, a **How to Use** section, and step-by-step instructions) plus optional `scripts/` or `references/`.
2. Run `.\install.ps1` to sync it globally.
3. Commit and push to this repo.
