import sys
import unittest
from pathlib import Path
from types import SimpleNamespace as NS

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Source/sdk_mods/GearRating"))
import card  # noqa: E402
import reader  # noqa: E402


class CardTests(unittest.TestCase):
    def test_our_lines_are_not_duplicated(self):
        lines = card.rating_lines(1234.4, 0.5)
        once = card.with_rating("Some stat\n", lines)
        twice = card.with_rating(once, lines)
        self.assertEqual(once, twice)
        self.assertIn("1,234", once)
        self.assertTrue(once.startswith("Some stat"))

    def test_game_rewrapped_paragraphs_are_still_removed(self):
        wrapped = ('<TEXTFORMAT LEADING="2"><P ALIGN="LEFT"><FONT>Gear Rating&nbsp; 9</FONT></P></TEXTFORMAT>\n'
                   '<TEXTFORMAT><P><FONT>Keep me</FONT></P></TEXTFORMAT>')
        result = card.without_ours(wrapped)
        self.assertNotIn("Gear Rating", result)
        self.assertIn("Keep me", result)

    def test_no_rating_clears_ours(self):
        self.assertEqual(card.with_rating(card.rating_lines(5), None), "")


def fake_gun(type_name="WeaponType_combat_shotgun", **extra):
    gun = NS(DefinitionData=NS(WeaponTypeDefinition=NS(Name=type_name)),
             InstantHitDamage=20.0, ProjectilesPerShot=9, FireInterval=0.9, ClipSize=6,
             ShotCost=1, ReloadTime=2.8, Spread=6.5, PerShotAccuracyImpulse=8.0,
             WeaponCardModifierStats=[NS(AttributePresentation="AttrPresent_PlayerCriticalHitBonus",
                                         ModifierValue=0.5)])
    gun.__dict__.update(extra)
    return gun


class ReaderTests(unittest.TestCase):
    def test_reads_a_gun(self):
        weapon = reader.read_weapon(fake_gun())
        self.assertEqual((weapon.kind, weapon.pellets, weapon.spread, weapon.crit_bonus),
                         ("shotgun", 9.0, 6.5, 0.5))

    def test_unsupported_type_is_not_scored(self):
        self.assertIsNone(reader.read_weapon(fake_gun("WeaponType_rocket_launcher")))

    def test_missing_fields_fall_back(self):
        gun = NS(DefinitionData=NS(WeaponTypeDefinition=NS(Name="WeaponType_sniper_rifle")))
        self.assertEqual(reader.read_weapon(gun).damage, 0.0)


if __name__ == "__main__":
    unittest.main()
