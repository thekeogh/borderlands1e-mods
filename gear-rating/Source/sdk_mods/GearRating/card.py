"""Builds the card text and keeps our lines from piling up. No game imports."""

from __future__ import annotations

import re

LABEL = "Gear Rating"
DETAIL = "Aim"
GOLD = "#ffd200"
GREY = "#9a9a9a"

TAGS = re.compile(r"<[^>]+>")
# The game rewrites card text into its own paragraphs, so a paragraph is the unit.
BLOCK = re.compile(r"<TEXTFORMAT.*?</TEXTFORMAT>|<font.*?</font>", re.IGNORECASE | re.DOTALL)


def _plain(markup: str) -> str:
    return TAGS.sub("", markup).replace("\xa0", " ").strip()


def without_ours(text: str) -> str:
    def drop(match: re.Match[str]) -> str:
        plain = _plain(match.group(0))
        return "" if plain.startswith((LABEL, DETAIL + " ")) else match.group(0)

    return "\n".join(line for line in BLOCK.sub(drop, text).split("\n") if line.strip())


def rating_lines(score: float, hit_rate: float | None = None, size: int = 12) -> str:
    lines = [f'<font size="{size}" color="{GOLD}"><b>{LABEL}</b>&nbsp; {round(score):,}</font>']
    if hit_rate is not None:
        lines.append(
            f'<font size="{max(size - 3, 8)}" color="{GREY}">'
            f"{DETAIL} {round(hit_rate * 100)}% of shots land</font>"
        )
    return "\n".join(lines)


def with_rating(existing: str, lines: str | None) -> str:
    """The card's own text with ours at the bottom, or without ours if there is none."""
    base = without_ours(existing)
    if not lines:
        return base
    return f"{base}\n{lines}" if base else lines
