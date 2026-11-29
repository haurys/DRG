"""Playtest option: active Condition Severity subtracts from the Movement Result."""
import copy
import unittest

from engine.simulate import Sim, make_condition, set_suppression
from tests.test_v14_candidate import CFG, ROOT, card


def fixture(**extra):
    cfg = copy.deepcopy(CFG)
    cfg.update(player_count=1, **extra)
    sim = Sim(ROOT, cfg)
    sim.build_course()
    sim.runners = [sim.new_runner(0, 'Balanced', [])]
    sim.draw, sim.discard = [], []
    return sim, sim.runners[0]


class SeverityMovement(unittest.TestCase):
    def segment(self, sim):
        return sim.course[0]

    def test_off_by_default(self):
        sim, r = fixture()
        r['active_conditions'] = [make_condition(card('CO-005'))]  # Blister 3
        self.assertEqual(sim.condition_movement(r, self.segment(sim))[0], 0)

    def test_full_severity_subtracts(self):
        sim, r = fixture(severity_movement_divisor=1)
        r['active_conditions'] = [make_condition(card('CO-005')), make_condition(card('CO-007'))]  # 3 + 2
        self.assertEqual(sim.condition_movement(r, self.segment(sim))[0], 5)

    def test_half_severity_rounds_up(self):
        sim, r = fixture(severity_movement_divisor=2)
        r['active_conditions'] = [make_condition(card('CO-005')), make_condition(card('CO-007'))]  # 5 -> 3
        self.assertEqual(sim.condition_movement(r, self.segment(sim))[0], 3)

    def test_gear_suppression_adds_movement_back(self):
        sim, r = fixture(severity_movement_divisor=1)
        blister = make_condition(card('CO-005'))
        r['active_conditions'] = [blister]
        set_suppression(blister, 2)
        self.assertEqual(sim.condition_movement(r, self.segment(sim))[0], 1)

    def test_preview_movement_uses_penalty(self):
        base, r0 = fixture()
        sev, r1 = fixture(severity_movement_divisor=1)
        for sim, r in ((base, r0), (sev, r1)):
            r['active_conditions'] = [make_condition(card('CO-009'))]  # Sore Feet 4
            r['pace'] = 'Steady'
        cards = [dict(card('FU-022'), use_mode='MOVEMENT')]  # Effort 8
        a = base.preview_movement(r0, cards)['movement_result']
        b = sev.preview_movement(r1, cards)['movement_result']
        self.assertEqual(a - b, 4)

    def test_direct_effects_can_be_dropped(self):
        sim, r = fixture(condition_direct_effects=False)
        r['active_conditions'] = [make_condition(card('CO-013'))]  # Gashed Knee: -> always
        self.assertEqual(sim.condition_movement(r, self.segment(sim))[1], 0)
        sim2, r2 = fixture()
        r2['active_conditions'] = [make_condition(card('CO-013'))]
        self.assertEqual(sim2.condition_movement(r2, self.segment(sim2))[1], -1)

    def test_per_condition_penalty_capped(self):
        sim, r = fixture(condition_movement_per_condition=1, condition_movement_cap=2)
        seg = self.segment(sim)
        r['active_conditions'] = [make_condition(card('CO-005'))]
        self.assertEqual(sim.condition_movement(r, seg)[0], 1)
        r['active_conditions'] += [make_condition(card('CO-007')), make_condition(card('CO-009'))]
        self.assertEqual(sim.condition_movement(r, seg)[0], 2)  # three Conditions, capped at 2

    def test_per_condition_skips_fully_treated(self):
        sim, r = fixture(condition_movement_per_condition=1, condition_movement_cap=2)
        blister = make_condition(card('CO-005'))  # Severity 3
        r['active_conditions'] = [blister]
        set_suppression(blister, 3)
        self.assertEqual(sim.condition_movement(r, self.segment(sim))[0], 0)

    def test_treated_condition_cancels_its_penalty(self):
        sim, r = fixture(condition_movement_per_condition=1, condition_movement_untreated_only=True)
        seg = self.segment(sim)
        blister, cramp = make_condition(card('CO-005')), make_condition(card('CO-001'))
        r['active_conditions'] = [blister, cramp]
        self.assertEqual(sim.condition_movement(r, seg)[0], 2)
        set_suppression(blister, 2)  # Gear attached: Severity 1 but treated
        self.assertEqual(sim.condition_movement(r, seg)[0], 1)
        cramp['current_severity'] -= 2  # Fuel lowered it
        self.assertEqual(sim.condition_movement(r, seg)[0], 0)

    def limit_fixture(self, held):
        sim, r = fixture(condition_limit=3)
        r['active_conditions'] = [make_condition(card(cid)) for cid in held]
        return sim, r

    def test_limit_drops_lowest_severity(self):
        sim, r = self.limit_fixture(['CO-007', 'CO-005', 'CO-009'])  # Hot Spot 2, Blister 3, Sore Feet 4
        sim.draw = [card('FU-001'), card('CO-001')]  # Cramp 4 drawn next
        sim.draw_one(r)
        self.assertEqual(sorted(c['title'] for c in r['active_conditions']), ['Blister', 'Cramp', 'Sore Feet'])
        self.assertIn('CO-007', [c['id'] for c in sim.discard])

    def test_limit_discards_new_when_it_is_lowest(self):
        sim, r = self.limit_fixture(['CO-005', 'CO-009', 'CO-001'])  # 3, 4, 4
        sim.draw = [card('FU-001'), card('CO-007')]  # Hot Spot 2
        sim.draw_one(r)
        self.assertEqual(len(r['active_conditions']), 3)
        self.assertNotIn('Hot Spot', [c['title'] for c in r['active_conditions']])
        self.assertIn('CO-007', [c['id'] for c in sim.discard])

    def test_no_limit_by_default(self):
        sim, r = fixture()
        r['active_conditions'] = [make_condition(card(cid)) for cid in ('CO-005', 'CO-009', 'CO-001')]
        sim.draw = [card('FU-001'), card('CO-007')]
        sim.draw_one(r)
        self.assertEqual(len(r['active_conditions']), 4)


if __name__ == '__main__':
    unittest.main()
