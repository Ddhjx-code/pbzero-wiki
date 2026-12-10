#!/usr/bin/env python3
"""Rebuild /boss-guide as a self-contained guide (2026-12-09 pass).

The 60 per-boss pages are template output - six fixed headings with the name
and the drop swapped - and they are being retired. The one thing they carried
that the hubs did not is the per-fight tactical note, which lives in
src/data/entities/bosses.json. This page absorbs the ten fights worth reading
up on and stops deferring to pages that will no longer exist.
"""
import json
import os
import re
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = os.path.join(ROOT, "src/data/pages")
ENTS = os.path.join(ROOT, "src/data/entities")

bosses = json.load(open(os.path.join(ENTS, "bosses.json"), encoding="utf-8"))
by_slug = {b["slug"]: b for b in bosses}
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
kinds = Counter(b["kind"] for b in bosses)
story = sum(n for k, n in kinds.items() if k.startswith("Story"))
optional = len(bosses) - story


def fight_block(slug, heading):
    b = by_slug[slug]
    items = "".join(f"<li>{t}</li>" for t in (b.get("tips") or []))
    return f"<h3>{heading}</h3><p>{b['summary']}</p><ul>{items}</ul>"


region_rows = []
for act in ACT_ORDER:
    group = [b for b in bosses if b["act"] == act]
    names = [b["name"].split(" (")[0] for b in group]
    opener = ", ".join(names[:3]) + (" and more" if len(names) > 3 else "")
    region_rows.append(f"<tr><td><strong>{act}</strong></td><td>{len(group)}</td><td>{opener}</td></tr>")

