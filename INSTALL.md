# Installation Guide

## Prerequisites

- [Claude Code](https://claude.ai/claude-code) (CLI) or Claude Desktop with Cowork mode
- Chrome browser with Claude in Chrome extension (for job-search and application-filler)
- Python 3.8+ with `reportlab` and `openpyxl` installed (for PDF generation and Excel tracking)

```bash
pip install reportlab openpyxl pyyaml
```

## Step 1: Clone or Download

```bash
git clone https://github.com/xiding-code/job-application-skills.git
cd job-application-skills
```

## Step 2: Create Your Configuration

Copy the example config and fill in your personal information:

```bash
cp config.example.yml config.yml
```

Edit `config.yml` with your details:

- **Personal info** (name, email, phone)
- **Education** (school, degree, discipline, dates)
- **Work experience** (current role, years)
- **Skills** (your strong skills, familiar skills, and skills NOT in your stack)
- **Projects** (name, summary, and details for each)
- **Visa status** (authorization, sponsorship needs)
- **Location preferences**
- **Search preferences** (target roles, platforms, freshness)
- **Rubric weights** (adjust scoring to your priorities)
- **Cover letter settings** (max words, debate rounds, score threshold)
- **File paths** (where your resume and cover letters live on YOUR computer)

Your `config.yml` is gitignored — your personal data stays private.

## Step 3: Install Skills

Copy each skill folder to your Claude skills directory:

```bash
# Create the skills directory if it doesn't exist
mkdir -p ~/.claude/skills

# Copy all 6 skills
cp -r self-check ~/.claude/skills/
cp -r job-search ~/.claude/skills/
cp -r job-screener ~/.claude/skills/
cp -r cover-letter-writer ~/.claude/skills/
cp -r application-filler ~/.claude/skills/
cp -r application-tracker ~/.claude/skills/

# Copy config to the skills root (so skills can find it)
cp config.yml ~/.claude/skills/config.yml
```

## Step 4: Set Up Auto-Memory (Optional but Recommended)

Create a `user_background.md` file in your auto-memory directory with detailed descriptions of your projects, work experience, and background. The cover-letter-writer uses this for rich narrative content beyond what's in the config.

```bash
mkdir -p ~/.auto-memory
# Create user_background.md with your detailed background
```

## Step 5: Verify Installation

Start a new Claude session and say:

> "Run self-check"

You should see a status report confirming all your data is loaded. If anything is missing, the self-check will flag it.

## Usage

Once installed, these natural-language triggers work:

| What you say | What happens |
|---|---|
| "Help me find jobs on Handshake" | self-check → job-search → job-screener |
| *Paste a JD* | job-screener → (if APPLY) cover-letter-writer → application-filler |
| "Write a cover letter for [company]" | cover-letter-writer with debate review |
| "Fill out this application" | application-filler reads form and fills fields |
| "What have I applied to?" | application-tracker summary |

## Customization

### Adjusting the Scoring Rubric

Edit `config.yml` → `rubric` section. The four weights must sum to 1.0:

- Increase `skill_match_weight` if you want stricter skill filtering
- Increase `visa_weight` if sponsorship is a major concern
- Set `apply_threshold` lower (e.g., 8.0) to apply more broadly
- Set `kill_on_no_sponsorship: false` if you don't need sponsorship

### Adding New Search Platforms

Add platform names to `config.search.platforms` and set them to `true`. The job-search skill will attempt to navigate and search any enabled platform.

### Cover Letter Style

- Adjust `max_words` for longer/shorter letters
- Change `debate_rounds_max` to control review iterations
- Lower `score_threshold` if you want faster turnaround

## Troubleshooting

| Issue | Solution |
|---|---|
| "config.yml not found" | Copy `config.example.yml` to `config.yml` and fill it in |
| File upload fails on Greenhouse | Chrome extension limitation — upload manually; the filler will provide file paths |
| Combobox values don't persist | The filler uses click→type→select pattern automatically |
| LinkedIn CAPTCHA | Stop and complete manually; don't retry |
| Skills not triggering | Verify files are in `~/.claude/skills/` with correct SKILL.md files |

## Security Notes

- `config.yml` contains personal information — it is gitignored by default
- Never commit `config.yml` to a public repository
- The application-filler never clicks Submit — you always review and submit manually
- No data is sent to external services; everything runs locally through Claude
