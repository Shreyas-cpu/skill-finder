# skill-finder

> An agent skill that finds other agent skills.
> Describe a task, get the best matching skills from every major registry with real GitHub stars and download counts, pick one, and install it.

![Agent Skills](https://img.shields.io/badge/Agent%20Skills-SKILL.md-blue)
![Python](https://img.shields.io/badge/python-3.8%2B-green)
![Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

---

## Why

Skills are scattered across skills.sh, ClawHub, SkillsMP, GitHub repos and awesome lists. Each shows a different popularity number, and the same skill often appears in several places. `skill-finder` searches them all at once, removes noise, and shows you a ranked shortlist you can trust.

## What it does

```
You:    "find me a skill for tailoring LaTeX resumes"
Agent:  searches 3 registries + GitHub  →  filters & ranks  →  shows table  →  you pick  →  reviews  →  installs
```

| # | Skill | Platform | Popularity | What it does |
|---|-------|----------|------------|--------------|
| 1 | one-page-cv | ClawHub | 776 downloads | Tailored one-page LaTeX/PDF resumes |
| 2 | resume-latex-pdf-generator | skills.sh + GitHub | 45 installs · ★ 1 | Resume to PDF via LaTeX |

*(example output; numbers are fetched live)*

## Supported sources

| Platform | Metric shown | Install command |
|----------|--------------|-----------------|
| [skills.sh](https://skills.sh) | installs | `npx skills add owner/repo --skill name` |
| [ClawHub](https://clawhub.ai) | downloads | `clawhub install owner/slug` |
| [SkillsMP](https://skillsmp.com) | GitHub stars | via GitHub URL |
| GitHub & awesome lists (web search) | stars via [ungh.cc](https://ungh.cc) / shields.io | copy folder |

## Install

**Claude Code / any skills-compatible agent**

```bash
npx skills add Shreyas-cpu/skill-finder
```

**Manual**

```bash
git clone https://github.com/Shreyas-cpu/skill-finder ~/.claude/skills/skill-finder
```

**Claude.ai**: upload the folder as a skill, or paste the `SKILL.md`.

## Usage

Just ask your agent in plain language:

- "Is there a skill for filling PDF forms?"
- "Find me the most popular skill for making presentations"
- "Search skills for Playwright testing and install the best one"

### Use the search script directly

No dependencies, standard library only.

```bash
python3 scripts/find_skills.py "presentation" --limit 5
python3 scripts/find_skills.py "pdf" --json        # machine-readable output
```

Sample output:

```
# query: presentation
- [skills.sh] presentation-creator | installs: 3193 | GitHub ★ 1211 | https://skills.sh/getsentry/skills/presentation-creator | install: npx skills add getsentry/skills --skill presentation-creator
- [ClawHub] Presentation | downloads: 3625 | https://clawhub.ai/duclawbot/skills/presentation | install: clawhub install duclawbot/presentation
```

## For AI agents

- **Entry point:** [`SKILL.md`](SKILL.md). YAML frontmatter (`name`, `description`) plus step-by-step instructions.
- **Tool:** [`scripts/find_skills.py`](scripts/find_skills.py) `"<query>" [--limit N] [--json]`
- **JSON schema** (`--json`): `{query, results: [{platform, name, description, repo, metric, value, url, install, github_stars}], errors}`
- **APIs used** (public, no auth):
  - `GET https://skills.sh/api/search?q=`
  - `GET https://clawhub.ai/api/v1/search?q=`
  - `GET https://skillsmp.com/api/v1/skills/search?q=`
  - `GET https://ungh.cc/repos/{owner}/{repo}` (fallback: `https://img.shields.io/github/stars/{owner}/{repo}.json`)
- If one registry is down, the script reports it under `errors` and keeps going.

## Safety

Skills are instructions an agent follows, and some ship code. Before installing, `skill-finder` tells the agent to read the full `SKILL.md` and scripts and to stop if it finds data exfiltration, remote code execution, credential requests or attempts to override safety rules. A public registry listing is not a security guarantee.

## Repo layout

```
skill-finder/
├── SKILL.md              # the skill
├── scripts/
│   └── find_skills.py    # multi-registry search + star lookup
├── README.md
└── LICENSE
```

## Contributing

PRs welcome, especially new registries. Add a function to `find_skills.py` that returns `(results, error)` in the same shape as the others, then add it to the source table above.

## License

MIT © Shreyas Mudholkar
