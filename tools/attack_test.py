"""Issue 3: stronger attack Events with low Effort, against the cards before December 29, 2026.

python tools/attack_test.py [--players 6] [--races 50]
Same seeds in every arm. "rivalry" is how much a computer runner values a nearby rival's lost space compared
with gaining one: 0 = never on purpose (how earlier tests ran), 0.5 = somewhat, 1 = as much as its own.
"""
import argparse
import collections
import copy
import json
import statistics as st
import types
from concurrent.futures import ProcessPoolExecutor

from card_use import BASE, ROOT, Tracked, engine, fast_copy, load_json

NEW_CARDS = 'simulation/variants/race_cards-draft.json'  # attack changes adopted December 29, 2026
CARDS = 'output/course-test/race_cards-old-attacks.json'
# id: (Effort, bolts) before the change; every attack cost its target 1 space, or 1 Energy.
ATTACKS = {'EV-001': (5, 2), 'EV-002': (7, 3), 'EV-011': (5, 1), 'EV-012': (7, 2), 'EV-025': (8, 3), 'EV-030': (5, 1)}
OLD_AI = {'attack_energy_min': 1}
ARMS = {'old cards, rivalry 0': (CARDS, {**OLD_AI, 'ai_attack_value': 0}),
        'old cards, rivalry 0.5': (CARDS, OLD_AI),
        'new cards, rivalry 0.5': (NEW_CARDS, {}),
        'new cards, rivalry 1': (NEW_CARDS, {'ai_attack_value': 1})}


def build_cards():
    cards = copy.deepcopy(load_json(ROOT / NEW_CARDS))
    for card in cards:
        if card['id'] in ATTACKS:
            effort, bolts = ATTACKS[card['id']]
            card.update(effort=effort, bolts=bolts, movement_energy_cost=bolts, movement_energy_icon='⚡' * bolts)
            for part in card['effect_components']:
                if part['type'] in ('direct_movement', 'energy_delta'):
                    part['value'] = -1
    (ROOT / CARDS).write_text(json.dumps(cards, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')


def race(args):
    arm, players, seed = args
    engine.copy = types.SimpleNamespace(deepcopy=fast_copy)
    path, extra = ARMS[arm]
    cfg = load_json(ROOT / 'simulation/config-working-candidate.json')
    cfg.update(player_count=players, seed=seed, race_cards_path=path, ai_slot_value=True, **{**BASE, **extra})
    sim = Tracked(ROOT, cfg)
    sim.setup()
    history = []
    while not sim.finish and not all(r.get('dnf') for r in sim.runners):
        assert sim.round < 80
        sim.run_round()
        history.append({r['player_id']: r['quarter_mile_space'] for r in sim.runners})
    out = {'arm': arm, 'seed': seed, 'rounds': sim.round, 'won': bool(sim.finish)}
    winner = sim.finish[0] if sim.finish else None
    for name, frac in (('half', 0.5), ('mile20', 0.77)):
        pos = next((p for p in history if max(p.values()) >= 104 * frac), history[-1])
        out[name] = winner is not None and pos[winner] == max(pos.values())
    spaces = sorted((min(104, v) for v in history[-1].values()), reverse=True)
    out['gap2'], out['last'] = spaces[0] - spaces[1], spaces[0] - spaces[-1]
    lead = [{k for k, v in p.items() if v == max(p.values())} for p in history]
    out['leads'] = sum(not (a & b) for a, b in zip(lead, lead[1:]))
    hits, uses = collections.Counter(), collections.Counter()
    for e in sim.events:
        p = e['payload'] or {}
        if e['type'] == 'EVENT_STAGE' and p['card'] in ATTACKS:
            hits[p['target']] += 1
            uses['spaces'] += 1
        elif e['type'] == 'EVENT_TARGET_CHOICE':
            hits[e['player_id']] += 1
            uses['energy'] += 1
        elif e['type'] == 'PLAY' and p['card']['id'] in ATTACKS and p['mode'] == 'MOVEMENT':
            uses['effort'] += 1
    out.update(attacks=sum(hits.values()), most_on_one=max(hits.values(), default=0), winner_hit=hits[winner], uses=dict(uses),
               held=sum(sim.held[k] for k in ATTACKS), dnf=sum(bool(r.get('dnf')) for r in sim.runners),
               gut=sum(e['type'] == 'GUT_MOVEMENT_STOP' for e in sim.events))
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--players', type=int, default=6)
    ap.add_argument('--races', type=int, default=50)
    a = ap.parse_args()
    build_cards()
    with ProcessPoolExecutor(10) as pool:
        rows = list(pool.map(race, [(m, a.players, 5001 + i) for i in range(a.races) for m in ARMS], chunksize=2))
    (ROOT / f'output/course-test/attacks-{a.players}p.json').write_text(json.dumps(rows), encoding='utf-8')
    base = {r['seed']: r for r in rows if r['arm'] == 'old cards, rivalry 0.5'}
    for arm in ARMS:
        g = [r for r in rows if r['arm'] == arm]
        mean = lambda k: st.mean(r[k] for r in g)
        d = [r['rounds'] - base[r['seed']]['rounds'] for r in g]
        uses = sum((collections.Counter(r['uses']) for r in g), collections.Counter())
        held = sum(r['held'] for r in g)
        ci = 1.96 * st.stdev(d) / len(d) ** .5 if len(d) > 1 else 0
        print(f"{a.players}p {arm:27} win {mean('rounds'):.2f} ({min(r['rounds'] for r in g)}-{max(r['rounds'] for r in g)}) d {st.mean(d):+.2f}+/-{ci:.2f}"
              f" | attacks {mean('attacks'):.1f} most on one {mean('most_on_one'):.1f} winner hit {mean('winner_hit'):.1f}"
              f" | cards drawn {held / len(g):.1f}: attack {100 * (uses['spaces'] + uses['energy']) / held:.0f}% effort {100 * uses['effort'] / held:.0f}%"
              f" (spaces {uses['spaces']} energy {uses['energy']}) | half leader wins {100 * mean('half'):.0f}% mile20 {100 * mean('mile20'):.0f}%"
              f" | leads {mean('leads'):.2f} gap2 {mean('gap2'):.1f} last {mean('last'):.0f} | gut {mean('gut'):.2f} dnf {sum(r['dnf'] for r in g)}")
