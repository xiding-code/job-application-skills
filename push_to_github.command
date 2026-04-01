#!/bin/bash
cd "$(dirname "$0")"

# Clean up any leftover .git from failed attempts
rm -rf .git

# Initialize fresh
git init
git branch -m main
git add -A
git rm --cached config.yml 2>/dev/null
git rm --cached .DS_Store 2>/dev/null

# Commit
git commit -m "Initial release: 6-skill automated job application pipeline

Config-driven Claude Code skills for end-to-end job search automation:
self-check, job-search, job-screener, cover-letter-writer,
application-filler, and application-tracker. Includes .skill packages
for Cowork one-click install, interactive setup mode, and 3-agent
cover letter debate review system.

Co-Authored-By: Claude Opus 4.6 <noreply@anthropic.com>"

# Push
git remote add origin https://github.com/xiding-code/job-application-skills.git
git push -u origin main

echo ""
echo "✅ Done! Press any key to close."
read -n 1
