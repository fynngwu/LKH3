"""Regenerate the file-keyed research dependency inventory, without tour tools.

Read declared Dependencies metadata and sections, not guesses from narrative.
The inventory never promotes a record. Historical filename collisions remain
explicit, and dependencies on drafts are output as missing.

Usage: python3 research/registry/rebuild_graph.py > research/registry/graph.md
"""

import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIRS = ("definitions", "lemmas", "theorems", "conjectures", "counterexamples",
        "empirical-findings", "derivations", "open-problems", "algorithms", "audits")
ID = r"(?:ALG|AUD|DR|[DCLTEXO])-[A-Z]+\d*-(?:\d{3}[a-z]?)"
FIELDS = re.compile(r"^- \*\*(?:Dependencies|Status):\*\*.*(?:\n[ \t].*)*", re.M)
SECTION = re.compile(r"^## Dependencies\s*\n(.*?)(?=^## |\Z)", re.S | re.M)
RECORD = re.compile(f"^({ID})(?:-|$)")
MENTION = re.compile(rf"(?<![\w*-]){ID}(?!\w)")
SERIES = re.compile(rf"({ID})((?:/[0-9]{{3}}[a-z]?)+)")
HEADING = re.compile(r"^# (.*)$", re.M)
RELATIVE_LINK = re.compile(r"\]\(([^)\s]+)\)")


def code(ident: str) -> str:
    return f"`{ident}`"


def main() -> None:
    records = []
    by_id = defaultdict(list)
    by_path = {}
    for directory in DIRS:
        for file in sorted((ROOT / directory).glob("*.md")):
            match = RECORD.match(file.stem)
            if match is None:
                continue
            ident = match.group(1)
            text = file.read_text(encoding="utf-8")
            heading = HEADING.search(text)
            title = heading.group(1).split(" — ", 1)[-1] if heading else file.stem
            fields = FIELDS.findall(text)
            dependencies = "\n".join(s for s in fields if "**Dependencies:**" in s)
            section = SECTION.search(text)
            if section:
                dependencies += "\n" + section.group(1)
            status = next((s.split("**Status:**", 1)[1].splitlines()[0].strip()
                           for s in fields if "**Status:**" in s), "no standard field")
            status = status.replace("|", "\\|")
            if len(status) > 120:
                status = status[:117] + "…"
            entry = (ident, file, title, status, dependencies)
            records.append(entry)
            by_id[ident].append(file)
            by_path[file] = ident

    print("# Knowledge dependency graph — Round 3 archive\n")
    print("Generated from filename IDs and declared Dependencies for "
          f"{len(records)} files (including formal audits and historical plans). "
          "This is a navigation aid, not a proof or a claim that each declared edge is valid. "
          "See the [registry](../registry.md) and [current audit ledger]"
          "(../INDEX-ROUND3.md#independent-review) before using an old result.\n")
    print("Rebuild with `python3 research/registry/rebuild_graph.py` (redirect stdout). "
          "`?` marks a missing/draft ID; `†` marks a legacy collision if no explicit "
          "file link disambiguates it. External sources and prose-only dependencies "
          "remain in the records. The status column records only the first metadata line.\n")
    print("| Record | Title | Status as recorded | Declared internal dependencies |")
    print("|---|---|---|---|")
    for ident, file, title, status, deps in records:
        title = title.replace("|", "\\|")
        label = file.stem if len(by_id[ident]) > 1 else ident
        path = "../" + file.relative_to(ROOT).as_posix()
        refs = []
        explicit = defaultdict(set)
        for link in RELATIVE_LINK.findall(deps):
            if "://" in link or link.startswith("#"):
                continue
            target = (file.parent / link.split("#", 1)[0]).resolve()
            if target in by_path and target != file:
                explicit[by_path[target]].add(target)
        mentions = set(MENTION.findall(deps)) | set(explicit)
        for first, suffixes in SERIES.findall(deps):
            mentions.update(first.rsplit("-", 1)[0] + "-" + s for s in suffixes[1:].split("/"))
        mentions.discard(ident)
        for dep in sorted(mentions):
            choices = explicit.get(dep) or by_id.get(dep)
            if not choices:
                refs.append(code(dep) + "?")
            elif len(choices) > 1:
                refs.append(code(dep) + "†")
            else:
                dest = next(iter(choices)).relative_to(ROOT).as_posix()
                refs.append(f"[{dep}](../{dest})")
        print(f"| [{label}]({path}) | {title} | {status} | {', '.join(refs) or '—'} |")


if __name__ == "__main__":
    main()
