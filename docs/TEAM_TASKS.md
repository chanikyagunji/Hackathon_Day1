# Team task split and Git workflow

Every member owns specific files. The check blocks any pull request that touches files owned by someone else.
Lead-only files: `.github/`, `tools/`, `.gitignore`.

| Member | Hackathon tasks | Files they own and push | Section 5 questions |
|---|---|---|---|
| **1 - Data cleaning** | Task 1 exploration, Task 2 cleaning | `scripts/00_generate_data.py, 01_profile.py, 02_clean.py, common.py`, `data/raw/`, `data/clean/`, `reports/data_profiling_report.md`, `requirements.txt` | Q1, 2, 12, 13, 22, 24 -> `docs/answers/Member1_Data_Cleaning.md` |
| **2 - Warehouse design and load** | Task 3 star schema, Task 4 database + loading | `sql/01_create_schema.sql` (+ sqlite test file), `scripts/03_load_dwh.py`, `scripts/07_diagrams.py`, both diagram PNGs in `docs/` | Q3, 4, 5, 6, 14, 21, 23 -> `docs/answers/Member2_Warehouse_Design_Load.md` |
| **3 - SQL and validation** | Task 5 SQL analysis, Task 6 validation | `sql/02_business_analysis.sql`, `sql/03_validation_queries.sql`, `scripts/04_run_sql.py`, `scripts/05_validate.py`, `reports/query_results/`, `reports/sql_results.xlsx`, `reports/data_quality_report.md` | Q8, 9, 11, 15, 18, 20 -> `docs/answers/Member3_SQL_Validation.md` |
| **4 - Dashboard and documentation** | Task 7 dashboard, project documentation, screenshots, demo | `scripts/06_dashboard.py`, `reports/Retail_Sales_Dashboard.xlsx`, `reports/dashboard_preview.png`, `docs/PowerBI_Guide.md`, `README.md`, `run_all.bat/.sh`, `docs/TEAM_TASKS.md` | Q7, 10, 16, 17, 19, 25 -> `docs/answers/Member4_Reporting_Ops.md` |

Dependency order: 1 (clean data) -> 2 (load) -> 3 (queries/validation) -> 4 (dashboard). Members 2-4 can start by reading and testing the existing files, then regenerate their outputs after Member 1 pushes the real data.

---
## LEAD: one-time setup (the repo owner)
1. Put the project into the repo and push to `main`: `git init`, `git add -A`, `git commit -m "Initial project"`, `git remote add origin <repo-url>`, `git push -u origin main`.
2. Edit `.github/ownership.json` and replace each `GITHUB_USERNAME_*` with the real GitHub usernames. Commit and push it.
3. Add the 4 members as collaborators (Settings -> Collaborators).
4. Settings -> Branches -> add a rule for `main`:
   - Require a pull request before merging
   - Require status checks to pass -> select **ownership** (appears after the first PR runs)
   - (Optional) Do not allow bypassing; require 1 approval
   On a private repo with a free plan, branch protection may be unavailable - then use a public repo, GitHub Pro/Team, or rely on the PR check + review manually.
5. Without branch protection, nothing on GitHub can stop a direct push to `main`; the PR check would only fail after the fact.

## EVERY MEMBER: workflow
```bash
git clone <repo-url> && cd <repo>
python tools/setup_member.py 2          # your member number - installs the local guard (once)
git checkout -b member2-load            # always work on your own branch
# ... edit/run only YOUR files ...
git add <your files>
git commit -m "Task 4: load dimensions and fact"
git push -u origin member2-load         # the pre-push hook blocks it if you touched others' files
```
Then open a Pull Request into `main` on GitHub. The **Check file ownership** action runs; when it is green the lead reviews and merges.
Before starting new work: `git checkout main && git pull`.

## Rules
- Do not edit someone else's file. If you need a change, tell the owner.
- If the check fails: `git restore --source=origin/main <file>` for each blocked file, commit, push again.
- `--no-verify` bypasses only the local hook; the GitHub check and branch protection still apply.
- Do not commit passwords. Set `MYSQL_PASSWORD` as an environment variable.
