"""Pace playtest options: no Push two rounds in a row, AI pacing plan, AI Energy budget weight."""
import copy
import unittest

from engine.simulate import Sim
from tests.test_v14_candidate import CFG, ROOT, card

PACE = {'Easy': {'modifier': 0, 'energy_cost': 0, 'energy_gain': 1}, 'Steady': {'modifier': 1, 'energy_cost': 0},
        'Race': {'modifier': 3, 'energy_cost': -1}, 'Push': {'modifier': 4, 'energy_cost': -2}}


def fixture(**extra):
    cfg = copy.deepcopy(CFG)
    cfg.update(player_count=1, pace=PACE, easy_max_energy=3, **extra)
    sim = Sim(ROOT, cfg)
    sim.build_course()
    sim.runners = [sim.new_runner(0, 'Balanced', [])]
    sim.draw, sim.discard = [], []
    return sim, sim.runners[0]


class PaceOptions(unittest.TestCase):
    def test_push_not_offered_after_push(self):
        sim, r = fixture(push_no_repeat=True)
        r['energy'], r['previous_pace'] = 15, 'Push'
        options, selected = sim.choose_pace(r)
        self.assertNotIn('Push', {o['pace'] for o in options})
        self.assertNotEqual(selected, 'Push')

    def test_push_offered_after_other_pace(self):
        sim, r = fixture(push_no_repeat=True)
        r['energy'], r['previous_pace'] = 15, 'Race'
        options, _ = sim.choose_pace(r)
        self.assertIn('Push', {o['pace'] for o in options})

    def test_pacing_plan_drops_paces_over_budget(self):
        sim, r = fixture(ai_pace_budget={'income_per_turn': 0, 'quarters_per_turn': 8})
        r['energy'] = 13  # 104 quarters / 8 = 13 turns left -> 1 Energy per turn
        options, _ = sim.choose_pace(r)
        self.assertEqual({o['pace'] for o in options}, {'Steady', 'Race'})

    def test_energy_weight_changes_score_only_when_set(self):
        base, r0 = fixture()
        heavy, r1 = fixture(ai_energy_weight=10)
        for r in (r0, r1):
            r['energy'] = 12
            r['hand'] = [card('FU-022'), card('FU-003'), card('TR-019')]
        a = dict((o['pace'], o['score']) for o in base.choose_pace(r0)[0])
        b = dict((o['pace'], o['score']) for o in heavy.choose_pace(r1)[0])
        self.assertGreater(b['Steady'] - b['Push'], a['Steady'] - a['Push'])


if __name__ == '__main__':
    unittest.main()
