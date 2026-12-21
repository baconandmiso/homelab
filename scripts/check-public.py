#!/usr/bin/env python3
"""公開リポジトリの Git index に対する補助的な検査。"""
import re
import subprocess
import sys
from pathlib import PurePosixPath

PRIVATE_DIRS = {"private", "local", "secrets", "backups", "data"}
PRIVATE_NAMES = re.compile(
    r"^(?:\.env(?:\..*)?|kubeconfig(?:\..*)?|k3s\.yaml|"
    r"id_(?:rsa|ed25519).*|age(?:\.key|-keys\.txt)|"
    r"credentials\.json|secrets?\.ya?ml|vault-password.*)$", re.I
)
PRIVATE_EXT = re.compile(
    r"(?:\.(?:pem|key|p12|pfx|kubeconfig|tfvars|tfvars\.json|tfstate(?:\..*)?|log|bak)|"
    r"\.(?:local|private)(?:\..*)?)$", re.I
)
SECRET_KIND = re.compile(
    r"""(?m)^\s*kind\s*:\s*['"]?Secret['"]?\s*(?:#.*)?$"""
)

def forbidden_path(path):
    p = PurePosixPath(path)
    if any(part.lower() in PRIVATE_DIRS for part in p.parts[:-1]):
        return True
    if p.name == ".env.example":
        return False
    return bool(PRIVATE_NAMES.search(p.name) or PRIVATE_EXT.search(p.name))

def git(*args):
    return subprocess.check_output(["git", *args])

def main():
    try:
        root = git("rev-parse", "--show-toplevel").decode().strip()
        paths = git("-C", root, "ls-files", "-z").decode().split("\0")
        violations = []
        for path in filter(None, paths):
            if forbidden_path(path):
                violations.append((path, "公開禁止ファイル名"))
                continue
            if PurePosixPath(path).suffix.lower() in {".yml", ".yaml"}:
                raw = git("-C", root, "show", f":{path}")
                if SECRET_KIND.search(raw.decode("utf-8")):
                    violations.append((path, "Kubernetes Secret を公開側に配置しない"))
        for path, reason in violations:
            print(f"{path!r}: {reason}", file=sys.stderr)
        if violations:
            return 1
        print("公開ファイル名・Secret 補助検査: OK")
        return 0
    except (subprocess.CalledProcessError, UnicodeError, OSError) as exc:
        print(f"検査を完了できません: {type(exc).__name__}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    sys.exit(main())
