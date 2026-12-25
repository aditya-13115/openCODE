---
name: "business-growth-skills"
description: "Use when a growth request needs routing between customer-success-manager, sales-engineer, revenue-operations, contract-and-proposal-writer and support-ops."
license: MIT
metadata:
  version: 2.9.0
  author: Alireza Rezvani
  tags:
    - business
    - customer-success
    - sales
    - revenue-operations
    - growth
  agents:
    - claude-code
    - codex-cli
    - openclaw
---

# Business & Growth Skills — Router

This plugin bundles **5 skills** (this router is the 6th folder under `business-growth/skills/`). Each skill is self-contained.

## Routing table

Match the request, then load `business-growth/skills/<skill>/SKILL.md`. If multiple rows match, ask one clarifying question first.

| Request signals | Skill | Path |
|---|---|---|
| Customer health scores, churn risk, expansion plays | customer-success-manager | `<this skill>/../customer-success-manager/` |
| RFP/RFI coverage, competitive positioning, PoC plans | sales-engineer | `<this skill>/../sales-engineer/` |
| Pipeline coverage, forecast accuracy (MAPE), GTM efficiency | revenue-operations | `<this skill>/../revenue-operations/` |
| Proposals, contracts, statements of work, DPAs | contract-and-proposal-writer | `<this skill>/../contract-and-proposal-writer/` |
| Support SLAs, agent staffing (Erlang C), ticket deflection | support-ops | `<this skill>/../support-ops/` |

## Quick start

```bash
# Example: route an account-health request
cat <this skill>/../customer-success-manager/SKILL.md
python3 <this skill>/../customer-success-manager/scripts/health_score_calculator.py --help
```

## Rules

- Route to exactly one skill, then follow that skill's workflow. This router ships no tools of its own.
- Use the skills' Python scorers for metrics, not manual estimates; deal/contract outputs are drafts for human legal/commercial review.
