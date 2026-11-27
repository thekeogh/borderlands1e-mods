# Gear Rating

**Version 0.1.0 · Author: keogh · Borderlands GOTY Enhanced**

Prints a rating on every weapon and shield card: backpack, vendors and ground loot.
There are no options. Install it and it works.

## Reading the rating

- A weapon's rating is its expected damage per second once misses and recoil are
  taken off. **Only compare guns of the same type.** A shotgun's number says nothing
  about a sniper rifle's.
- Accuracy always counts, on every type, but counts for more on guns you shoot from
  further away. Recoil is scored too, which the card's own numbers don't do.
- Critical hit damage is a small bonus, larger on guns you aim.
- Shields rate capacity plus what they recharge in ten seconds out of fire, at most
  one extra bar.

## How it works

From the game's data: the card's Accuracy is the gun's spread, `100 × (1 − spread / 12)`.
Recoil Reduction is the per-shot accuracy impulse, which drains at 8 per second after a
0.2 second pause. The rating turns spread into a hit chance at a typical range for the
weapon type, with recoil building shot by shot through the magazine.

The ranges and weights per weapon type are estimates and are being tuned in game.
They live in the `TUNING` section of `scoring.py`.

Not yet scored: rocket and grenade launchers, Eridian weapons, zig-zag bullets
(such as the Madjack).

## Install

1. Close the game.
2. Copy `dist/GearRating.sdkmod` into the game's `sdk_mods/` folder.
3. Restart, then enable **Gear Rating** in the Mods menu.

Requires the BL1 PythonSDK mod manager.
