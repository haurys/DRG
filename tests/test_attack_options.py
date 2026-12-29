"""Attack Events take the spaces or Energy printed on the card, in the baseline and draft card sets."""
import copy
import unittest

from engine.simulate import Sim, load_json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def fixture(**extra):
    cfg = load_json(ROOT / 'simulation/config-working-candidate.json')
    cfg.update(player_count=2, seed=1, **extra)
    sim = Sim(ROOT, cfg)
    sim.setup()
    sim.round = 1
    return sim, sim.runners[0], sim.runners[1]


def play(sim, source, target, event_id):
    card = copy.deepcopy(sim.card(event_id))
    card['use_mode'] = 'EFFECT'
    return sim.resolve_event_play(source, card, target)


DRAFT = {'race_cards_path': 'simulation/variants/race_cards-draft.json'}


class AttackEvents(unittest.TestCase):
    def test_spaces_lost(self):
        for event_id, extra, loss in (('EV-001', {}, -1), ('EV-001', DRAFT, -3), ('EV-030', DRAFT, -2)):
            sim, a, b = fixture(**extra)
            play(sim, a, b, event_id)
            sim.round = 2
            self.assertEqual(sim.event_current_effects(b, [])[1], loss, (event_id, extra))

    def test_potholes_energy_or_spaces(self):
        for energy, extra, left, staged in ((5, {}, 4, 0), (0, {}, 0, 1), (2, DRAFT, 0, 0), (1, DRAFT, 1, 1),
                                            (5, {**DRAFT, 'attack_energy_min': 6}, 5, 1)):
            sim, a, b = fixture(**extra)
            b['energy'] = energy
            play(sim, a, b, 'EV-011')
            self.assertEqual((b['energy'], len(b['staged_events'])), (left, staged), (energy, extra))


if __name__ == '__main__':
    unittest.main()
