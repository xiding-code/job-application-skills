#!/usr/bin/env python3
"""
validate_config.py — Pre-flight config validator for Job Application Skills.

Usage:
    python validate_config.py                  # looks for config.yml in current dir
    python validate_config.py path/to/config.yml

Checks:
    1. File exists and is valid YAML
    2. All required sections and fields are present
    3. Rubric weights sum to 1.0
    4. Thresholds are logically consistent (apply > ask)
    5. File paths are accessible (if running on user's machine)
    6. Visa logic is consistent
    7. At least one search platform is enabled
    8. At least one target role is defined
"""

import sys
import os

try:
    import yaml
except ImportError:
    print("ERROR: PyYAML not installed. Run: pip install pyyaml")
    sys.exit(1)


class ConfigValidator:
    def __init__(self, config_path: str):
        self.config_path = config_path
        self.config = None
        self.errors = []      # hard failures — must fix
        self.warnings = []    # soft issues — should fix

    def load(self) -> bool:
        if not os.path.exists(self.config_path):
            self.errors.append(f"Config file not found: {self.config_path}")
            self.errors.append("Run: cp config.example.yml config.yml")
            return False
        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                self.config = yaml.safe_load(f)
        except yaml.YAMLError as e:
            self.errors.append(f"Invalid YAML syntax: {e}")
            return False
        if not isinstance(self.config, dict):
            self.errors.append("Config file is empty or not a YAML mapping")
            return False
        return True

    # ── Section checkers ──────────────────────────────────────────

    def check_personal(self):
        p = self.config.get("personal", {})
        if not p:
            self.errors.append("[personal] section is missing")
            return
        for field in ["first_name", "last_name", "email", "phone"]:
            val = p.get(field, "")
            if not val or val in ("Your First Name", "Your Last Name",
                                   "you@example.com", "1234567890"):
                self.errors.append(f"[personal.{field}] is empty or still has placeholder value")
        if p.get("email") and "@" not in str(p["email"]):
            self.errors.append("[personal.email] doesn't look like a valid email")

    def check_education(self):
        e = self.config.get("education", {})
        if not e:
            self.errors.append("[education] section is missing")
            return
        for field in ["school", "degree", "discipline"]:
            val = e.get(field, "")
            if not val or val.startswith("Your "):
                self.errors.append(f"[education.{field}] is empty or placeholder")
        start = e.get("start_year")
        end = e.get("end_year")
        if start and end and start > end:
            self.errors.append(f"[education] start_year ({start}) > end_year ({end})")

    def check_skills(self):
        s = self.config.get("skills", {})
        if not s:
            self.errors.append("[skills] section is missing")
            return
        strong = s.get("strong", [])
        if not strong or len(strong) == 0:
            self.errors.append("[skills.strong] is empty — add your core skills")
        elif len(strong) < 3:
            self.warnings.append(f"[skills.strong] only has {len(strong)} items — consider adding more")

    def check_projects(self):
        projects = self.config.get("projects", [])
        if not projects:
            self.warnings.append("[projects] is empty — cover-letter-writer needs project data")
            return
        for i, proj in enumerate(projects):
            if not proj.get("name") or proj["name"] == "Project Alpha":
                self.warnings.append(f"[projects[{i}].name] is placeholder — update it")
            if not proj.get("summary"):
                self.warnings.append(f"[projects[{i}].summary] is empty")

    def check_visa(self):
        v = self.config.get("visa", {})
        if not v:
            self.warnings.append("[visa] section is missing — defaulting to no sponsorship needed")
            return
        if v.get("needs_sponsorship") and not v.get("authorized_to_work"):
            self.warnings.append("[visa] needs_sponsorship=true but authorized_to_work=false — are you sure?")
        if v.get("kill_on_no_sponsorship") and not v.get("needs_sponsorship"):
            self.warnings.append("[visa] kill_on_no_sponsorship=true but needs_sponsorship=false — this has no effect")

    def check_rubric(self):
        r = self.config.get("rubric", {})
        if not r:
            self.errors.append("[rubric] section is missing")
            return
        weights = [
            r.get("freshness_weight", 0),
            r.get("skill_match_weight", 0),
            r.get("experience_match_weight", 0),
            r.get("visa_weight", 0),
        ]
        total = sum(weights)
        if abs(total - 1.0) > 0.01:
            self.errors.append(
                f"[rubric] weights sum to {total:.2f}, must equal 1.0 "
                f"(freshness={weights[0]}, skill={weights[1]}, "
                f"experience={weights[2]}, visa={weights[3]})"
            )
        apply_t = r.get("apply_threshold", 8.5)
        ask_t = r.get("ask_threshold", 7.5)
        if apply_t <= ask_t:
            self.errors.append(
                f"[rubric] apply_threshold ({apply_t}) must be > ask_threshold ({ask_t})"
            )
        if apply_t > 10 or ask_t > 10:
            self.errors.append("[rubric] thresholds cannot exceed 10")
        if ask_t < 0 or apply_t < 0:
            self.errors.append("[rubric] thresholds cannot be negative")

    def check_search(self):
        s = self.config.get("search", {})
        if not s:
            self.warnings.append("[search] section is missing — job-search skill won't know what to look for")
            return
        roles = s.get("target_roles", [])
        if not roles:
            self.errors.append("[search.target_roles] is empty — add at least one search query")
        platforms = s.get("platforms", {})
        if platforms and not any(platforms.values()):
            self.errors.append("[search.platforms] no platform is enabled — enable at least one")
        freshness = s.get("freshness_days")
        if freshness and freshness > 30:
            self.warnings.append(f"[search.freshness_days] is {freshness} — jobs older than 2 weeks are rarely worth applying to")

    def check_cover_letter(self):
        cl = self.config.get("cover_letter", {})
        if not cl:
            self.warnings.append("[cover_letter] section is missing — using defaults")
            return
        max_words = cl.get("max_words", 330)
        if max_words < 100:
            self.warnings.append(f"[cover_letter.max_words] is {max_words} — very short, may not be effective")
        if max_words > 600:
            self.warnings.append(f"[cover_letter.max_words] is {max_words} — recruiters prefer < 400 words")
        threshold = cl.get("score_threshold", 8)
        if threshold > 10:
            self.errors.append(f"[cover_letter.score_threshold] is {threshold} — max is 10")
        rounds = cl.get("debate_rounds_max", 3)
        if rounds > 5:
            self.warnings.append(f"[cover_letter.debate_rounds_max] is {rounds} — more than 5 rounds is diminishing returns")

    def check_files(self):
        f = self.config.get("files", {})
        if not f:
            self.warnings.append("[files] section is missing — application-filler won't know where your resume is")
            return
        resume = f.get("resume", "")
        if resume and resume.startswith("~/"):
            expanded = os.path.expanduser(resume)
            if os.path.exists(expanded):
                # Check file age
                import time
                age_days = (time.time() - os.path.getmtime(expanded)) / 86400
                if age_days > 14:
                    self.warnings.append(
                        f"[files.resume] last modified {int(age_days)} days ago — consider updating"
                    )
            else:
                self.warnings.append(f"[files.resume] path not found: {expanded}")

    def check_primary_strength(self):
        ps = self.config.get("primary_strength", "")
        if not ps or ps == "analytical skills":
            self.warnings.append("[primary_strength] is empty or still placeholder — set your #1 differentiator")
        evidence = self.config.get("primary_strength_evidence", "")
        if not evidence or "Describe the evidence" in str(evidence):
            self.warnings.append("[primary_strength_evidence] is placeholder — add concrete examples")

    # ── Run all checks ────────────────────────────────────────────

    def validate(self) -> bool:
        if not self.load():
            return False

        self.check_personal()
        self.check_education()
        self.check_skills()
        self.check_projects()
        self.check_visa()
        self.check_rubric()
        self.check_search()
        self.check_cover_letter()
        self.check_files()
        self.check_primary_strength()

        return len(self.errors) == 0

    def report(self):
        print("=" * 60)
        print("  Job Application Skills — Config Validation Report")
        print("=" * 60)
        print()

        if not self.errors and not self.warnings:
            print("  ✅ All checks passed! Config is ready to use.")
            print()
            return

        if self.errors:
            print(f"  ❌ {len(self.errors)} ERROR(S) — must fix before using skills:")
            print()
            for i, err in enumerate(self.errors, 1):
                print(f"    {i}. {err}")
            print()

        if self.warnings:
            print(f"  ⚠️  {len(self.warnings)} WARNING(S) — recommended to fix:")
            print()
            for i, warn in enumerate(self.warnings, 1):
                print(f"    {i}. {warn}")
            print()

        if self.errors:
            print("  ❌ RESULT: Config has errors. Fix them and re-run.")
        else:
            print("  ✅ RESULT: Config is usable (but check warnings above).")
        print()


