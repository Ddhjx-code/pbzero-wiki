#!/usr/bin/env python3
"""Post-launch cleanup of stale pre-release statements on pbzero.wiki.

The 43 pages that survived the 12-10 prune still carry sentences written
before the 29 October 2026 release. Three kinds:

- pc-requirements: the opening section still says specs are "not out yet",
  while the Steam listing now publishes full Minimum and Recommended
  tables (read 17 December 2026). Fixed, and the answer is now in the
  first section instead of below the fold.
- guide / weapons / best-build: whole sentences that address a reader
  "before launch" or promise content "at launch".
- faq / how-many-bosses: answer says no boss count exists at all; the
  site's own boss-list records 60 encounters. Reconcile the two.

Only token-level substitutions and the pc-requirements rewrite are made;
no titles/keywords changed except pc-requirements, whose old description
("have not been published") is now factually false.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = os.path.join(ROOT, "src/data/pages")
DATE = "2026-12-17"


def load(name):
    return json.load(open(os.path.join(PAGES, name), encoding="utf-8"))


def save(name, data):
    with open(os.path.join(PAGES, name), "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


def replace_in_section(data, section_id, old, new):
    for section in data["sections"]:
        if section["id"] == section_id:
            assert old in section["content"], f"{section_id}: old text not found"
            section["content"] = section["content"].replace(old, new)
            return
    raise AssertionError(f"section not found: {section_id}")


# ---------------------------------------------------------------- guide
guide = load("guide.json")
replace_in_section(
    guide,
    "overview",
    '<div class="warning-box"><p><strong>Pre-release note:</strong> Phantom Blade Zero has not launched (release date: October 29, 2026). Weapon counts, category breakdowns and similar specifics below are based on pre-release material and are subject to change. Confirmed details are limited to what S-GAME has officially shown.</p></div>',
    '<div class="warning-box"><p><strong>Out now:</strong> Phantom Blade Zero launched on October 29, 2026 for PS5 and PC (Steam, Epic Games Store). This guide covers the shipped game; figures that remain unverified are labelled where they appear.</p></div>',
)
replace_in_section(
    guide,
    "66-day-system",
    '<p>Playtime has not been announced; see <a href="/how-long-to-beat">how long Phantom Blade Zero is</a> and why pre-launch estimates are unreliable here.</p>',
    '<p>For how long a run actually takes, see <a href="/how-long-to-beat">how long Phantom Blade Zero is</a>: 20-25 hours for the story, 30-40 with side content and 50-55 if you are thorough.</p>',
)
guide["lastUpdated"] = DATE
save("guide.json", guide)

# ---------------------------------------------------------------- weapons
weapons = load("weapons.json")
replace_in_section(
    weapons,
    "main-weapons",
    '<p>What is still not published is the roster itself - no list of names, models, stats or acquisition points exists pre-launch. So the honest shape is: total count known, composition unknown.</p>',
    '<p>The full roster of 30+ blades and 25 Phantom Edges has still not been published as one official list, so the tables below record the 26 blades and 16 edges that a source ties to a location: the total is official, the complete composition is not.</p>',
)
replace_in_section(
    weapons,
    "weapon-acquisition",
    '<p><em>Complete weapon list with locations and stats will be added at launch.</em></p>',
    '<p>The <a href="#every-weapon-and-where-to-find-it">table below</a> lists every weapon this site can tie to a location and how it is obtained. S-GAME publishes no per-weapon stat sheet, so no damage numbers are given.</p>',
)
weapons["lastUpdated"] = DATE
save("weapons.json", weapons)

# ---------------------------------------------------------------- best-build
best = load("best-build.json")
replace_in_section(
    best,
    "reviews",
    '<p><strong>What this page will become at launch:</strong> per-weapon notes filled from player measurement rather than speculation, with the source of each claim recorded.</p>',
    '<p><strong>Where this leaves a build guide:</strong> the game has been out since 29 October 2026, but no outlet has published per-weapon damage measurements. This page therefore describes the shape of a build - two main weapons, two Phantom Edges, two flasks and six accessories - and does not rank weapons it cannot measure.</p>',
)
best["lastUpdated"] = DATE
save("best-build.json", best)

# ---------------------------------------------------------------- faq
faq = load("faq.json")
replace_in_section(
    faq,
    "how-many-bosses",
    '<p><strong>S-Game has not disclosed a boss count</strong>, and this is deliberate rather than an oversight. In a developer Q&amp;A, Soulframe Liang said:</p><blockquote><p>"There are a considerable number of unique and distinctive bosses in the game, but the specific quantity cannot be disclosed yet. Additionally, there are also plenty of secret bosses concealed in the deepest corners of dungeons."</p></blockquote><p>So while any specific number you see quoted before launch is speculation, two things <em>are</em> confirmed:</p><ul><li>Bosses are the centrepiece of the game by design - the studio calls them "the game\'s highlights"</li><li>There are <strong>secret bosses</strong> hidden in dungeons, beyond the critical path</li></ul><p>We will update this answer once a figure is officially published.</p>',
    '<p><strong>S-GAME has never published a single official boss count.</strong> In a developer Q&amp;A before release, Soulframe Liang said:</p><blockquote><p>"There are a considerable number of unique and distinctive bosses in the game, but the specific quantity cannot be disclosed yet. Additionally, there are also plenty of secret bosses concealed in the deepest corners of dungeons."</p></blockquote><p>What can be said now that the game is out: the <a href="/boss-list">boss list</a> records <strong>60 encounters</strong> across eight regions and the Mirage Estate - 34 on the story path and 26 optional or recurring. That fits the director\'s pre-release wording of "50 or more"; no studio figure exists to check it against.</p><p>Two points from that Q&amp;A still hold:</p><ul><li>Bosses are the centrepiece of the game by design - the studio calls them "the game\'s highlights"</li><li>There are <strong>secret bosses</strong> hidden in dungeons, beyond the critical path</li></ul>',
)
faq["lastUpdated"] = DATE
save("faq.json", faq)

# ---------------------------------------------------------------- pc-requirements
pc = load("pc-requirements.json")
pc["title"] = "Phantom Blade Zero PC Requirements - Minimum & Recommended"
pc["description"] = (
    "Phantom Blade Zero PC requirements are published: minimum is a GTX 1660 6GB / RX 5500 XT 8GB "
    "with 16GB RAM for 1080p30; recommended is an RTX 3060 Ti 8GB / RX 6700 XT 12GB for 1440p60. "
    "145GB SSD, Windows 10/11 64-bit, DirectX 12."
)
pc["lastUpdated"] = DATE
pc["facts"] = [
    {"label": "Minimum GPU", "value": "GTX 1660 6GB / RX 5500 XT 8GB"},
    {"label": "Recommended GPU", "value": "RTX 3060 Ti 8GB / RX 6700 XT 12GB"},
    {"label": "RAM", "value": "16 GB (both tiers)"},
    {"label": "Storage", "value": "145 GB, SSD required"},
    {"label": "OS", "value": "Windows 10/11 64-bit, DirectX 12"},
    {"label": "Source", "value": "Steam store listing, read 17 December 2026"},
    {"label": "Engine", "value": "Unreal Engine 5"},
    {"label": "Upscaling", "value": "Native DLSS 4.5; both targets assume upscaling"},
    {"label": "Release date", "value": "October 29, 2026"},
    {"label": "Anti-tamper", "value": "Denuvo"},
]

SPECS_TABLE = (
    '<table><thead><tr><th></th><th>Minimum</th><th>Recommended</th></tr></thead><tbody>'
    "<tr><td><strong>OS</strong></td><td>Windows 10/11 (64-bit required)</td><td>Windows 10/11 (64-bit required)</td></tr>"
    "<tr><td><strong>CPU</strong></td><td>Intel Core i7-8700K / AMD Ryzen 5 3600</td><td>Intel Core i5-10600K / AMD Ryzen 5 5600X</td></tr>"
    "<tr><td><strong>RAM</strong></td><td>16 GB</td><td>16 GB</td></tr>"
    "<tr><td><strong>GPU</strong></td><td>NVIDIA GeForce GTX 1660 6GB / AMD Radeon RX 5500 XT 8GB</td><td>NVIDIA GeForce RTX 3060 Ti 8GB / AMD Radeon RX 6700 XT 12GB</td></tr>"
    "<tr><td><strong>DirectX</strong></td><td>Version 12</td><td>Version 12</td></tr>"
    "<tr><td><strong>Storage</strong></td><td>145 GB available space, SSD required</td><td>145 GB available space, SSD required</td></tr>"
    "<tr><td><strong>Target</strong></td><td>1080p / 30 FPS with upscaling enabled</td><td>1440p / 60 FPS with upscaling enabled</td></tr>"
    "</tbody></table>"
)

pc["sections"] = [
    {
        "id": "status",
        "title": "The Short Answer: Minimum and Recommended Specs",
        "content": (
            "<p><strong>Phantom Blade Zero&rsquo;s PC requirements are published.</strong> Minimum is a GeForce GTX 1660 6GB "
            "or Radeon RX 5500 XT 8GB, 16GB RAM and an Intel Core i7-8700K or Ryzen 5 3600 for 1080p at 30fps with upscaling. "
            "Recommended is a GeForce RTX 3060 Ti 8GB or Radeon RX 6700 XT 12GB, 16GB RAM and a Core i5-10600K or Ryzen 5 5600X "
            "for 1440p at 60fps with upscaling. Both tiers need Windows 10/11 64-bit, DirectX 12 and 145GB of SSD space.</p>"
            + SPECS_TABLE
            + '<p class="text-sm">Source: the <a href="https://store.steampowered.com/app/4115450/Phantom_Blade_Zero/" rel="noopener nofollow" target="_blank">Steam store listing</a>, read 17 December 2026. Both tiers were still listed in full on that date.</p>'
        ),
    },
    {
        "id": "what-to-expect",
        "title": "What the Two Tiers Mean",
        "content": (
            "<p>The two targets are both upscaling-assisted, not native-resolution guarantees: the minimum tier is 1080p at 30fps, "
            "the recommended tier moves to 1440p at 60fps. That matters more here than on most games because parry timing is the core "
            "skill check, and frame-time consistency is what a parry window depends on.</p>"
            "<ul><li><strong>RAM and storage are the fixed floor.</strong> Both tiers pin 16GB of RAM and 145GB of SSD space, so those two "
            "requirements disqualify a machine before the GPU tier comes into it.</li>"
            "<li><strong>The minimum GPU is a 6GB card; the recommended tier is 8GB+.</strong> The gap between a GTX 1660 6GB and an "
            "RTX 3060 Ti is the jump from 1080p30 to 1440p60 under upscaling.</li>"
            "<li><strong>An SSD is explicitly required.</strong> The listing does not offer a hard-drive fallback at either tier.</li></ul>"
        ),
    },
    {
        "id": "confirmed-tech",
        "title": "Other Confirmed PC Features",
        "content": (
            "<table><thead><tr><th>Feature</th><th>Status</th><th>What it means</th></tr></thead><tbody>"
            "<tr><td>Unreal Engine 5</td><td>Confirmed</td><td>Engine the shipping game runs on</td></tr>"
            "<tr><td>Native DLSS 4.5</td><td>Confirmed</td><td>NVIDIA upscaling and frame generation on supported cards</td></tr>"
            "<tr><td>Ray-traced reflections</td><td>Confirmed</td><td>Reflections are ray traced; a separate graphics setting</td></tr>"
            "<tr><td>Ray-traced shadows</td><td>Confirmed</td><td>Second ray-traced effect, also switchable</td></tr>"
            "<tr><td>Path tracing</td><td>Supported</td><td>On top of ray-traced reflections and shadows</td></tr>"
            "<tr><td>Denuvo anti-tamper</td><td>Confirmed</td><td>Third-party DRM on the Steam release</td></tr>"
            "<tr><td>FSR / XeSS support</td><td>Not announced</td><td>DLSS being native does not confirm AMD or Intel upscaling</td></tr>"
            "</tbody></table>"
        ),
    },
    {
        "id": "when",
        "title": "Where These Numbers Come From",
        "content": (
            "<p>S-GAME lists both tiers on the Steam store page, not in a separate spec sheet. Steam asks for 145GB of available space; "
            "the PS5 preload listing was 134.857GB before patches, so use the Steam figure for PC planning. Requirements can still change "
            "with later patches, so re-check the store page before buying for a machine sitting exactly on the minimum line.</p>"
        ),
    },
    {
        "id": "review-performance",
        "title": "What The Reviews Say About Performance",
        "content": (
            "<p>Reviews lifted 25-26 October 2026 and the performance picture got closer, not settled:</p><ul>"
            "<li><strong>Screen Rant (9/10)</strong> reports PC performance that &quot;barely ever skips a frame&quot;. That is one reviewer on one machine, with no hardware list and no frame-time capture published alongside it.</li>"
            "<li><strong>Combo Infinito (95)</strong> names PC performance as one of the things keeping the game from perfection.</li>"
            "<li><strong>Critical Hits</strong>, in the review that leaked before the embargo and was deleted, described smooth visuals in Balanced mode on a base PS5 - PlayStation hardware, not PC.</li>"
            "<li><strong>The October previews</strong> had flagged unstable frame rates during heavy combat; the studio&rsquo;s own delay to 29 October was justified partly on visual polish.</li></ul>"
            "<p>Two things are still missing: measured frame-pacing data, and any testing of the <strong>Denuvo</strong> anti-tamper that ships on the PC release. "
            "For a game whose parry windows are its core skill check, frame-time consistency is the number that matters, and nobody has published it yet.</p>"
            "<p>Meanwhile the published requirements stand, as tabled at the top of this page: Windows 10/11 64-bit, 16GB RAM, a 145GB SSD install, "
            "and a GTX 1660 6GB / RX 5500 XT 8GB minimum tier targeting 1080p30 <em>with upscaling</em> rather than without it.</p>"
        ),
    },
    {
        "id": "related",
        "title": "Related",
        "content": (
            '<p>The <a href="/release-date">release date page</a> tracks the launch timeline. '
            'For playtime see <a href="/how-long-to-beat">how long to beat</a>, and for what critics said about the PC build see <a href="/reviews">reviews</a>.</p>'
        ),
    },
]
save("pc-requirements.json", pc)

print("updated: guide, weapons, best-build, faq, pc-requirements")
