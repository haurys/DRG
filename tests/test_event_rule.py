"""Events give Effort and Effect together; weather and Congestion hit everyone; Helpful Runner moves another runner."""
import copy
import unittest
from pathlib import Path

from engine.simulate import EVENT_OPTIONS, Sim, active_effect_cards, load_json

ROOT = Path(__file__).resolve().parents[1]


def fixture():
    cfg = load_json(ROOT / 'simulation/config-working-candidate.json')
    cfg.update(player_count=3, seed=1, always_event_effect=True, ai_help_last=True,
               race_cards_path='simulation/variants/race_cards-draft.json')
    sim = Sim(ROOT, cfg)
    sim.setup()
    sim.round = 1
    return sim


def play(sim, event_id, target=None):
    card = copy.deepcopy(sim.card(event_id))
    card['use_mode'] = 'MOVEMENT'
    return card, sim.resolve_event_play(sim.runners[0], card, target)


class EventRule(unittest.TestCase):
    def tearDown(self):
        EVENT_OPTIONS['always_effect'] = False

    def test_effort_play_also_gives_the_effect(self):
        sim = fixture()
        cards = [{**sim.card(i), 'use_mode': 'MOVEMENT'} for i in ('EV-003', 'TR-001')]
        self.assertEqual([c['id'] for c in active_effect_cards(cards)], ['EV-003'])

    def test_hot_spell_costs_everyone_unless_protected(self):
        sim = fixture()
        singlet = sim.card('GE-015')
        for r in sim.runners:
            r.update(energy=10, active_training=[], equipped_gear=[])
        sim.runners[2]['equipped_gear'] = [{'card': singlet, 'installed_turn': 0, 'remaining_turns': None}]
        play(sim, 'EV-006')
        sim.start_round()
        losses = {e['player_id']: e['payload']['actual_loss'] for e in sim.events if e['type'] == 'GLOBAL_WEATHER'}
        self.assertEqual([losses[r['player_id']] for r in sim.runners], [1, 1, 0])

    def test_current_set_is_13_good_13_bad_4_rival(self):
        events = [c for c in fixture().cards if c['family'] == 'Event']
        kinds = [c['event_balance'] for c in events]
        self.assertEqual([kinds.count(k) for k in ('good', 'bad', 'rival')], [13, 13, 4])
        self.assertEqual(sorted(c['card_number'] for c in events), [f'EV-{n:03}' for n in range(1, 31)])

    def test_rival_cards_cost_their_player_only_when_they_hit(self):
        for target_left, energy, spaces in ((True, 9, -1), (False, 10, 0)):
            sim = fixture()
            a, b, c = sim.runners
            for r in (b, c):
                r['finished'] = not target_left
            a['energy'] = 10
            play(sim, 'EV-001')
            card, _ = play(sim, 'EV-025', c if target_left else None)
            self.assertEqual(a['energy'], energy)
            self.assertEqual(sim.event_current_effects(a, [card])[1], spaces)

    def test_congestion_slows_everyone_next_round_only(self):
        sim = fixture()
        card, _ = play(sim, 'EV-009')
        self.assertEqual(sim.event_current_effects(sim.runners[0], [card])[1], 0)
        sim.round = 2
        self.assertEqual([sim.event_current_effects(r, [])[1] for r in sim.runners], [-1, -1, -1])
        sim.round = 3
        self.assertEqual(sim.event_current_effects(sim.runners[1], [])[1], 0)

    def test_helpful_runner_moves_the_one_farthest_back(self):
        sim = fixture()
        for r, space in zip(sim.runners, (5, 9, 2)):
            r['quarter_mile_space'] = space
        play(sim, 'EV-020')
        sim.round = 2
        self.assertEqual([sim.event_current_effects(r, [])[1] for r in sim.runners], [0, 0, 1])


if __name__ == '__main__':
    unittest.main()
