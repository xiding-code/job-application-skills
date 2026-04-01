---
name: application-tracker
description: |
  Automatically log and track all job applications submitted. Use this skill after every application submission to record the details in a tracking spreadsheet and save relevant documents. Also trigger when the user asks "application status", "what have I applied to", "tracking", or wants to review their application history. Maintains a single source of truth for all job search activity.
---

# Application Tracker

Every application submitted must be logged. This skill maintains a tracking spreadsheet and organizes application documents. It's the system of record for the entire job search.

## Tracking Spreadsheet

**Location:** `[config.files.tracker_dir]/Job_Tracker_Week_[DATE].xlsx`

Check if a tracker file already exists in the working folder. If one exists for the current week, append to it. If not, create a new one.

### Spreadsheet Columns

| Column | Description | Example |
|--------|-------------|---------|
| Date | Submission date (YYYY-MM-DD) | 2026-04-01 |
| Company | Company name | Point72 |
| Position | Full job title | 2026 AI Intern, Long/Short Equities |
| Location | City, State + Remote/Hybrid/Onsite | New York, NY (Onsite) |
| Pay | Hourly/salary if listed | $30/hr |
| Source | Where the user found it | Handshake |
| Rubric Score | Total score from job-screener | 8.75 |
| Cover Letter | Yes/No + version | Yes (v2) |
| Status | Current status | Submitted |
| Platform | ATS platform used | Greenhouse |
| Notes | Any special notes | File upload manual, visa sponsorship required |
| JD Link | URL to the job posting | https://... |

### Status Values
- **Submitted** — Application sent
- **In Review** — Acknowledgment received
- **Interview** — Interview scheduled/completed
- **Rejected** — Got rejection notice
- **Offer** — Received offer
- **Withdrawn** — the user withdrew

## Document Organization

After each application, ensure these files are saved in `config.files.cover_letter_dir`:

1. **Cover Letter PDF:** `[Company]_CoverLetter_[config.personal.last_name].pdf`
2. **JD Snapshot:** `[Company]_JD_[Position_short].md` — Save a text copy of the JD so the user has it even if the posting goes down

### JD Snapshot Format

```markdown
# [Company] — [Position Title]

**Saved:** [Date]
**Source:** [URL]
**Rubric Score:** [X.XX]

## Job Description
[Full JD text]

## Key Requirements
- [Bullet list of must-haves]

## the user's Match Notes
- [What matched well]
- [What was a stretch]
```

## Auto-Logging Workflow

After user submits (or you complete filling) an application:

1. **Read the existing tracker** spreadsheet (use xlsx skill if needed)
2. **Append a new row** with all the details from this application
3. **Save the JD snapshot** as markdown in the working folder
4. **Verify the cover letter PDF** is saved (if applicable)
5. **Report to user:**
   ```
   Logged: [Company] — [Position]
   Total applications: [N]
   This week: [M]
   ```

## Weekly Summary

When the user asks for a summary or at the end of a search session, provide:

```
## 本周求职进度 (Week of [Date])

**投递统计:**
- 本周新投: X 份
- 累计投递: Y 份
- 平均Rubric分: Z

**状态分布:**
- Submitted: X
- In Review: X
- Interview: X
- Rejected: X

**待办:**
- [Company A] — 需要手动上传文件
- [Company B] — 等待回复中
```

## Integration with Other Skills

- **job-screener** passes the rubric score to tracker
- **cover-letter-writer** passes the CL version number
- **application-filler** passes the submission status and any manual-action notes
- **job-search** checks tracker for duplicates before presenting new positions

## Data Integrity

- Never overwrite existing tracker entries — always append
- If updating a status (e.g., got interview), find the existing row and update the Status column
- Back up the tracker before making changes (copy to `Job_Tracker_backup_[timestamp].xlsx`)
