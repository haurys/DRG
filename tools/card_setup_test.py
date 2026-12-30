"""Find the best Effort, bolts and Effect for the cards tied to the course's surface.

Ground (Muddy, Rocky...) was also tried and did no better than Rolling, so it left the game on December 29, 2026.

python tools/card_setup_test.py use [--races 300]       every race gives each card a random setup; how often is it slotted?
python tools/card_setup_test.py strength [--races 24]   half the field starts with the card slotted, half with it in hand
python tools/card_setup_test.py set [--races 48]         current cards against the best set, same seeds

Races alternate marathon decks (rotating) and random courses. A healthy card is slotted about 15-35% of the
times it is drawn (the range of most Training and Gear) on both, and slotting it is worth about as much as running with it.
"""
import argparse
import collections
import copy
import itertools
import json
import random
import statistics as st
import types
from concurrent.futures import ProcessPoolExecutor

from card_use import BASE, ROOT, engine, fast_copy, load_json
from course_test import COURSES, CourseSim


def gain(n=1, **where):
    return {'type': 'energy_gain', 'energy_delta': n, **where}


EFFECTS = {
    'Trail Runs': {'Trail +1': gain(route='Trail'), 'Trail/Rolling +1': gain(route='Trail', or_elevation=['Rolling'])},
    'Trail Shoes': {'Trail +2': gain(2, route='Trail'), 'Trail/Rolling +1': gain(route='Trail', or_elevation=['Rolling']),
                    'Trail/Rolling +2': gain(2, route='Trail', or_elevation=['Rolling'])},
    'Road Trainers': {'Asphalt +1': gain(surface='Asphalt'),
                      'Asphalt Race free': {'type': 'pace_preserve', 'pace': 'Race', 'surface': 'Asphalt', 'energy_delta': 1},
                      'Asphalt at Race +1': gain(surface='Asphalt', pace='Race')},
    'Support Insoles': {'Concrete +1': gain(surface='Concrete'), 'Concrete +2': gain(2, surface='Concrete'),
                        'Hard +1': gain(surface=['Concrete', 'Brick', 'Cobblestone'])},
}
EFFORT = {'Trail Runs': (4, 5, 6), 'Trail Shoes': (4, 5, 6, 7), 'Road Trainers': (5, 6, 7), 'Support Insoles': (4, 5, 6)}
BOLTS = (1, 2, 3)
CONDITIONS = {'Sore Feet': {'Concrete/Asphalt': {'surface': ['Concrete', 'Asphalt']}, 'Concrete': {'surface': ['Concrete']}},
              'Gashed Knee': {'Trail': {'route': ['Trail']},
                              'Trail/Descent': {'route': ['Trail'], 'or_elevation': ['Descent', 'Steep Descent']}}}
# CURRENT = the cards before BEST was adopted on December 29, 2026.
CURRENT = {'Trail Runs': (5, 2, 'Trail +1'), 'Trail Shoes': (7, 1, 'Trail +2'), 'Road Trainers': (7, 1, 'Asphalt +1'),
           'Support Insoles': (6, 1, 'Concrete +1'), 'Sore Feet': 'Concrete/Asphalt', 'Gashed Knee': 'Trail'}
BEST = {'Trail Runs': (5, 2, 'Trail/Rolling +1'), 'Trail Shoes': (7, 2, 'Trail/Rolling +1'),
        'Road Trainers': (7, 2, 'Asphalt +1'), 'Support Insoles': (6, 2, 'Concrete +1'),
        'Sore Feet': 'Concrete', 'Gashed Knee': 'Trail/Descent'}
SETUPS = [('Trail Runs', CURRENT['Trail Runs']), ('Trail Runs', BEST['Trail Runs']),
          ('Trail Shoes', CURRENT['Trail Shoes']), ('Trail Shoes', BEST['Trail Shoes']), ('Trail Shoes', (7, 2, 'Trail/Rolling +2')),
          ('Road Trainers', CURRENT['Road Trainers']), ('Road Trainers', BEST['Road Trainers']),
          ('Road Trainers', (7, 2, 'Asphalt at Race +1')),
          ('Support Insoles', CURRENT['Support Insoles']), ('Support Insoles', BEST['Support Insoles'])]
REAL_LOAD = engine.load_json


def apply_setup(cards, setup):
    for card in cards:
        s = setup.get(card['title'])
        if s is None:
            continue
        if card['title'] in CONDITIONS:
            card['effect_components'][0] = {'type': 'difficulty_delta', 'difficulty_delta': 2, **CONDITIONS[card['title']][s]}
        else:
            effort, bolts, effect = s
            card.update(effort=effort, bolts=bolts, movement_energy_cost=bolts, movement_energy_icon='⚡' * bolts)
            card['effect_components'][0] = copy.deepcopy(EFFECTS[card['title']][effect])
    return cards


