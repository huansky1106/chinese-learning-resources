#!/usr/bin/env python3
"""Validate data/resources.json and generate README.md.

Usage:
    python3 scripts/build.py           # validate + write README.md
    python3 scripts/build.py --check   # validate only; fail if README.md is stale

No third-party dependencies.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "resources.json"
README = ROOT / "README.md"

SECTIONS = [
    ("characters", "Characters", "Learn to recognise, break down and write characters."),
    ("dictionaries", "Dictionaries", "Look up words, characters and examples."),
    ("hsk", "HSK", "Prepare for HSK 2.0 or the new HSK 3.0."),
    ("grammar", "Grammar", "Understand how sentences work."),
    ("reading", "Reading", "Start reading at a comfortable level."),
    ("listening", "Listening", "Train your ear with comprehensible input."),
    ("speaking", "Speaking", "Work on pronunciation and tones."),
    ("video", "Video", "Watch Chinese shows and videos."),
    ("flashcards", "Flashcards", "Review vocabulary with spaced repetition."),
    ("tools", "Tools", "Annotate, analyse and translate text."),
    ("data", "Open data", "Data and libraries for building your own tools."),
    ("community", "Community", "Ask questions and compare notes with other learners."),
]

LEVELS = {"beginner": "Beginner", "intermediate": "Intermediate", "advanced": "Advanced"}
PRICING = {"free": "Free", "freemium": "Free tier"}
LOGIN = {"none": "No login", "partial": "Login for some features"}
PLATFORMS = {
    "web": "Web",
    "ios": "iOS",
    "android": "Android",
    "desktop": "Desktop",
    "chrome": "Chrome",
    "youtube": "YouTube",
    "podcast": "Podcast",
    "anki": "Anki",
    "data": "Data",
}
REQUIRED = {"id", "name", "url", "description", "goal", "pricing", "login", "levels", "platforms"}

INTRO = """# Chinese Learning Resources

Free-first Chinese learning resources, organised by what you want to do. Every entry has a usable free tier, and its core content opens without an account; where some features need a login, that is marked.

> **Disclosure:** maintained by the [HanziSkills](https://hanziskills.com/) team. HanziSkills (marked **ours**) is our own site. We include competing products and describe every entry by the same standard. Corrections and additions are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md).

**Legend:** Free / Free tier · No login / Login for some features · level · platform.
"""

OUTRO = """## How resources are chosen

- Relevant to learning Mandarin Chinese.
- Has a usable free tier; paid-only products are not listed.
- Core content opens without an account. Resources that need a login for some features are marked.
- Active, or clearly kept as an archive.
- No piracy, malware, scam or affiliate links.
- One entry per resource.

## Contributing

Add or correct a resource by editing `data/resources.json` and running `python3 scripts/build.py`; see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

The list text is released under [CC0 1.0](LICENSE). Names and trademarks belong to their owners.
"""


def fail(message):
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def load_resources():
    try:
        data = json.loads(DATA.read_text(encoding="utf-8"))
    except FileNotFoundError:
        fail(f"missing file: {DATA.relative_to(ROOT)}")
    except json.JSONDecodeError as exc:
        fail(f"invalid JSON in {DATA.relative_to(ROOT)}: {exc}")

    resources = data.get("resources")
    if not isinstance(resources, list) or not resources:
        fail("data/resources.json must contain a non-empty 'resources' array")
    return resources


def validate(resources):
    seen_ids = set()
    seen_urls = set()
    goals = {goal for goal, _, _ in SECTIONS}

    for index, resource in enumerate(resources):
        where = f"resources[{index}]"
        if not isinstance(resource, dict):
            fail(f"{where} must be an object")

        missing = REQUIRED - resource.keys()
        if missing:
            fail(f"{where} is missing: {', '.join(sorted(missing))}")

        rid = resource["id"]
        if not re.fullmatch(r"[a-z0-9-]+", rid):
            fail(f"{where}: id must use lowercase letters, digits and dashes")
        if rid in seen_ids:
            fail(f"duplicate id: {rid}")
        seen_ids.add(rid)

        if resource["goal"] not in goals:
            fail(f"{rid}: unknown goal '{resource['goal']}'")

        if resource["pricing"] not in PRICING:
            fail(f"{rid}: pricing must be one of {sorted(PRICING)} (paid-only resources are not listed)")
        if resource["login"] not in LOGIN:
            fail(f"{rid}: login must be one of {sorted(LOGIN)}")

        if not resource["url"].startswith(("http://", "https://")):
            fail(f"{rid}: url must start with http:// or https://")
        url_key = resource["url"].rstrip("/").lower()
        if url_key in seen_urls:
            fail(f"duplicate url: {resource['url']}")
        seen_urls.add(url_key)

        if not isinstance(resource["levels"], list) or not resource["levels"]:
            fail(f"{rid}: levels must be a non-empty array")
        for level in resource["levels"]:
            if level not in LEVELS:
                fail(f"{rid}: unknown level '{level}'")

        if not isinstance(resource["platforms"], list) or not resource["platforms"]:
            fail(f"{rid}: platforms must be a non-empty array")
        for platform in resource["platforms"]:
            if platform not in PLATFORMS:
                fail(f"{rid}: unknown platform '{platform}'")

        if len(resource["description"]) > 220:
            fail(f"{rid}: description is longer than 220 characters")

    unknown = sorted({r["goal"] for r in resources} - goals)
    if unknown:
        fail(f"unknown goals: {', '.join(unknown)}")


def level_label(levels):
    if set(levels) == set(LEVELS):
        return "All levels"
    ordered = [LEVELS[level] for level in LEVELS if level in levels]
    return "–".join(ordered)


def entry_line(resource):
    tags = [
        PRICING[resource["pricing"]],
        LOGIN[resource["login"]],
        level_label(resource["levels"]),
        " / ".join(PLATFORMS[platform] for platform in resource["platforms"]),
    ]
    if resource.get("ours"):
        tags.append("**ours**")
    return f"- [{resource['name']}]({resource['url']}) — {resource['description']} <sub>{' · '.join(tags)}</sub>"


def build_readme(resources):
    by_goal = {goal: [] for goal, _, _ in SECTIONS}
    for resource in resources:
        by_goal[resource["goal"]].append(resource)

    for items in by_goal.values():
        items.sort(key=lambda item: item["name"].casefold())

    lines = [INTRO.rstrip(), "", "## Contents", ""]
    for goal, heading, _ in SECTIONS:
        lines.append(f"- [{heading}](#{heading.lower().replace(' ', '-')}) · {len(by_goal[goal])}")
    lines.append("")

    for goal, heading, intro in SECTIONS:
        items = by_goal[goal]
        if not items:
            continue
        lines.append(f"## {heading}")
        lines.append("")
        lines.append(intro)
        lines.append("")
        for resource in items:
            lines.append(entry_line(resource))
        lines.append("")

    lines.append(OUTRO.rstrip())
    lines.append("")
    return "\n".join(lines)


def main():
    check = "--check" in sys.argv[1:]
    resources = load_resources()
    validate(resources)
    generated = build_readme(resources)

    if check:
        current = README.read_text(encoding="utf-8") if README.exists() else ""
        if current != generated:
            fail("README.md is out of date; run python3 scripts/build.py and commit the result")
        print(f"OK: {len(resources)} resources, README.md is up to date")
        return

    README.write_text(generated, encoding="utf-8")
    print(f"Wrote README.md with {len(resources)} resources")


if __name__ == "__main__":
    main()
