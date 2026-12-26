# -*- coding: utf-8 -*-
"""发布脚本：在站点根目录（git 仓库）里提交并推送到 GitHub。
用法：
  python3 publish.py --root <站点根> -m "daily: 2026-12-27"   # add + commit + push
  python3 publish.py --root <站点根> --status                 # 查看状态
远端：git@github.com:nenghuadianyuan888/dianjie-nhpwr.git（SSH key ~/.ssh/id_ed25519_nhpwr）
"""
import os, sys, subprocess, argparse, datetime


def run(cmd, cwd, check=True):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if check and r.returncode != 0:
        print("FAILED:", " ".join(cmd), "\n", r.stdout[-2000:], r.stderr[-2000:])
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("-m", "--message", default="")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--no-push", action="store_true")
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    key = os.path.expanduser("~/.ssh/id_ed25519_nhpwr")
    env = os.environ.copy()
    if os.path.exists(key):
        env["GIT_SSH_COMMAND"] = "ssh -i %s -o IdentitiesOnly=yes -o StrictHostKeyChecking=accept-new" % key
    def g(args, check=True):
        r = subprocess.run(["git"] + args, cwd=root, capture_output=True, text=True, env=env)
        if check and r.returncode != 0:
            print("FAILED git", args, "\n", r.stdout[-1500:], r.stderr[-1500:])
        return r
    if a.status:
        print(g("status", ["-s", "--branch"], check=False).stdout[:3000])
        return 0
    g(["add", "-A"])
    st = g("status", ["--porcelain"]).stdout.strip()
    if st:
        msg = a.message or ("site update " + datetime.datetime.now().strftime("%Y-%m-%d %H:%M"))
        r = g(["commit", "-m", msg], check=False)
        print((r.stdout or r.stderr)[-300:])
    else:
        print("nothing to commit")
    if not a.no_push:
        r = g(["push", "origin", "HEAD"], check=False)
        print((r.stdout + r.stderr)[-500:])
        return r.returncode
    return 0


if __name__ == "__main__":
    sys.exit(main())