def make_sim(kind, seed, setup):
    engine.copy = types.SimpleNamespace(deepcopy=fast_copy)
    cfg = load_json(ROOT / 'simulation/config-working-candidate.json')
    cfg.update(player_count=6, seed=seed, race_cards_path='simulation/variants/race_cards-draft.json', ai_slot_value=True, **BASE)
    engine.load_json = lambda path: (apply_setup(REAL_LOAD(path), setup) if str(path).endswith('race_cards-draft.json')
                                     else REAL_LOAD(path))
    try:
        sim = CourseSim(ROOT, cfg)
    finally:
        engine.load_json = REAL_LOAD
    if kind == 'marathon':
        courses = load_json(COURSES)
        sim.major = courses[sorted(courses)[seed % 8]]
    sim.setup()
    return sim


def finish(sim, watch=None):
    while not sim.finish and not all(r.get('dnf') for r in sim.runners):
        assert sim.round < 80
        if watch:
            watch()
        sim.run_round()


def use_race(args):
    kind, seed, *fixed = args
    rng = random.Random(seed * 31 + 7)
    setup = {t: (rng.choice(EFFORT[t]), rng.choice(BOLTS), rng.choice(list(EFFECTS[t]))) for t in EFFECTS}
    setup.update({t: rng.choice(list(CONDITIONS[t])) for t in CONDITIONS})
    setup = fixed[0] if fixed else setup
    sim = make_sim(kind, seed, setup)
    active, bite = collections.Counter(), collections.Counter()

    def watch():
        for r in sim.runners:
            if r['finished'] or r.get('dnf'):
                continue
            mile = sim.course[min(25, r['quarter_mile_space'] // 4)]
            for c in r['active_conditions']:
                if c['title'] in CONDITIONS and c['effective_severity'] > 0:
                    active[c['title']] += 1
                    bite[c['title']] += engine.condition_effects(c, surface=mile['surface'], route=mile['route'],
                                                                 elevation=mile['elevation'])['difficulty_penalty'] > 0
    finish(sim, watch)
    title = {c['id']: c['title'] for c in sim.cards}
    slots = collections.Counter(title[e['payload']['card']] for e in sim.events if e['type'] == 'TREAT_PREPARE'
                                and e['payload'].get('action') in ('training', 'gear') and e['payload'].get('card'))
    held = collections.Counter()
    for cid, n in sim.held.items():
        held[title[cid]] += n
    spaces = sorted((min(104, r['quarter_mile_space']) for r in sim.runners), reverse=True)
    return {'gap2': spaces[0] - spaces[1], 'dnf': sum(bool(r.get('dnf')) for r in sim.runners),
            'kind': kind, 'seed': seed, 'setup': setup, 'slots': {t: slots[t] for t in EFFECTS},
            'held': {t: held[t] for t in EFFECTS}, 'active': dict(active), 'bite': dict(bite), 'rounds': sim.round,
            'gut': sum(e['type'] == 'GUT_MOVEMENT_STOP' for e in sim.events)}


def strength_race(args):
    kind, seed, name, title, setup, flip = args
    sim = make_sim(kind, seed, {**CURRENT, title: tuple(setup)})
    model = next(c for c in sim.cards if c['title'] == title)
    slotted = [r for i, r in enumerate(sim.runners) if i % 2 == flip]
    for i, r in enumerate(sim.runners):
        card = {**model, 'id': f"{model['id']}-extra{i}"}
        sim.cards.append(card)
        if r in slotted:
            r['active_training' if card['family'] == 'Training' else 'equipped_gear'].append(
                {'card': card, 'installed_turn': 0, 'remaining_turns': None})
        else:
            r['hand'].append(card)
    ids = {r['player_id'] for r in slotted}
    finish(sim)
    pos = {r['player_id']: min(104, r['quarter_mile_space']) for r in sim.runners}
    return {'kind': kind, 'seed': seed, 'name': name, 'won': bool(sim.finish) and sim.finish[0] in ids,
            'edge': st.mean(v for k, v in pos.items() if k in ids) - st.mean(v for k, v in pos.items() if k not in ids)}


def report_use(rows):
    for title in EFFECTS:
        print(f'\n{title}: % slotted when drawn (marathon / random, draws)')
        for axis, name in enumerate(('Effort', 'bolts', 'Effect')):
            values = (EFFORT[title], BOLTS, list(EFFECTS[title]))[axis]
            print('  ' + name + ': ' + '; '.join(f"{v}: " + ' / '.join(rate(rows, title, k, {axis: v}) for k in ('marathon', 'random')) for v in values))
        table = []
        for combo in itertools.product(EFFORT[title], BOLTS, EFFECTS[title]):
            table.append((combo, *(fit(rows, title, k, combo) for k in ('marathon', 'random'))))
        print('  estimated: ' + '; '.join(f'{e}/{b}/{x} {100 * m:.0f}/{100 * r:.0f}' for (e, b, x), m, r in table))
    for title in CONDITIONS:
        for v in CONDITIONS[title]:
            for k in ('marathon', 'random'):
                g = [r for r in rows if r['kind'] == k and r['setup'][title] == v]
                a, b = (sum(r[f].get(title, 0) for r in g) for f in ('active', 'bite'))
                print(f"{title} {v} {k}: untreated turns {a}, bites {100 * b / max(1, a):.0f}% | rounds {st.mean(r['rounds'] for r in g):.2f} gut {st.mean(r['gut'] for r in g):.2f} ({len(g)} races)")


def pick(rows, title, kind, want):
    g = [r for r in rows if r['kind'] == kind and all(r['setup'][title][a] == v for a, v in want.items())]
    return sum(r['slots'][title] for r in g), sum(r['held'][title] for r in g)


def rate(rows, title, kind, want):
    s, h = pick(rows, title, kind, want)
    return f'{100 * s / max(1, h):.0f}%({h})'


def fit(rows, title, kind, combo):
    """Main-effects estimate: overall odds times each axis's odds ratio."""
    odds = lambda s, h: (s + .5) / (h - s + .5)
    base = odds(*pick(rows, title, kind, {}))
    out = base
    for axis, v in enumerate(combo):
        out *= odds(*pick(rows, title, kind, {axis: v})) / base
    return out / (1 + out)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('part', choices=('use', 'strength', 'set'))
    ap.add_argument('--races', type=int, default=300)
    ap.add_argument('--start', type=int, default=20000)
    a = ap.parse_args()
    seeds = range(a.start, a.start + a.races)
    if a.part == 'use':
        jobs, work = [(k, s) for s in seeds for k in ('marathon', 'random')], use_race
    elif a.part == 'set':
        jobs, work = [(k, s, x) for s in seeds for k in ('marathon', 'random') for x in (CURRENT, BEST)], use_race
    else:
        setups = {f'{n} {e}/{b} {x}': (n, (e, b, x)) for n, (e, b, x) in SETUPS}
        jobs = [(k, s, n, t, v, f) for s in seeds for k in ('marathon', 'random') for n, (t, v) in setups.items() for f in (0, 1)]
        work = strength_race
    with ProcessPoolExecutor(10) as pool:
        rows = list(pool.map(work, jobs, chunksize=2))
    (ROOT / f'output/course-test/setup-{a.part}.json').write_text(json.dumps(rows), encoding='utf-8')
    if a.part == 'use':
        report_use(rows)
    elif a.part == 'set':
        for k in ('marathon', 'random'):
            for name, x in (('current', CURRENT), ('best', BEST)):
                g = [r for r in rows if r['kind'] == k and r['setup'] == x]
                old = {r['seed']: r for r in rows if r['kind'] == k and r['setup'] == CURRENT}
                line = f'{k:9}{name:8}'
                for f in ('rounds', 'gut', 'gap2', 'dnf'):
                    d = [r[f] - old[r['seed']][f] for r in g]
                    line += f"{f} {st.mean(r[f] for r in g):.2f} ({st.mean(d):+.2f}+/-{1.96 * st.stdev(d) / len(d) ** .5 if len(d) > 1 else 0:.2f}) "
                print(line, {t: f"{100 * sum(r['slots'][t] for r in g) / max(1, sum(r['held'][t] for r in g)):.0f}%" for t in EFFECTS})
    else:
        for n in setups:
            out = []
            for k in ('marathon', 'random'):
                g = [r for r in rows if r['kind'] == k and r['name'] == n]
                d = [st.mean(r['edge'] for r in g if r['seed'] == s) for s in seeds]
                out.append(f"{k} {st.mean(d):+.1f}+/-{1.96 * st.stdev(d) / len(d) ** .5 if len(d) > 1 else 0:.1f} wins {100 * st.mean(r['won'] for r in g):.0f}%")
            print(f'{n:44}', ' | '.join(out))
