"""Checks that a person only changed files assigned to them.
Usage (CI):    python tools/check_ownership.py --user <github-username> --base origin/main
Usage (local): python tools/check_ownership.py --member 2 --base origin/main
"""
import argparse, json, os, subprocess, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
cfg = json.load(open(os.path.join(ROOT, ".github", "ownership.json")))
ap = argparse.ArgumentParser(); ap.add_argument("--user"); ap.add_argument("--member"); ap.add_argument("--base", default="origin/main"); ap.add_argument("--head", default="HEAD")
a = ap.parse_args()

if a.user and a.user in cfg["admins"]: print(f"{a.user} is an admin - all paths allowed"); sys.exit(0)
member = a.member or next((k for k, v in cfg["members"].items() if v["github"].lower() == (a.user or "").lower()), None)
if member is None: print(f"ERROR: '{a.user}' is not listed in .github/ownership.json"); sys.exit(1)
allowed = cfg["members"][member]["paths"] + cfg.get("shared_everyone_may_edit", [])
ok = lambda f: any(f == p or (p.endswith("/") and f.startswith(p)) for p in allowed)
changed = subprocess.run(["git", "diff", "--name-only", f"{a.base}...{a.head}"], capture_output=True, text=True, cwd=ROOT, check=True).stdout.split()
bad = [f for f in changed if not ok(f)]
print(f"{cfg['members'][member]['name']}: {len(changed)} changed file(s)")
if bad:
    print("\nBLOCKED - these files are not assigned to you:"); [print("  -", f) for f in bad]
    print("\nUndo them (git restore --source=origin/main <file>) or ask the owner / lead."); sys.exit(1)
print("OK - only your assigned files were changed")
