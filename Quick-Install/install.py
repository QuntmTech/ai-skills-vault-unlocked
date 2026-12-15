#!/usr/bin/env python3
"""Install only the reviewed selection. No network, dependency installation or skill execution."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
TARGETS = {"codex": ".agents/skills", "claude": ".claude/skills"}
PREVIOUS_UI = "c0a525deaba85db646534d91a22440e27f8917d5aafe427328dda3ba13856c7c"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def fingerprint(directory):
    result = {}
    for f in directory.rglob("*"):
        if f.is_symlink() or not (f.is_dir() or f.is_file()):
            raise ValueError(f"Unsupported local item: {f}")
        if f.is_file():
            result[f.relative_to(directory).as_posix()] = sha(f.read_bytes())
    return result


def unpack(payload, item, host):
    name = item["name"]
    if sha(payload) != item["sha256"] or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
        raise ValueError(f"Invalid package: {name}")
    files = {}
    seen = set()
    with zipfile.ZipFile(io.BytesIO(payload)) as z:
        if sum(m.file_size for m in z.infolist()) > 50_000_000:
            raise ValueError(f"Oversized archive: {name}")
        for member in z.infolist():
            path = PurePosixPath(member.filename)
            if (path.is_absolute() or len(path.parts) < 2 or path.parts[0] != name
                    or ".." in path.parts or "\\" in member.filename
                    or stat.S_ISLNK(member.external_attr >> 16)
                    or member.filename.casefold() in seen or member.is_dir()):
                raise ValueError(f"Unsafe archive member: {member.filename}")
            seen.add(member.filename.casefold())
            rel = path.relative_to(name).as_posix()
            if rel.startswith("original/") or rel == "UPSTREAM-SKILL.md":
                continue  # historical sources are retained in the vault
            files[rel] = z.read(member)
    if not files["SKILL.md"].startswith(f"---\nname: {name}\n".encode()):
        raise ValueError(f"Unexpected entrypoint: {name}")
    if item["manual"]:
        if host == "claude":
            files["SKILL.md"] = files["SKILL.md"].replace(
                b"---\n", b"---\ndisable-model-invocation: true\n", 1)
        else:
            policy = "agents/openai.yaml"
            if policy not in files:
                files[policy] = b"policy:\n  allow_implicit_invocation: false\n"
    return files


def sync(item, files, host, args):
    name = item["name"]
    home = Path.home()
    root = home / TARGETS[host]
    state = home / ".local/state/ai-skills-vault" / host
    dst, receipt = root / name, state / (name + ".json")
    for path in [root, state, receipt, dst]:
        if path.is_symlink() or not path.resolve().is_relative_to(home.resolve()):
            return "skip link"
    existed = dst.exists()
    if existed:
        if not dst.is_dir():
            return "skip file"
        current = fingerprint(dst)
        if current == {k: sha(b) for k, b in files.items()}:
            return "current"
        managed = receipt.exists() and json.loads(receipt.read_text()) == current
        prior_ui = (name == "vault-ui-ux-pro-max" and args.upgrade_ui
                    and current.get("SKILL.md") == PREVIOUS_UI)
        if not (managed or prior_ui):
            return "skip existing or edited"
    if args.preview:
        return "would update" if existed else "would install"
    root.mkdir(parents=True, exist_ok=True)
    state.mkdir(parents=True, exist_ok=True, mode=0o700)
    with tempfile.TemporaryDirectory(dir=root.parent, prefix=".vault-stage-") as tmp:
        stage = Path(tmp) / name
        for relative, data in files.items():
            f = stage / relative
            f.parent.mkdir(parents=True, exist_ok=True)
            with f.open("xb") as stream:
                stream.write(data)
            if f.suffix == ".sh":
                f.chmod(0o700)
        record = json.dumps(fingerprint(stage), sort_keys=True)
        if existed:
            backup = Path(tempfile.mkdtemp(prefix="backup-", dir=state)) / name
            dst.rename(backup)
            print(f"Backup: {backup}")
        try:
            stage.rename(dst)
        except Exception:
            if existed and not dst.exists():
                backup.rename(dst)
            raise
        with tempfile.NamedTemporaryFile(mode="w", dir=state, delete=False) as out:
            out.write(record)
        os.replace(out.name, receipt)
    return "updated" if existed else "installed"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=["both", *TARGETS])
    parser.add_argument("--preview", action="store_true", help="Show the plan without writing")
    parser.add_argument("--upgrade-ui", action="store_true", help="Back up and upgrade the recognized September vault UI package")
    parser.add_argument("--group", action="append", help="Group number, e.g. 01. Repeat to combine groups.")
    parser.add_argument("--only", nargs="+", help="One or more exact skill names")
    args = parser.parse_args()
    items = json.loads((HERE / "index.json").read_text())
    groups = set(args.group or [])
    names = set(args.only or [])
    if groups - {i["folder"][:2] for i in items} or names - {i["name"] for i in items}:
        parser.error("Unknown group or skill. See CATALOG.md.")
    selected = [i for i in items if (not groups or i["folder"][:2] in groups)
                and (not names or i["name"] in names)]
    if not selected:
        parser.error("No matching skills")
    plans = []
    with zipfile.ZipFile(HERE / "Skill-Pack.zip") as bundle:
        for item in selected:
            payload = bundle.read("Upload/" + item["folder"] + "/" + item["name"] + ".zip")
            for host in TARGETS if args.target == "both" else [args.target]:
                plans.append((item, unpack(payload, item, host), host))
    counts = {}
    for item, files, host in plans:
        status = sync(item, files, host, args)
        print(f"{host:7} {status:24} {item['name']}")
        counts[status] = counts.get(status, 0) + 1
    print(counts)


if __name__ == "__main__":
    main()
