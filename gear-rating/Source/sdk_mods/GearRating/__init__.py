"""Gear Rating: a score on every weapon and shield card."""

from __future__ import annotations

import sys
from pathlib import Path

from mods_base import build_mod, hook
from unrealsdk import logging
from unrealsdk.hooks import Type

# Mods are packages, but sibling modules are plain files beside this one.
sys.path.insert(0, str(Path(__file__).parent))

import card  # noqa: E402
import reader  # noqa: E402
import scoring  # noqa: E402

FLASH_CARD = "topLevel_mc.card"
PICKUP_CARD = "inventory.card1"
TEXT_FIELD = "funstats.htmlText"

comparing_item = None


def is_weapon(item) -> bool:
    return item is not None and "WillowWeapon" in str(item.Class)


def rating_for(item) -> str | None:
    """The lines to print for an item, or None when it is not scored."""
    if is_weapon(item):
        weapon = reader.read_weapon(item)
        report = None if weapon is None else scoring.weapon_report(weapon)
        return None if report is None else card.rating_lines(report.score, report.hit_rate)

    stats = reader.ui_stats(item) if item is not None else {}
    capacity = stats.get("ShieldMaxValue")
    rate = stats.get("ShieldOnIdleRegenerationRate")
    if capacity is None or rate is None:
        return None
    delay = stats.get("ShieldOnIdleRegenerationDelay", 0.0)
    return card.rating_lines(scoring.shield_score(capacity, rate, delay))


def write_card(movie, path: str, item) -> None:
    field = f"{path}.{TEXT_FIELD}"
    try:
        existing = str(movie.GetVariableString(field))
        movie.SetVariableString(field, card.with_rating(existing, rating_for(item)))
    except Exception as ex:
        logging.dev_warning(f"[Gear Rating] could not write {path} ({ex})")


def highlighted_item(movie):
    try:
        return movie.GetCurrentHighlightedObject()
    except AttributeError:
        pass
    try:
        if movie.bOnItemOfTheDay is True:
            return movie.ItemOfTheDayData.Item
        return movie.ActiveTextList.GetHighlightedObject()
    except Exception:
        return None


def update_cards(movie) -> None:
    item = highlighted_item(movie)
    if item is None:
        return
    try:
        comparing = movie.IsComparing() is True
    except Exception:
        comparing = False
    if comparing:
        # Card 1 is what the comparison started from, card 2 the highlighted item.
        if comparing_item is not None:
            write_card(movie, f"{FLASH_CARD}1", comparing_item)
        write_card(movie, f"{FLASH_CARD}2", item)
    else:
        write_card(movie, f"{FLASH_CARD}1", item)


def _card_hook(function: str):
    # One function per hook: the decorator marks the function it is given.
    def on_card(obj, *_args) -> None:
        update_cards(obj)

    return hook(hook_func=function, hook_type=Type.POST)(on_card)


card_hooks = [
    _card_hook("WillowGame.StatusMenuExGFxMovie:UpdateCardPanelWithCurrentCell"),
    _card_hook("WillowGame.StatusMenuExGFxMovie:UpdateCardPanelWithCurrentActiveListEntry"),
    _card_hook("WillowGame.StatusMenuExGFxMovie:extSetMouseOverCell"),
    _card_hook("WillowGame.StatusMenuExGFxMovie:UpdateCardPanel"),
    _card_hook("WillowGame.StatusMenuExGFxMovie:extCard2Visible"),
    _card_hook("WillowGame.VendingMachineGFxMovie:UpdateCardPanel"),
]


@hook(hook_func="WillowGame.StatusMenuExGFxMovie:extCompare", hook_type=Type.PRE)
def on_compare_start(obj, *_args) -> None:
    global comparing_item
    comparing_item = highlighted_item(obj)


@hook(hook_func="WillowGame.ItemPickupGFxMovie:UpdateCompareAgainstThing", hook_type=Type.POST)
def on_pickup_card(obj, *_args) -> None:
    try:
        ground_item = obj.MyHUDOwner.ItemComparison[0]
    except Exception:
        return
    write_card(obj, PICKUP_CARD, ground_item)


build_mod(
    options=[],
    keybinds=[],
    hooks=[*card_hooks, on_compare_start, on_pickup_card],
    commands=[],
)

logging.info(f"Gear Rating loaded: {__version__}")  # noqa: F821
