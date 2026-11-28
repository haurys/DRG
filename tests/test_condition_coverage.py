"""Condition coverage variant: every Condition has a preventing card and a treatment."""
import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

import engine.simulate as m
from engine.simulate import Sim, make_condition, CONDITION_DEFS
from tests.test_v14_candidate import CFG, ROOT

VARIANT = 'simulation/variants/race_cards-coverage.json'
subprocess.run([sys.executable, str(Path(ROOT) / 'simulation/variants/build_condition_coverage.py')],
               check=True, capture_output=True)
CARDS = {c['id']: c for c in json.loads((Path(ROOT) / VARIANT).read_text(encoding='utf-8'))}


def card(cid):
    return copy.deepcopy(CARDS[cid])


def fixture(**extra):
    cfg = copy.deepcopy(CFG)
    cfg.update(player_count=1, race_cards_path=VARIANT, **extra)
    sim = Sim(ROOT, cfg)
    sim.build_course()
    sim.runners = [sim.new_runner(0, 'Balanced', [])]
    sim.draw, sim.discard = [], []
    return sim, sim.runners[0]


class Coverage(unittest.TestCase):
    def test_every_condition_has_prevention_and_treatment(self):
        sim, _ = fixture(aid_remedies_add=['Cold Chills'])
        prevented = set().union(*sim.slot_prevents.values())
        treated = (set(m.FUEL_REMEDY.values()) | {t for t, _ in m.FUEL_SEVERITY.values()}
                   | {t for title in m.ATTACHMENT for t in m.attach_targets(title)})
        aid = sim.station_zero_remedies['Aid'] | set(sim.station_aid_reductions)
        for title in CONDITION_DEFS:
            with self.subTest(condition=title):
                self.assertIn(title, prevented)
                self.assertTrue(title in treated or title in aid)

    def test_training_prevents_condition(self):
        sim, r = fixture()
        sim.install_training(r, card('TR-001'))  # Long Run: Prevent Nausea
        sim.draw = [card('FU-001'), card('CO-012')]
        sim.draw_one(r)
        self.assertEqual(r['active_conditions'], [])
        prevent = [e for e in sim.events if e['type'] == 'CONDITION_PREVENT'][-1]
        self.assertEqual(prevent['payload']['source'], 'Long Run')

    def test_orange_slice_remedies_nausea_despite_nausea(self):
        sim, r = fixture()
        r['active_conditions'] = [make_condition(card('CO-012'))]
        self.assertFalse(sim.use_fuel(r, card('FU-001')))  # other Fuel still blocked
        self.assertTrue(sim.use_fuel(r, card('FU-021'), 'remedy'))
        self.assertEqual(r['active_conditions'], [])

    def test_sports_drink_remedies_side_stitch(self):
        sim, r = fixture()
        r['active_conditions'] = [make_condition(card('CO-014'))]
        sim.use_fuel(r, card('FU-013'), 'remedy')
        self.assertEqual(r['active_conditions'], [])

    def test_energy_chews_lower_dead_legs(self):
        sim, r = fixture()
        legs = make_condition(card('CO-004'))
        r['active_conditions'] = [legs]
        sim.use_fuel(r, card('FU-004'), 'severity')
        self.assertEqual(legs['current_severity'], 3)
        self.assertIn(legs, r['active_conditions'])  # Dead Legs is permanent

    def test_support_insoles_slot_or_attach(self):
        sim, r = fixture()
        sore = make_condition(card('CO-009'))
        r['active_conditions'] = [sore]
        self.assertTrue(sim.attach_gear(r, card('GE-020'), sore))
        self.assertEqual(sore['effective_severity'], 2)
        r['hand'] = [card('GE-020')]
        self.assertIn('gear', {p['action'] for p in sim.treat_candidates(r) if p})

    def test_elastic_wrap_attaches_to_ankle_or_knee(self):
        for cid in ('CO-015', 'CO-013'):
            with self.subTest(condition=cid):
                sim, r = fixture()
                cond = make_condition(card(cid))
                r['active_conditions'] = [cond]
                self.assertTrue(sim.attach_gear(r, card('GE-017'), cond))
                self.assertEqual(cond['effective_severity'], cond['current_severity'] - 2)
        sim, r = fixture()
        ankle, knee = make_condition(card('CO-015')), make_condition(card('CO-013'))
        r['active_conditions'] = [ankle, knee]
        r['hand'] = [card('GE-017')]
        targets = {p['condition_id'] for p in sim.treat_candidates(r) if p and p['action'] == 'attach'}
        self.assertEqual(targets, {ankle['id'], knee['id']})
        self.assertFalse(sim.attach_gear(r, card('GE-017'), make_condition(card('CO-003'))))

    def test_aid_option_removes_cold_chills(self):
        sim, r = fixture(aid_remedies_add=['Cold Chills'])
        chills = make_condition(card('CO-011'))
        r['active_conditions'] = [chills]
        sim.station_remedy(r, chills, 'Aid')
        self.assertEqual(r['active_conditions'], [])

    def test_printed_cards_unchanged(self):
        from tests.test_v14_candidate import card as printed, fixture as printed_fixture
        sim, r = printed_fixture()
        r['active_conditions'] = [make_condition(printed('CO-012'))]
        self.assertFalse(sim.use_fuel(r, printed('FU-021'), 'remedy'))
        self.assertEqual(m.ATTACHMENT['Recovery Sleeves'], ('Tight Calf', 1))


if __name__ == '__main__':
    unittest.main()
