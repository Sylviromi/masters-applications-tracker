#!/usr/bin/env python3
"""Parse application-deadlines-winter-2027.md into data.json for the tracker app.

Uses the winter-only file, not application-deadlines-2027.md (all intakes).
The all-intake file picks each university's single *nearest* deadline across
both intakes, which for some universities (e.g. TU Munich) is a summer-only
programme even though the university also runs real winter-intake
programmes — so text-filtering "Summer semester" out of that file silently
drops universities that do have a winter option. The winter file is
pre-vetted per university for genuine winter availability and explicitly
distinguishes "summer-only, drop" from "winter intake exists, just no
parseable date" in its own text, which this parser reads rather than
re-deriving.
"""
import json
import re
from pathlib import Path

SRC = Path("/mnt/Projects/masters-germany/application-deadlines-winter-2027.md")
OUT = Path(__file__).parent / "data.json"

MONTHS = {m: i for i, m in enumerate(
    "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), 1)}

SECTION_RE = re.compile(r"^## \d+\. (Engineering.*|Social Sciences)$")
NO_DEADLINE_HEADER_RE = re.compile(r"^### No winter-semester deadline found$")
ROW_RE = re.compile(
    r"^\|\s*\d+\s*\|\s*\*\*(\d{1,2}) (\w{3}) (\d{4})\*\*\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|"
    r"\s*(.+?)\s*\|\s*(.+?)\s*\|\s*\[Requirements\]\((.+?)\)\s*\|$"
)
NO_DEADLINE_ROW_RE = re.compile(
    r"^\|\s*\d+\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*\[Requirements\]\((.+?)\)\s*\|$"
)

# Universities confirmed present in DAAD's live "international programmes" search
# (api/solr/en/search.json) with a genuine winter intake, that are absent from
# both local DAAD scrapes in masters-germany/ entirely (not just filtered out).
# Each deadline cross-checked against the programme's own DAAD detail page.
# Checked 2026-12-04.
MANUAL_ADDITIONS = [
    {
        "category": "engineering", "university": "Esslingen University of Applied Sciences",
        "deadline": "2027-03-31", "programme": "Automotive Systems",
        "window": "", "notes": "All countries",
        "requirements_url": "https://www2.daad.de/deutschland/studienangebote/international-programmes/en/detail/5423/#registration",
    },
    {
        "category": "engineering", "university": "FH Münster University of Applied Sciences",
        "deadline": None, "programme": "Master in Chemical Engineering (MSc)",
        "window": "", "notes": "This programme has no deadline.",
        "requirements_url": "https://www2.daad.de/deutschland/studienangebote/international-programmes/en/detail/3969/#registration",
    },
    {
        "category": "engineering", "university": "Flensburg University of Applied Sciences",
        "deadline": "2027-07-01", "programme": "Wind Energy Engineering",
        "window": "", "notes": "All countries",
        "requirements_url": "https://www2.daad.de/deutschland/studienangebote/international-programmes/en/detail/11121/#registration",
    },
    {
        "category": "engineering", "university": "Harz University of Applied Sciences",
        "deadline": "2027-12-15", "programme": "Technology and Innovation Management",
        "window": "", "notes": "All countries",
        "requirements_url": "https://www2.daad.de/deutschland/studienangebote/international-programmes/en/detail/9682/#registration",
    },
    {
        "category": "engineering",
        "university": "Hochschule Wismar - University of Applied Sciences, Technology, Business and Design",
        "deadline": "2027-07-15", "programme": "Master Marine Engineering (Double Degree)",
        "window": "", "notes": "All countries",
        "requirements_url": "https://www2.daad.de/deutschland/studienangebote/international-programmes/en/detail/6336/#registration",
    },
    {
        "category": "engineering", "university": "Landshut University of Applied Sciences",
        "deadline": "2027-07-15", "programme": "Process Management and Resource Efficiency",
        "window": "", "notes": "All countries",
        "requirements_url": "https://www2.daad.de/deutschland/studienangebote/international-programmes/en/detail/11139/#registration",
    },
    {
        "category": "engineering", "university": "Merseburg University of Applied Sciences",
        "deadline": "2027-06-15", "programme": "Master of Science in Polymer Materials Science",
        "window": "", "notes": "All countries",
        "requirements_url": "https://www2.daad.de/deutschland/studienangebote/international-programmes/en/detail/11196/#registration",
    },
    {
        "category": "engineering",
        "university": "Ostfalia University of Applied Sciences - Hochschule Braunschweig/Wolfenbüttel",
        "deadline": "2027-05-15", "programme": "Automotive Service Technology and Processes (ASTP)",
        "window": "", "notes": "Official deadline 15 May, later applications may be accepted on remaining capacity",
        "requirements_url": "https://www2.daad.de/deutschland/studienangebote/international-programmes/en/detail/9187/#registration",
    },
    {
        "category": "engineering", "university": "Technical University of Applied Sciences Wildau",
        "deadline": "2027-06-15", "programme": "Photonics",
        "window": "", "notes": "All countries",
        "requirements_url": "https://www2.daad.de/deutschland/studienangebote/international-programmes/en/detail/10598/#registration",
    },
    {
        "category": "engineering",
        "university": "Technical University of Applied Sciences Würzburg-Schweinfurt (THWS)",
        "deadline": "2027-06-15", "programme": "MEng in Business Engineering",
        "window": "", "notes": "All countries",
        "requirements_url": "https://www2.daad.de/deutschland/studienangebote/international-programmes/en/detail/8604/#registration",
    },
    {
        "category": "engineering", "university": "Technische Universität Berlin",
        "deadline": "2027-05-15", "programme": "Process Energy and Environmental Systems Engineering (PEESE)",
        "window": "", "notes": "All countries, via uni-assist",
        "requirements_url": "https://www2.daad.de/deutschland/studienangebote/international-programmes/en/detail/9788/#registration",
    },
]


def parse():
    text = SRC.read_text()
    category = None
    mode = "dated"
    rows = []
    seen = set()
    for line in text.splitlines():
        sec = SECTION_RE.match(line)
        if sec:
            category = "engineering" if sec.group(1).startswith("Engineering") else "social"
            mode = "dated"
            continue
        if NO_DEADLINE_HEADER_RE.match(line):
            mode = "no_deadline"
            continue
        if category is None:
            continue

        if mode == "dated":
            m = ROW_RE.match(line)
            if not m:
                continue
            day, mon, year, university, programme, window, notes, url = m.groups()
            row = {
                "id": f"{category}:{university}",
                "category": category,
                "deadline": f"{year}-{MONTHS[mon]:02d}-{int(day):02d}",
                "university": university,
                "programme": programme,
                "window": window,
                "notes": notes.replace(" · ", ", "),
                "requirements_url": url,
            }
        else:
            m = NO_DEADLINE_ROW_RE.match(line)
            if not m:
                continue
            university, programme, reason, url = m.groups()
            if "Summer-only" in reason:
                continue  # user only applies for winter semester intakes
            row = {
                "id": f"{category}:{university}",
                "category": category,
                "deadline": None,
                "university": university,
                "programme": programme,
                "window": "",
                "notes": reason,
                "requirements_url": url,
            }

        key = row["id"]
        assert key not in seen, f"duplicate university in same category: {key}"
        seen.add(key)
        rows.append(row)

    for extra in MANUAL_ADDITIONS:
        row = {"id": f"{extra['category']}:{extra['university']}", **extra}
        assert row["id"] not in seen, f"manual addition duplicates existing row: {row['id']}"
        seen.add(row["id"])
        rows.append(row)

    return rows


if __name__ == "__main__":
    rows = parse()
    assert len(rows) >= 150, f"expected >150 rows, got {len(rows)}"
    no_deadline = sum(1 for r in rows if r["deadline"] is None)
    assert no_deadline == 17 + sum(1 for e in MANUAL_ADDITIONS if e["deadline"] is None), \
        f"unexpected rolling row count: {no_deadline}"
    OUT.write_text(json.dumps(rows, indent=2, ensure_ascii=False))
    eng = sum(1 for r in rows if r["category"] == "engineering")
    soc = sum(1 for r in rows if r["category"] == "social")
    print(f"wrote {len(rows)} rows ({eng} engineering, {soc} social, {no_deadline} rolling) to {OUT}")
