"""Original equation playtest: Movement = Effort + Pace - Difficulty - Severity, Severity on a 1-3 scale,
and the option of Energy (not Movement) bonuses for installed Training and Gear."""
import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

import engine.simulate as m
from engine.simulate import Sim, make_condition, set_suppression
from tests.test_v14_candidate import CFG, ROOT

VARIANT = 'simulation/variants/race_cards-severity-scaled.json'
WC_PACE = json.loads((Path(ROOT) / 'simulation/config-working-candidate.json').read_text(encoding='utf-8'))['pace']
subprocess.run([sys.executable, str(Path(ROOT) / 'simulation/variants/build_severity_scaled.py')],
               check=True, capture_output=True)
sys.path.insert(0, str(Path(ROOT) / 'simulation/variants'))
from build_severity_scaled import SEVERITY  # noqa: E402

CARDS = {c['id']: c for c in json.loads((Path(ROOT) / VARIANT).read_text(encoding='utf-8'))}
ORIGINAL = dict(race_cards_path=VARIANT, condition_rules='proposed', condition_severity=SEVERITY,
                condition_limit=3, severity_movement_divisor=1, condition_direct_effects=False)


def card(cid):
    return copy.deepcopy(CARDS[cid])


def fixture(**extra):
    cfg = copy.deepcopy(CFG)
    cfg.update(player_count=1, **{**ORIGINAL, **extra})
    sim = Sim(ROOT, cfg)
    sim.build_course()
    sim.runners = [sim.new_runner(0, 'Balanced', [])]
    sim.draw, sim.discard = [], []
    return sim, sim.runners[0]