def interactive_setup(output_path: str):
    """Walk the user through creating config.yml step by step."""
    print("=" * 60)
    print("  Job Application Skills — Interactive Setup")
    print("=" * 60)
    print()
    print("  I'll ask you a few questions to generate your config.yml.")
    print("  Press Enter to skip optional fields.\n")

    def ask(prompt, default=""):
        val = input(f"  {prompt}" + (f" [{default}]" if default else "") + ": ").strip()
        return val if val else default

    def ask_list(prompt):
        print(f"  {prompt}")
        print("  (enter one per line, empty line to finish)")
        items = []
        while True:
            item = input("    - ").strip()
            if not item:
                break
            items.append(item)
        return items

    # Personal
    print("── Personal Info ──")
    first = ask("First name")
    last = ask("Last name")
    preferred = ask("Preferred name (if different)", first)
    email = ask("Email")
    phone = ask("Phone number")
    country = ask("Country", "United States")

    # Education
    print("\n── Education ──")
    school = ask("School")
    degree = ask("Degree (e.g., Master's Degree, Bachelor's Degree)")
    discipline = ask("Major/Discipline")
    start_year = ask("Start year", "2024")
    end_year = ask("Expected graduation year", "2026")

    # Work
    print("\n── Work Experience ──")
    company = ask("Current company (or N/A)")
    title = ask("Current title (or N/A)")
    yoe = ask("Years of experience", "0")

    # Skills
    print("\n── Skills ──")
    strong = ask_list("Your strongest skills:")
    not_in = ask_list("Skills you do NOT have (auto-deduct when JD requires them):")

    # Projects
    print("\n── Key Projects (up to 3) ──")
    projects = []
    for i in range(1, 4):
        name = ask(f"Project {i} name (Enter to skip)")
        if not name:
            break
        summary = ask(f"  One-line summary")
        details = ask(f"  Key details/metrics")
        projects.append({"name": name, "summary": summary, "details": details})

    # Visa
    print("\n── Visa / Work Authorization ──")
    sponsor = ask("Need visa sponsorship? (yes/no)", "no").lower().startswith("y")
    permit = ask("Work permit type (e.g., OPT, H-1B, none)", "none") if sponsor else "none"

    # Location
    print("\n── Location ──")
    city = ask("Current city", "")
    cities = ask_list("Preferred work cities:")

    # Search
    print("\n── Job Search ──")
    job_type = ask("Job type (Internship / Full-time)", "Internship")
    roles = ask_list("Target role titles to search:")
    max_jobs = ask("Max jobs to score per run", "10")
    max_apply = ask("Max applications per run", "3")

    # Files
    print("\n── Files ──")
    resume = ask("Path to your resume PDF", "~/Desktop/resume.pdf")

    # Strength
    print("\n── Primary Strength ──")
    strength = ask("Your #1 differentiator (e.g., analytical skills)")
    evidence = ask("Evidence for it (one sentence)")

    # Build YAML
    proj_yaml = ""
    for p in projects:
        proj_yaml += f"""
  - name: "{p['name']}"
    summary: "{p['summary']}"
    details: "{p['details']}"
"""

    strong_yaml = "\n".join(f'    - "{s}"' for s in strong) if strong else '    - "Python"'
    not_yaml = "\n".join(f'    - "{s}"' for s in not_in) if not_in else ""
    cities_yaml = "\n".join(f'    - "{c}"' for c in cities) if cities else '    - "Remote"'
    roles_yaml = "\n".join(f'    - "{r}"' for r in roles) if roles else '    - "Intern"'

    config_content = f"""# Auto-generated by validate_config.py --setup
personal:
  first_name: "{first}"
  last_name: "{last}"
  preferred_name: "{preferred}"
  email: "{email}"
  phone: "{phone}"
  country: "{country}"

education:
  school: "{school}"
  degree: "{degree}"
  discipline: "{discipline}"
  start_year: {start_year}
  end_year: {end_year}

work:
  current_company: "{company}"
  current_title: "{title}"
  years_of_experience: {yoe}

skills:
  strong:
{strong_yaml}
  familiar: []
  not_in_stack:
{not_yaml if not_yaml else '    - "placeholder"'}

projects:{proj_yaml if proj_yaml else '''
  - name: "My Project"
    summary: "Update this"
    details: "Update this"
'''}
visa:
  authorized_to_work: true
  needs_sponsorship: {str(sponsor).lower()}
  work_permit_type: "{permit}"
  kill_on_no_sponsorship: {str(sponsor).lower()}

location:
  current_city: "{city}"
  preferred_cities:
{cities_yaml}
  willing_to_relocate: true

search:
  job_type: "{job_type}"
  target_roles:
{roles_yaml}
  freshness_days: 7
  max_jobs_per_run: {max_jobs}
  max_apply_per_run: {max_apply}
  platforms:
    handshake: true
    linkedin: true
    indeed: false
    glassdoor: false

rubric:
  freshness_weight: 0.20
  skill_match_weight: 0.35
  experience_match_weight: 0.20
  visa_weight: 0.25
  apply_threshold: 8.5
  ask_threshold: 7.5

cover_letter:
  must_write: true
  max_words: 330
  font: "Times-Roman"
  debate_rounds_max: 3
  score_threshold: 8

form_defaults:
  gender: "Prefer not to say"
  race_ethnicity: "Prefer not to say"
  veteran_status: "No"
  disability: "Prefer not to say"
  first_gen_college: "Ask me"
  how_heard: "Handshake"
  spoken_languages: []
  written_languages: []

files:
  resume: "{resume}"
  cover_letter_dir: "~/Desktop/"
  tracker_dir: "~/Desktop/"

domain_expertise: []

primary_strength: "{strength}"
primary_strength_evidence: "{evidence}"
"""

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(config_content)

    print(f"\n  ✅ Config saved to: {output_path}")
    print("  Run 'python validate_config.py' to check for issues.\n")


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))

    # Interactive setup mode
    if len(sys.argv) > 1 and sys.argv[1] == "--setup":
        output = os.path.join(script_dir, "config.yml")
        if len(sys.argv) > 2:
            output = sys.argv[2]
        interactive_setup(output)
        sys.exit(0)

    # Normal validation mode
    if len(sys.argv) > 1:
        config_path = sys.argv[1]
    else:
        config_path = os.path.join(script_dir, "config.yml")

    validator = ConfigValidator(config_path)
    is_valid = validator.validate()
    validator.report()
    sys.exit(0 if is_valid else 1)


if __name__ == "__main__":
    main()
