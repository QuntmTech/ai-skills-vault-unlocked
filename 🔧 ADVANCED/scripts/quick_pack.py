"""Build one conflict-free set from canonical packages. No fetched code is executed."""
import hashlib
import io
import json
from pathlib import Path
from urllib.parse import quote
import zipfile

BASE = "https://github.com/QuntmTech/ai-skills-vault-unlocked"


def quick_outputs(root, primary):
    folder = root / "Quick-Install"
    imports = json.loads((root / "🔧 ADVANCED/metadata/community-imports.json").read_text())["entries"]
    wanted = {key: value for key, value in imports.items() if value.get("upload_group")}
    by_path = {row["path"]: row for row in primary}
    records = []
    contents = {}
    catalog = ["# Individual skill downloads", "",
               "Download a ZIP and leave it zipped for Claude. The source link identifies the pinned project. "
               "For the five independent guides it points to the related tool, whose software is separate.", "",
               "[All individual uploads in one download](https://raw.githubusercontent.com/QuntmTech/ai-skills-vault-unlocked/main/Quick-Install/Skill-Pack.zip) · [Install and update](README.md)", ""]
    for path, meta in sorted(wanted.items(), key=lambda x: (x[1]["upload_group"], x[0])):
        row = by_path[path]
        name = row["_internal_name"]
        group = meta["upload_group"]
        payload = (root / row["zip"]).read_bytes()
        with zipfile.ZipFile(io.BytesIO(payload)) as inner:
            text = inner.read(name + "/SKILL.md")
        contents[f"Upload/{group}/{name}.zip"] = payload
        contents[f"Text/{group}/{name}.md"] = text
        kind = "Independent guide" if meta["license"] == "Original vault guide" else "Adapted skill"
        if not records or records[-1]["folder"] != group:
            catalog.extend(["## " + group, ""])
        note = meta["setup_notes"][0]
        url = meta["repository"] + "/tree/" + meta["commit"]
        download = BASE + "/raw/refs/heads/main/" + quote(row["zip"])
        mode = " · Request explicitly" if meta["manual_only"] else ""
        catalog.extend([f"- **[{name}.zip]({download})** · [{kind}]({url}){mode}", "  " + note, ""])
        records.append(dict(name=name, folder=group, manual=meta["manual_only"], kind=kind,
                            source=url, sha256=hashlib.sha256(payload).hexdigest()))
    assert len(records) == len({r["name"] for r in records}) == len(wanted)
    contents["START HERE.md"] = (folder / "README.md").read_bytes()
    contents["CATALOG.md"] = "\n".join(catalog).encode()
    contents["SHA256SUMS.txt"] = "".join(
        f"{r['sha256']}  Upload/{r['folder']}/{r['name']}.zip\n" for r in records).encode()
    return {
        folder / "Skill-Pack.zip": bundle_bytes(contents),
        folder / "index.json": (json.dumps(records, ensure_ascii=False, indent=2) + "\n").encode(),
        folder / "CATALOG.md": "\n".join(catalog).encode(),
        **copywriting_outputs(folder, records, contents),
    }


def copywriting_outputs(folder, records, contents):
    """A focused download with a ZIP-only selection folder and the same offline installer."""
    items = [r for r in records if r["folder"] == "13 Copywriting and CRO"]
    batch = folder.parent / "📤 UPLOAD BATCHES/✍️ Copywriting and CRO — 15 Skills"
    guide = (folder / "Copywriting-CRO.md").read_bytes()
    files = {"README.md": guide}
    for item in items:
        name = item["name"]
        files[f"Upload/{name}.zip"] = contents[f"Upload/{item['folder']}/{name}.zip"]
        files[f"Text/{name}.md"] = contents[f"Text/{item['folder']}/{name}.md"]
    generated = {batch / path: data for path, data in files.items()}
    installer = {
        f"Upload/{item['folder']}/{item['name']}.zip": files[f"Upload/{item['name']}.zip"]
        for item in items
    }
    files["Install/install.py"] = (folder / "install.py").read_bytes()
    files["Install/index.json"] = (json.dumps(items, ensure_ascii=False, indent=2) + "\n").encode()
    files["Install/Skill-Pack.zip"] = bundle_bytes(installer)
    generated[folder / "Copywriting-CRO.zip"] = bundle_bytes(
        {"Copywriting-CRO/" + path: data for path, data in files.items()}
    )
    return generated


def bundle_bytes(contents):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as bundle:
        for filename, data in sorted(contents.items()):
            info = zipfile.ZipInfo(filename, date_time=(2020, 1, 1, 0, 0, 0))
            info.external_attr = 0o100644 << 16
            bundle.writestr(info, data)
    return buffer.getvalue()
