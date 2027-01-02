"""Copy files in shared/ into the skills that use them, so each skill still installs alone.

python3 scripts/sync_shared.py          write the copies
python3 scripts/sync_shared.py --check  report copies that differ, change nothing
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def copies():
    manifest = json.loads((ROOT / "shared/manifest.json").read_text(encoding="utf-8"))
    for source, rule in manifest.items():
        for skill in rule["skills"]:
            yield ROOT / source, ROOT / "skills" / skill / rule["to"]


def stale():
    """Return (source, target) pairs whose target is missing or differs."""
    return [(s, t) for s, t in copies() if not t.is_file() or t.read_bytes() != s.read_bytes()]


def main():
    pairs = stale()
    if "--check" in sys.argv[1:]:
        for source, target in pairs:
            print(f"{target.relative_to(ROOT)}: differs from {source.relative_to(ROOT)}", file=sys.stderr)
        return bool(pairs)
    for source, target in pairs:
        skill = ROOT / "skills" / target.relative_to(ROOT / "skills").parts[0]
        if not skill.is_dir():
            raise SystemExit(f"shared/manifest.json names a missing skill: {skill.name}")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(source.read_bytes())
        print(f"updated {target.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
