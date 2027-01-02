"""Check skill metadata and guide coverage without running any skill."""

import json
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import unquote, urlsplit

import yaml

from sync_shared import stale

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")


def entries(node):
    """Catalog leaves are skill names, grouped by domain and role."""
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict) and node:
        for child in node.values():
            yield from entries(child)
    else:
        raise ValueError(f"Unexpected catalog entry: {node!r}")


def check_metadata(folder):
    name = folder.name
    text = (folder / "SKILL.md").read_text(encoding="utf-8")
    header = re.match(r"\A---\n(.*?)\n---(?:\n|$)", text, re.DOTALL)
    if not header:
        raise ValueError("missing SKILL.md front matter")
    meta = yaml.safe_load(header[1])
    if meta.get("name") != name or not meta.get("description", "").strip():
        yield f"{name}: check name and description in SKILL.md"

    card = folder / "agents/openai.yaml"
    ui = yaml.safe_load(card.read_text(encoding="utf-8"))["interface"]
    for key in ("display_name", "short_description", "default_prompt"):
        if not ui.get(key, "").strip():
            yield f"{name}: missing interface.{key}"
    if f"${name}" not in re.findall(r"\$[\w-]+", ui.get("default_prompt", "")):
        yield f"{name}: default_prompt must mention ${name}"


def check_guide(path, names):
    text = path.read_text(encoding="utf-8")
    anchors = set(re.findall(r'<a id="([^"]+)"', text))
    for title in re.findall(r"^## (.+)$", text, re.MULTILINE):
        anchors.add(title.lower().replace(" ", "-"))
    for _, url in LINK.findall(text):
        target = urlsplit(url)
        if target.scheme or target.netloc:
            continue
        if target.path and not (ROOT / unquote(target.path)).is_file():
            yield f"{path.name}: broken link {url}"
        if not target.path and target.fragment and unquote(target.fragment) not in anchors:
            yield f"{path.name}: broken section link {url}"

    if path.name == "README.md":
        linked = set(re.findall(r"\]\(skills/([^/]+)/SKILL\.md\)", text))
        for name in sorted(names - linked):
            yield f"README.md: missing {name}"
        return

    rows = Counter()
    for number, line in enumerate(text.splitlines(), 1):
        if not line.startswith("|") or "/SKILL.md)" not in line:
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        match = re.fullmatch(r"\[`\$([\w-]+)`\]\(skills/\1/SKILL\.md\)", cells[0])
        if not match or len(cells) != 3:
            yield f"{path.name}:{number}: check skill name, link and column count"
            continue
        rows[match[1]] += 1
        if not re.search(r"[\u4e00-\u9fff]", cells[1]) or not re.search(r"[a-zA-Z]", cells[2]):
            yield f"{path.name}:{number}: expected Chinese and English prompts"
    for name in sorted(names | rows.keys()):
        if rows[name] != 1 or name not in names:
            yield f"{path.name}: check {name} ({rows[name]} rows)"


def main():
    folders = {
        p.name: p for p in (ROOT / "skills").iterdir()
        if p.is_dir() and not p.name.startswith(".")
    }
    names = set(folders)
    catalog = Counter(entries(json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))))
    errors = []
    for name in sorted(names | catalog.keys()):
        if name not in names or catalog[name] != 1:
            errors.append(f"catalog.json: check {name} ({catalog[name]} entries)")
        if name in names:
            try:
                errors.extend(check_metadata(folders[name]))
            except (OSError, ValueError, KeyError, AttributeError, TypeError, yaml.YAMLError) as error:
                errors.append(f"{name}: {error}")
    for guide in ("README.md", "SKILLS.md"):
        errors.extend(check_guide(ROOT / guide, names))
    for source, target in stale():
        errors.append(f"{target.relative_to(ROOT)}: run scripts/sync_shared.py (source {source.relative_to(ROOT)})")
    for path in sorted((ROOT / "skills").glob("*/SKILL.md")):
        used = re.findall(r"\.(?:codex|claude|agents)/skills/([\w-]+)", path.read_text(encoding="utf-8"))
        if names.intersection(used):
            errors.append(f"{path.relative_to(ROOT)}: use a path relative to the skill folder")
    if errors:
        print(*errors, sep="\n", file=sys.stderr)
        return 1
    print(f"OK: {len(names)} skills, catalog, metadata, bilingual prompts and guide links")
    return 0


if __name__ == "__main__":
    sys.exit(main())
