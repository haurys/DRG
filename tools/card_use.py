"""Per-card use: how often each card that reaches a hand is slotted, attached, used for Effect, played for
Effort, or never played. Runs the original-equation setup (slots preserve Energy, three Paces: no Easy).

python tools/card_use.py --cards simulation/variants/race_cards-bolts-v2.json --output output/card-use/NAME.json
    [--races 150] [--players 6] [--set KEY=JSON ...]

"unused" = held minus plays from hand. effort_slot (a slotted card later played for Effort) is a second use
of a card already counted as slotted, so it is not subtracted.
"""
import argparse
import collections
import json
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'simulation/variants'))
import types  # noqa: E402

import engine.simulate as engine  # noqa: E402
from engine.simulate import Sim, load_json  # noqa: E402
from build_severity_scaled import SEVERITY  # noqa: E402

BASE = {'condition_severity': SEVERITY, 'severity_movement_divisor': 1, 'condition_movement_per_condition': 0,
        'condition_movement_untreated_only': False, 'training_effort_bonus': 0, 'gear_difficulty_reduction': 0,
        'slot_preserve_energy': True, 'ai_attack_value': 0.5, 'attack_energy_min': 6,
        'always_event_effect': True, 'ai_help_last': True,  # Events give Effort and Effect
        'pace': {'Steady': {'modifier': 1, 'energy_cost': 0},
                 'Race': {'modifier': 3, 'energy_cost': -1}, 'Push': {'modifier': 4, 'energy_cost': -2}}}


REAL_COPY = engine.copy.deepcopy


def fast_copy(o):
    """deepcopy for plain runner state, about 3x faster per race. Printed cards are shared, as play never
    changes them. Event logs matched deepcopy exactly on seeds 2001-2003."""
    kind = type(o)
    if kind is dict:
        return o if 'family' in o and 'effort' in o else {k: fast_copy(v) for k, v in o.items()}
    if kind is list:
        return [fast_copy(v) for v in o]
    if kind in (str, int, float, bool, type(None)):
        return o
    if kind is tuple:
        return tuple(fast_copy(v) for v in o)
    return REAL_COPY(o)


class Tracked(Sim):
    def new_runner(self, index, profile, hand):
        self.held = getattr(self, 'held', collections.Counter())
        self.held.update(c['id'] for c in hand)
        return super().new_runner(index, profile, hand)

    def draw_one(self, runner, replacement=False):
        before = {id(c) for c in runner['hand']}
        result = super().draw_one(runner, replacement)
        self.held.update(c['id'] for c in runner['hand'] if id(c) not in before)
        return result


def run(args):
    path, players, seed, extra = args
    engine.copy = types.SimpleNamespace(deepcopy=fast_copy)
    cfg = load_json(ROOT / 'simulation/config-working-candidate.json')
    cfg.update(player_count=players, seed=seed, race_cards_path=path, **{**BASE, **extra})
    sim = Tracked(ROOT, cfg)
    sim.run()
    use, totals = collections.defaultdict(collections.Counter), collections.Counter()
    for event in sim.events:
        p, kind = event['payload'] or {}, event['type']
        if kind == 'TREAT_PREPARE' and p.get('card'):
            use[p['card']][{'training': 'slot', 'gear': 'slot'}.get(p['action'], p['action'])] += 1
        elif kind == 'PLAY':
            source = p.get('source', 'hand')
            use[p['card']['id']]['effect' if p['mode'] != 'MOVEMENT' else
                                 'effort' if source == 'hand' else 'effort_slot'] += 1
        elif kind == 'CONDITION_REACT':
            use[p['source_card']]['react'] += 1
        if kind in ('CONDITION_APPLY', 'CONDITION_PREVENT', 'CONDITION_REACT'):
            totals[kind] += 1
        elif kind == 'PACE_PAYMENT':
            totals['pace:' + p['selected_pace']] += 1
    totals['finished'] = sum(bool(r['finished']) for r in sim.runners)
    totals['runners'] = len(sim.runners)
    return {k: dict(v) for k, v in use.items()}, dict(sim.held), dict(totals), sim.round


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--cards', required=True)
    ap.add_argument('--output', required=True)
    ap.add_argument('--races', type=int, default=150)
    ap.add_argument('--players', type=int, default=6)
    ap.add_argument('--set', action='append', default=[])
    a = ap.parse_args()
    extra = {k: json.loads(v) for k, v in (s.split('=', 1) for s in a.set)}
    use, held, totals, rounds = collections.defaultdict(collections.Counter), collections.Counter(), collections.Counter(), []
    with ProcessPoolExecutor() as pool:
        for u, h, t, r in pool.map(run, [(a.cards, a.players, 2001 + i, extra) for i in range(a.races)]):
            for cid, c in u.items():
                use[cid].update(c)
            held.update(h)
            totals.update(t)
            rounds.append(r)
    cards = {}
    for cid in sorted(held):
        played = sum(v for k, v in use[cid].items() if k != 'effort_slot')
        cards[cid] = {'held': held[cid], **use[cid], 'unused': held[cid] - played}
    out = Path(a.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({'cards_file': a.cards, 'set': extra, 'races': a.races, 'players': a.players,
                               'rounds_mean': statistics.mean(rounds), 'totals': totals, 'cards': cards}, indent=1),
                   encoding='utf-8')
    print(out.name, 'rounds', round(statistics.mean(rounds), 2), dict(totals))
