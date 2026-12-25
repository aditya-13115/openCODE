---
name: "marketing-skills"
description: "Use when looking for which of the 44 marketing skills fits a task. Lists them by pod and routes to one; does no marketing work itself."
license: MIT
metadata:
  version: 2.10.3
  author: Alireza Rezvani
  tags:
    - marketing
    - router
    - index
  agents:
    - claude-code
    - codex-cli
    - openclaw
---

# Marketing Skills — Directory + Router

This is the index skill for the marketing plugin. It does one job: route you to the right specialist skill, then get out of the way. For request-by-request routing logic, [../marketing-ops/SKILL.md](../marketing-ops/SKILL.md) is the canonical router — this file is the map.

**Counts (kept honest):** 44 specialist skills in `skills/` (plus this index and the deprecated `content-creator` redirect), 1 video skill in `video-content-strategist/`, 59 stdlib-only Python tools. No pip installs needed.

## Start Here

1. **First run ever?** Use `<this skill>/../marketing-context/` to create `.claude/product-marketing-context.md`. Every other skill reads it for brand voice, personas, and competitive landscape.
2. **Know your task?** Find it in the route table below and load only that skill's `SKILL.md`.
3. **Ambiguous request?** Load `<this skill>/../marketing-ops/` — its routing matrix maps phrasings to skills.

## Route Table

All paths are relative to `marketing-skill/`.

### Foundation + Ops
| Task | Skill |
|---|---|
| Capture brand/product context (run first) | `<this skill>/../marketing-context/` |
| Route a request, plan campaigns, pick channels | `<this skill>/../marketing-ops/` |
| Demand gen programs, funnel + CRM ops | `<this skill>/../marketing-demand-acquisition/` |
| Positioning, ICP, product marketing strategy | `<this skill>/../marketing-strategy-pmm/` |
| Brand voice/visual consistency audits | `<this skill>/../brand-guidelines-builder/` |

### Content
| Task | Skill |
|---|---|
| Write blog posts, articles, guides | `<this skill>/../content-production/` |
| Plan what content to create | `<this skill>/../content-strategy/` |
| Edit copy (Seven Sweeps) | `<this skill>/../copy-editing/` |
| Fix AI-sounding content | `<this skill>/../content-humanizer/` |
| Landing/sales page copy | `<this skill>/../copywriting/` |
| Headlines, hooks, idea generation | `<this skill>/../marketing-ideas/` |
| Persuasion frameworks, mental models | `<this skill>/../marketing-psychology/` |

### SEO + AEO
| Task | Skill |
|---|---|
| Traditional SEO audit | `<this skill>/../seo-audit/` |
| AI search citations (ChatGPT, Perplexity, AI Overviews) | `<this skill>/../aeo/` |
| Programmatic SEO at scale | `<this skill>/../programmatic-seo/` |
| Structured data / schema.org | `<this skill>/../schema-markup/` |
| Site structure, internal linking | `<this skill>/../site-architecture/` |

### CRO (conversion)
| Task | Skill |
|---|---|
| Landing/marketing page conversion | `<this skill>/../page-cro/` |
| Forms | `<this skill>/../form-cro/` |
| Signup flow | `<this skill>/../signup-flow-cro/` |
| Onboarding/activation | `<this skill>/../onboarding-cro/` |
| Popups/modals | `<this skill>/../popup-cro/` |
| Paywall/upgrade screens | `<this skill>/../paywall-upgrade-cro/` |
| A/B test design + sample size | `<this skill>/../ab-test-setup/` |

### Channels
| Task | Skill |
|---|---|
| Email sequences/drips | `<this skill>/../email-sequence/` |
| Cold outbound email | `<this skill>/../cold-email/` |
| Paid ads (Google/Meta/LinkedIn) | `<this skill>/../paid-ads/` |
| Ad creative + copy | `<this skill>/../ad-creative/` |
| Social calendar + management | `<this skill>/../social-media-manager/` |
| Platform-native social posts | `<this skill>/../social-content/` |
| X/Twitter growth | `<this skill>/../x-twitter-growth/` |
| YouTube (data + strategy) | `<this skill>/../youtube-full/` |
| Video content strategy | `video-content-strategist/` (sibling folder, own plugin) |
| Webinars (funnel math) | `<this skill>/../webinar-marketing/` |
| App Store / Play Store (ASO) | `<this skill>/../app-store-optimization/` |

### Growth
| Task | Skill |
|---|---|
| Launches (PH, HN, etc.) | `<this skill>/../launch-strategy/` |
| Pricing + packaging | `<this skill>/../pricing-strategy/` |
| Referral programs | `<this skill>/../referral-program/` |
| Free tools as acquisition | `<this skill>/../free-tool-strategy/` |
| Churn prevention | `<this skill>/../churn-prevention/` |

### Intelligence + Sales Enablement
| Task | Skill |
|---|---|
| Campaign performance, attribution | `<this skill>/../campaign-analytics/` |
| Tracking plans, UTM, GA4 key events | `<this skill>/../analytics-tracking/` |
| Social account analysis | `<this skill>/../social-media-analyzer/` |
| Competitor/alternatives pages | `<this skill>/../competitor-alternatives/` |
| LLM prompt templates + governance for marketing teams | `<this skill>/../prompt-engineer-toolkit/` |

## Python Tools

Each skill documents its own tools in its SKILL.md (a "Tools" or workflow section with exact CLI lines). Invoke from the skill's folder:

```bash
python3 skills/<skill>/scripts/<tool>.py --help
```

All 59 scripts are stdlib-only; most run a demo with no args.

## Rules

- Load ONE specialist skill per task — never bulk-load.
- If `.claude/product-marketing-context.md` exists, read it before any marketing task.
- `content-creator` is deprecated — use `<this skill>/../content-production/`.
- Don't pip-install anything for these tools.
