"""Terrain cards: Trail/Rolling Energy, a Pace free on one surface, and Conditions tied to card terrain."""
import copy
import sys
import unittest
from pathlib import Path

from engine.simulate import Sim, effective_difficulty, load_json, make_condition

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'simulation/variants'))
sys.path.insert(1, str(ROOT / 'tools'))
from build_severity_scaled import SEVERITY  # noqa: E402

OLD, NEW = 'race_cards-bolts-v2', 'race_cards-draft'
CONFIG = ROOT / 'simulation/config-working-candidate.json'


def fixture(words):
    cfg = load_json(CONFIG)
    cfg.update(player_count=1, seed=1, slot_preserve_energy=False, condition_severity=SEVERITY,
               race_cards_path=f'simulation/variants/{words}.json')
    sim = Sim(ROOT, cfg)
    sim.setup()
    sim.course = [dict(side) for side in sim.course]
    return sim, sim.runners[0]


def wear(sim, runner, cid, **side):
    card = copy.deepcopy(sim.card(cid))
    runner['active_training'], runner['equipped_gear'] = [], []
    runner['active_training' if card['family'] == 'Training' else 'equipped_gear'].append(
        {'card': card, 'installed_turn': 0})
    sim.course[0].update({'surface': 'Asphalt', 'route': 'Road', 'elevation': 'Flat', **side})
    return sum(v for _, v in sim.installed_energy(runner))


class TerrainCards(unittest.TestCase):
    def tearDown(self):
        Sim(ROOT, load_json(CONFIG))  # restore the shared Condition rules

    def test_trail_cards_pay_on_rolling(self):
        for words, trail, rolling, both in ((OLD, 2, 0, 2), (NEW, 1, 1, 1)):
            sim, r = fixture(words)
            self.assertEqual(wear(sim, r, 'GE-005', route='Trail'), trail)
            self.assertEqual(wear(sim, r, 'GE-005', elevation='Rolling'), rolling)
            self.assertEqual(wear(sim, r, 'GE-005', route='Trail', elevation='Rolling'), both)
            self.assertEqual(wear(sim, r, 'GE-005'), 0)

    def test_a_pace_can_be_free_on_one_surface(self):
        sim, r = fixture(NEW)
        sim.card('GE-001')['effect_components'][0] = {
            'type': 'pace_preserve', 'pace': 'Race', 'surface': 'Asphalt', 'energy_delta': 1}
        self.assertEqual(wear(sim, r, 'GE-001'), 0)
        self.assertEqual([sim.pace_cost(r, p)['final'] for p in ('Steady', 'Race', 'Push')], [0, 0, 2])
        wear(sim, r, 'GE-001', surface='Concrete')
        self.assertEqual(sim.pace_cost(r, 'Race')['final'], 1)

    def test_conditions_follow_the_card(self):
        for words, asphalt, descent in ((OLD, 4, 2), (NEW, 2, 4)):
            sim, _ = fixture(words)
            sim_cfg_mile = {'difficulty': 2, 'surface': 'Asphalt', 'route': 'Road', 'elevation': 'Descent'}
            sore, knee = (make_condition(copy.deepcopy(sim.card(c))) for c in ('CO-009', 'CO-013'))
            self.assertEqual(effective_difficulty(sim_cfg_mile, [sore]), asphalt)
            self.assertEqual(effective_difficulty(sim_cfg_mile, [knee]), descent)
            self.assertEqual(effective_difficulty({**sim_cfg_mile, 'surface': 'Concrete', 'elevation': 'Flat'}, [sore]), 4)


    def test_draft_matches_the_tested_setup(self):
        from card_setup_test import BEST, apply_setup
        draft = load_json(ROOT / f'simulation/variants/{NEW}.json')
        self.assertEqual(apply_setup(copy.deepcopy(draft), BEST), draft)

    def test_ground_is_artwork_only(self):
        for side in load_json(ROOT / 'data/course_cards.json'):
            self.assertNotIn('condition', side)


if __name__ == '__main__':
    unittest.main()
