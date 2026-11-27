"""Reads a gun or shield off the game's item object. Duck-typed, so it can be tested."""

from __future__ import annotations

from scoring import Weapon

# Weapon type definition names, from the game data, to the model's types.
KINDS = (
    ("combat_rifle", "rifle"),
    ("support_machinegun", "rifle"),
    ("repeater", "repeater"),
    ("machine_pistol", "repeater"),
    ("revolver", "revolver"),
    ("smg", "smg"),
    ("shotgun", "shotgun"),
    ("sniper", "sniper"),
    ("scorpio", "sniper"),
)
ELEMENTS = ("incendiary", "shock", "corrosive", "explosive")
CRIT_ATTRIBUTE = "PlayerCriticalHitBonus"


def number(obj, name: str, fallback: float = 0.0) -> float:
    value = getattr(obj, name, None)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return fallback
    return float(value)


def kind_of(item) -> str | None:
    try:
        name = str(item.DefinitionData.WeaponTypeDefinition.Name).lower()
    except Exception:
        return None
    for needle, kind in KINDS:
        if needle in name:
            return kind
    return None


def element_of(item) -> tuple[str | None, int]:
    try:
        damage_type = item.StaticGetWeaponDamageType(item.DefinitionData)[0]
        package = str(damage_type.Outer.Outer.Name).lower()
    except Exception:
        return None, 1
    for element in ELEMENTS:
        if element in package:
            try:
                level = int(item.StaticCalculateWeaponTechLevelForUI(item.DefinitionData)[0])
            except Exception:
                level = 1
            return element, min(max(level, 1), 4)
    return None, 1


def crit_bonus_of(item) -> float:
    try:
        for entry in item.WeaponCardModifierStats:
            if CRIT_ATTRIBUTE in str(entry.AttributePresentation):
                return float(entry.ModifierValue)
    except Exception:
        pass
    return 0.0


def read_weapon(item) -> Weapon | None:
    kind = kind_of(item)
    if kind is None:
        return None
    element, level = element_of(item)
    return Weapon(
        kind=kind,
        damage=number(item, "InstantHitDamage"),
        pellets=number(item, "ProjectilesPerShot", 1.0),
        fire_interval=number(item, "FireInterval"),
        clip_size=number(item, "ClipSize"),
        shot_cost=number(item, "ShotCost", 1.0),
        reload_time=number(item, "ReloadTime"),
        spread=number(item, "Spread"),
        recoil_impulse=number(item, "PerShotAccuracyImpulse"),
        burst_count=number(item, "AutomaticBurstCount"),
        crit_bonus=crit_bonus_of(item),
        element=element,
        element_level=level,
    )


def ui_stats(item) -> dict[str, float]:
    """Shields keep their numbers in a list rather than plain properties."""
    stats: dict[str, float] = {}
    try:
        definition = item.DefinitionData.ItemDefinition
        for index, modifier in enumerate(item.UIStatModifiers):
            name = str(definition.UIStats[index].Attribute).rsplit(".", 1)[-1].rstrip("'")
            stats[name] = float(modifier.ModifierTotal)
    except Exception:
        pass
    return stats
