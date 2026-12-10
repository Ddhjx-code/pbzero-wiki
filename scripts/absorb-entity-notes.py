#!/usr/bin/env python3
"""Push the per-entity notes that only existed on the retired pages back into
the hubs that replace them.

- /boss-list gets one tactical rule per boss, grouped by region.
- /weapons gets a property/role column that the 42 weapon pages used to carry.

Both are generated from src/data/entities/*.json so the hubs cannot drift from
the data. Idempotent: re-running replaces the section instead of appending.
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = os.path.join(ROOT, "src/data/pages")
ENTS = os.path.join(ROOT, "src/data/entities")

ACT_ORDER = [
    "Prologue & Weeping Creek Valley",
    "Crimson Manor & Crimson Forest",
    "Village of Lu",
    "Pangzhen",
    "Mandate Encampment",
    "Meigu Lake",
    "Mountain of Imprisonment",
    "Mirage Estate",
    "Mount Soulrend & endgame",
]


def load(name):
    return json.load(open(os.path.join(ENTS, f"{name}.json"), encoding="utf-8"))


def put_section(page, section, after_id=None):
    page["sections"] = [s for s in page["sections"] if s["id"] != section["id"]]
    if after_id is None:
        page["sections"].append(section)
        return
    idx = next(i for i, s in enumerate(page["sections"]) if s["id"] == after_id)
    page["sections"].insert(idx + 1, section)


def save(slug, page):
    path = os.path.join(PAGES, f"{slug}.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(page, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


# ---------------------------------------------------------------- boss list
bosses = load("bosses")
blocks = []
for act in ACT_ORDER:
    group = [b for b in bosses if b["act"] == act]
    rows = []
    for b in group:
        note = " ".join(b.get("tips") or [])
        name = b["name"]
        rows.append(f"<li><strong>{name}</strong> - {note}</li>" if note else f"<li><strong>{name}</strong></li>")
    blocks.append(f"<h3>{act}</h3><ul>{''.join(rows)}</ul>")

boss_list = json.load(open(os.path.join(PAGES, "boss-list.json"), encoding="utf-8"))
tip_section = {
    "id": "one-rule-per-boss",
    "title": "One Rule That Works, Boss by Boss",
    "content": (
        "<p>Each fight below is summarised in the one habit that decides it, in the order you meet them. "
        "Where a boss has no published note, nothing is written rather than guessed. The longer write-ups for "
        "the hardest fights are on the <a href=\"/boss-guide\">boss guide</a>.</p>"
        + "".join(blocks)
    ),
}
put_section(boss_list, tip_section, after_id="mount-soulrend-endgame")
boss_list["lastUpdated"] = "2026-12-09"
save("boss-list", boss_list)

# ------------------------------------------------------------------ weapons
weapons = load("weapons")
BOILER = re.compile(r"^.*?weapon set\.\s*", re.S)
rows = []
for w in weapons:
    note = BOILER.sub("", w.get("summary", "")).strip()
    prop = w.get("property") or ""
    klass = w["category"]
    if klass.lower().startswith("not stated"):
        klass = "&mdash;"
    cells = f"<td><strong>{w['name']}</strong></td><td>{klass}</td>"
    cells += f"<td>{prop}</td>" if prop else "<td>&mdash;</td>"
    cells += f"<td>{note}</td>"
    rows.append(f"<tr>{cells}</tr>")

wpage = json.load(open(os.path.join(PAGES, "weapons.json"), encoding="utf-8"))
prop_section = {
    "id": "what-each-weapon-does",
    "title": "What Each Weapon Actually Does",
    "content": (
        "<p>The table above answers where a weapon comes from. This one answers why you would carry it: the "
        "printed property where the game states one, and the role the weapon plays in a loadout. Slot matters "
        "more than damage here, because two primaries and two Phantom Edges can be carried at once and "
        "switching between them refills stamina.</p>"
        "<table><thead><tr><th>Weapon</th><th>Class</th><th>Property</th><th>Why it is in the list</th></tr></thead>"
        f"<tbody>{''.join(rows)}</tbody></table>"
        "<p>An em dash in the property column means no property is printed for that weapon in the sources "
        "checked, not that it has none in play. Acquisition points are the same as the table above and are "
        "cross-referenced on <a href=\"/boss-drops\">boss drops</a>.</p>"
    ),
}
put_section(wpage, prop_section, after_id="every-weapon-and-where-to-find-it")
wpage["lastUpdated"] = "2026-12-09"
save("weapons", wpage)

for slug, page in (("boss-list", boss_list), ("weapons", wpage)):
    words = sum(len(re.findall(r"[A-Za-z']+", s["content"])) for s in page["sections"])
    print(f"{slug}: {len(page['sections'])} 节 / 约 {words} 词")
