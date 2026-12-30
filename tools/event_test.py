"""Events that give Effort AND their Effect whenever they are played.  python tools/event_test.py [--races 40]

either:   Effort or Effect, how tests ran before (printed Events)
both:     Effort and Effect, printed Effort. Hot Spell, Cold Snap and Congestion hit everyone next round,
          Helpful Runner moves another runner forward next round.
wild:     the 13 good / 13 bad / 4 rival set from November, where rivals also cost their player.
repriced: the same as both, with helpful Events at low Effort and harmful ones at high Effort (see REPRICED).
Same seeds in every arm; races alternate the marathon decks and random courses.
"""
import argparse
import collections
import json
import statistics as st
import types
from concurrent.futures import ProcessPoolExecutor

from card_use import BASE, ROOT, engine, fast_copy, load_json
from course_test import COURSES, CourseSim

EVERYONE = {'EV-006': 'Everyone -⚡ (Next Round)', 'EV-010': 'Everyone -⚡ (Next Round)', 'EV-009': 'Everyone -→ (Next Round)'}
# id: (Effort, bolts)
REPRICED = {'EV-004': (5, 1), 'EV-005': (6, 1), 'EV-006': (7, 1), 'EV-010': (7, 1), 'EV-008': (4, 0), 'EV-009': (7, 1),
            'EV-013': (6, 2), 'EV-014': (3, 0), 'EV-016': (6, 1), 'EV-017': (6, 1), 'EV-018': (4, 0), 'EV-019': (6, 1),
            'EV-020': (7, 1), 'EV-021': (3, 0), 'EV-022': (4, 1), 'EV-023': (5, 1), 'EV-024': (4, 0), 'EV-026': (6, 1),
            'EV-027': (5, 1), 'EV-028': (4, 0), 'EV-029': (3, 0)}
# The 13 good / 13 bad / 4 rival set chosen on November 25, 2026, with today's attack losses and Helpful
# Runner kept in place of the second Tailwind (Dropped Gel moves to that card's place).
WILD_BOLTS = {'good': 0, 'rival': 0, 'bad': 1}
BOTH = {'always_event_effect': True, 'ai_help_last': True}
# The first four arms start from the cards of December 29, 2026; 'now' is the current card set, as it stands.
OLD_CARDS = 'race_cards-draft-dec29.json'
ARMS = {'now': ({}, BOTH), 'either': ({}, {}), 'both': ({}, BOTH), 'repriced': (REPRICED, BOTH), 'wild': (None, BOTH)}
REAL_LOAD = engine.load_json


def wild_cards(cards):
    balanced = {c.get('replaces', c['id']): c for c in
                REAL_LOAD(ROOT / 'simulation/variants/race_cards-events-balanced.json') if c['family'] == 'Event'}
    balanced['EV-004'] = {**balanced['EV-020'], 'replaces': 'EV-004'}
    for i, card in enumerate(cards):
        if card['family'] != 'Event':
            continue
        if card['id'] == 'EV-020':
            card.update(effort=3, bolts=0, event_balance='good')
        else:
            new = balanced[card['id']]
            kind = new['event_balance']
            if new.get('replaces'):
                card = cards[i] = dict(new)
            card.update(effort=new['effort'], event_balance=kind, bolts=WILD_BOLTS[kind] + (new['effort'] > 6))
            if kind == 'rival':
                card.update(self_cost=new['self_cost'],
                            effect_text=card['effect_text'] + '; ' + new['effect_text'].rsplit('; ', 1)[1])
        card.update(movement_energy_cost=card['bolts'], movement_energy_icon='⚡' * card['bolts'])
    return cards


def apply_events(cards, prices, both):
    if prices is None:
        cards, prices = wild_cards(cards), {}
    for card in cards:
        if both and card['id'] in EVERYONE:
            card.update(everyone=True, effect_text=EVERYONE[card['id']])
        if not both:  # the cards as they were before the rule was restored
            card.pop('everyone', None)
            card.pop('runner_moves', None)
        if both and card['id'] == 'EV-020':
            card.update(runner_moves=1, effect_text='Runner +→')
        if card['id'] in prices:
            effort, bolts = prices[card['id']]
            card.update(effort=effort, bolts=bolts, movement_energy_cost=bolts, movement_energy_icon='⚡' * bolts)
    return cards


