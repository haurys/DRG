"""Proposed Condition cards (condition_rules: "proposed") with the 3-Condition limit."""
import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

import engine.simulate as m
from engine.simulate import Sim, make_condition, condition_effects, effective_difficulty
from tests.test_v14_candidate import CFG, ROOT

VARIANT = 'simulation/variants/race_cards-conditions-proposed.json'
subprocess.run([sys.executable, str(Path(ROOT) / 'simulation/variants/build_condition_proposal.py')],
               check=True, capture_output=True)
CARDS = {c['id']: c for c in json.loads((Path(ROOT) / VARIANT).read_text(encoding='utf-8'))}
PROPOSED = dict(race_cards_path=VARIANT, condition_rules='proposed', condition_limit=3,
                condition_movement_per_condition=1, condition_movement_untreated_only=True,
                condition_direct_effects=False)


def card(cid):
    return copy.deepcopy(CARDS[cid])


def fixture(**extra):
    cfg = copy.deepcopy(CFG)
    cfg.update(player_count=1, **{**PROPOSED, **extra})
    sim = Sim(ROOT, cfg)
    sim.build_course()
    sim.runners = [sim.new_runner(0, 'Balanced', [])]
    sim.draw, sim.discard = [], []
    return sim, sim.runners[0]


class ProposedConditions(unittest.TestCase):
    def tearDown(self):
        Sim(ROOT, copy.deepcopy(CFG))  # restore the printed Condition rules for other tests

    def test_gashed_knee_severity_four_and_trail(self):
        fixture()
        knee = make_condition(card('CO-013'))
        self.assertEqual(knee['base_severity'], 4)
        self.assertEqual(effective_difficulty({'difficulty': 2, 'surface': 'Dirt', 'route': 'Trail'}, [knee]), 4)
        self.assertEqual(effective_difficulty({'difficulty': 2, 'surface': 'Asphalt', 'route': 'Road'}, [knee]), 2)
        self.assertEqual(condition_effects(knee, 'Push')['direct_movement'], 0)

    def test_dead_legs_and_side_stitch_cost_energy(self):
        fixture()
        legs, stitch = make_condition(card('CO-004')), make_condition(card('CO-014'))
        self.assertEqual(condition_effects(legs, 'Race')['extra_energy'], 1)
        self.assertEqual(condition_effects(legs, 'Steady')['extra_energy'], 0)
        self.assertEqual(condition_effects(stitch, 'Push')['extra_energy'], 1)
        self.assertEqual(condition_effects(stitch, 'Race')['extra_energy'], 0)
        self.assertEqual(condition_effects(legs, 'Push')['direct_movement'], 0)

    def test_hot_spot_only_the_movement_penalty(self):
        sim, r = fixture()
        spot = make_condition(card('CO-007'))
        r['active_conditions'] = [spot]
        effect = condition_effects(spot, 'Push')
        self.assertEqual((effect['direct_movement'], effect['extra_energy']), (0, 0))
        self.assertEqual(sim.condition_movement(r, sim.course[0])[0], 1)

    def test_printed_rules_restored(self):
        Sim(ROOT, copy.deepcopy(CFG))
        self.assertEqual(m.CONDITION_DEFS['Gashed Knee'][0], 5)
        from tests.test_v14_candidate import card as printed
        self.assertEqual(condition_effects(make_condition(printed('CO-013')))['direct_movement'], -1)


if __name__ == '__main__':
    unittest.main()
