# SKILLS.md

Skills installed in this repo for Claude Code, and when to reach for them. Read this alongside `CLAUDE.md` when starting work here.

## Installed

Managed by the `skills` CLI (https://skills.sh); source of truth is `skills-lock.json`.

| Skill | Source | Location | Use when |
|---|---|---|---|
| `frontend-design` | `anthropics/claude-plugins-official` | `.claude/skills/frontend-design/SKILL.md` | Making any visual/UI change to `index.html` — palette, typography, layout, motion, or copy. Encodes the studio-quality bar and the specific anti-patterns (templated AI-portfolio tells) this design already avoids; see the "Design system" section of `CLAUDE.md` for the project-specific rules layered on top. |

## Adding or updating skills

```bash
npx skills add anthropics/claude-plugins-official --skill <name> --agent claude-code
```

Requires Node >=22.20.0 (`nvm use v22.23.2` if the shell default is older — this repo's environment defaults to Node 16). Installing writes to `.claude/skills/` and updates `skills-lock.json`; update this table when the skill set changes.

Review a skill's `SKILL.md` before relying on it — it runs with full agent permissions.