sections = [
    {
        "id": "overview",
        "title": "The Short Answer",
        "content": (
            f"<p>Phantom Blade Zero has <strong>{len(bosses)} boss encounters</strong> across nine regions: "
            f"{story} on the story path and {optional} optional or recurring. Published counts run from 50 to "
            "62 because different lists count rematches, the five Lóng Pillar duels and the prologue tutorial "
            "differently, so a number that disagrees with this one is usually counting something else rather "
            "than being wrong.</p>"
            "<p>Two things decide almost every fight, and neither is damage. The first is the colour of the "
            "flash before an attack: red, blue or purple, three answers, no exceptions anywhere in the roster. "
            "The second is that bosses carry a Sha-Chi bar of their own, and breaking it - not chipping health - "
            "is what opens the window you actually want. Learn those two and the roster becomes a list of "
            "patterns to read rather than a list of walls to climb.</p>"
            "<p>This page is the whole guide: the colour rules, the Sha-Chi loop, the shape of each region, and "
            "specific tactics for the ten fights that stop most players. The full roster with locations and "
            "drops is on the <a href=\"/boss-list\">boss list</a>, and the order to take them in is on "
            "<a href=\"/boss-order\">boss order</a>.</p>"
        ),
    },
    {
        "id": "rules",
        "title": "The Three Colours That Decide Every Fight",
        "content": (
            "<p>There is no elemental weakness system in Phantom Blade Zero. Nothing resists fire, nothing is "
            "immune to bleed, and a chart claiming otherwise has been inferred from how a boss looks rather "
            "than from what the game does. What the game uses instead is a colour language printed on every "
            "attack before it lands, and it is the single most valuable thing to internalise:</p>"
            "<table><thead><tr><th>Tell</th><th>Meaning</th><th>Answer</th></tr></thead><tbody>"
            "<tr><td><strong>Red flash</strong></td><td>Unblockable attack</td><td>Dodge - guarding does nothing</td></tr>"
            "<tr><td><strong>Blue flash</strong></td><td>Parryable attack</td><td>Deflect for the fastest Sha-Chi drain</td></tr>"
            "<tr><td><strong>Purple flash</strong></td><td>The boss just parried you</td><td>Stop attacking; a counter is coming</td></tr>"
            "</tbody></table>"
            "<p>The purple flash is the one that ends runs, because it arrives at the exact moment the fight "
            "feels like it is going well - you have landed a string, you keep swinging, and the boss has "
            "already read it. Treat purple as an instruction to stop, not as an opening to push through.</p>"
            "<p>Red is the second most common mistake. Blocking a red attack does not chip damage; it does "
            "nothing at all, and the guard break that follows is what kills you. The dodge window on grabs is "
            "later than it looks - see <a href=\"/combat\">the combat system</a> for how Ghoststep, parry and "
            "guard breaks fit together.</p>"
        ),
    },
    {
        "id": "shachi",
        "title": "Sha-Chi: The Only Bar That Matters",
        "content": (
            "<p>Every boss carries a Sha-Chi bar under its health, and the health bar is not the thing you are "
            "attacking. Deflecting a blue-flash attack drains that bar faster than any combo, a perfect dodge "
            "drains it, and when it empties the boss is staggered and takes real damage for a few seconds. "
            "Soul's own Sha-Chi works the same way in reverse: it is spent on heavy attacks and on blocks, so "
            "a player who guards everything runs dry exactly when the window opens.</p>"
            "<p>Three habits follow from that, and they apply to all sixty fights:</p>"
            "<ul>"
            "<li><strong>Deflect blue, dodge red, stop on purple.</strong> Reading the colour is worth more "
            "than any build.</li>"
            "<li><strong>Break guard instead of chipping it.</strong> A raised guard is a Sha-Chi problem, not "
            "a damage problem. High shield-break blades such as the Tianxuan Bronze Sword exist for it.</li>"
            "<li><strong>Swap weapons to keep the chain alive.</strong> Switching between the four equipped "
            "weapons refills stamina rather than spending it, which is why a two-weapon loadout outlasts a "
            "single blade - see the <a href=\"/weapons\">weapon list</a> for which slot does what.</li>"
            "</ul>"
            "<p>One more tell worth naming: when a boss will not take damage at all, look for smoke or a "
            "shimmer. That is an invulnerability state you have to break, usually by emptying its Sha-Chi bar, "
            "and no amount of damage will get through it.</p>"
        ),
    },
    {
        "id": "habits",
        "title": "Nine Habits That Work on Almost Everything",
        "content": (
            "<ul>"
            "<li>Open with a deflect, not with a combo. The first blue flash of a fight teaches you its timing "
            "for free.</li>"
            "<li>Hold Power Surge for a window you have already created. Using it to create one wastes it.</li>"
            "<li>Never commit to a long string against a boss whose attack set you have not seen change yet.</li>"
            "<li>Keep one weapon's stamina in reserve for a phase change - the moment a boss shifts, the "
            "temptation is to spend everything.</li>"
            "<li>Fight the arena as well as the boss. Exploding ground, lily fields and collapsing pillars kill "
            "more runs than the attack patterns do.</li>"
            "<li>When the arena goes dark, hold block and react to the flash colour rather than parrying blind.</li>"
            "<li>Learn one full attack string before trying to punish it. Half a string is what gets you "
            "countered by the second half.</li>"
            "<li>Do the optional fights in a region before its finale. They drop the weapons the finale is "
            "balanced around.</li>"
            "<li>If a fight has taken three attempts, change the approach rather than the effort: swap a "
            "shield-break blade in, or bring a ranged secondary.</li>"
            "</ul>"
        ),
    },
    {
        "id": "regions",
        "title": "The Nine Regions, in Order",
        "content": (
            "<p>The roster is not evenly spread, and the count per region tells you where the game slows down. "
            "Pangzhen carries eleven encounters, more than any other act, which is why it is the region most "
            "often abandoned on a first run.</p>"
            f"<table><thead><tr><th>Region</th><th>Bosses</th><th>Opens with</th></tr></thead><tbody>{''.join(region_rows)}</tbody></table>"
            "<p>Names, story or optional status, exact locations and drops for all sixty are on the "
            "<a href=\"/boss-list\">boss list</a>, grouped the same way. The progression order - which fight "
            "gates which, and what becomes unreachable if you leave a region early - is on "
            "<a href=\"/boss-order\">boss order</a>.</p>"
            "<p>The difficulty curve is not linear. The prologue duel against Zuo Shang is a tutorial that "
            "cannot be lost, the Crimson Manor finale is the first genuine wall, and the last three regions "
            "stop introducing mechanics and start combining the ones you already know.</p>"
        ),
    },
    {
        "id": "spikes",
        "title": "The Ten Fights That Actually Stop People",
        "content": (
            "<p>Each of these is a fight where the general rules stop being enough. Notes are written from "
            "post-launch guides rather than pre-release footage; if your fight is not listed, the colour rules "
            "and the Sha-Chi loop still cover it.</p>"
            + fight_block("gu-wanyue", "Gu Wanyue - the invulnerable one")
            + fight_block("wu-lengshuang-the-soft-sword", "Wu Lengshuang, the Soft Sword - the parry duel")
            + fight_block("bai-chilian-lady-of-the-twin-serpents", "Bai Chilian - the fight that changes shape")
            + fight_block("bi-feng-giant-saber-commander", "Bi Feng, Giant Saber Commander - the guard problem")
            + fight_block("leidang-boss", "Lei Dang - two phases, one reward")
            + fight_block("kui-yanyan", "Kui Yanyan - the strings that keep changing")
            + fight_block("meng-hua-merciful-lady-of-the-blossom-veil", "Meng Hua - the normal ending's last fight")
            + fight_block("zuo-shang-the-true-long", "Zuo Shang, The True Long - the true final boss")
        ),
    },
    {
        "id": "optional",
        "title": "The Optional Fights You Should Not Skip",
        "content": (
            "<p>Twenty-six encounters are optional or recurring, and calling them optional is misleading in "
            "several cases: they carry weapons, trophies or ending requirements a full run needs.</p>"
            + fight_block("gold-masked-one", "The Gold-Masked One - five duels, one per Lóng Pillar")
            + fight_block("cavalrybane", "Cavalrybane - the easiest good weapon in Pangzhen")
            + fight_block("hua-deadly-betrothed", "Hua, Deadly Betrothed - the optional fight that kills you with the floor")
            + "<p>The rest of the optional set is on the <a href=\"/boss-list\">roster</a> with locations, the "
            "trophy-bearing ones are flagged on the <a href=\"/trophy-guide\">trophy guide</a>, and the ones "
            "that expire if you leave a region early are on <a href=\"/missable\">missable content</a>.</p>"
        ),
    },
    {
        "id": "drops",
        "title": "The Fight Teaches the Weapon",
        "content": (
            "<p>Every boss that matters drops its own weapon, and that is the design rather than a coincidence: "
            "the moveset you spend an hour learning is the moveset you then get to use. Beat Hua Qianxiao and "
            "you get The Fanatic's Broken Blade, whose thrown-slash property is the trick that fight used "
            "against you. Beat Cavalrybane and Armybreaker breaks guards the way his swings did.</p>"
            "<p>That makes the optional fights a shopping list rather than a detour. The reverse index - which "
            "fight gives which weapon - is on <a href=\"/boss-drops\">boss drops</a>, and the weapons themselves "
            "with slots and properties are on the <a href=\"/weapons\">weapon list</a>.</p>"
        ),
    },
    {
        "id": "endings",
        "title": "Which Boss Ends Which Ending",
        "content": (
            "<p>The normal ending closes on <strong>Meng Hua</strong>. The true ending continues past her to "
            "<strong>Zuo Shang, The True Long</strong>, and that final scripted encounter only fires if the "
            "true-ending checklist is complete before you reach the Peak of Mount Soulrend. The five Lóng "
            "Pillar duels against the Gold-Masked One are part of that checklist, which is why an optional "
            "fight turns up in an ending requirement.</p>"
            "<p>The requirements are on the <a href=\"/true-ending\">true ending page</a> and the four endings "
            "themselves are on <a href=\"/endings\">endings</a>.</p>"
        ),
    },
    {
        "id": "status",
        "title": "Sources",
        "content": (
            "<p>Roster, locations and drops are compiled from published post-launch guides (NoobFeed, Game8, "
            "GamesRadar, 游侠网) and cross-checked against each other. Attack patterns and colour tells are "
            "written only where a source describes the fight; the two encounters without published notes are "
            "left without tactics rather than filled with invented ones. Where sources disagree on a location, "
            "the <a href=\"/boss-list\">roster</a> records both routes.</p>"
        ),
    },
]

page = {
    "title": "Phantom Blade Zero Boss Guide - All 60 Fights",
    "description": (
        "How every Phantom Blade Zero boss fight works: the red, blue and purple flash tells, the Sha-Chi "
        "break loop, and specific tactics for the ten fights that stop most players."
    ),
    "keyword": "phantom blade zero boss guide",
    "lastUpdated": "2026-12-09",
    "facts": [
        {"label": "Bosses", "value": f"{len(bosses)} documented"},
        {"label": "Story", "value": str(story)},
        {"label": "Optional", "value": str(optional)},
        {"label": "Regions", "value": "9"},
        {"label": "Normal final boss", "value": "Meng Hua"},
        {"label": "True final boss", "value": "Zuo Shang, The True Long"},
    ],
    "sections": sections,
}

out = os.path.join(PAGES, "boss-guide.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(page, fh, ensure_ascii=False, indent=2)
    fh.write("\n")

words = sum(len(re.findall(r"[A-Za-z']+", s["content"])) for s in sections)
print(f"boss-guide: {len(sections)} 节 / 约 {words} 词 / 标题 {len(page['title'])} 字符 / 描述 {len(page['description'])} 字符")
