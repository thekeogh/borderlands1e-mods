import sys
import unittest
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Source/sdk_mods/GearRating"))
import scoring as s  # noqa: E402

SHOTGUN = s.Weapon("shotgun", 20, 9, 0.9, 6, 1, 2.8, 6.5, 8.0)
SNIPER = s.Weapon("sniper", 300, 1, 1.0, 6, 1, 3.0, 0.4, 15.0)
SMG = s.Weapon("smg", 20, 1, 0.1, 28, 1, 2.0, 2.0, 1.5)


class ScoringTests(unittest.TestCase):
    def test_accuracy_percent_matches_card(self):
        self.assertAlmostEqual(s.accuracy_percent(0.4), 96.67, 1)
        self.assertAlmostEqual(s.accuracy_percent(6.0), 50.0)

    def test_more_accuracy_always_scores_higher_on_every_type(self):
        for gun in (SHOTGUN, SNIPER, SMG):
            tighter = replace(gun, spread=gun.spread * 0.8)
            self.assertGreater(s.weapon_score(tighter), s.weapon_score(gun), gun.kind)

    def test_less_recoil_scores_higher(self):
        calmer = replace(SMG, recoil_impulse=0.5)
        self.assertGreater(s.weapon_score(calmer), s.weapon_score(SMG))

    def test_accuracy_matters_more_to_a_sniper_than_a_shotgun(self):
        def relative_loss(gun):
            worse = replace(gun, spread=gun.spread + 1.0)
            return 1 - s.weapon_score(worse) / s.weapon_score(gun)
        self.assertGreater(relative_loss(SNIPER), relative_loss(SHOTGUN))

    def test_crit_helps_a_sniper_more_than_a_shotgun(self):
        def gain(gun):
            return s.weapon_score(replace(gun, crit_bonus=1.0)) / s.weapon_score(gun)
        self.assertGreater(gain(SNIPER), gain(SHOTGUN))
        self.assertGreater(gain(SHOTGUN), 1.0)

    def test_unreadable_gun_has_no_score(self):
        self.assertIsNone(s.weapon_score(replace(SMG, damage=0)))
        self.assertIsNone(s.weapon_score(replace(SMG, kind="rocket")))

    def test_shield_recharge_is_capped_at_one_bar(self):
        self.assertEqual(s.shield_score(100, 1000, 1), 200)
        self.assertEqual(s.shield_score(100, 5, 3), 135)
        self.assertEqual(s.shield_score(100, 5, 12), 100)


if __name__ == "__main__":
    unittest.main()