def race(args):
    kind, arm, players, seed = args
    prices, extra = ARMS[arm]
    engine.copy = types.SimpleNamespace(deepcopy=fast_copy)
    cfg = load_json(ROOT / 'simulation/config-working-candidate.json')
    cfg.update(player_count=players, seed=seed, race_cards_path='simulation/variants/' + ('race_cards-draft.json' if arm == 'now' else OLD_CARDS),
               ai_slot_value=True, **{**BASE, 'always_event_effect': False, 'ai_help_last': False, **extra})
    engine.load_json = lambda path: (apply_events(REAL_LOAD(path), prices, bool(extra))
                                     if str(path).endswith(OLD_CARDS) else REAL_LOAD(path))
    try:
        sim = CourseSim(ROOT, cfg)
    finally:
        engine.load_json = REAL_LOAD
    if kind == 'marathon':
        courses = load_json(COURSES)
        sim.major = courses[sorted(courses)[seed % 8]]
    sim.setup()
    history = []
    while not sim.finish and not all(r.get('dnf') for r in sim.runners):
        assert sim.round < 80
        sim.run_round()
        history.append({r['player_id']: r['quarter_mile_space'] for r in sim.runners})
    winner = sim.finish[0] if sim.finish else None
    spaces = sorted((min(104, v) for v in history[-1].values()), reverse=True)
    pos = next((p for p in history if max(p.values()) >= 80), history[-1])
    title = {c['id']: c['title'] for c in sim.cards}
    balance = collections.Counter()
    family = {c['id']: c['family'] for c in sim.cards}
    plays, slots, held = collections.Counter(), collections.Counter(), collections.Counter()
    for e in sim.events:
        p = e['payload'] or {}
        if e['type'] == 'PLAY' and family[p['card']['id']] == 'Event':
            plays[p['card']['id']] += 1
            balance[sim.card(p['card']['id']).get('event_balance')] += 1
        elif e['type'] == 'TREAT_PREPARE' and p.get('card') and p.get('action') in ('training', 'gear'):
            slots[title[p['card']]] += 1
    for cid, n in sim.held.items():
        held[cid if family[cid] == 'Event' else title[cid]] += n
    return {'kind': kind, 'arm': arm, 'seed': seed, 'rounds': sim.round, 'gap2': spaces[0] - spaces[1],
            'last': spaces[0] - spaces[-1], 'mile20': winner is not None and pos[winner] == max(pos.values()),
            'gut': sum(e['type'] == 'GUT_MOVEMENT_STOP' for e in sim.events),
            'dnf': sum(bool(r.get('dnf')) for r in sim.runners),
            'hits': sum(e['type'] == 'EVENT_TARGET_CHOICE' or (e['type'] == 'EVENT_STAGE' and e['payload']['card'] in engine.ATTACK_EVENTS)
                        for e in sim.events),
            'events': sum(plays.values()), 'balance': {str(k): v for k, v in balance.items()}, 'plays': dict(plays), 'slots': dict(slots), 'held': dict(held)}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--races', type=int, default=40)
    ap.add_argument('--players', type=int, default=6)
    ap.add_argument('--arms', nargs='+', default=[x for x in ARMS if x != 'now'], help='always include either: it is the comparison')
    a = ap.parse_args()
    jobs = [(k, arm, a.players, 40000 + i) for i in range(a.races) for k in ('marathon', 'random') for arm in a.arms]
    with ProcessPoolExecutor(10) as pool:
        rows = list(pool.map(race, jobs, chunksize=2))
    (ROOT / f'output/course-test/events-{a.players}p-{'-'.join(a.arms)}.json').write_text(json.dumps(rows), encoding='utf-8')
    for k in ('marathon', 'random'):
        old = {r['seed']: r for r in rows if r['kind'] == k and r['arm'] == 'either'}
        for arm in a.arms:
            g = [r for r in rows if r['kind'] == k and r['arm'] == arm]
            line = f'{a.players}p {k:9}{arm:9}'
            for f in ('rounds', 'gut', 'dnf', 'hits', 'events', 'gap2', 'last', 'mile20'):
                d = [r[f] - old[r['seed']][f] for r in g]
                line += f"{f} {st.mean(r[f] for r in g):.2f} ({st.mean(d):+.2f}+/-{1.96 * st.stdev(d) / len(d) ** .5 if len(d) > 1 else 0:.2f}) "
            print(line)
    cards = {c['id']: c for c in load_json(ROOT / 'simulation/variants' / OLD_CARDS)}
    slots, held = ({arm: collections.Counter() for arm in a.arms} for _ in range(2))
    for r in rows:
        slots[r['arm']].update(r['slots'])
        held[r['arm']].update(r['held'])
    print('Training and Gear: % slotted when drawn, ' + ' / '.join(a.arms))
    for t in sorted({t for s in slots.values() for t in s}):
        print(f'  {t:20}', ' / '.join(f'{100 * slots[x][t] / max(1, held[x][t]):.0f}' for x in a.arms))
    print('Events: % played when drawn, ' + ' / '.join(a.arms))
    for arm in a.arms:
        g = [r for r in rows if r['arm'] == arm]
        print(arm, 'plays per race:', {k: round(sum(r['balance'].get(k, 0) for r in g) / len(g), 1) for k in ('good', 'bad', 'rival', 'None')})
    for cid in sorted({c for r in rows for c in r['plays']}):
        print(f"{cid} {cards[cid]['title'] if cid in cards else 'new':17} -> {REPRICED.get(cid, 'same')}  " + ' / '.join(
            f"{100 * sum(r['plays'].get(cid, 0) for r in rows if r['arm'] == arm) / max(1, sum(r['held'].get(cid, 0) for r in rows if r['arm'] == arm)):.0f}" for arm in a.arms))
