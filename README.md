<p align="center"><img src="assets/banner.svg" alt="NorthSkills Powerhouse — 2,992 original agent skills" width="100%"></p>

# NorthSkills Powerhouse

**2,992 original, safety-reviewed agent skills for Muse and other compatible AI agents — free, MIT, ready to use.**

![License: MIT](https://img.shields.io/badge/License-MIT-c9a227)
![Skills](https://img.shields.io/badge/skills-2%2C992-0a1f44)
![Categories](https://img.shields.io/badge/categories-14-0a1f44)
![Safety](https://img.shields.io/badge/safety--review-100%2F100-2e7d32)
![Python](https://img.shields.io/badge/python-3.9%2B-3776ab)
![CI](https://github.com/abusamet/northskills-powerhouse/actions/workflows/ci.yml/badge.svg)
![PRs Welcome](https://img.shields.io/badge/PRs-welcome-c9a227)

By **Abu Samet Ibna Haque**. Community-curated style, original work — **not affiliated with Meta**. Skills use the open Agent Skills format (`SKILL.md` with YAML frontmatter), so they work with Muse and other assistants that support the format: install a skill folder, or paste a `SKILL.md` into chat and ask the agent to follow it.

## Why this exists

Agent skill libraries are exploding, but giant folders of thousands of files are hard to search, review and trust. NorthSkills Powerhouse keeps **2,992 distinct skills in a compact registry** (one JSON line per skill, 14 files), safety-reviews every entry with an automated validator, and **materializes proper `SKILL.md` folders on demand** when you install a skill, a category, or everything. No filler count: the number above is the real, test-asserted registry size.

## Categories (real counts)

| Category | Skills | Covers |
|---|---:|---|
| agentic | 272 | planning, decomposition, tool use, multi-agent orchestration, memory/context, evaluation, guardrails, human-in-the-loop, MCP integration, research/coding/business agents |
| coding | 272 | Python, JS/TS, React, APIs, SQL, debugging, refactoring, testing, DevOps, code review |
| research | 204 | market/competitor research, fact-checking, literature review, surveys, forecasting |
| design | 204 | brand, UI/UX, colour, typography, posters, dashboards, accessibility |
| productivity | 204 | tasks, calendar, meetings, email, notes, goals, focus systems |
| automation | 204 | spreadsheets, webhooks, CRM, invoices, notifications, API integration |
| content-creation | 204 | blogs, video/reels, podcasts, newsletters, SEO, copywriting |
| business-fcommerce | 204 | Facebook commerce, COD, courier, pricing, real-estate leads, agency ops |
| data | 204 | cleaning, SQL, dashboards, visualization, forecasting, A/B testing |
| security | 204 | phishing defense, account security, privacy, backups, incident response |
| marketing | 204 | Facebook ads, SEO, funnels, launches, retention, community |
| education | 204 | exam prep, language, tutoring, study planning, career learning |
| operations | 204 | projects, vendors, quality, HR ops, procurement, risk |
| finance | 204 | budgeting, invoicing, cash flow, loans, reporting, savings |
| **Total** | **2,992** | |

Every skill entry has: unique slug, name, category, tags, trigger ("Use when…"), description, 5-step workflow, inputs, outputs, guardrails, and an example prompt.

## Architecture

<p align="center"><img src="assets/architecture.svg" alt="Registry to SKILL.md materialization" width="100%"></p>

`skills/registry/<category>.jsonl` → search / safety-validate → install or bundle → `<slug>/SKILL.md` folders for your agent. `skills/catalog.json` is the generated lightweight index. The dashboard is a single offline HTML file (navy/gold, searchable, no external assets).

## Quick start (verified)

```bash
git clone https://github.com/abusamet/northskills-powerhouse.git
cd northskills-powerhouse
export PYTHONPATH=src

python3 -m northskills_powerhouse stats
# Total skills: 2992
# Categories: 14
#   agentic: 272
#   coding: 272
#   ... (204 in each of the other 12 categories)

python3 -m northskills_powerhouse search "agent planning" --limit 3
# agentic-task-planning-design	agentic	Design task planning
# agentic-task-planning-plan	agentic	Plan task planning
# agentic-task-planning-audit	agentic	Audit task planning

python3 -m northskills_powerhouse install agentic-task-planning-design --target ./my-skills
# Installed 1 skill(s) into ./my-skills

python3 -m northskills_powerhouse install --category agentic --target ./my-skills
python3 -m northskills_powerhouse bundle --category coding --out coding-skills.zip
python3 -m northskills_powerhouse validate --strict
# Reviewed 2992 skills — safety score 100/100, 0 error(s), 0 warning(s)

python3 -m northskills_powerhouse dashboard --out dashboard.html
python3 -m northskills_powerhouse export --format md --out CATALOG.md
python3 -m northskills_powerhouse show agentic-tool-use-design
python3 -m northskills_powerhouse list --category business-fcommerce --limit 10
```

Or install the CLI: `pip install .` then use `northskills …` (set `NORTHSKILLS_ROOT` to your checkout so it finds the registry). Not on PyPI — install from this repo.

## All features

- **Search / list / show / stats** over the full 2,992-skill registry, filter by category and tag.
- **Safety review validator** — required fields, unique kebab-case slugs, duplicate detection, dangerous-instruction scan (credential theft, malware, spam, phishing, CAPTCHA/paywall/auth bypass, fake reviews, impersonation), secret scan, placeholder scan, safety score. Negated guardrails ("never share passwords") pass; harmful instructions fail.
- **Install** one skill, a whole category, or all 2,992 — materialized as proper `<slug>/SKILL.md` folders with frontmatter.
- **Bundle / export** — `.zip` or `.tar.gz` skill packs; catalog export as Markdown, JSON or HTML.
- **Offline dashboard** — navy/gold, category cards with real counts, instant search, zero external assets.
- **Scaffolder** — `northskills new "My Skill" --category productivity --description "..."` emits a valid registry entry.
- **Prompts library** — see below.
- **Tests + CI** — 41 tests assert count ≥ 2,800, unique slugs/descriptions/prompts, all categories, agentic share, validator catching unsafe entries, and install generating valid `SKILL.md`.

## Prompts library (`prompts/`)

| File | Use |
|---|---|
| `system_agent.md` | System prompt that makes an agent search and follow skills |
| `automation_workflow.md` | Weekly validate/stats/export/dashboard/bundle routine |
| `skill_authoring.md` | Write one original, valid skill entry |
| `safety_review.md` | Strict safety-reviewer prompt for submissions |
| `curation_guide.md` | Community curation rules |
| `install_and_use.md` | Install/use guide in prompt form |
| `agentic_starter.md` | Agentic starter prompts (planning, orchestration, guardrails…) |
| `category_starters.md` | One starter prompt per category |

## Safety review

Automated gate on every entry (see `docs/safety-review.md`), plus human review for community submissions. Guardrails in every skill: never invent prices, dates, approvals, statistics or credentials; ask before irreversible, paid, public or message-sending actions; protect personal data. Current registry: **safety score 100/100, 0 errors**.

## Contributing

One original skill per PR — scaffold it, append the JSON line to the right registry file, run the validator and tests, explain the real use case. See [CONTRIBUTING.md](CONTRIBUTING.md) and `prompts/curation_guide.md`. Never copy another library's skills, text or assets.

## Roadmap

- Community submissions with reviewed/community safety tiers
- Per-skill quality ratings and usage examples from real runs
- Bangla trigger phrases for F-commerce and education skills
- Category bundle releases and a hosted searchable catalog
- Skill dependency/composition metadata for multi-agent workflows

## Honest limitations

- The 2,992 count is real and test-asserted, but entries are compact registry skills generated from structured domain × task matrices with distinct triggers, workflows and guardrails — they are starting playbooks, not 2,992 hand-written essays. Deepen the ones you use.
- Safety review is automated scanning plus maintainer review; no scanner catches everything — read a skill before trusting it with sensitive work.
- Not affiliated with Meta; Muse compatibility is via the open Agent Skills `SKILL.md` format.
- CLI is Python 3.9+ standard library only; not published on PyPI.

## License

MIT © 2026 Abu Samet Ibna Haque — see [LICENSE](LICENSE).