class OriginalEquation(unittest.TestCase):
    def tearDown(self):
        Sim(ROOT, copy.deepcopy(CFG))  # restore printed Condition rules for other tests

    def test_scaled_severity_subtracts_directly(self):
        sim, r = fixture()
        r['active_conditions'] = [make_condition(card('CO-015')), make_condition(card('CO-005'))]  # 3 + 1
        self.assertEqual(sim.condition_movement(r, sim.course[0])[0], 4)

    def test_treatment_lowers_the_subtraction(self):
        sim, r = fixture()
        ankle = make_condition(card('CO-015'))  # Twisted Ankle 3
        r['active_conditions'] = [ankle]
        set_suppression(ankle, 2)  # Elastic Wrap
        self.assertEqual(sim.condition_movement(r, sim.course[0])[0], 1)

    def test_scale_restored_without_option(self):
        Sim(ROOT, copy.deepcopy(CFG))
        self.assertEqual(m.CONDITION_DEFS['Twisted Ankle'][0], 7)

    def test_install_energy_bonus_per_card_and_cap(self):
        sim, r = fixture(install_energy_per_card=1, install_energy_cap=2)
        for cid in ('TR-005', 'TR-006'):
            sim.install_training(r, card(cid))
        sim.equip_gear(r, card('GE-009'))
        bonus = sum(a for cid, a in sim.installed_energy(r) if cid.startswith('install-bonus:'))
        self.assertEqual(bonus, 2)
        before = r['energy']
        sim.apply_installed_energy(r)
        self.assertGreaterEqual(r['energy'] - before, 2)

    def test_slot_gains_bolts_once(self):
        sim, r = fixture(slot_gain_bolts=True)
        before = r['energy']
        sim.install_training(r, card('TR-001'))  # Effort 7: 2 bolts
        self.assertEqual(r['energy'] - before, 2)
        self.assertFalse([cid for cid, _ in sim.installed_energy(r) if cid.startswith('install-bonus:')])

    def test_slot_bolts_every_turn(self):
        sim, r = fixture(slot_bolts_per_turn=True)
        sim.install_training(r, card('TR-001'))  # 2 bolts
        sim.equip_gear(r, card('GE-003'))  # Effort 4: 1 bolt
        bonus = sum(a for cid, a in sim.installed_energy(r) if cid.startswith('install-bonus:'))
        self.assertEqual(bonus, 3)

    def test_slot_preserves_pace_then_card_costs(self):
        sim, r = fixture(slot_preserve_energy=True, pace=WC_PACE)
        sim.install_training(r, card('TR-001'))  # 2 bolts preserved
        cost = sim.pace_cost(r, 'Push')  # Push costs 2
        self.assertEqual((cost['final'], cost['slot_leftover']), (0, 0))
        cost = sim.pace_cost(r, 'Race')  # Race costs 1, less Long Run's own printed saving
        before_slots = max(0, cost['base'] - len(cost['preservation_sources']))
        self.assertEqual((cost['final'], cost['slot_leftover']), (0, 2 - before_slots))
        self.assertEqual(sim.preserved_card_cost(r, 'Race', 3), 3 - (2 - before_slots))

    def test_current_rules_have_no_easy_pace(self):
        self.assertEqual(list(WC_PACE), ['Steady', 'Race', 'Push'])

    def test_slot_preserve_never_gains(self):
        sim, r = fixture(slot_preserve_energy=True, pace=WC_PACE, easy_recover_max_energy=None)
        sim.install_training(r, card('TR-001'))
        r['energy'] = 10
        self.assertEqual(sim.pace_cost(r, 'Steady')['final'], 0)
        self.assertEqual(sim.preserved_card_cost(r, 'Steady', 0), 0)
        no_gain = {**WC_PACE, 'Easy': {'modifier': 0, 'energy_cost': 0}}
        sim, r = fixture(slot_preserve_energy=True, pace=no_gain)
        sim.install_training(r, card('TR-001'))
        self.assertEqual(sim.pace_cost(r, 'Easy')['final'], 0)

    def test_card_bolts_override_effort_tiers(self):
        c = card('TR-001')  # Effort 7: 2 bolts by tier
        self.assertEqual(m.movement_energy_cost(c), 2)
        c['bolts'] = 0
        self.assertEqual(m.movement_energy_cost(c), 0)

    def test_react_prevent_trades_held_gear_for_the_condition(self):
        for on in (True, False):
            sim, r = fixture(react_prevent=on)
            socks = card('GE-003')
            r['hand'] = [socks]
            sim.draw = [card('TR-005'), card('CO-005')]  # Blister is drawn first
            sim.draw_one(r)
            self.assertEqual([c['title'] for c in r['active_conditions']], [] if on else ['Blister'])
            self.assertEqual('GE-003' in [c['id'] for c in r['hand']], not on)
            self.assertEqual(sorted(c['id'] for c in sim.discard), ['CO-005', 'GE-003'] if on else [])

    def test_react_ignores_gear_that_does_not_prevent_it(self):
        sim, r = fixture(react_prevent=True)
        r['hand'] = [card('GE-003')]
        sim.draw = [card('TR-005'), card('CO-001')]  # Cramp; Socks only stop Blister
        sim.draw_one(r)
        self.assertEqual([c['title'] for c in r['active_conditions']], ['Cramp'])
        self.assertIn('GE-003', [c['id'] for c in r['hand']])

    def test_react_during_tough_decision_swap(self):
        sim, r = fixture(react_prevent=True)
        r['hand'] = [card('TR-017'), card('GE-003')]  # both would be swapped
        sim.draw = [card('TR-005'), card('TR-006'), card('CO-005')]
        cycled = m.tough_decision_cycle(r['hand'])
        self.assertEqual([c['id'] for c in cycled][-1], 'GE-003')  # Socks go second, after the Blister draw
        sim.after_movement_events(r, [card('EV-017')], {})
        self.assertEqual([c['id'] for c in r['hand']], ['TR-006'])
        self.assertFalse(r['active_conditions'])

    def test_long_run_extra_paces(self):
        for extra, push in (({}, False), ({'long_run_extra_paces': ['Push']}, True)):
            sim, r = fixture(pace=WC_PACE, **extra)
            sim.install_training(r, card('TR-001'))
            self.assertIn('Long Run', sim.pace_preservation(r, 'Race'))
            self.assertEqual('Long Run' in sim.pace_preservation(r, 'Push'), push)

    def test_no_install_energy_by_default(self):
        sim, r = fixture()
        sim.install_training(r, card('TR-005'))
        self.assertFalse([cid for cid, _ in sim.installed_energy(r) if cid.startswith('install-bonus:')])


if __name__ == '__main__':
    unittest.main()
