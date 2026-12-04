#!/usr/bin/env python3
"""Parse application-deadlines-2027.md into data.json for the tracker app.

shortcut: only reads application-deadlines-2027.md (the all-deadlines view),
not application-deadlines-winter-2027.md, since the latter is a winter-only
subset of the same universities/deadlines. Re-run if the source file changes.
"""
import json
import re
from pathlib import Path

SRC = Path("/mnt/Projects/masters-germany/application-deadlines-2027.md")
OUT = Path(__file__).parent / "data.json"

MONTHS = {m: i for i, m in enumerate(
    "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), 1)}

SECTION_RE = re.compile(r"^## \d+\. (Engineering.*|Social Sciences)$")
ROW_RE = re.compile(
    r"^\|\s*\d+\s*\|\s*\*\*(\d{1,2}) (\w{3}) (\d{4})\*\*\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|"
    r"\s*(.+?)\s*\|\s*(.+?)\s*\|\s*\[Requirements\]\((.+?)\)\s*\|$"
)


def parse():
    text = SRC.read_text()
    category = None
    rows = []
    for line in text.splitlines():
        sec = SECTION_RE.match(line)
        if sec:
            category = "engineering" if sec.group(1).startswith("Engineering") else "social"
            continue
        m = ROW_RE.match(line)
        if not m or category is None:
            continue
        day, mon, year, university, programme, window, notes, url = m.groups()
        deadline = f"{year}-{MONTHS[mon]:02d}-{int(day):02d}"
        if "Summer semester" in notes:
            continue  # user only applies for winter semester intakes
        rows.append({
            "id": f"{category}:{university}",
            "category": category,
            "deadline": deadline,
            "university": university,
            "programme": programme,
            "window": window,
            "notes": notes.replace(" · ", ", "),
            "requirements_url": url,
        })
    return rows


if __name__ == "__main__":
    rows = parse()
    assert len(rows) >= 100, f"expected >100 non-summer rows, got {len(rows)}"
    OUT.write_text(json.dumps(rows, indent=2, ensure_ascii=False))
    eng = sum(1 for r in rows if r["category"] == "engineering")
    soc = sum(1 for r in rows if r["category"] == "social")
    print(f"wrote {len(rows)} rows ({eng} engineering, {soc} social) to {OUT}")
