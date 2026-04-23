#!/usr/bin/env python3
"""Validate SKILL.md structure and frontmatter.

Checks that:
- Frontmatter is valid YAML
- Required keys (name, description, metadata.version, license) are present
- Required sections (## Workflow, ## Sentiment Classification Rules, etc.) exist
- No references to sibling/competitor platforms that shouldn't be in a public skill
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).parent.parent
SKILL = REPO_ROOT / "SKILL.md"

REQUIRED_FRONTMATTER_KEYS = ["name", "description", "metadata", "license"]
REQUIRED_METADATA_KEYS = ["version", "author"]
REQUIRED_SECTIONS = [
    "## Positioning",
    "## Workflow",
    "## Upstream Data Contract",
    "## Sentiment Classification Rules",
    "## Low-Quality Filtering Rules",
    "## User-Facing Output Templates",
    "## Normalized Output Contract",
    "## Behavior Rules",
    "## Security",
]

FORBIDDEN_PHRASES = [
    # Avoid competitor names in official skill content; keep it platform-neutral.
    # Users can still read the README for positioning context.
    "futu stock_feed",
    "moomoo ",
]


def fail(msg: str) -> None:
    print(f"❌ {msg}", file=sys.stderr)
    sys.exit(1)


def main() -> None:
    if not SKILL.exists():
        fail(f"{SKILL} does not exist")

    content = SKILL.read_text(encoding="utf-8")

    # ---- Frontmatter ----
    m = re.match(r"^---\n(.*?)\n---\n", content, re.DOTALL)
    if not m:
        fail("SKILL.md is missing YAML frontmatter (--- ... ---)")

    try:
        front = yaml.safe_load(m.group(1))
    except yaml.YAMLError as e:
        fail(f"Frontmatter is not valid YAML: {e}")

    for key in REQUIRED_FRONTMATTER_KEYS:
        if key not in front:
            fail(f"Frontmatter missing required key: {key}")

    for key in REQUIRED_METADATA_KEYS:
        if key not in front.get("metadata", {}):
            fail(f"Frontmatter metadata missing required key: {key}")

    # ---- Required sections ----
    body = content[m.end():]
    for section in REQUIRED_SECTIONS:
        if section not in body:
            fail(f"Required section missing: {section}")

    # ---- Forbidden phrases ----
    lowered = body.lower()
    for phrase in FORBIDDEN_PHRASES:
        if phrase.lower() in lowered:
            fail(
                f"Forbidden phrase found in SKILL.md: '{phrase}'. "
                "Keep public skill text platform-neutral."
            )

    # ---- Sanity on version ----
    version = str(front["metadata"]["version"])
    if not re.match(r"^\d+\.\d+\.\d+", version):
        fail(f"metadata.version should be semver-like, got: {version}")

    print("✅ SKILL.md is valid")
    print(f"   name    = {front['name']}")
    print(f"   version = {version}")
    print(f"   license = {front['license']}")


if __name__ == "__main__":
    main()
