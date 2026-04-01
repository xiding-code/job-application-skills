# Job Application Skills for Claude Code

Six Claude Code skills that form a complete, automated job application pipeline. Config-driven and generalizable — fill in your `config.yml` and the entire pipeline adapts to your profile.

## Pipeline Overview

```
┌─────────────┐
│  self-check  │  ← runs at session start
│  load config │     reads profile, resume, tracker
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  job-search  │  ← browse Handshake / LinkedIn / others
│  search+rank │     extract JDs, batch score
└──────┬──────┘
       │
       ▼
┌──────────────┐
│  job-screener │  ← 4-dimension scoring (configurable weights)
│  score+decide │     APPLY / ASK / SKIP / BLACKLIST
└──────┬───────┘
       │ APPLY (≥ threshold)
       ▼
┌────────────────────┐
│  cover-letter-writer│  ← 3-agent debate review
│  write+iterate      │     Opus×2 + Sonnet judge
└──────┬─────────────┘
       │
       ▼
┌────────────────────┐
│  application-filler │  ← auto-fill ATS forms
│  fill forms         │     Greenhouse/Lever/Workday
└──────┬─────────────┘
       │
       ▼
┌─────────────────────┐
│  application-tracker │  ← auto-log everything
│  track+archive       │     Excel tracker + JD snapshots
└─────────────────────┘
```

## Quick Start

### Option A: Claude Code (Recommended — fastest)

```bash
# 1. Clone & configure
git clone https://github.com/xiding-code/job-application-skills.git
cd job-application-skills
cp config.example.yml config.yml

# 2. Either edit config.yml manually, or let Claude do it:
claude  # then say: "Run self-check" — it will walk you through setup interactively

# 3. Install dependencies
pip install reportlab openpyxl pyyaml

# 4. Install skills to Claude Code
cp -r self-check job-search job-screener cover-letter-writer application-filler application-tracker ~/.claude/skills/
cp config.yml ~/.claude/skills/config.yml

# 5. Start Claude Code and say: "Run self-check"
```

### Option B: Cowork (Desktop app, no Terminal needed)

1. Download all 6 `.skill` files from [Releases](https://github.com/xiding-code/job-application-skills/releases)
2. In Claude Desktop → Cowork mode, open the Skills panel
3. Click **+** → **Import skill** for each `.skill` file
4. Start a new session and say "Run self-check" — it will walk you through config setup interactively

### Option C: Interactive setup (no YAML editing at all)

If you don't want to edit config.yml by hand, just install the skills and say "Run self-check" in your first session. The self-check skill will detect that config is empty and ask you questions one by one to build your profile. You can also run `python validate_config.py --setup` in Terminal for a guided setup.

See [INSTALL.md](INSTALL.md) for detailed setup instructions.

## Skills

### 1. `self-check` — Session Initialization
Runs at the start of every session. Loads your config, reads your resume, scans your working folder for existing applications, and builds a duplicate-detection list. Reports a concise status dashboard.

### 2. `job-search` — Job Board Automation
Browses Handshake, LinkedIn, and other enabled platforms. Rotates through your configured search queries, applies filters (job type, freshness, location, work authorization), extracts JDs, and feeds them into the screener.

### 3. `job-screener` — Scoring & Decision
Four-dimension weighted rubric: Freshness, Skill Match, Experience Match, and Visa Friendliness. All weights and thresholds are configurable. Decisions: APPLY (auto-proceed), ASK (borderline, you decide), SKIP, or BLACKLIST (visa kill rule).

### 4. `cover-letter-writer` — 3-Agent Debate Review
Writes a JD-specific cover letter, then runs it through a 3-agent debate: Opus Advocate (strengths), Opus Devil's Advocate (weaknesses), and Sonnet Judge (synthesis). Iterates until both critics score above your threshold. Generates a PDF.

### 5. `application-filler` — ATS Form Automation
Fills application forms on Greenhouse, Lever, Workday, and Handshake using Chrome MCP. Handles React combobox dropdowns (click→type→select). Never auto-submits — you always review first.

### 6. `application-tracker` — Record Keeping
Logs every application to an Excel spreadsheet (date, company, position, score, status, etc.) and saves JD snapshots as markdown. Provides weekly summaries.

## Repository Structure

```
├── self-check/SKILL.md          ← Source files (for Claude Code CLI)
├── job-search/SKILL.md
├── ...4 more skill folders...
├── self-check.skill             ← Packaged installers (for Cowork desktop app)
├── job-search.skill
├── ...4 more .skill files...
├── config.example.yml           ← Template config (copy to config.yml)
├── config.example.intern.yml    ← Filled sample config for reference
├── validate_config.py           ← Config validator + interactive setup
├── INSTALL.md                   ← Detailed installation guide
└── requirements.txt             ← Python dependencies
```

The folders and `.skill` files are **not duplicates** — they serve different installation methods. The folders contain the raw SKILL.md source files used by Claude Code CLI (`cp -r` to `~/.claude/skills/`). The `.skill` files are packaged versions of the same skills for one-click import in Cowork's desktop app.

## Configuration

All personal data lives in `config.yml` (gitignored). The example template `config.example.yml` documents every field:

- Personal info, education, work experience
- Skills (strong, familiar, not-in-stack)
- Projects with details for cover letter content
- Visa/work authorization settings
- Location and search preferences
- Rubric weights and decision thresholds
- Cover letter settings (word limit, debate rounds, font)
- Form default answers (gender, ethnicity, languages — all "Prefer not to say" by default)
- File paths for resume, cover letters, and tracker

## Requirements

- Claude Code CLI or Claude Desktop (Cowork mode)
- Chrome + Claude in Chrome extension
- Python 3.8+ with: `reportlab`, `openpyxl`, `pyyaml`

## License

MIT — see [LICENSE](LICENSE)

## Contributing

Contributions welcome! Some areas that need work:

- Additional ATS platform support (Indeed Apply, Glassdoor, LinkedIn Easy Apply)
- Workday multi-page form handling improvements
- Status update automation (email parsing for interview/rejection notices)
- Config validation script
- Unit tests for scoring rubric logic

Please open an issue first to discuss major changes.
