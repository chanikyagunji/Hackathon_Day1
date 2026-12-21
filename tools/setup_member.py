"""Run once on each person's computer:  python tools/setup_member.py 2   (2 = your member number)
Installs a pre-push hook that stops you pushing files that are not yours."""
import os, shutil, stat, subprocess, sys
root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if len(sys.argv) != 2 or sys.argv[1] not in "1234": sys.exit("usage: python tools/setup_member.py <1|2|3|4>")
subprocess.run(["git", "config", "retail.member", sys.argv[1]], cwd=root, check=True)
dst = os.path.join(root, ".git", "hooks", "pre-push"); shutil.copy(os.path.join(root, "tools", "hooks", "pre-push"), dst)
os.chmod(dst, os.stat(dst).st_mode | stat.S_IEXEC)
print(f"Done. You are Member {sys.argv[1]}. Pushes that touch other people's files will be blocked.")
