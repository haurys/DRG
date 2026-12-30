#!/usr/bin/env python3
"""Deterministic, audit-first DRG engine with integrated live-turn rules."""
from pathlib import Path
import argparse, collections, copy, hashlib, itertools, json, random, statistics

ALL_PACES = ['Easy', 'Steady', 'Race', 'Push']
# Active Pace order, slowest first. Sim() narrows it in place to the Paces in its config,
# so the optional playtest Easy Pace exists only when the config defines it.
PACE_ORDER = ['Steady', 'Race', 'Push']
# Highest card Effort that costs no Energy for Movement (playtest option; printed rule is 3).
MOVEMENT_COST_TIERS = {'free_max': 3, 'one_max': 6}
MILESTONES = {
    'marathon': {'Water': [4, 8, 12, 16, 20, 24], 'Aid/Fuel': [8, 16, 24], 'Gut Check': [10, 18, 23]},
    'half': {'Water': [3, 6, 9], 'Aid/Fuel': [6], 'Gut Check': [6, 11]},
}
GUT_CHECK_THRESHOLDS = {'half': {6: 9, 11: 11}}
GUT_RECOVERY_TURNS = {10: 4, 18: 3, 23: 2}
CONDITION_DEFS = {
    'Cramp': (4, False), 'Tight Calf': (3, True), 'Dead Legs': (5, True),
    'Blister': (3, True), 'Hot Spot': (2, True), 'Sore Feet': (4, True),
    'Dehydrated': (5, False), 'Nausea': (4, False), 'Gashed Knee': (5, True),
    'Side Stitch': (3, False), 'Twisted Ankle': (7, True), 'Heat Exhaustion': (8, False),
    'Cold Chills': (5, False),
}
BASE_CONDITION_DEFS = dict(CONDITION_DEFS)
# Playtest option condition_rules = "proposed": the per-Condition movement rule replaces the
# printed -> effects, so Dead Legs and Side Stitch cost Energy, Hot Spot has no extra effect,
# and Gashed Knee (Severity 4) makes Trail routes 2 harder. Set per Sim.
CONDITION_RULES = {'proposed': False}
# Where terrain Conditions apply; rebuilt per Sim from the card set (difficulty_delta components).
BASE_SORE_SURFACES, BASE_KNEE_ELEVATIONS = ('Concrete', 'Asphalt'), ()
CONDITION_RULES.update(sore_surfaces=BASE_SORE_SURFACES, knee_elevations=BASE_KNEE_ELEVATIONS)
PROPOSED_SEVERITY = {'Gashed Knee': 4}
TRAINING_DURATION = {}
GEAR_DURATION = {'Tempo Trainers': 5, 'Carbon Racers': 3, 'Pace Watch': 2}
BASE_ATTACHMENT = {'Running Socks': ('Blister', 2), 'Compression Sleeves': ('Tight Calf', 2),
                   'Recovery Sleeves': ('Tight Calf', 1)}
# Rebuilt per Sim from the card set (condition_suppression components on Gear).
ATTACHMENT = dict(BASE_ATTACHMENT)
# Gear that may attach to any one of several Conditions (title -> tuple of Condition titles).
ATTACH_TARGETS = {}


def attach_targets(title):
    return ATTACH_TARGETS.get(title) or (ATTACHMENT[title][0],)
# Fuel that removes a Condition (remedy) or lowers its Severity; rebuilt per Sim from card components.
BASE_FUEL_REMEDY = {'Electrolytes': 'Dehydrated', 'Salt Tabs': 'Cramp'}
BASE_FUEL_SEVERITY = {'Banana': ('Tight Calf', 2), 'Water Bottle': ('Heat Exhaustion', 2)}
FUEL_REMEDY = dict(BASE_FUEL_REMEDY)
FUEL_SEVERITY = dict(BASE_FUEL_SEVERITY)
# Slotted (equipped) Gear that prevents a new Condition when it is drawn.
SLOT_PREVENTS = {'Anti-Chafe': {'Hot Spot'}, 'Compression Sleeves': {'Cramp', 'Tight Calf'}}
# Gear that may either be slotted or attached to its Condition.
DUAL_USE_GEAR = {title for title in SLOT_PREVENTS if title in ATTACHMENT}  # rebuilt per Sim
TRAINING_RESISTANCE = {
    'Long Run': {'Dead Legs': 2},
    'Base Miles': {'Dead Legs': 1, 'Tight Calf': 1},
    'Strength Training': {'Cramp': 1, 'Tight Calf': 1},
    'Pace Practice': {'Side Stitch': 2},
    'Form Drills': {'Hot Spot': 1, 'Sore Feet': 1},
}
OTHER_EVENTS = {'EV-001', 'EV-002', 'EV-011', 'EV-012', 'EV-019', 'EV-025', 'EV-030'}
ATTACK_EVENTS = {'EV-001', 'EV-002', 'EV-011', 'EV-012', 'EV-025', 'EV-030'}
BENEFICIAL_OTHER_EVENTS = {'EV-015', 'EV-016', 'EV-019', 'EV-020'}
TARGET_REQUIRED_EVENTS = OTHER_EVENTS | BENEFICIAL_OTHER_EVENTS | {'EV-018'}
DIRECT_PLUS = {'EV-003', 'EV-004', 'EV-008', 'EV-013', 'EV-019', 'EV-023', 'EV-027'}
AFTER_ENERGY = {'EV-007': 1, 'EV-015': 1, 'EV-016': 1, 'EV-021': 3, 'EV-022': 3,
                'EV-024': 2, 'EV-028': 1, 'EV-029': 1}
EVENT_COVERAGE = {
    'EV-001': 'NEXT_ROUND_OTHER', 'EV-002': 'NEXT_ROUND_OTHER',
    'EV-003': 'CURRENT_DIRECT', 'EV-004': 'CURRENT_DIRECT', 'EV-005': 'COURSE',
    'EV-006': 'SELF_NEXT_ROUND', 'EV-007': 'ENERGY_GAIN', 'EV-008': 'CURRENT_DIRECT',
    'EV-009': 'CURRENT_DIRECT_LOSS', 'EV-010': 'SELF_NEXT_ROUND',
    'EV-011': 'NEXT_ROUND_OTHER_CHOICE', 'EV-012': 'NEXT_ROUND_OTHER_CHOICE',
    'EV-013': 'CURRENT_DIRECT', 'EV-014': 'CURRENT_IGNORE_DIFFICULTY',
    'EV-015': 'IMMEDIATE_ENERGY_SELF_OTHER', 'EV-016': 'IMMEDIATE_ENERGY_SELF_OTHER', 'EV-017': 'AFTER_CYCLE',
    'EV-018': 'IMMEDIATE_PACK_ENERGY', 'EV-019': 'CURRENT_DIRECT_OTHER',
    'EV-020': 'OTHER_ENERGY', 'EV-021': 'ENERGY_GAIN', 'EV-022': 'ENERGY_GAIN',
    'EV-023': 'CURRENT_DIRECT', 'EV-024': 'IMMEDIATE_ENERGY',
    'EV-025': 'NEXT_ROUND_OTHER', 'EV-026': 'CURRENT_DIRECT_ENERGY_GAIN',
    'EV-027': 'CURRENT_DIRECT', 'EV-028': 'IMMEDIATE_ENERGY', 'EV-029': 'IMMEDIATE_ENERGY',
    'EV-030': 'NEXT_ROUND_OTHER',
}


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def load_json(path):
    with open(path, encoding='utf-8') as stream:
        return json.load(stream)


def movement(result):
    if result <= 0:
        return 0
    return (result + 1) // 2


def movement_energy_cost(card):
    """The physical card's printed expenditure applies only to Movement use."""
    effort = card.get('effort')
    if effort is None:
        raise ValueError('Condition cannot be used for Movement')
    if 'bolts' in card:  # playtest card files may print bolts per card, not by Effort
        return card['bolts']
    free_max = MOVEMENT_COST_TIERS['free_max']
    return 0 if effort <= free_max else 1 if effort <= MOVEMENT_COST_TIERS['one_max'] else 2


def card_effort(card):
    return (card.get('effort') or 0) if card.get('use_mode', 'MOVEMENT') == 'MOVEMENT' else 0


# Playtest options set per Sim: always_event_effect makes an Event played for Effort
# also resolve its Effect; GENERIC_EVENTS holds data-driven Effects for redesigned cards.
EVENT_OPTIONS = {'always_effect': False}
GENERIC_EVENTS = {}
# Rival Events: the printed attack still resolves, and the player who plays it pays this.
EVENT_SELF_COSTS = {}


def active_effect_cards(cards):
    return [card for card in cards if card.get('use_mode', 'MOVEMENT') == 'EFFECT'
            or (EVENT_OPTIONS['always_effect'] and card.get('family') == 'Event')]


def generic_choice_takes_energy(energy):
    # "Lose 1 Movement or 1 Energy": a runner with Energy to spare gives Energy.
    return energy >= 4


def calculate_total_effort(cards, modes):
    return sum((card.get('effort') or 0) for card, mode in zip(cards, modes)
               if mode in ('MOVEMENT', 'EFFORT'))


def make_condition(card):
    base, persistent = CONDITION_DEFS[card['title']]
    assert card.get('severity') == base and card.get('effort') is None
    return {'id': card['id'], 'title': card['title'], 'base_severity': base,
            'current_severity': base, 'suppression': 0, 'effective_severity': base,
            'persistent': persistent, 'attachments': []}


def update_effective_severity(condition):
    condition['effective_severity'] = max(0, condition['current_severity'] - condition.get('suppression', 0))
    return condition


def condition_treated(condition):
    """A Condition counts as treated once Gear is attached (suppression) or Fuel/Training lowered it."""
    return condition.get('suppression', 0) > 0 or condition['current_severity'] < condition['base_severity']


def set_suppression(condition, amount):
    condition['suppression'] = max(0, amount)
    return update_effective_severity(condition)


def apply_remedy(condition, remedy):
    if remedy == 'Aid' and condition['title'] in ('Twisted Ankle', 'Heat Exhaustion'):
        condition['current_severity'] = max(0, condition['current_severity'] -
                                            (3 if condition['title'] == 'Twisted Ankle' else 4))
        update_effective_severity(condition)
        return condition if condition['persistent'] or condition['current_severity'] else None
    allowed = {('Dehydrated', 'Water'), ('Nausea', 'Aid'), ('Gashed Knee', 'Aid')}
    if (condition['title'], remedy) not in allowed and FUEL_REMEDY.get(remedy) != condition['title']:
        return condition
    condition['current_severity'] = 0
    update_effective_severity(condition)
    return condition if condition['persistent'] else None


def condition_effects(condition, pace=None, surface=None, route=None, elevation=None):
    severity = condition.get('effective_severity', 0)
    title = condition['title']
    result = {'effort_penalty': 0, 'difficulty_penalty': 0, 'direct_movement': 0, 'extra_energy': 0,
              'max_pace': None, 'push_available': True, 'fuel_available': True,
              'fuel_energy_penalty': 0}
    if severity <= 0:
        return result
    if CONDITION_RULES['proposed']:
        if title == 'Dead Legs' and pace in ('Race', 'Push'):
            result['extra_energy'] = 1
        elif title == 'Side Stitch' and pace == 'Push':
            result['extra_energy'] = 1
        elif title == 'Gashed Knee' and (route == 'Trail' or elevation in CONDITION_RULES['knee_elevations']):
            result['difficulty_penalty'] = 2
        if title in ('Dead Legs', 'Side Stitch', 'Gashed Knee', 'Hot Spot'):
            return result
    if title in ('Hot Spot', 'Side Stitch', 'Dead Legs') and pace in ('Race', 'Push'):
        result['direct_movement'] = -1
    if title == 'Gashed Knee':
        result['direct_movement'] = -1
    if title == 'Sore Feet' and surface in CONDITION_RULES['sore_surfaces']:
        result['difficulty_penalty'] = 2
    if title == 'Cramp':
        result['push_available'] = False
    if title in ('Tight Calf', 'Blister') and pace == 'Push':
        result['extra_energy'] = 1
    if title == 'Dehydrated' and pace in ('Steady', 'Race', 'Push'):
        result['extra_energy'] = 1
    if title == 'Cold Chills' and pace in ('Race', 'Push'):
        result['extra_energy'] = 1
    if title == 'Twisted Ankle':
        result['max_pace'] = 'Steady'
    if title == 'Heat Exhaustion':
        result['max_pace'] = 'Steady'
    if title == 'Nausea':
        result['fuel_available'] = False
    return result


def anti_chafe_prevents(title, active):
    return active and title == 'Hot Spot'


def training_difficulty_reduction(title, elevation):
    if title == 'Hill Repeats':
        return {'Incline': 2, 'Steep Incline': 1}.get(elevation, 0)
    if title == 'Downhill Practice':
        return {'Descent': 2, 'Steep Descent': 1}.get(elevation, 0)
    return 0


def effective_difficulty(segment, conditions=(), training=(), course_bonus=0):
    penalties = sum(condition_effects(c, surface=segment.get('surface'), route=segment.get('route'),
                                      elevation=segment.get('elevation'))['difficulty_penalty']
                    for c in conditions)
    reductions = sum(training_difficulty_reduction(t, segment.get('elevation')) for t in training)
    return max(0, segment['difficulty'] + penalties + course_bonus - reductions)


def gut_check(hand, active_training=(), active_gear=(), threshold=0):
    """Legacy Half Marathon hand-only check and shared specialist calculation."""
    cards = [card for card in hand if card.get('family') != 'Condition']
    hand_effort = sum(card.get('effort') or 0 for card in cards)
    modifier_sources = ([{'card': title, 'value': value} for title in active_training
                         for name, value in (('Strength Training', 1), ('Mental Toughness', 3))
                         if title == name]
                        + [{'card': 'Pace Band', 'value': 2} for title in active_gear
                           if title == 'Pace Band'])
    modifiers = sum(source['value'] for source in modifier_sources)
    total = hand_effort + modifiers
    return {'cards': [{'id': card['id'], 'title': card['title'], 'effort': card.get('effort') or 0}
                      for card in cards],
            'hand_effort': hand_effort, 'modifiers': modifiers,
            'modifier_sources': modifier_sources, 'total': total,
            'threshold': threshold, 'passed': total >= threshold,
            'energy_loss': 0 if total >= threshold else 2}


def prepared_gut_check(hand, training=(), gear=(), energy=0, effort_threshold=0,
                       energy_threshold=0, will_available=False):
    """Evaluate counted zones without consuming cards or stored Energy."""
    base = gut_check(hand, [item['card']['title'] for item in training],
                     [item['card']['title'] for item in gear], effort_threshold)
    training_effort = sum(item['card']['effort'] for item in training)
    gear_effort = sum(item['card']['effort'] for item in gear)
    total = base['hand_effort'] + training_effort + gear_effort + base['modifiers']
    effort_ok = total >= effort_threshold
    energy_shortfall = max(0, energy_threshold - energy)
    use_will = effort_ok and bool(energy_shortfall) and will_available
    energy_ok = not energy_shortfall or use_will
    return {'hand_effort': base['hand_effort'], 'training_effort': training_effort,
            'gear_effort': gear_effort, 'bonus_effort': base['modifiers'],
            'bonus_sources': base['modifier_sources'], 'prepared_effort': total,
            'energy': energy, 'effort_threshold': effort_threshold,
            'energy_threshold': energy_threshold, 'energy_shortfall': energy_shortfall,
            'will_used': use_will, 'passed': effort_ok and energy_ok,
            'failure_type': None if effort_ok and energy_ok else
                            'both' if not effort_ok and not energy_ok else
                            'effort_only' if not effort_ok else 'energy_only'}


def tough_decision_cycle(hand, event_id='EV-017', limit=2):
    eligible = [card for card in hand if card['id'] != event_id]
    return eligible[:min(limit, len(eligible))]


def sudden_rain(card_id, current_mile, total_miles, round_number):
    if current_mile >= total_miles:
        return None
    return {'source_card': card_id, 'affected_mile': current_mile + 1,
            'start_round': round_number, 'remaining_duration': 4,
            'expiry_round': round_number + 4, 'difficulty_bonus': 1}


def tick_course_events(events):
    for event in events:
        event['remaining_duration'] -= 1
    return [event for event in events if event['remaining_duration'] > 0]


def course_event_bonus(events, mile):
    return sum(event['difficulty_bonus'] for event in events
               if event['affected_mile'] == mile and event['remaining_duration'] > 0)


def apply_trade(a, b, card_a, card_b, limit=3):
    if a['exchanges_used'] >= limit or b['exchanges_used'] >= limit:
        return False
    a['hand'].remove(card_a)
    b['hand'].remove(card_b)
    a['hand'].append(card_b)
    b['hand'].append(card_a)
    a['exchanges_used'] += 1
    b['exchanges_used'] += 1
    a.setdefault('locked_ids', set()).add(card_b['id'])
    b.setdefault('locked_ids', set()).add(card_a['id'])
    return True


def recycle_discard(draw, discard, rng, in_play_ids=(), audit=None):
    if draw:
        return True
    blocked = set(in_play_ids)
    eligible = [card for card in discard if card['id'] not in blocked]
    if not eligible:
        return False
    discard[:] = [card for card in discard if card['id'] in blocked]
    rng.shuffle(eligible)
    draw.extend(eligible)
    if audit is not None:
        audit.append({'eligible_count': len(eligible), 'excluded_count': len(discard)})
    return True


def resolve_movement(start_space, movement_result, difficulties, course_quarters,
                     direct_movement=0, quarters_per_space=1, result_per_space=2):
    """Resolve Base Movement with boundary deltas, then distinct Direct Movement.

    quarters_per_space=1 is the printed quarter-mile board. quarters_per_space=2 is the
    half-mile-space playtest variant: each board space is half a mile, still costs 2
    integer Movement Result, and Direct Movement moves whole spaces. Positions stay in
    quarter-mile units so milestones, stations and Gut Checks are unchanged.
    """
    qps = quarters_per_space
    rps = result_per_space  # Movement Result per space; 1 is the 1-for-1 playtest option.

    def convert(result):
        return movement(result) if rps == 2 else -(-result // rps)

    pos, remaining, moved, boundaries = start_space, movement_result, 0, []
    direct_movement *= qps
    while remaining > 0 and pos < course_quarters:
        segment = min(pos // 4, len(difficulties) - 1)
        boundary = min((segment + 1) * 4, course_quarters)
        distance_to_boundary = boundary - pos
        possible = convert(remaining) * qps
        if possible < distance_to_boundary:
            step = min(possible, course_quarters - pos)
            pos += step
            moved += step
            remaining -= -(-step // qps) * rps
            break
        step = min(distance_to_boundary, course_quarters - pos)
        pos += step
        moved += step
        remaining -= -(-step // qps) * rps
        if step < distance_to_boundary or pos >= course_quarters:
            break
        previous, new = difficulties[segment], difficulties[segment + 1]
        change, before = new - previous, remaining
        adjustment_applied = remaining > 0
        if adjustment_applied:
            remaining -= change
        boundaries.append({
            'boundary_space': pos, 'boundary_mile': pos / 4,
            'movement_result_used': -(-step // qps) * rps, 'remaining_before_adjustment': before,
            'previous_difficulty': previous, 'new_difficulty': new,
            'difficulty_change': change, 'adjustment_applied': adjustment_applied,
            'adjusted_remaining': remaining,
            'stopped': adjustment_applied and remaining <= 0,
            'stop_reason': ('harder_terrain' if adjustment_applied and remaining <= 0 and change > 0
                            else 'movement_result_exhausted' if not adjustment_applied and remaining <= 0
                            else None),
        })
        if remaining <= 0:
            break
    base_moved = moved
    direct = max(-base_moved, direct_movement)
    direct_applied = max(-base_moved, min(direct, course_quarters - pos))
    pos += direct_applied
    moved += direct_applied
    unused_direct = max(0, direct_movement - max(0, direct_applied))
    finish_crossed = pos >= course_quarters and (remaining > 0 or unused_direct > 0)
    return {
        'from_space': start_space, 'to_space': pos, 'quarter_miles': moved,
        'base_quarter_miles': base_moved, 'direct_quarter_miles': direct_applied,
        'direct_requested': direct_movement, 'direct_remaining': unused_direct,
        'movement_result': movement_result,
        'converted_movement_quarters': convert(movement_result) * qps,
        'remaining_result': remaining, 'positive_finish_movement': finish_crossed,
        'finish_discarded_quarters': max(0, convert(remaining) * qps + unused_direct - 1)
                                     if finish_crossed else 0,
        'boundaries': boundaries,
    }


def public_runner(runner):
    result = {key: value for key, value in runner.items() if key != 'hand'}
    if isinstance(result.get('locked_ids'), set):
        result['locked_ids'] = sorted(result['locked_ids'])
    return result


class Sim:
    def __init__(self, root, cfg):
        self.root, self.cfg = root, cfg
        PACE_ORDER[:] = [pace for pace in ALL_PACES if pace in cfg['pace']]
        MOVEMENT_COST_TIERS['free_max'] = cfg.get('free_movement_effort_max', 3)
        MOVEMENT_COST_TIERS['one_max'] = cfg.get('one_energy_effort_max', 6)
        self.rng = random.Random(cfg['seed'])
        self.events, self.seq, self.round = [], 0, 0
        self.cards = load_json(root / cfg.get('race_cards_path', 'data/race_cards.json'))
        EVENT_OPTIONS['always_effect'] = bool(cfg.get('always_event_effect', False))
        GENERIC_EVENTS.clear()
        GENERIC_EVENTS.update({card['id']: card['generic_effect'] for card in self.cards
                               if card.get('generic_effect')})
        # Prevention (slotted Gear or installed Training), Gear attachments and Fuel treatments:
        # the built-in tables plus whatever the card set's effect_components say.
        self.slot_prevents = {title: set(conditions) for title, conditions in SLOT_PREVENTS.items()}
        CONDITION_RULES.update(proposed=cfg.get('condition_rules') == 'proposed',
                               sore_surfaces=BASE_SORE_SURFACES, knee_elevations=BASE_KNEE_ELEVATIONS)
        CONDITION_DEFS.clear()
        CONDITION_DEFS.update(BASE_CONDITION_DEFS)
        if CONDITION_RULES['proposed']:
            CONDITION_DEFS.update({t: (sev, CONDITION_DEFS[t][1]) for t, sev in PROPOSED_SEVERITY.items()})
        # Playtest option: printed Severity per Condition title (the card file must print the same values).
        CONDITION_DEFS.update({t: (sev, CONDITION_DEFS[t][1]) for t, sev in cfg.get('condition_severity', {}).items()})
        ATTACHMENT.clear()
        ATTACHMENT.update(BASE_ATTACHMENT)
        ATTACH_TARGETS.clear()
        suppressions = collections.defaultdict(list)
        FUEL_REMEDY.clear()
        FUEL_REMEDY.update(BASE_FUEL_REMEDY)
        FUEL_SEVERITY.clear()
        FUEL_SEVERITY.update(BASE_FUEL_SEVERITY)
        for card in self.cards:
            for effect in card.get('effect_components') or []:
                kind, family = effect.get('type'), card.get('family')
                if kind == 'difficulty_delta' and card['title'] == 'Sore Feet' and effect.get('surface'):
                    CONDITION_RULES['sore_surfaces'] = tuple(effect['surface'])
                elif kind == 'difficulty_delta' and card['title'] == 'Gashed Knee':
                    CONDITION_RULES['knee_elevations'] = tuple(effect.get('or_elevation', ()))
                if family in ('Gear', 'Training') and kind == 'condition_prevention':
                    self.slot_prevents.setdefault(card['title'], set()).add(effect['condition'])
                elif family == 'Gear' and kind == 'condition_suppression':
                    if effect['condition'] not in suppressions[card['title']]:
                        suppressions[card['title']].append(effect['condition'])
                    ATTACHMENT[card['title']] = (suppressions[card['title']][0], -effect['severity_delta'])
                elif family == 'Fuel' and kind == 'remedy':
                    FUEL_REMEDY[card['title']] = effect['condition']
                elif family == 'Fuel' and kind == 'severity_delta':
                    FUEL_SEVERITY[card['title']] = (effect['condition'], -effect['severity_delta'])
        ATTACH_TARGETS.update({title: tuple(conds) for title, conds in suppressions.items() if len(conds) > 1})
        DUAL_USE_GEAR.clear()
        DUAL_USE_GEAR.update(title for title in self.slot_prevents if title in ATTACHMENT)
        EVENT_SELF_COSTS.clear()
        EVENT_SELF_COSTS.update({card['id']: card['self_cost'] for card in self.cards
                                 if card.get('self_cost')})
        self.course_cards = load_json(root / 'data/course_cards.json')
        # Playtest options: scale printed Course Difficulty and shift printed card Effort.
        divisor = cfg.get('difficulty_divisor')
        if divisor:
            for side in self.course_cards:
                side['difficulty'] = -(-side['difficulty'] // divisor)
        effort_add = cfg.get('effort_add', 0)
        if effort_add:
            for card in self.cards:
                if card.get('effort') is not None:
                    card['effort'] += effort_add
        # Playtest option: a Race Day Forecast card drawn at setup ('random' or a card id).
        self.forecast = None
        if cfg.get('forecast'):
            deck = load_json(root / cfg.get('forecast_cards_path', 'simulation/variants/forecast_cards.json'))
            self.forecast = (random.Random(cfg['seed'] * 7919 + 17).choice(deck) if cfg['forecast'] == 'random'
                             else next(card for card in deck if card['id'] == cfg['forecast']))
        self.profiles = load_json(root / 'simulation/players.json')
        self.draw, self.discard, self.course, self.runners = [], [], [], []
        self.finish, self.pending_finishers, self.turn_records = [], [], []
        self.course_events, self.global_events = [], []
        self.deck_audit, self.round_pack_snapshot = [], {}
        self.ai_rationale_enabled = True
        self.ai_decisions = []
        rule_conditions = load_json(root / 'data/rules_config.json')['condition_severity']
        self.station_zero_remedies = {kind: set() for kind in ('Water', 'Aid')}
        for entry in rule_conditions['remedies_set_current_to_zero']:
            kind, title = entry.split(':', 1)
            if kind in self.station_zero_remedies:
                self.station_zero_remedies[kind].add(title)
        self.station_aid_reductions = rule_conditions['aid_severity_reduction']
        # Playtest option: extra Conditions an Aid station removes (e.g. Cold Chills).
        self.station_zero_remedies['Aid'].update(cfg.get('aid_remedies_add', []))
        self.marathon_gut = {int(mile): values for mile, values in
                             cfg.get('marathon_gut_provisional_thresholds', {}).items()}
        # Playtest option: scale every Gut Check hand-Effort threshold (rounded).
        gut_scale = cfg.get('gut_effort_scale')
        if gut_scale:
            self.marathon_gut = {mile: {**values, 'prepared_effort': round(values['prepared_effort'] * gut_scale)}
                                 for mile, values in self.marathon_gut.items()}
        if cfg['race_format'] == 'marathon' and set(self.marathon_gut) != set(GUT_RECOVERY_TURNS):
            raise ValueError('three provisional Marathon Gut thresholds required')

    def emit(self, event_type, player=None, payload=None, state=None):
        self.seq += 1
        event = {'event_id': f'EV-{self.seq:06d}', 'sequence': self.seq,
                 'type': event_type, 'round': self.round, 'player_id': player,
                 'payload': payload or {}, 'state': state or {}}
        self.events.append(event)
        return event

    def card(self, card_id):
        return next(card for card in self.cards if card['id'] == card_id)

    def cardview(self, card):
        return {key: card.get(key) for key in ['id', 'title', 'family', 'effort', 'severity',
                                               'movement_energy_cost', 'movement_energy_icon',
                                               'energy', 'effect_text']}

    def build_course(self):
        by_card = {}
        for side in self.course_cards:
            by_card.setdefault(side['course_card_id'], {})[side['side']] = side
        count = 13 if self.cfg['race_format'] == 'marathon' else 7
        selected = self.rng.sample(sorted(by_card), count)
        self.rng.shuffle(selected)
        oriented = []
        for position, card_id in enumerate(selected, 1):
            flip = self.rng.choice([False, True])
            outbound, returning = ('B', 'A') if flip else ('A', 'B')
            oriented.append((position, card_id, outbound, returning))
            self.emit('COURSE_SELECT', payload={'position': position, 'course_card_id': card_id})
            self.emit('COURSE_ORIENT', payload={'position': position, 'course_card_id': card_id,
                                                'outbound_side': outbound, 'return_side': returning})
        if self.cfg['race_format'] == 'marathon':
            mapping = ([(position, by_card[card_id][outbound]) for position, card_id, outbound, _ in oriented]
                       + [(27 - position, by_card[card_id][returning])
                          for position, card_id, _, returning in reversed(oriented)])
        else:
            mapping = ([(position, by_card[card_id][outbound]) for position, card_id, outbound, _ in oriented]
                       + [(14 - position, by_card[card_id][returning])
                          for position, card_id, _, returning in reversed(oriented[:-1])])
        self.course = []
        for mile, segment in sorted(mapping):
            item = copy.deepcopy(segment)
            item['mile'] = mile
            item['quarter_positions'] = [(mile - 1) * 4 + index for index in range(1, 5)]
            self.course.append(item)
        for kind, miles in MILESTONES[self.cfg['race_format']].items():
            for mile in miles:
                self.course[mile - 1].setdefault('milestones', []).append(kind)

    def new_runner(self, index, profile, hand):
        colors = ['Blue', 'Orange', 'Green', 'Purple', 'Red', 'Yellow', 'Teal', 'Black']
        stats = {key: 0 for key in ['cards_drawn', 'cards_played', 'cards_discarded', 'total_effort_used',
                                    'energy_gained', 'energy_spent', 'conditions_drawn', 'conditions_treated',
                                    'distance_moved', 'zero_movement_turns', 'deck_exchanges', 'pack_entries',
                                    'pack_exits', 'will_used', 'treat_prepare_actions', 'events_played']}
        return {
            'player_id': f'P{index + 1}', 'player_name': profile, 'profile': profile,
            'color': colors[index % len(colors)], 'race_turn_number': 0, 'round': 0,
            'distance_completed': 0.0, 'quarter_mile_space': 0,
            'current_course_card': self.course[0]['course_card_id'],
            'current_course_side': self.course[0]['side'], 'current_mile': 1,
            'current_difficulty': self.course[0]['difficulty'], 'pace': 'Steady',
            'previous_pace': None, 'energy': self.cfg['starting_energy'], 'will_available': True,
            'hand': hand, 'active_conditions': [], 'active_training': [],
            'equipped_gear': [], 'attached_gear': [], 'staged_events': [],
            'active_effects': [], 'pack_state': None, 'pack_members_snapshot': [],
            'pack_leader': None, 'finished': False, 'finish_pending': False,
            'race_status': 'RUNNING', 'energy_recovery': None,
            'round_start_pace': None, 'dnf': False, 'dnf_reason': None,
            'dnf_round': None, 'dnf_turn': None,
            'finish_order': None, 'finish_turn': None, 'finish_round': None,
            'locked_ids': set(), 'exchanges_used': 0, 'stats': stats,
            'gut_cleared': [], 'gut_stall': None, 'gut_history': [],
        }

    def setup(self):
        self.build_course()
        non_conditions = [copy.deepcopy(card) for card in self.cards if card['family'] != 'Condition']
        conditions = [copy.deepcopy(card) for card in self.cards if card['family'] == 'Condition']
        self.rng.shuffle(non_conditions)
        profiles = (self.profiles * ((self.cfg['player_count'] + 7) // 8))[:self.cfg['player_count']]
        for index, profile in enumerate(profiles):
            hand = [non_conditions.pop() for _ in range(self.cfg['starting_hand'])]
            runner = self.new_runner(index, profile['profile'], hand)
            self.runners.append(runner)
            self.emit('DEAL', runner['player_id'], {'cards': [self.cardview(card) for card in hand]},
                      {'private_hand': [card['id'] for card in hand]})
        surrendered = []
        expected_draw_value = statistics.mean(self.prevalue(card) for card in self.cards
                                               if card['family'] != 'Condition')
        for runner in self.runners:
            while runner['exchanges_used'] < self.cfg['exchange_limit'] and non_conditions:
                eligible = [card for card in runner['hand'] if card['id'] not in runner['locked_ids']]
                if not eligible:
                    break
                old = min(eligible, key=self.prevalue)
                if self.prevalue(old) >= expected_draw_value:
                    break
                new = non_conditions.pop()
                runner['hand'].remove(old)
                runner['hand'].append(new)
                runner['locked_ids'].add(new['id'])
                runner['exchanges_used'] += 1
                runner['stats']['deck_exchanges'] += 1
                surrendered.append(old)
                self.emit('DECK_EXCHANGE', runner['player_id'], {'surrendered': old['id'],
                          'replacement': new['id'], 'locked': new['id'],
                          'exchanges_used': runner['exchanges_used']})
        non_conditions.extend(surrendered)
        non_conditions.extend(conditions)
        self.rng.shuffle(non_conditions)
        self.draw = non_conditions
        self.emit('DECK_SHUFFLE', payload={'seed': self.cfg['seed'], 'remaining_count': len(self.draw)})

    def prevalue(self, card):
        # Before the race, no replacement identity or future draw is visible.
        # Keep printed Movement Effort foremost; recovery is a small tie-break.
        return (card.get('effort') or 0) * 10 + (card.get('energy') or 0)

    def locate(self, runner):
        quarter = min(runner['quarter_mile_space'], len(self.course) * 4 - 1)
        segment = self.course[quarter // 4]
        runner['current_mile'] = segment['mile']
        runner['current_course_card'] = segment['course_card_id']
        runner['current_course_side'] = segment['side']
        runner['current_difficulty'] = segment['difficulty']

    def installed_titles(self, runner, kind):
        key = 'active_training' if kind == 'training' else 'equipped_gear'
        return [item['card']['title'] for item in runner[key]]

    def anti_chafe_active(self, runner):
        return 'Anti-Chafe' in self.installed_titles(runner, 'gear')

    def preventing_gear(self, runner, condition_title):
        installed = self.installed_titles(runner, 'gear') + self.installed_titles(runner, 'training')
        return next((title for title in installed
                     if condition_title in self.slot_prevents.get(title, ())), None)

    def in_play_ids(self):
        ids = set()
        for runner in self.runners:
            ids.update(card['id'] for card in runner['hand'])
            ids.update(item['card']['id'] for item in runner['active_training'])
            ids.update(item['card']['id'] for item in runner['equipped_gear'])
            ids.update(item['card']['id'] for item in runner['attached_gear'])
            ids.update(condition['id'] for condition in runner['active_conditions'])
            ids.update(event['card']['id'] for event in runner['staged_events'])
        ids.update(event['source_card'] for event in self.course_events)
        ids.update(event['card']['id'] for event in self.global_events)
        return ids

    def refill(self):
        if self.draw:
            return True
        audit = []
        if not recycle_discard(self.draw, self.discard, self.rng, self.in_play_ids(), audit):
            self.emit('DRAW_FAILED', payload={'reason': 'draw and eligible discard empty'})
            return False
        row = audit[-1]
        self.deck_audit.append(row)
        self.emit('DECK_SHUFFLE', payload={'reason': 'eligible discard recycle',
                                          'count': len(self.draw), **row})
        return True

    def draw_one(self, runner, replacement=False):
        if not self.refill():
            return None
        card = self.draw.pop()
        runner['stats']['cards_drawn'] += 1
        self.emit('REPLACEMENT_DRAW' if replacement else 'DRAW', runner['player_id'],
                  {'card': self.cardview(card), 'draw_count': len(self.draw),
                   'discard_count': len(self.discard)})
        if card['family'] == 'Condition':
            runner['stats']['conditions_drawn'] += 1
            preventer = self.preventing_gear(runner, card['title'])
            if preventer:
                self.discard.append(card)
                self.emit('CONDITION_PREVENT', runner['player_id'],
                          {'condition': card['id'], 'source': preventer})
                return self.draw_one(runner, True)
            # Playtest option: Gear held in hand may be discarded to stop a Condition it prevents.
            if self.cfg.get('react_prevent'):
                reactor = next((c for c in runner['hand'] if c['family'] == 'Gear'
                                and card['title'] in self.slot_prevents.get(c['title'], ())), None)
                if reactor:
                    runner['hand'].remove(reactor)
                    self.discard.extend([card, reactor])
                    self.emit('CONDITION_REACT', runner['player_id'],
                              {'condition': card['id'], 'source_card': reactor['id']})
                    return self.draw_one(runner, True)
            condition = make_condition(card)
            bonus = (self.forecast or {}).get('severity_bonus', {}).get(card['title'], 0)
            if bonus:
                condition['base_severity'] += bonus
                condition['current_severity'] += bonus
            reductions = [{'card': item['card']['id'], 'title': item['card']['title'],
                           'amount': TRAINING_RESISTANCE.get(item['card']['title'], {}).get(card['title'], 0)}
                          for item in runner['active_training']]
            reductions = [item for item in reductions if item['amount']]
            condition['current_severity'] = max(0, condition['base_severity']
                                                - sum(item['amount'] for item in reductions))
            update_effective_severity(condition)
            limit = self.cfg.get('condition_limit')
            if limit and len(runner['active_conditions']) >= limit:
                lowest = min(runner['active_conditions'], key=lambda c: c['effective_severity'])
                if condition['effective_severity'] <= lowest['effective_severity']:
                    self.discard.append(card)
                    self.emit('CONDITION_LIMIT_DISCARD', runner['player_id'],
                              {'condition': card['id'], 'title': card['title'], 'kept': 'existing'})
                    return self.draw_one(runner, True)
                self.discard_condition(runner, lowest, 'condition limit')
                self.emit('CONDITION_LIMIT_DISCARD', runner['player_id'],
                          {'condition': lowest['id'], 'title': lowest['title'], 'kept': 'new'})
            runner['active_conditions'].append(condition)
            self.emit('CONDITION_APPLY', runner['player_id'],
                      {'condition': card['id'], **condition, 'training_resistance': reductions})
            if condition['current_severity'] == 0 and not condition['persistent']:
                self.discard_condition(runner, condition, 'acquisition severity zero')
            return self.draw_one(runner, True)
        runner['hand'].append(card)
        return card

    def replenish(self, runner):
        normal_draws, before = 0, len(runner['hand'])
        for _ in range(min(self.cfg['normal_draw_count'], self.cfg['starting_hand'] - before)):
            card = self.draw_one(runner)
            if card is None:
                break
            normal_draws += 1
        self.emit('REPLENISH', runner['player_id'], {'hand_before': before,
                  'normal_cards_drawn': normal_draws, 'hand_after': len(runner['hand'])})
        return normal_draws

    def condition_by_title(self, runner, title):
        return next((condition for condition in runner['active_conditions'] if condition['title'] == title), None)

    def discard_condition(self, runner, condition, reason):
        if condition in runner['active_conditions']:
            runner['active_conditions'].remove(condition)
        for item in list(runner['attached_gear']):
            if item['condition_id'] == condition['id']:
                runner['attached_gear'].remove(item)
                self.discard.append(item['card'])
                self.emit('GEAR_DETACH', runner['player_id'], {'card': item['card']['id'],
                          'condition': condition['id'], 'destination': 'discard',
                          'policy': 'v1.4 committed Condition attachment'})
        self.discard.append(copy.deepcopy(self.card(condition['id'])))
        self.emit('CONDITION_REMOVE', runner['player_id'], {'condition': condition['id'], 'reason': reason})

    def recompute_suppression(self, runner, condition):
        total = sum(item['amount'] for item in runner['attached_gear'] if item['condition_id'] == condition['id'])
        before = condition['effective_severity']
        set_suppression(condition, total)
        self.emit('CONDITION_SUPPRESSION', runner['player_id'], {'condition': condition['id'],
                  'suppression': total, 'effective_before': before,
                  'effective_after': condition['effective_severity']})

    def install_training(self, runner, card, replace_id=None):
        replaced = None
        if len(runner['active_training']) >= self.cfg['training_slots']:
            replaced = next((item for item in runner['active_training']
                             if item['card']['id'] == replace_id), None)
            if replaced is None:
                raise ValueError('Training replacement required')
            runner['active_training'].remove(replaced)
            self.discard.append(replaced['card'])
        entry = {'card': card, 'remaining_turns': TRAINING_DURATION.get(card['title']),
                 'installed_turn': runner['race_turn_number']}
        runner['active_training'].append(entry)
        self.emit('TRAINING_INSTALL', runner['player_id'], {'card': card['id'],
                  'remaining_turns': entry['remaining_turns'],
                  'replaced': replaced['card']['id'] if replaced else None})
        self.apply_slot_gain(runner, card)
        options = TRAINING_RESISTANCE.get(card['title'], {})
        matching = [condition for condition in runner['active_conditions']
                    if condition['title'] in options and condition['current_severity'] > 0]
        if matching:
            target = max(matching, key=lambda condition: (condition['effective_severity'], condition['id']))
            before = target['current_severity']
            target['current_severity'] = max(0, before - options[target['title']])
            update_effective_severity(target)
            self.emit('CONDITION_SEVERITY_CHANGE', runner['player_id'], {'source': card['id'],
                      'condition': target['id'], 'current_before': before,
                      'current_after': target['current_severity'],
                      'effective_after': target['effective_severity']})
            if target['current_severity'] == 0 and not target['persistent']:
                self.discard_condition(runner, target, 'Training installation reduction')

    def equip_gear(self, runner, card, replace_id=None):
        replaced = None
        if card.get('is_footwear', False):
            existing = next((item for item in runner['equipped_gear']
                             if item['card'].get('is_footwear', False)), None)
            if existing:
                runner['equipped_gear'].remove(existing)
                self.discard.append(existing['card'])
                replaced = existing
        if replaced is None and len(runner['equipped_gear']) >= self.cfg['gear_slots']:
            replaced = next((item for item in runner['equipped_gear']
                             if item['card']['id'] == replace_id), None)
            if replaced is None:
                raise ValueError('Gear replacement required')
            runner['equipped_gear'].remove(replaced)
            self.discard.append(replaced['card'])
        entry = {'card': card, 'remaining_turns': GEAR_DURATION.get(card['title']),
                 'installed_turn': runner['race_turn_number']}
        runner['equipped_gear'].append(entry)
        self.emit('GEAR_EQUIP', runner['player_id'], {'card': card['id'],
                  'remaining_turns': entry['remaining_turns'],
                  'replaced': replaced['card']['id'] if replaced else None})
        self.apply_slot_gain(runner, card)

    def apply_slot_gain(self, runner, card):
        """Playtest option: slotting a Training or Gear card gains its printed bolts once."""
        if self.cfg.get('slot_gain_bolts'):
            bolts = movement_energy_cost(card)
            if bolts:
                self.apply_energy(runner, bolts, f'Slotted {card["id"]}')

    def attach_gear(self, runner, card, condition):
        amount = ATTACHMENT[card['title']][1]
        if condition['title'] not in attach_targets(card['title']):
            return False
        entry = {'card': card, 'condition_id': condition['id'], 'amount': amount,
                 'remaining_turns': GEAR_DURATION.get(card['title'])}
        runner['attached_gear'].append(entry)
        condition['attachments'].append(card['id'])
        self.recompute_suppression(runner, condition)
        self.emit('GEAR_ATTACH', runner['player_id'], {'card': card['id'],
                  'condition': condition['id'], 'suppression': amount})
        return True

    def remove_gear(self, runner, item, reason='expired'):
        collection = runner['attached_gear'] if item in runner['attached_gear'] else runner['equipped_gear']
        collection.remove(item)
        self.discard.append(item['card'])
        condition = next((c for c in runner['active_conditions']
                          if c['id'] == item.get('condition_id')), None)
        if condition:
            if item['card']['id'] in condition['attachments']:
                condition['attachments'].remove(item['card']['id'])
            self.recompute_suppression(runner, condition)
        self.emit('GEAR_REMOVE', runner['player_id'], {'card': item['card']['id'], 'reason': reason})

    def treat_condition(self, runner, condition, effort):
        before = condition['current_severity']
        condition['current_severity'] = max(0, before - effort)
        update_effective_severity(condition)
        runner['stats']['conditions_treated'] += 1
        self.emit('CONDITION_TREAT', runner['player_id'], {'condition': condition['id'],
                  'effort': effort, 'current_before': before,
                  'current_after': condition['current_severity'],
                  'effective_after': condition['effective_severity']})
        if condition['current_severity'] == 0 and not condition['persistent']:
            self.discard_condition(runner, condition, 'nonpersistent severity zero')

    def named_remedy(self, runner, condition, remedy):
        result = apply_remedy(condition, remedy)
        self.emit('CONDITION_REMEDY', runner['player_id'], {'condition': condition['id'],
                  'remedy': remedy, 'removed': result is None,
                  'current_severity': 0 if result is None else result['current_severity']})
        if result is None:
            self.discard_condition(runner, condition, f'{remedy} remedy')

    def station_remedy(self, runner, condition, station):
        """Resolve each configured station remedy independently, including fixture additions."""
        title = condition['title']
        before = condition['current_severity']
        if title in self.station_zero_remedies[station]:
            condition['current_severity'] = 0
        elif station == 'Aid' and title in self.station_aid_reductions:
            condition['current_severity'] = max(0, before - self.station_aid_reductions[title])
        else:
            return
        update_effective_severity(condition)
        removed = condition['current_severity'] == 0 and not condition['persistent']
        runner['stats']['conditions_treated'] += 1
        self.emit('CONDITION_REMEDY', runner['player_id'], {'condition': condition['id'],
                  'remedy': station, 'current_before': before,
                  'current_severity': condition['current_severity'], 'removed': removed})
        if removed:
            self.discard_condition(runner, condition, f'{station} remedy')

    def use_fuel(self, runner, card, choice=None):
        if not self.fuel_available(runner, card, choice):
            return False
        title = card['title']
        if (title in FUEL_REMEDY or title in FUEL_SEVERITY) and choice not in ('energy', 'remedy', 'severity'):
            raise ValueError('Fuel choice required')
        recovery = (card.get('energy') or 0) if choice in (None, 'energy') else 0
        old = runner['energy']
        runner['energy'] += recovery
        if title in FUEL_REMEDY and choice == 'remedy':
            condition = self.condition_by_title(runner, FUEL_REMEDY[title])
            if condition:
                self.named_remedy(runner, condition, title)
        elif title in FUEL_SEVERITY and choice == 'severity':
            target = self.condition_by_title(runner, FUEL_SEVERITY[title][0])
            if target:
                self.treat_condition(runner, target, FUEL_SEVERITY[title][1])
        self.emit('FUEL_USE', runner['player_id'], {'card': card['id'], 'choice': choice,
                  'energy_before': old, 'energy_after': runner['energy'],
                  'recovery': runner['energy'] - old})
        return True

    def fuel_available(self, runner, card=None, choice=None):
        # A Fuel that remedies the Condition blocking Fuel (e.g. Nausea) may still be used for that remedy.
        return all(condition_effects(condition)['fuel_available'] or
                   (card is not None and choice == 'remedy'
                    and FUEL_REMEDY.get(card['title']) == condition['title'])
                   for condition in runner['active_conditions'])

    def legal_treat_prepare(self, runner, plan):
        if not plan:
            return True
        card = next((item for item in runner['hand'] if item['id'] == plan.get('card_id')), None)
        if card is None or card['family'] == 'Event':
            return False
        action = plan.get('action')
        if action == 'fuel':
            if card['family'] != 'Fuel' or not self.fuel_available(runner, card, plan.get('choice')):
                return False
            if card['title'] in FUEL_REMEDY:
                return plan.get('choice') == 'energy' or (
                    plan.get('choice') == 'remedy' and self.condition_by_title(
                        runner, FUEL_REMEDY[card['title']]) is not None)
            if card['title'] in FUEL_SEVERITY:
                return plan.get('choice') == 'energy' or (
                    plan.get('choice') == 'severity' and self.condition_by_title(
                        runner, FUEL_SEVERITY[card['title']][0]) is not None)
            return plan.get('choice') in (None, 'energy')
        if action == 'training':
            if card['family'] != 'Training':
                return False
            if len(runner['active_training']) < self.cfg['training_slots']:
                return plan.get('replace_id') is None
            return any(item['card']['id'] == plan.get('replace_id')
                       for item in runner['active_training'])
        if action == 'gear':
            if card['family'] != 'Gear' or (card['title'] in ATTACHMENT
                                             and card['title'] not in DUAL_USE_GEAR):
                return False
            footwear = next((item for item in runner['equipped_gear']
                             if item['card'].get('is_footwear', False)), None)
            if card.get('is_footwear', False) and footwear:
                return plan.get('replace_id') == footwear['card']['id']
            if len(runner['equipped_gear']) < self.cfg['gear_slots']:
                return plan.get('replace_id') is None
            return any(item['card']['id'] == plan.get('replace_id')
                       for item in runner['equipped_gear'])
        if action == 'attach':
            target = next((condition for condition in runner['active_conditions']
                           if condition['id'] == plan.get('condition_id')), None)
            return (card['family'] == 'Gear' and card['title'] in ATTACHMENT
                    and target is not None and target['title'] in attach_targets(card['title'])
                    and not target['attachments'])
        return False

    def choose_treat_prepare(self, runner):
        return self.choose_turn_plan(runner)['treat_prepare']

    def treat_candidates(self, runner):
        """Generate legal preparation choices without inspecting any future draw."""
        candidates = [None]
        for card in runner['hand']:
            if card['family'] == 'Fuel':
                if card['title'] in FUEL_REMEDY and self.condition_by_title(runner, FUEL_REMEDY[card['title']]):
                    candidates.append({'card_id': card['id'], 'action': 'fuel', 'choice': 'remedy'})
                if card['title'] in FUEL_SEVERITY:
                    if self.condition_by_title(runner, FUEL_SEVERITY[card['title']][0]):
                        candidates.append({'card_id': card['id'], 'action': 'fuel', 'choice': 'severity'})
        for card in runner['hand']:
            if card['title'] in ATTACHMENT:
                for required in attach_targets(card['title']):
                    target = self.condition_by_title(runner, required)
                    if target:
                        candidates.append({'card_id': card['id'], 'action': 'attach', 'condition_id': target['id']})
        for card in runner['hand']:
            if card['family'] == 'Training':
                replacements = ([item['card']['id'] for item in runner['active_training']]
                                if len(runner['active_training']) >= self.cfg['training_slots'] else [None])
                candidates.extend({'card_id': card['id'], 'action': 'training', 'replace_id': old}
                                  for old in replacements)
            if card['family'] == 'Gear' and (card['title'] not in ATTACHMENT or card['title'] in DUAL_USE_GEAR):
                footwear = next((item for item in runner['equipped_gear'] if item['card'].get('is_footwear', False)), None)
                replacements = ([footwear['card']['id']] if card.get('is_footwear', False) and footwear
                                else [item['card']['id'] for item in runner['equipped_gear']]
                                if len(runner['equipped_gear']) >= self.cfg['gear_slots'] else [None])
                candidates.extend({'card_id': card['id'], 'action': 'gear', 'replace_id': old}
                                  for old in replacements)
            if card['family'] == 'Fuel':
                candidates.append({'card_id': card['id'], 'action': 'fuel',
                                   'choice': 'energy'})
        return [plan for plan in candidates if self.legal_treat_prepare(runner, plan)]

    def resolve_treat_prepare(self, runner, plan):
        if not plan:
            self.emit('TREAT_PREPARE', runner['player_id'], {'action': 'none'})
            return 0
        if plan['action'] == 'relocate':
            item = next((entry for entry in runner['equipped_gear'] + runner['attached_gear']
                         if entry['card']['id'] == plan['card_id']), None)
            if item is None:
                raise ValueError('Gear relocation source is not installed')
            if item in runner['attached_gear']:
                raise ValueError('Condition attachment cannot be reassigned')
            old_condition = next((condition for condition in runner['active_conditions']
                                  if condition['id'] == item.get('condition_id')), None)
            if item in runner['equipped_gear']:
                runner['equipped_gear'].remove(item)
            else:
                runner['attached_gear'].remove(item)
            if old_condition:
                self.recompute_suppression(runner, old_condition)
            if plan.get('condition_id'):
                condition = next(c for c in runner['active_conditions'] if c['id'] == plan['condition_id'])
                if item['card']['title'] not in ATTACHMENT or not self.attach_gear(runner, item['card'], condition):
                    raise ValueError('incompatible Gear relocation')
                destination = condition['id']
            else:
                self.equip_gear(runner, item['card'])
                destination = 'equipped'
            self.emit('GEAR_RELOCATE', runner['player_id'], {'card': item['card']['id'],
                      'destination': destination, 'card_play_budget': 0,
                      'policy': 'PLAYTEST ASSUMPTION for RR-11'})
            runner['stats']['treat_prepare_actions'] += 1
            return 0
        if not self.legal_treat_prepare(runner, plan):
            raise ValueError('illegal Treat/Prepare action')
        card = next((item for item in runner['hand'] if item['id'] == plan['card_id']), None)
        if card is None or card['family'] == 'Event':
            raise ValueError('illegal Treat/Prepare card')
        runner['hand'].remove(card)
        action = plan['action']
        if action == 'training' and card['family'] == 'Training':
            self.install_training(runner, card, plan.get('replace_id'))
        elif action == 'gear' and card['family'] == 'Gear':
            self.equip_gear(runner, card, plan.get('replace_id'))
        elif action == 'attach' and card['family'] == 'Gear':
            condition = next(c for c in runner['active_conditions'] if c['id'] == plan['condition_id'])
            if not self.attach_gear(runner, card, condition):
                raise ValueError('incompatible Gear attachment')
        elif action == 'fuel' and card['family'] == 'Fuel':
            if not self.use_fuel(runner, card, plan.get('choice')):
                runner['hand'].append(card)
                raise ValueError('Fuel unavailable')
            self.discard.append(card)
        else:
            runner['hand'].append(card)
            raise ValueError('illegal Treat/Prepare action')
        runner['stats']['cards_played'] += 1
        runner['stats']['treat_prepare_actions'] += 1
        self.emit('TREAT_PREPARE', runner['player_id'], {'action': action, 'card': card['id'],
                  'movement_effort': 0})
        return 1

    def maximum_legal_pace(self, runner):
        maximum = 'Push'
        for condition in runner['active_conditions']:
            effect = condition_effects(condition)
            if not effect['push_available']:
                maximum = min(maximum, 'Race', key=PACE_ORDER.index)
            if effect['max_pace']:
                maximum = min(maximum, effect['max_pace'], key=PACE_ORDER.index)
        return maximum

    def payable_pace(self, runner):
        """Condition limits are checked after Replenish and Treat/Prepare."""
        maximum = self.maximum_legal_pace(runner)
        intended = runner['pace'] or maximum
        return min(intended, maximum, key=PACE_ORDER.index)

    def choose_pace(self, runner):
        maximum = self.maximum_legal_pace(runner)
        candidates = PACE_ORDER[:PACE_ORDER.index(maximum) + 1]
        if (self.cfg.get('easy_no_repeat') and runner['previous_pace'] == 'Easy'
                and len(candidates) > 1):
            candidates = [pace for pace in candidates if pace != 'Easy']
        if (self.cfg.get('push_no_repeat') and runner['previous_pace'] == 'Push'
                and len(candidates) > 1):
            candidates = [pace for pace in candidates if pace != 'Push']  # no Push two rounds in a row
        easy_max = self.cfg.get('easy_max_energy')
        if easy_max is not None and runner['energy'] > easy_max and len(candidates) > 1:
            candidates = [pace for pace in candidates if pace != 'Easy']  # Easy as a low-Energy fail-safe.
        budget = self.cfg.get('ai_pace_budget')
        if budget and len(candidates) > 1:
            # AI option: a pacing plan. Spread stored Energy (plus expected income) over the
            # expected remaining turns and avoid Paces whose base cost exceeds that rate.
            remaining = max(0, len(self.course) * 4 - runner['quarter_mile_space'])
            turns_left = max(1.0, remaining / budget.get('quarters_per_turn', 8))
            rate = runner['energy'] / turns_left + budget.get('income_per_turn', 0.5)
            within = [p for p in candidates
                      if abs(self.cfg['pace'][p]['energy_cost']) <= rate + budget.get('slack', 0)]
            if within:
                candidates = within
        scored = []
        for pace in candidates:
            preview = copy.deepcopy(runner)
            preview['race_turn_number'] += 1  # Round Start previews the upcoming runner turn.
            preview['pace'] = pace
            preview['pack_state'] = None  # Packs form after Pace choices, starting in round 2.
            plan = self.choose_turn_plan(preview)
            pack_style = 0.4 if self.round >= 2 and runner['profile'] == 'Pack Runner' and any(
                other is not runner and not other['finished'] and not other.get('dnf')
                and abs(other['quarter_mile_space'] - runner['quarter_mile_space']) <= 2
                and (other['previous_pace'] or other['pace']) == pace
                for other in self.runners) else 0
            scored.append({'pace': pace, 'score': plan['score'] + pack_style,
                           'movement_quarters': plan['movement_quarters'],
                           'expected_turns_remaining': plan['expected_turns_remaining']})
        return scored, max(scored, key=lambda item: (item['score'], -PACE_ORDER.index(item['pace'])))['pace']

    def movement_candidates(self, runner, available_plays):
        legal = [{**card, 'source': 'hand'} for card in runner['hand'] if card.get('effort') is not None]
        for zone in ('active_training', 'equipped_gear'):
            legal.extend({**item['card'], 'source': zone} for item in runner[zone]
                         if item.get('installed_turn') is not None
                         and runner['race_turn_number'] - item['installed_turn'] >= 2)
        choices = [()]
        for size in range(1, min(available_plays, len(legal)) + 1):
            for combo in itertools.combinations(legal, size):
                if sum(card['family'] == 'Event' for card in combo) > 1:
                    continue
                choices.append(tuple({**card, 'use_mode': 'MOVEMENT'} for card in combo))
                if any(card['family'] == 'Event' for card in combo) and not EVENT_OPTIONS['always_effect']:
                    event = next(card for card in combo if card['family'] == 'Event')
                    if event['id'] in TARGET_REQUIRED_EVENTS and not self.eligible_event_target(runner, event['id']):
                        continue
                    choices.append(tuple({**card, 'use_mode': 'EFFECT' if card['family'] == 'Event' else 'MOVEMENT'}
                                         for card in combo))
        return choices

    def preview_slot_sacrifice(self, runner, cards):
        projected = copy.deepcopy(runner)
        for card in cards:
            if card.get('source') in ('active_training', 'equipped_gear'):
                zone = projected[card['source']]
                zone.remove(next(item for item in zone if item['card']['id'] == card['id']))
        return projected

    def energy_gains_on_side(self, runner, side):
        """Visible trigger check; future evaluation uses current Pace only as a proxy."""
        gains = []
        for entry in runner['active_training'] + runner['equipped_gear']:
            for effect in entry['card'].get('effect_components', []):
                if effect['type'] != 'energy_gain':
                    continue
                if effect.get('trigger') == 'Water':
                    continue
                applies = all(not effect.get(field) or value in
                              (effect[field] if isinstance(effect[field], list) else [effect[field]])
                              for field, value in [('pace', runner['pace']), ('route', side['route']),
                                                   ('surface', side['surface']), ('elevation', side['elevation'])])
                # or_elevation: these elevations also count, whatever the route ("Trail/Rolling").
                if applies or side['elevation'] in effect.get('or_elevation', ()):
                    gains.append((entry['card']['id'], effect['energy_delta']))
        return gains

    def installed_energy(self, runner):
        """Once per runner-turn, on the Movement's starting Course side and locked Pace."""
        side = self.course[min(runner['quarter_mile_space'] // 4, len(self.course) - 1)]
        gains = self.energy_gains_on_side(runner, side)
        # Playtest option: each installed Training / equipped Gear card gives +N Energy per
        # runner-turn, up to install_energy_cap in total.
        if self.cfg.get('slot_bolts_per_turn'):
            for item in runner['active_training'] + runner['equipped_gear']:
                bolts = movement_energy_cost(item['card'])
                if bolts:
                    gains.append(('install-bonus:' + item['card']['id'], bolts))
        per = self.cfg.get('install_energy_per_card', 0)
        if per:
            cap = self.cfg.get('install_energy_cap')
            total = 0
            for item in runner['active_training'] + runner['equipped_gear']:
                amount = per if cap is None else min(per, cap - total)
                if amount <= 0:
                    break
                gains.append(('install-bonus:' + item['card']['id'], amount))
                total += amount
        return gains

    def apply_installed_energy(self, runner):
        for card_id, amount in self.installed_energy(runner):
            self.apply_energy(runner, amount, f'Installed {card_id}')
            if not card_id.startswith('install-bonus:') and self.card(card_id)['title'] == 'Pace Watch':
                item = next(i for i in runner['equipped_gear'] if i['card']['id'] == card_id)
                self.emit('GPS_WATCH_TICK', runner['player_id'], {'card': card_id,
                          'round': self.round, 'nominal_gain': amount,
                          'remaining_turns_including_current': item['remaining_turns']})

    def preview_preparation(self, runner, plan):
        projected = copy.deepcopy(runner)
        if not plan:
            projected['pace'] = self.payable_pace(projected)
            return projected
        card = next(c for c in projected['hand'] if c['id'] == plan['card_id'])
        projected['hand'].remove(card)
        action = plan['action']
        if action in ('training', 'gear'):
            zone = projected['active_training'] if action == 'training' else projected['equipped_gear']
            if plan.get('replace_id'):
                zone[:] = [item for item in zone if item['card']['id'] != plan['replace_id']]
            zone.append({'card': card, 'remaining_turns':
                         (TRAINING_DURATION if action == 'training' else GEAR_DURATION).get(card['title']),
                         'installed_turn': projected['race_turn_number']})
            if self.cfg.get('slot_gain_bolts'):
                projected['energy'] += movement_energy_cost(card)
            if action == 'training':
                options = TRAINING_RESISTANCE.get(card['title'], {})
                matching = [c for c in projected['active_conditions']
                            if c['title'] in options and c['current_severity'] > 0]
                if matching:
                    target = max(matching, key=lambda c: (c['effective_severity'], c['id']))
                    target['current_severity'] = max(0, target['current_severity'] - options[target['title']])
                    update_effective_severity(target)
                    if target['current_severity'] == 0 and not target['persistent']:
                        projected['active_conditions'].remove(target)
                        projected['attached_gear'][:] = [item for item in projected['attached_gear']
                                                         if item['condition_id'] != target['id']]
        elif action == 'attach':
            target = next(c for c in projected['active_conditions'] if c['id'] == plan['condition_id'])
            amount = ATTACHMENT[card['title']][1]
            projected['attached_gear'].append({'card': card, 'condition_id': target['id'],
                                                'amount': amount, 'remaining_turns': None})
            set_suppression(target, target['suppression'] + amount)
        elif action == 'fuel':
            if plan.get('choice') in ('remedy', 'severity'):
                if plan.get('choice') == 'severity':
                    title, amount = FUEL_SEVERITY[card['title']]
                else:
                    title = FUEL_REMEDY[card['title']]
                target = next(c for c in projected['active_conditions'] if c['title'] == title)
                if plan.get('choice') == 'severity':
                    target['current_severity'] = max(0, target['current_severity'] - amount)
                    update_effective_severity(target)
                    if target['current_severity'] == 0 and not target['persistent']:
                        projected['active_conditions'].remove(target)
                        projected['attached_gear'][:] = [item for item in projected['attached_gear']
                                                         if item['condition_id'] != target['id']]
                elif apply_remedy(target, card['title']) is None:
                    projected['active_conditions'].remove(target)
                    projected['attached_gear'][:] = [item for item in projected['attached_gear']
                                                     if item['condition_id'] != target['id']]
            else:
                projected['energy'] += card['energy'] or 0
        projected['pace'] = self.payable_pace(projected)
        return projected

    def preview_payment(self, runner, movement_cost=0, allow_will=True):
        projected = copy.deepcopy(runner)
        selected = self.resolve_payment_pace(projected, movement_cost, allow_will)
        if selected is None:
            return None
        projected['pace'] = selected
        self.drop_adjusted_pack(projected)
        projected['energy'] += sum(amount for _, amount in self.installed_energy(projected))
        cost = self.pace_cost(projected, projected['pace'])['final']
        total = cost + self.preserved_card_cost(projected, projected['pace'], movement_cost)
        if total > projected['energy']:
            if allow_will and projected['will_available']:
                projected['will_available'] = False
                projected['energy'] = 0
            else:
                return None
        else:
            projected['energy'] -= total
        return projected

    def drop_adjusted_pack(self, runner, log=False):
        if runner.get('round_start_pace') and runner['pace'] != runner['round_start_pace']:
            former_pack = runner['pack_state']
            if log and former_pack:
                runner['stats']['pack_exits'] += 1
                self.emit('PACK_EXIT', runner['player_id'], {'from': former_pack,
                          'to': None, 'members': [], 'leader': None,
                          'pace_preservation': 0, 'reason': 'pace_adjustment'})
            runner['pack_state'] = None
            runner['pack_members_snapshot'] = []
            runner['pack_leader'] = None

    def resolve_payment_pace(self, runner, movement_cost=0, allow_will=True):
        """Price each legal Pace with its own installed gain and Pack eligibility."""
        limit = self.payable_pace(runner)
        for pace in reversed(PACE_ORDER[:PACE_ORDER.index(limit) + 1]):
            candidate = copy.deepcopy(runner)
            candidate['pace'] = pace
            self.drop_adjusted_pack(candidate)
            energy = candidate['energy'] + sum(amount for _, amount in self.installed_energy(candidate))
            if (energy >= self.pace_cost(candidate, pace)['final'] +
                    self.preserved_card_cost(candidate, pace, movement_cost) or
                    allow_will and candidate['will_available']):
                return pace
        return None

    def preview_movement(self, runner, cards):
        """Estimate this legal plan from visible state, without mutation or random draws."""
        course_end = len(self.course) * 4
        index = min(runner['quarter_mile_space'] // 4, len(self.course) - 1)
        segment = self.course[index]
        installed, _ = self.movement_effort_bonus(runner, segment)
        ids = {c['id'] for c in active_effect_cards(cards) if c['family'] == 'Event'}
        event_bonus = 0
        direct = sum(2 if event_id == 'EV-023' else 1 for event_id in ids & DIRECT_PLUS)
        direct -= self.congestion_now()
        if self.congestion_hits_self(ids) or 'EV-026' in ids:
            direct -= 1
        staged_energy_cost = 0
        for staged in self.active_staged(runner):
            event_id = staged['card']['id']
            if event_id in ('EV-019', 'EV-020'):  # EV-020 is staged only when it prints "Runner +→"
                direct += 1
            if event_id in ATTACK_EVENTS:
                direct -= self.attack_spaces(event_id)
        direct += sum(EVENT_SELF_COSTS[event_id].get('self_move', 0)
                      for event_id in ids & EVENT_SELF_COSTS.keys()
                      if not event_id in TARGET_REQUIRED_EVENTS or self.eligible_event_target(runner, event_id))
        for event_id in ids & GENERIC_EVENTS.keys():
            effect = GENERIC_EVENTS[event_id]
            direct += effect.get('self_move', 0)
            if effect.get('self_choice') and not generic_choice_takes_energy(runner['energy']):
                direct -= 1
        ignored = 'EV-014' in ids
        rain = (sudden_rain('EV-005', segment['mile'], len(self.course), self.round)
                if 'EV-005' in ids else None)
        visible_events = self.course_events + ([rain] if rain else [])
        difficulties = [(0 if ignored else effective_difficulty(
            s, runner['active_conditions'], self.installed_titles(runner, 'training'),
            course_event_bonus(visible_events, s['mile']))) for s in self.course]
        penalty, condition_direct = self.condition_movement(runner, segment)
        direct += condition_direct
        result = (sum(card_effort(c) for c in cards) + installed + event_bonus
                  + self.cfg['pace'][runner['pace']]['modifier'] - penalty
                  - (0 if runner['quarter_mile_space'] >= course_end else difficulties[index]))
        resolved = resolve_movement(runner['quarter_mile_space'], result, difficulties, course_end,
                                    direct_movement=direct,
                                    quarters_per_space=self.cfg.get('quarters_per_space', 1),
                                    result_per_space=self.cfg.get('movement_result_per_space', 2))
        resolved['staged_energy_cost'] = staged_energy_cost
        resolved['milestone_energy_gain'] = (sum(
            runner['quarter_mile_space'] < mile * 4 <= resolved['to_space']
            for mile in MILESTONES[self.cfg['race_format']]['Water'])
            if 'Hydration Belt' in self.installed_titles(runner, 'gear') else 0)
        return resolved

    def known_event_energy(self, cards):
        """Self Energy from selected Event Effects; no hidden draws or other-runner choices."""
        ids = {card['id'] for card in active_effect_cards(cards) if card['family'] == 'Event'}
        generic = sum(GENERIC_EVENTS[card_id].get('self_energy', 0)
                      + GENERIC_EVENTS[card_id].get('field_energy', 0)
                      for card_id in ids & GENERIC_EVENTS.keys())
        generic += sum(EVENT_SELF_COSTS[card_id].get('self_energy', 0)
                       for card_id in ids & EVENT_SELF_COSTS.keys())
        return generic + sum(AFTER_ENERGY.get(card_id, 0) for card_id in ids) + (
            2 if 'EV-026' in ids else 1 if 'EV-018' in ids else 0)

    def preview_post_movement_state(self, paid, cards, resolved):
        """Known state when post-Movement Treat begins, before concealed replacements."""
        projected = copy.deepcopy(paid)
        projected['energy'] += self.known_event_energy(cards)
        start, end = paid['quarter_mile_space'], resolved['to_space']
        for mile in range(start // 4 + 1, end // 4 + 1):
            for station in ('Water', 'Aid'):
                key = 'Aid/Fuel' if station == 'Aid' else station
                if mile not in MILESTONES[self.cfg['race_format']][key]:
                    continue
                if station == 'Water':
                    projected['energy'] += sum(item['card']['title'] == 'Hydration Belt'
                                               for item in projected['equipped_gear'])
                for condition in list(projected['active_conditions']):
                    title = condition['title']
                    if title in self.station_zero_remedies[station]:
                        condition['current_severity'] = 0
                    elif station == 'Aid' and title in self.station_aid_reductions:
                        condition['current_severity'] = max(
                            0, condition['current_severity'] - self.station_aid_reductions[title])
                    else:
                        continue
                    update_effective_severity(condition)
                    if condition['current_severity'] == 0 and not condition['persistent']:
                        projected['active_conditions'].remove(condition)
                        projected['attached_gear'][:] = [item for item in projected['attached_gear']
                            if item['condition_id'] != condition['id']]
            if self.cfg['race_format'] == 'half' and mile in MILESTONES['half']['Gut Check']:
                check = gut_check(projected['hand'], self.installed_titles(projected, 'training'),
                    self.installed_titles(projected, 'gear'), GUT_CHECK_THRESHOLDS['half'][mile])
                projected['energy'] = max(0, projected['energy'] - check['energy_loss'])
        if resolved.get('gut_preview', {}).get('will_used'):
            projected['will_available'] = False
        # Tough Decision cycles the first two held cards after Movement. Which
        # replacements arrive is concealed and must not be read from self.draw.
        if any(card['id'] == 'EV-017' for card in active_effect_cards(cards)):
            cycled = tough_decision_cycle(projected['hand'])
            cycled_ids = {card['id'] for card in cycled}
            projected['hand'] = [card for card in projected['hand']
                                 if card['id'] not in cycled_ids]
        projected['quarter_mile_space'] = end
        return projected

    def preview_gut_progress(self, runner, resolved, cards=()):
        """Apply the same counted-zone checkpoint test to a paid candidate plan."""
        if self.cfg['race_format'] != 'marathon':
            return resolved
        start, end = runner['quarter_mile_space'], resolved['to_space']
        will_available = runner['will_available']
        will_used = False
        for mile in GUT_RECOVERY_TURNS:
            if not start < mile * 4 <= end or mile in runner['gut_cleared']:
                continue
            water = sum(start < station * 4 <= mile * 4 for station in
                        MILESTONES['marathon']['Water']) if 'Hydration Belt' in self.installed_titles(
                            runner, 'gear') else 0
            check = prepared_gut_check(runner['hand'], runner['active_training'],
                        runner['equipped_gear'], runner['energy'] + water +
                        self.known_event_energy(cards),
                        self.marathon_gut[mile]['prepared_effort'],
                        self.marathon_gut[mile]['energy'], will_available)
            will_available = will_available and not check['will_used']
            will_used |= check['will_used']
            resolved['gut_preview'] = {'mile': mile, **check, 'will_used': will_used}
            if not check['passed']:
                resolved['to_space'] = mile * 4
                resolved['quarter_miles'] = mile * 4 - start
                resolved['gut_movement_lost_quarters'] = end - mile * 4
                resolved['positive_finish_movement'] = False
                resolved['finish_discarded_quarters'] = 0
                resolved['milestone_energy_gain'] = water
                return resolved
        return resolved

    def plan_score(self, runner, prepared, paid, plan, cards, movement_result,
                   condition_reference=None):
        moved = movement_result['quarter_miles']
        remaining = max(0, len(self.course) * 4 - movement_result['to_space'])
        opponents = [r['quarter_mile_space'] for r in self.runners if r['player_id'] != runner['player_id']
                     and not r['finished'] and not r.get('dnf')]
        gap = max(opponents, default=runner['quarter_mile_space']) - runner['quarter_mile_space']
        progress_weight = 12 + min(2, max(0, gap) / 16)
        turns = remaining / max(2, moved or 2)
        score = progress_weight * moved - remaining / 8 - turns * 0.15
        if movement_result['to_space'] >= len(self.course) * 4 and movement_result['positive_finish_movement']:
            score += 1000
        rivalry = self.cfg.get('ai_attack_value')
        if rivalry:
            # AI option: spaces a rival loses count as this share of a space gained, or a quarter of that
            # when the rival is more than 16 spaces away.
            for card in active_effect_cards(cards):
                if card['id'] in ATTACK_EVENTS:
                    rival = self.event_target(runner)
                    if rival:
                        near = abs(rival['quarter_mile_space'] - runner['quarter_mile_space']) <= 16
                        score += 12 * rivalry * (1 if near else 0.25) * self.attack_spaces(card['id'])
        setup_baseline = condition_reference if condition_reference is not None else runner
        # Setup pays only over the visible remaining Course. Its card's lost Effort is
        # already charged through the full Movement comparison; replacement removes
        # the old installed effect from this projection.
        if plan and plan['action'] in ('training', 'gear', 'attach'):
            horizon = min(remaining, 24) / 24
            setup_card = next(c for c in runner['hand'] if c['id'] == plan['card_id'])
            duration = (TRAINING_DURATION if plan['action'] == 'training' else GEAR_DURATION).get(
                setup_card['title'])
            if duration:
                horizon *= min(1, duration / 6)
            current = copy.deepcopy(setup_baseline)
            current['pace'] = self.payable_pace(current)
            cost_delta = self.pace_cost(current, current['pace'])['final'] - self.pace_cost(prepared, prepared['pace'])['final']
            energy_delta = sum(amount for _, amount in self.installed_energy(prepared)) - sum(
                amount for _, amount in self.installed_energy(current))
            visible = self.course[min(setup_baseline['quarter_mile_space'] // 4, len(self.course) - 1):]
            visible = visible[:min(6, len(visible))]
            effort_delta = (sum(self.movement_effort_bonus(prepared, s)[0]
                                - self.movement_effort_bonus(setup_baseline, s)[0]
                                for s in visible) / len(visible)) if visible else 0
            old_titles = self.installed_titles(setup_baseline, 'training')
            new_titles = self.installed_titles(prepared, 'training')
            difficulty_delta = (sum(effective_difficulty(s, setup_baseline['active_conditions'], old_titles)
                                    - effective_difficulty(s, prepared['active_conditions'], new_titles)
                                    for s in visible) / len(visible)) if visible else 0
            future_sides = visible[1:]
            future_energy_delta = (sum(sum(v for _, v in self.energy_gains_on_side(prepared, s))
                                       - sum(v for _, v in self.energy_gains_on_side(current, s))
                                       for s in future_sides) / len(future_sides)) if future_sides else 0
            # Already-staged next-round weather is public; unseen weather draws are not.
            water_delta = sum(
                ('Hydration Belt' in self.installed_titles(prepared, 'gear'))
                - ('Hydration Belt' in self.installed_titles(setup_baseline, 'gear'))
                for side in future_sides
                if side['mile'] in MILESTONES[self.cfg['race_format']]['Water'])
            if self.forecast and self.forecast.get('weather'):
                water_delta += sum(
                    bool(self.forecast_protection(prepared, self.forecast['weather']))
                    - bool(self.forecast_protection(setup_baseline, self.forecast['weather']))
                    for side in future_sides
                    if side['mile'] in MILESTONES[self.cfg['race_format']]['Water']
                    and self.forecast_weather_at(side['mile']))
            weather_next = [e for e in self.global_events if e['activate_round'] == self.round + 1
                            and e['source'] == runner['player_id']]
            weather_preservation = sum(
                any(ef['type'] == 'weather_protection' and
                    {'EV-006': 'Heat', 'EV-010': 'Cold'}.get(event['card']['id']) in ef['weather']
                    for entry in prepared['equipped_gear'] for ef in entry['card'].get('effect_components', []))
                - any(ef['type'] == 'weather_protection' and
                      {'EV-006': 'Heat', 'EV-010': 'Cold'}.get(event['card']['id']) in ef['weather']
                      for entry in setup_baseline['equipped_gear'] for ef in entry['card'].get('effect_components', []))
                for event in weather_next)
            score += horizon * (max(-3, min(3, effort_delta)) * 2
                                + max(-3, min(3, difficulty_delta)) * 2
                                + cost_delta * 2 + energy_delta * 2
                                + future_energy_delta * 2 + min(3, water_delta) * 2
                                + weather_preservation * 2)
            score -= 1 - 0.6 * horizon
            if plan['action'] == 'training':
                old_resistance = sum(sum(TRAINING_RESISTANCE.get(title, {}).values()) for title in old_titles)
                new_resistance = sum(sum(TRAINING_RESISTANCE.get(title, {}).values()) for title in new_titles)
                score += horizon * max(-2, min(2, (new_resistance - old_resistance) / 2))
            gut_miles = [mile for mile in MILESTONES[self.cfg['race_format']]['Gut Check']
                         if setup_baseline['quarter_mile_space'] < mile * 4]
            if gut_miles:
                old_mod = gut_check([], old_titles, self.installed_titles(setup_baseline, 'gear'))['modifiers']
                new_mod = gut_check([], new_titles, self.installed_titles(prepared, 'gear'))['modifiers']
                score += horizon * (new_mod - old_mod)
            if self.cfg.get('ai_slot_value'):
                # AI option: also count bolts preserved from Movement card costs (typical 2 per turn);
                # cost_delta above only sees the Pace part.
                old_left = self.pace_cost(current, current['pace'])['slot_leftover']
                new_left = self.pace_cost(prepared, prepared['pace'])['slot_leftover']
                score += horizon * 2 * (min(2, new_left) - min(2, old_left))
            old_prevented = set().union(*(self.slot_prevents.get(t, set()) for t in self.installed_titles(setup_baseline, 'gear')))
            new_prevented = set().union(*(self.slot_prevents.get(t, set()) for t in self.installed_titles(prepared, 'gear')))
            if self.cfg.get('ai_slot_value'):
                # Prevention from Training counts too, weighted by Severity and copies in the deck.
                # 0.25 keeps the average Condition near the flat 0.5 used otherwise.
                old_prevented |= set().union(*(self.slot_prevents.get(t, set()) for t in old_titles))
                new_prevented |= set().union(*(self.slot_prevents.get(t, set()) for t in new_titles))
                copies = collections.Counter(c['title'] for c in self.cards if c['family'] == 'Condition')
                score += horizon * 0.25 * (
                    sum(CONDITION_DEFS[t][0] * copies[t] for t in new_prevented)
                    - sum(CONDITION_DEFS[t][0] * copies[t] for t in old_prevented))
            else:
                score += horizon * 0.5 * len(new_prevented - old_prevented)
        if plan and plan['action'] in ('fuel', 'attach'):
            future = {c['id']: c for c in prepared['active_conditions']}
            reduction = sum(max(0, c['effective_severity'] -
                                (future[c['id']]['effective_severity'] if c['id'] in future else 0))
                            for c in setup_baseline['active_conditions'])
            caps_removed = sum(4 for c in setup_baseline['active_conditions']
                               if c['effective_severity'] > 0 and c['title'] in
                               ('Cramp', 'Twisted Ankle', 'Heat Exhaustion', 'Nausea')
                               and (c['id'] not in future or future[c['id']]['effective_severity'] == 0))
            score += min(remaining, 24) / 24 * min(14, 2 * reduction + caps_removed)
        if plan and plan['action'] in ('fuel', 'attach', 'training') and self.cfg.get('condition_movement_per_condition'):
            segment = self.course[min(setup_baseline['quarter_mile_space'] // 4, len(self.course) - 1)]
            saved = (self.condition_movement(setup_baseline, segment)[0]
                     - self.condition_movement(prepared, segment)[0])
            if saved:
                # This turn's gain is already in `moved`; later turns are discounted by half.
                score += progress_weight * 0.5 * saved * min(max(0, turns - 1), 8)
        event_gain = self.known_event_energy(cards)
        energy = (max(0, setup_baseline['energy']) if condition_reference is not None else
                  max(0, paid['energy'] - movement_result['staged_energy_cost']) +
                  event_gain + movement_result['milestone_energy_gain'])
        if movement_result.get('gut_preview'):
            check = movement_result['gut_preview']
            if not check['passed']:
                score -= 70 + 3 * movement_result.get('gut_movement_lost_quarters', 0)
            elif check['will_used']:
                score -= 3
        upcoming = next((mile for mile in GUT_RECOVERY_TURNS
                         if self.cfg['race_format'] == 'marathon' and
                         runner['quarter_mile_space'] < mile * 4 and
                         mile not in runner['gut_cleared']), None)
        if upcoming is not None and runner['quarter_mile_space'] < upcoming * 4:
            distance = upcoming * 4 - runner['quarter_mile_space']
            if distance <= 12:
                prepared_effort = sum(c['effort'] for c in paid['hand']) + sum(
                    item['card']['effort'] for kind in ('active_training', 'equipped_gear')
                    for item in paid[kind]) + gut_check([], self.installed_titles(
                    paid, 'training'), self.installed_titles(paid, 'gear'))['modifiers']
                need = self.marathon_gut[upcoming]
                score += (12 - distance) / 12 * (min(prepared_effort, need['prepared_effort']) * 1.3
                         + min(energy, need['energy']) * 3)
        budget_weight = self.cfg.get('ai_energy_weight')
        if budget_weight:
            # AI option: stored Energy is a race budget. Each Energy up to the expected
            # remaining turns is worth budget_weight; any surplus is worth little.
            need = max(1.0, turns)
            score += budget_weight * min(energy, need) + 0.15 * max(0, energy - need)
        else:
            score += min(energy, 5) * 0.8 + max(0, energy - 5) * 0.15
        if energy == 0 and remaining > 0:
            score -= 4
        if runner['will_available'] and not paid['will_available']:
            score -= 3
        if remaining:
            consumed = {c['id'] for c in cards if c.get('source', 'hand') == 'hand'}
            held = sum(c.get('effort') or 0 for c in prepared['hand'] if c['id'] not in consumed)
            score += min(1.0, held * 0.025) * min(1, remaining / 16)
        if runner['profile'] in ('Aggressive', 'Front Runner'):
            score += 0.55 * PACE_ORDER.index(paid['pace'])
        elif runner['profile'] == 'Energy Conservative':
            score += min(1.5, energy * 0.3)
        elif runner['profile'] == 'Pack Runner' and runner['pack_state']:
            score += 0.4
        elif runner['profile'] == 'Course Planner' and plan and plan['action'] == 'training':
            score += 0.2
        elif runner['profile'] == 'Opportunist' and event_gain:
            score += 0.2
        return score, turns

    def remaining_card_plays(self, used):
        return self.cfg['max_voluntary_plays'] - used

    def choose_turn_plan(self, runner, rationale=None, allow_treat=True, card_plays_used=0):
        candidates = []
        for plan in (self.treat_candidates(runner) if allow_treat else [None]):
            prepared = self.preview_preparation(runner, plan)
            # Relocation uses Treat/Prepare but plays no new card.
            allowance = self.remaining_card_plays(card_plays_used +
                                                  (bool(plan) and plan['action'] != 'relocate'))
            for cards in self.movement_candidates(prepared, allowance):
                if not cards:
                    continue
                liquidated = self.preview_slot_sacrifice(prepared, cards)
                consumed = {c['id'] for c in cards if c['source'] == 'hand'}
                liquidated['hand'] = [c for c in liquidated['hand'] if c['id'] not in consumed]
                cost = sum(movement_energy_cost(card) for card in cards
                           if card['use_mode'] == 'MOVEMENT')
                after_cards = self.preview_payment(liquidated, cost)
                if after_cards is None:
                    continue
                resolved = self.preview_movement(after_cards, cards)
                resolved = self.preview_gut_progress(after_cards, resolved, cards)
                score, turns = self.plan_score(runner, liquidated, after_cards, plan, cards, resolved)
                candidates.append({'treat_prepare': plan, 'treat_timing': 'before',
                                   'movement_cards': [c['id'] for c in cards],
                                   'card_modes': [c['use_mode'] for c in cards],
                                   'card_sources': [c['source'] for c in cards],
                                   'movement_energy_cost': cost,
                                   'movement_quarters': resolved['quarter_miles'],
                                   'expected_turns_remaining': turns, 'score': score})
        # A post-Movement preparation sees the depleted hand and vacated slots.
        # Its effects are excluded from payment and Movement previews above.
        if allow_treat:
            for cards in self.movement_candidates(runner, self.remaining_card_plays(card_plays_used)):
                if not cards:
                    continue
                liquidated = self.preview_slot_sacrifice(runner, cards)
                consumed = {c['id'] for c in cards if c['source'] == 'hand'}
                liquidated['hand'] = [c for c in liquidated['hand'] if c['id'] not in consumed]
                cost = sum(movement_energy_cost(c) for c in cards if c['use_mode'] == 'MOVEMENT')
                paid = self.preview_payment(liquidated, cost)
                if paid is None:
                    continue
                resolved = self.preview_gut_progress(paid, self.preview_movement(paid, cards), cards)
                if (resolved['to_space'] >= len(self.course) * 4 and
                        resolved['positive_finish_movement']) or resolved.get('gut_preview', {}).get('passed') is False:
                    continue
                post_before = self.preview_post_movement_state(paid, cards, resolved)
                for plan in self.treat_candidates(post_before):
                    if not plan or (plan['action'] != 'relocate' and
                                    len(cards) >= self.remaining_card_plays(card_plays_used)):
                        continue
                    post = self.preview_preparation(post_before, plan)
                    score, turns = self.plan_score(runner, post, paid, plan, cards, resolved,
                                                   condition_reference=post_before)
                    if plan['action'] == 'fuel' and plan.get('choice', 'energy') == 'energy':
                        score += min(2, post['energy'] - post_before['energy']) * 2
                    candidates.append({'treat_prepare': plan, 'treat_timing': 'after',
                                       'movement_cards': [c['id'] for c in cards],
                                       'card_modes': [c['use_mode'] for c in cards],
                                       'card_sources': [c['source'] for c in cards],
                                       'movement_energy_cost': cost,
                                       'movement_quarters': resolved['quarter_miles'],
                                       'expected_turns_remaining': turns, 'score': score})
        if not candidates:
            fallback = {'treat_prepare': None, 'treat_timing': 'before', 'movement_cards': [], 'card_modes': [],
                        'card_sources': [],
                        'movement_energy_cost': 0, 'movement_quarters': 0,
                        'expected_turns_remaining': len(self.course) * 2, 'score': -1000}
            if rationale is not None:
                rationale.update({'candidates': [], 'eligible': [], 'selected': fallback,
                                  'emergency': False})
            return fallback
        all_candidates = candidates
        positive = any(item['movement_quarters'] > 0 for item in candidates)
        emergency = False
        if positive:
            emergency = runner['energy'] <= 1 or any(
                c['effective_severity'] >= 4 for c in runner['active_conditions'])
            if not emergency:
                candidates = [item for item in candidates if item['movement_quarters'] > 0]
        selected = max(candidates, key=lambda item: (item['score'], item['movement_quarters'],
                                                     tuple(item['movement_cards']),
                                                     str(item['treat_prepare'])))
        if rationale is not None:
            rationale.update({'candidates': all_candidates, 'eligible': candidates,
                              'selected': selected, 'emergency': emergency})
        return selected

    def continuation_paths(self, runner, allow_treat=True, future_replenish=True):
        """Known legal options only; unknown future draws count as possible, not certain."""
        capture = {}
        self.choose_turn_plan(runner, capture, allow_treat=allow_treat)
        options = capture['candidates']
        positive = [p for p in options if p['movement_quarters'] > 0]
        if positive:
            return {'viable': True, 'kind': 'forward_movement',
                    'movement_quarters': max(p['movement_quarters'] for p in positive)}
        if allow_treat and not options and capture['selected']['treat_prepare']:
            return {'viable': True, 'kind': 'treat_recovery', 'movement_quarters': 0}
        projected = copy.deepcopy(runner)
        projected['pace'] = self.payable_pace(projected)
        if self.installed_energy(projected):
            projected['energy'] += sum(amount for _, amount in self.installed_energy(projected))
            if projected['energy'] > runner['energy']:
                return {'viable': True, 'kind': 'installed_energy', 'movement_quarters': 0}
        # A playable recovery, treatment, or card cycle can create a next-turn path.
        for plan in options:
            treat = plan['treat_prepare']
            if treat and treat['action'] == 'fuel':
                prepared = self.preview_preparation(runner, treat)
                if prepared['energy'] > runner['energy'] or any(
                        c['effective_severity'] > next((n['effective_severity'] for n in
                        prepared['active_conditions'] if n['id'] == c['id']), 0)
                        for c in runner['active_conditions']):
                    return {'viable': True, 'kind': 'treat_recovery', 'movement_quarters': 0}
            if plan['movement_cards']:
                return {'viable': True, 'kind': 'legal_card_cycle', 'movement_quarters': 0}
            if treat and treat['action'] in ('training', 'gear', 'attach'):
                return {'viable': True, 'kind': 'legal_preparation', 'movement_quarters': 0}
        future_slot = copy.deepcopy(runner)
        future_slot['race_turn_number'] += 1
        future_slot['pace'] = 'Steady'
        if any(item.get('installed_turn') is not None and
               future_slot['race_turn_number'] - item['installed_turn'] >= 2
               for zone in ('active_training', 'equipped_gear') for item in future_slot[zone]):
            future_capture = {}
            self.choose_turn_plan(future_slot, future_capture, allow_treat=False)
            future_positive = [p for p in future_capture['candidates'] if p['movement_quarters'] > 0]
            if future_positive:
                return {'viable': True, 'kind': 'next_turn_slot_movement',
                        'movement_quarters': max(p['movement_quarters'] for p in future_positive)}
        # A received Fuel/Training/Gear card needs the next Treat opportunity.
        if not allow_treat:
            following = copy.deepcopy(runner)
            following['pace'] = 'Steady'
            later = self.continuation_paths(following, allow_treat=True, future_replenish=False)
            if later['viable']:
                return {'viable': True, 'kind': 'next_turn_' + later['kind'],
                        'movement_quarters': later['movement_quarters']}
        if future_replenish and len(runner['hand']) < self.cfg['starting_hand'] and (self.draw or any(
                c['id'] not in self.in_play_ids() for c in self.discard)):
            return {'viable': True, 'kind': 'future_replenishment', 'movement_quarters': 0}
        return {'viable': False, 'kind': 'exhausted_known_paths', 'movement_quarters': 0}

    def assistance_helper(self, requester):
        active = sorted((r for r in self.runners if not r['finished'] and not r.get('dnf')
                         and not r['finish_pending']),
                        key=lambda r: (-r['quarter_mile_space'], r['player_id']))
        position = next((i + 1 for i, r in enumerate(active) if r is requester), None)
        helper = next((r for r in active if r is not requester), None)
        return helper, position, next((i + 1 for i, r in enumerate(active) if r is helper), None)

    def request_assistance(self, runner, emergency=False, acceptance=None):
        helper, position, helper_position = self.assistance_helper(runner)
        if emergency and helper and helper['race_status'] != 'RUNNING':
            helper = next((r for r in sorted(self.runners,
                          key=lambda r: (-r['quarter_mile_space'], r['player_id']))
                          if r is not runner and r['race_status'] == 'RUNNING'
                          and not r['finished'] and not r.get('dnf')), None)
            active = sorted((r for r in self.runners if not r['finished'] and not r.get('dnf')
                             and not r['finish_pending']),
                            key=lambda r: (-r['quarter_mile_space'], r['player_id']))
            helper_position = next((i + 1 for i, r in enumerate(active) if r is helper), None)
        self.emit('ASSISTANCE_REQUEST', runner['player_id'], {'requester_position': position,
                  'requester_hand': [c['id'] for c in runner['hand']],
                  'treat_prepare_cost': 1, 'race_card_plays_used': 0})
        self.emit('ASSISTANCE_PARTNER_SELECT', runner['player_id'], {
                  'helper': helper['player_id'] if helper else None,
                  'helper_position': helper_position,
                  'reason': 'no_eligible_active_helper' if helper is None else
                            'second_place_if_leading' if position == 1 else 'current_leader',
                  'helper_hand': [c['id'] for c in helper['hand']] if helper else []})
        runner['stats']['treat_prepare_actions'] += 1
        self.emit('TREAT_PREPARE', runner['player_id'], {'action': 'assistance',
                  'card_play_budget': 0, 'helper_action_cost': 0})
        evaluations = []
        if helper:
            helper_score = self.choose_turn_plan(helper)['score']
            for offered in sorted(runner['hand'], key=lambda c: c['id']):
                for received in sorted(helper['hand'], key=lambda c: c['id']):
                    if offered['family'] == 'Condition' or received['family'] == 'Condition':
                        continue
                    request_copy, helper_copy = copy.deepcopy(runner), copy.deepcopy(helper)
                    request_copy['hand'].remove(next(c for c in request_copy['hand'] if c['id'] == offered['id']))
                    request_copy['hand'].append(received)
                    helper_copy['hand'].remove(next(c for c in helper_copy['hand'] if c['id'] == received['id']))
                    helper_copy['hand'].append(offered)
                    if emergency:
                        plan = self.ordinary_movement_plan(request_copy, allow_will=False)
                        path = {'viable': plan is not None,
                                'kind': 'assisted_final_movement' if plan else 'unaffordable',
                                'movement_quarters': plan['movement_quarters'] if plan else 0}
                    else:
                        path = self.continuation_paths(request_copy, allow_treat=False,
                                                       future_replenish=False)
                    loss = helper_score - self.choose_turn_plan(helper_copy)['score']
                    evaluations.append({'offered': offered['id'], 'received': received['id'],
                                        'rescue': path['viable'], 'continuation': path['kind'],
                                        'movement_quarters': path['movement_quarters'],
                                        'helper_competitive_loss': round(loss, 6),
                                        'received_card_value': self.prevalue(offered)})
        rescues = [e for e in evaluations if e['rescue'] and (
                   not emergency or acceptance is True or (
                       acceptance is None and e['helper_competitive_loss'] <= 0))]
        if emergency and acceptance is False:
            rescues = []
        selected = min(rescues, key=lambda e: (-e['movement_quarters'],
                       e['helper_competitive_loss'], -e['received_card_value'],
                       e['offered'], e['received'])) if rescues else None
        self.emit('ASSISTANCE_SWAP_EVALUATE', runner['player_id'], {
                  'legal_swaps': evaluations, 'rescue_capable_count': len(rescues),
                  'selected': selected})
        if selected:
            offered = next(c for c in runner['hand'] if c['id'] == selected['offered'])
            received = next(c for c in helper['hand'] if c['id'] == selected['received'])
            runner['hand'].remove(offered)
            helper['hand'].remove(received)
            runner['hand'].append(received)
            helper['hand'].append(offered)
            path = ({'viable': True, 'kind': 'assisted_final_movement',
                     'movement_quarters': selected['movement_quarters']} if emergency else
                    self.continuation_paths(runner, allow_treat=False))
            self.emit('ASSISTANCE_SWAP', runner['player_id'], {'helper': helper['player_id'],
                      'offered': offered['id'], 'received': received['id'],
                      'requester_energy': runner['energy'], 'helper_energy': helper['energy'],
                      'requester_continuation': path, 'dnf_avoided': path['viable'],
                      'helper_action_cost': 0, 'card_plays_used': 0})
            return path['viable']
        self.emit('ASSISTANCE_FAIL', runner['player_id'], {'helper': helper['player_id'] if helper else None,
                  'reason': 'no_rescue_capable_swap' if helper else 'no_eligible_active_helper',
                  'dnf_remains_possible': True})
        return False

    def evaluate_dnf(self, runner, assistance_evaluated=False, treat_available=True):
        """Legacy continuation diagnostic; Stage 2R DNF is resolved by the stopped turn."""
        path = self.continuation_paths(runner, allow_treat=treat_available)
        next_station = next((mile for kind in ('Water', 'Aid/Fuel')
                            for mile in MILESTONES[self.cfg['race_format']][kind]
                            if runner['quarter_mile_space'] < mile * 4), None)
        reasons = {'energy_zero': runner['energy'] == 0,
                   'will_spent': not runner['will_available'], 'continuation': path,
                   'next_station': next_station, 'assistance_evaluated': assistance_evaluated}
        self.emit('DNF_EVALUATION', runner['player_id'], {**reasons,
                  'dnf': False, 'status': runner['race_status'],
                  'stage2r_resolution': 'energy_recovery_turn'})
        return False

    def ordinary_movement_plan(self, runner, allow_treat=True, allow_will=False):
        """Find a payable Movement-phase card action; Event effects remain legal."""
        probe = copy.deepcopy(runner)
        if probe['pace'] is None:
            probe['pace'] = self.maximum_legal_pace(probe)
        if not allow_will:
            probe['will_available'] = False
        capture = {}
        self.choose_turn_plan(probe, capture, allow_treat=allow_treat)
        plans = [row for row in capture['candidates'] if row['movement_cards']]
        return max(plans, key=lambda row: (row['score'], row['movement_quarters'],
                   tuple(row['movement_cards'])), default=None)

    def stop_for_energy(self, runner, phase):
        former_pack = runner['pack_state']
        if former_pack:
            runner['stats']['pack_exits'] += 1
            self.emit('PACK_EXIT', runner['player_id'], {'from': former_pack,
                      'to': None, 'members': [], 'leader': None, 'pace_preservation': 0})
        runner['race_status'] = 'STOPPED'
        runner['energy_recovery'] = phase
        runner['pace'] = None
        runner['pack_state'] = None
        runner['pack_members_snapshot'] = []
        runner['pack_leader'] = None
        self.emit('ENERGY_STOP', runner['player_id'], {'phase': phase,
                  'energy': runner['energy'], 'will_available': runner['will_available'],
                  'pace_token_removed': True})

    def energy_dnf(self, runner):
        runner.update(race_status='DNF', dnf=True, dnf_reason='energy_exhaustion',
                      dnf_round=self.round, dnf_turn=runner['race_turn_number'],
                      pace=None, energy_recovery=None)
        self.emit('DNF', runner['player_id'], {'reason': 'energy_exhaustion',
                  'round': self.round, 'turn': runner['dnf_turn'],
                  'distance': runner['distance_completed'], 'energy': runner['energy'],
                  'will_available': runner['will_available'],
                  'conditions': copy.deepcopy(runner['active_conditions'])})

    def end_stopped_turn(self, runner, phase):
        runner['stats']['zero_movement_turns'] += 1
        self.expire_temporary(runner)
        self.consume_staged_events(runner)
        self.locate(runner)
        self.turn_records.append({'round': self.round, 'player_id': runner['player_id'],
                                  'movement_quarters': 0, 'movement_result': 0,
                                  'converted_movement_quarters': 0,
                                  'finish_discarded_quarters': 0,
                                  'gut_movement_lost_quarters': 0,
                                  'cards_played': 0, 'pace': None, 'boundaries': [],
                                  'hand_size_at_decision': len(runner['hand']),
                                  'effort_count': 0, 'energy_effect_count': 0,
                                  'energy_recovery_phase': phase})
        self.emit('TURN_END', runner['player_id'], {'position': runner['quarter_mile_space'],
                  'energy': runner['energy'], 'hand': [c['id'] for c in runner['hand']],
                  'race_status': runner['race_status'], 'energy_recovery_phase': phase})

    def form_packs(self):
        old = {runner['player_id']: runner['pack_state'] for runner in self.runners}
        for runner in self.runners:
            runner['pack_state'] = None
            runner['pack_members_snapshot'] = []
            runner['pack_leader'] = None
        pack_number = 0
        for pace in PACE_ORDER:
            if pace == 'Easy' and self.cfg.get('easy_breaks_pack'):
                continue  # Optional playtest rule: Easy runners never form a Pack.
            available = sorted((runner for runner in self.runners if self.round >= 2 and runner['race_status'] == 'RUNNING' and not runner['finished'] and not runner.get('dnf') and runner['pace'] == pace
                                and not any(event['card']['id'] == 'EV-030'
                                            for event in self.active_staged(runner))),
                               key=lambda runner: (-runner['quarter_mile_space'], runner['player_id']))
            groups = []
            for runner in available:
                eligible = [group for group in groups
                            if group[0]['quarter_mile_space'] - runner['quarter_mile_space'] <= 2]
                if eligible:
                    nearest = min(eligible, key=lambda group: (
                        group[0]['quarter_mile_space'] - runner['quarter_mile_space'],
                        group[0]['player_id']))
                    nearest.append(runner)
                else:
                    groups.append([runner])
            for members in groups:
                if len(members) < 2:
                    continue
                leader = members[0]
                pack_number += 1
                pack_id = f'PACK-R{self.round}-{pack_number}'
                member_ids = [runner['player_id'] for runner in members]
                for runner in members:
                    runner['pack_state'] = pack_id
                    runner['pack_members_snapshot'] = member_ids
                    runner['pack_leader'] = leader['player_id']
        self.round_pack_snapshot = {runner['player_id']: list(runner['pack_members_snapshot']) for runner in self.runners}
        for runner in self.runners:
            if old[runner['player_id']] != runner['pack_state']:
                key = 'pack_entries' if runner['pack_state'] else 'pack_exits'
                runner['stats'][key] += 1
                self.emit('PACK_ENTER' if runner['pack_state'] else 'PACK_EXIT', runner['player_id'],
                          {'from': old[runner['player_id']], 'to': runner['pack_state'],
                           'members': runner['pack_members_snapshot'], 'leader': runner['pack_leader'],
                           'pace_preservation': 1 if runner['pack_state'] else 0})

    def start_round(self, scripted_paces=None):
        self.round += 1
        for runner in self.runners:
            for event in self.active_staged(runner):
                self.emit('STAGED_EVENT_ACTIVATE', runner['player_id'], {'card': event['card']['id'],
                          'source': event['source'], 'target_lock': event.get('target_lock', True)})
        for event in self.global_events:
            if event['activate_round'] == self.round:
                self.emit('GLOBAL_EVENT_ACTIVATE', payload={'card': event['card']['id'],
                          'source': event['source']})
                weather = {'EV-006': 'Heat', 'EV-010': 'Cold'}.get(event['card']['id'])
                if weather:
                    for runner in self.runners:
                        if ((runner['player_id'] != event['source'] and not event.get('everyone'))
                                or runner['finished'] or runner.get('dnf')):
                            continue
                        protector = next((entry['card']['title'] for entry in runner['equipped_gear']
                                          if any(effect['type'] == 'weather_protection'
                                                 and weather in effect['weather']
                                                 for effect in entry['card'].get('effect_components', []))), None)
                        before = runner['energy']
                        if not protector:
                            self.apply_energy(runner, -1, f'{event["card"]["title"]} weather')
                        self.emit('GLOBAL_WEATHER', runner['player_id'], {'card': event['card']['id'],
                                  'weather': weather, 'protected_by': protector,
                                  'energy_before': before, 'energy_after': runner['energy'],
                                  'actual_loss': before - runner['energy']})
        for runner in self.runners:
            if runner['finished'] or runner.get('dnf'):
                continue
            runner['round_start_position'] = runner['quarter_mile_space']
            runner['previous_pace'] = runner['pace']
            if runner['race_status'] == 'STOPPED':
                runner['round_start_pace'] = None
                runner['pace'] = None
                continue
            options, selected = self.choose_pace(runner)
            if scripted_paces and runner['player_id'] in scripted_paces:
                selected = scripted_paces[runner['player_id']]
                maximum = self.maximum_legal_pace(runner)
                if PACE_ORDER.index(selected) > PACE_ORDER.index(maximum):
                    selected = maximum
            runner['pace'] = selected
            runner['round_start_pace'] = selected
            self.emit('PACE_SELECT', runner['player_id'], {'options': options, 'selected': selected,
                      'maximum_legal': self.maximum_legal_pace(runner)})
        self.form_packs()
        self.emit('ROUND_START', payload={'positions': {runner['player_id']: runner['round_start_position']
                                                        for runner in self.runners if not runner['finished'] and not runner.get('dnf')},
                                          'packs': self.round_pack_snapshot})

    def active_staged(self, runner):
        return [event for event in runner['staged_events'] if event['activate_round'] == self.round]

    def pace_preservation(self, runner, pace):
        sources = []
        if runner['pack_state'] and not any(event['card']['id'] == 'EV-030' for event in self.active_staged(runner)):
            sources.append('Pack')
        training = self.installed_titles(runner, 'training')
        gear = self.installed_titles(runner, 'gear')
        if 'Long Run' in training and (pace == 'Race' or pace in self.cfg.get('long_run_extra_paces', ())):
            sources.append('Long Run')
        if pace == 'Steady' and 'Pace Practice' in training:
            sources.append('Pace Practice')
        # Gear that makes a Pace free on one surface ("Asphalt: No -⚡ at Race"), by the starting mile.
        for item in runner['equipped_gear']:
            for effect in item['card'].get('effect_components') or []:
                if effect['type'] == 'pace_preserve' and effect['pace'] == pace:
                    side = self.course[min(runner['quarter_mile_space'] // 4, len(self.course) - 1)]
                    if effect.get('surface', side['surface']) == side['surface']:
                        sources.append(item['card']['title'])
        return sources

    def pace_cost(self, runner, pace):
        base = abs(self.cfg['pace'][pace]['energy_cost'])
        # Optional playtest Easy Pace may recover Energy; a negative final cost is a gain.
        gain = self.cfg['pace'][pace].get('energy_gain', 0)
        condition_extra = sum(condition_effects(condition, pace)['extra_energy']
                              for condition in runner['active_conditions'])
        staged_extra = 0
        sources = self.pace_preservation(runner, pace)
        final = max(0, base + condition_extra + staged_extra - len(sources))
        # Playtest option slot_preserve_energy: each slotted Training/Gear card preserves its
        # printed bolts of this turn's spending (Pace first, then Movement card costs). Never a gain.
        preserve = self.slot_preservation(runner)
        slot_preserved = min(preserve, final)
        final -= slot_preserved
        recover_max = self.cfg.get('easy_recover_max_energy')
        if gain and condition_extra == 0 and (recover_max is None or runner['energy'] <= recover_max):
            final -= gain
        return {'base': base, 'condition_extra': condition_extra, 'staged_extra': staged_extra,
                'preservation_sources': sources, 'energy_gain': gain if final < 0 else 0,
                'slot_preserved': slot_preserved, 'slot_leftover': preserve - slot_preserved,
                'final': final}

    def slot_preservation(self, runner):
        if not self.cfg.get('slot_preserve_energy'):
            return 0
        return sum(movement_energy_cost(item['card'])
                   for item in runner['active_training'] + runner['equipped_gear'])

    def preserved_card_cost(self, runner, pace, movement_cost):
        return max(0, movement_cost - self.pace_cost(runner, pace)['slot_leftover'])

    def pay_pace(self, runner, movement_cost=0, allow_will=True):
        runner['pace'] = self.payable_pace(runner)
        cost = self.pace_cost(runner, runner['pace'])
        will_used = False
        movement_cost = max(0, movement_cost - cost['slot_leftover'])
        total = cost['final'] + movement_cost
        shortfall = max(0, total - runner['energy'])
        if shortfall:
            if allow_will and runner['will_available']:
                will_used = True
                runner['will_available'] = False
                runner['stats']['will_used'] += 1
                paid = min(cost['final'], runner['energy'])
                runner['energy'] -= paid
                self.emit('WILL_USE', runner['player_id'], {'pace_cost': cost['final'],
                          'movement_cost': movement_cost, 'shortfall': shortfall,
                          'stored_energy_paid_for_pace': paid})
            else:
                if cost['final'] > runner['energy']:
                    affordable = [pace for pace in PACE_ORDER[:PACE_ORDER.index(runner['pace']) + 1]
                                  if self.pace_cost(runner, pace)['final'] <= runner['energy']]
                    if not affordable:
                        raise ValueError('Movement Energy unavailable')
                    runner['pace'] = affordable[-1]
                    cost = self.pace_cost(runner, runner['pace'])
                if cost['final'] + movement_cost > runner['energy']:
                    raise ValueError('Movement Energy unavailable')
                paid = cost['final']
                runner['energy'] -= paid
        else:
            paid = cost['final']
            runner['energy'] -= paid
        if paid < 0:
            runner['stats']['energy_gained'] -= paid
        else:
            runner['stats']['energy_spent'] += paid
        self.emit('PACE_PAYMENT', runner['player_id'], {**cost, 'selected_pace': runner['pace'],
                  'paid': paid, 'will_used': will_used, 'will_shortfall': shortfall if will_used else 0,
                  'movement_cost': movement_cost, 'energy_after': runner['energy']})
        return cost, will_used

    def condition_movement(self, runner, segment):
        """Condition penalty to the Movement Result and Direct Movement from Condition Effects.

        Playtest option severity_movement_divisor: total active Severity subtracts from the
        Movement Result (Movement = Effort + Pace + bonuses - Difficulty - Severity);
        1 = full Severity, 2 = half (rounded up). Gear or Fuel that lowers Severity adds movement.
        condition_direct_effects false drops the printed -> (Direct Movement) Condition Effects.
        """
        effects = [condition_effects(c, runner['pace'], segment['surface']) for c in runner['active_conditions']]
        penalty = sum(e['effort_penalty'] for e in effects)
        divisor = self.cfg.get('severity_movement_divisor')
        if divisor:
            total = sum(c.get('effective_severity', 0) for c in runner['active_conditions'])
            penalty += -(-total // divisor)
        per_condition = self.cfg.get('condition_movement_per_condition')
        if per_condition:
            # Option A: a flat penalty per active Condition (Severity above 0), capped.
            untreated_only = self.cfg.get('condition_movement_untreated_only')
            active = sum(1 for c in runner['active_conditions'] if c.get('effective_severity', 0) > 0
                         and not (untreated_only and condition_treated(c)))
            flat = active * per_condition
            cap = self.cfg.get('condition_movement_cap')
            penalty += flat if cap is None else min(flat, cap)
        direct = (sum(e['direct_movement'] for e in effects)
                  if self.cfg.get('condition_direct_effects', True) else 0)
        return penalty, direct

    def movement_effort_bonus(self, runner, segment):
        # Printed rules: installed effects produce Energy or Difficulty changes, never
        # generic Movement Effort. Tuning options (off by default) test stronger installs:
        # training_effort_bonus = +N Effort per installed Training card;
        # gear_difficulty_reduction = -N Difficulty per equipped Gear card on the current mile.
        bonus, sources = 0, []
        per_training = self.cfg.get('training_effort_bonus', 0)
        if per_training:
            for item in runner['active_training']:
                bonus += per_training
                sources.append({'card': item['card']['title'], 'value': per_training})
        per_gear = self.cfg.get('gear_difficulty_reduction', 0)
        if per_gear and runner['equipped_gear']:
            relief = min(per_gear * len(runner['equipped_gear']), segment.get('difficulty', 0))
            if relief:
                bonus += relief
                sources.append({'card': 'Gear', 'value': relief})
        return bonus, sources

    def choose_movement_cards(self, runner, available_plays):
        choices = self.movement_candidates(runner, available_plays)
        ranked = []
        for cards in choices:
            cost = sum(movement_energy_cost(c) for c in cards if c['use_mode'] == 'MOVEMENT')
            liquidated = self.preview_slot_sacrifice(runner, cards)
            after = self.preview_payment(liquidated, cost)
            if after is None:
                continue
            resolved = self.preview_movement(after, cards)
            score, _ = self.plan_score(runner, liquidated, after, None, cards, resolved)
            ranked.append((score, resolved['quarter_miles'], tuple(c['id'] for c in cards), cards))
        due = self.due_events(runner)
        forced = [row for row in ranked if due & set(row[2])]
        if forced:
            ranked = forced
        return list(max(ranked, key=lambda row: row[:3])[-1]) if ranked else []

    def congestion_hits_self(self, event_ids):
        """Printed Congestion slows its player now; the "Everyone" version slows the whole field next round."""
        return 'EV-009' in event_ids and not self.card('EV-009').get('everyone')

    def congestion_now(self):
        return sum(event['card']['id'] == 'EV-009' and event['activate_round'] == self.round
                   for event in self.global_events)

    def attack_spaces(self, event_id):
        return self.attack_loss(event_id, 'direct_movement')

    def attack_loss(self, event_id, kind):
        """Spaces or Energy the printed attack card takes from its target."""
        return next((-part['value'] for part in self.card(event_id).get('effect_components') or []
                     if part['type'] == kind), 1)

    def event_target(self, source):
        locked = {event['target'] for runner in self.runners for event in runner['staged_events']
                  if event.get('target_lock', True)}
        candidates = [runner for runner in self.runners if runner['player_id'] != source['player_id']
                      and not runner['finished']
                      and not runner.get('dnf')
                      and not runner['finish_pending']
                      and runner['player_id'] not in locked]
        return sorted(candidates, key=lambda runner: (-runner['quarter_mile_space'],
                                                      runner['player_id']))[0] if candidates else None

    def beneficial_target(self, source):
        candidates = [runner for runner in self.runners if runner['player_id'] != source['player_id']
                      and not runner['finished'] and not runner.get('dnf') and not runner['finish_pending']]
        # AI option ai_help_last: help the runner farthest back, not always the lowest seat.
        behind = (lambda r: (r['quarter_mile_space'], r['player_id'])) if self.cfg.get('ai_help_last') else (
            lambda r: r['player_id'])
        return sorted(candidates, key=behind)[0] if candidates else None

    def eligible_event_target(self, source, event_id):
        if event_id == 'EV-018':
            members = self.round_pack_snapshot.get(source['player_id'], [])
            if not members:
                return self.beneficial_target(source)
            return next((runner for runner in self.runners
                         if runner['player_id'] != source['player_id']
                         and runner['player_id'] in members and not runner['finished']
                         and not runner.get('dnf') and not runner['finish_pending']), None)
        if event_id in BENEFICIAL_OTHER_EVENTS:
            return self.beneficial_target(source)
        if event_id in OTHER_EVENTS:
            return self.event_target(source)
        return None

    def stage_other_event(self, source, card, target=None):
        beneficial = card['id'] in ('EV-019', 'EV-020')
        target = target or (self.beneficial_target(source) if beneficial else self.event_target(source))
        if target is None:
            self.emit('EVENT_NO_TARGET', source['player_id'], {'card': card['id']})
            return False
        if not beneficial and any(event.get('target_lock', True) for event in target['staged_events']):
            raise ValueError('OTHER Target Lock violation')
        entry = {'card': card, 'source': source['player_id'], 'target': target['player_id'],
                 'staged_round': self.round, 'activate_round': self.round + 1,
                 'target_lock': not beneficial}
        target['staged_events'].append(entry)
        self.emit('EVENT_STAGE', source['player_id'], {'card': card['id'], 'target': target['player_id'],
                  'activate_round': self.round + 1, 'target_lock': not beneficial})
        return True

    def event_current_effects(self, runner, cards):
        event_ids = {card['id'] for card in active_effect_cards(cards) if card['family'] == 'Event'}
        effort_bonus, direct, ignore_difficulty = 0, 0, False
        direct += sum(2 if event_id == 'EV-023' else 1 for event_id in event_ids & DIRECT_PLUS)
        direct -= int(self.congestion_hits_self(event_ids)) + int('EV-026' in event_ids) + self.congestion_now()
        for card in active_effect_cards(cards):
            if card.get('self_cost_paid'):
                direct += EVENT_SELF_COSTS[card['id']].get('self_move', 0)
            effect = GENERIC_EVENTS.get(card['id'])
            if effect:
                direct += effect.get('self_move', 0)
                if effect.get('self_choice') and not card.get('choice_paid_energy'):
                    direct -= 1
        if 'EV-014' in event_ids:
            ignore_difficulty = True
        for event in self.active_staged(runner):
            event_id = event['card']['id']
            if event_id in ('EV-019', 'EV-020'):  # EV-020 is staged only when it prints "Runner +→"
                direct += 1
            if event_id in ATTACK_EVENTS:
                direct -= self.attack_spaces(event_id)
        return effort_bonus, direct, ignore_difficulty

    def resolve_event_play(self, runner, card, target=None):
        event_id = card['id']
        if target and (target['player_id'] == runner['player_id'] or target['finished']
                       or target.get('dnf') or target['finish_pending']):
            raise ValueError('Event requires a legal other Runner')
        if event_id == 'EV-018' and target and self.round_pack_snapshot.get(runner['player_id']) and (
                target['player_id'] not in self.round_pack_snapshot[runner['player_id']]):
            raise ValueError('High Five recipient must be an eligible Pack member')
        if (EVENT_OPTIONS['always_effect'] and event_id in TARGET_REQUIRED_EVENTS
                and not (target or self.eligible_event_target(runner, event_id))):
            self.emit('EVENT_NO_TARGET', runner['player_id'], {'card': event_id})
            return 'discard'
        if event_id in TARGET_REQUIRED_EVENTS and not (target or self.eligible_event_target(runner, event_id)):
            raise ValueError('Event requires another Runner')
        runner['stats']['events_played'] += 1
        if event_id in EVENT_SELF_COSTS:
            card['self_cost_paid'] = True
            cost = EVENT_SELF_COSTS[event_id]
            if cost.get('self_energy'):
                self.apply_energy(runner, cost['self_energy'], f'{card["title"]} cost')
        if event_id in GENERIC_EVENTS:
            effect = GENERIC_EVENTS[event_id]
            if effect.get('self_energy'):
                self.apply_energy(runner, effect['self_energy'], card['title'])
            if effect.get('self_choice'):
                card['choice_paid_energy'] = generic_choice_takes_energy(runner['energy'])
                if card['choice_paid_energy']:
                    self.apply_energy(runner, -1, f'{card["title"]} choice')
            if effect.get('field_energy'):
                for other in self.runners:
                    if (other['current_mile'] == runner['current_mile'] and not other['finished']
                            and not other.get('dnf')):
                        self.apply_energy(other, effect['field_energy'], card['title'])
            return 'discard'
        if event_id in ('EV-011', 'EV-012', 'EV-025'):
            target = target or self.event_target(runner)
            # AI option attack_energy_min: below this much Energy the target gives up spaces instead.
            loss = self.attack_loss(event_id, 'energy_delta')
            if target and target['energy'] >= self.cfg.get('attack_energy_min', loss):
                if any(event.get('target_lock', True) for event in target['staged_events']):
                    raise ValueError('OTHER Target Lock violation')
                self.apply_energy(target, -loss, f'{card["title"]} Runner choice')
                self.emit('EVENT_TARGET_CHOICE', target['player_id'],
                          {'card': event_id, 'source': runner['player_id'],
                           'choice': f'lose {loss} Energy', 'timing': 'IMMEDIATE'})
                return 'discard'
            return 'staged' if self.stage_other_event(runner, card, target) else 'discard'
        if event_id in OTHER_EVENTS:
            return 'staged' if self.stage_other_event(runner, card, target) else 'discard'
        if event_id == 'EV-005':
            rain = sudden_rain(event_id, runner['current_mile'], len(self.course), self.round)
            if rain:
                self.course_events.append(rain)
                self.emit('COURSE_EVENT_APPLY', runner['player_id'], rain)
                return 'course'
        everyone = bool(card.get('everyone'))
        if event_id in ('EV-006', 'EV-010') or (event_id == 'EV-009' and everyone):
            entry = {'card': card, 'source': runner['player_id'], 'staged_round': self.round,
                     'activate_round': self.round + 1, 'expiry_round': self.round + 1, 'everyone': everyone}
            self.global_events.append(entry)
            self.emit('GLOBAL_EVENT_STAGE', runner['player_id'], {'card': event_id,
                      'activate_round': self.round + 1, 'scope': 'EVERYONE' if everyone else 'CURRENT_PLAYER'})
            return 'global'
        if event_id in AFTER_ENERGY:
            self.apply_energy(runner, AFTER_ENERGY[event_id], card['title'])
            if event_id in ('EV-015', 'EV-016'):
                recipient = target or self.beneficial_target(runner)
                if recipient:
                    self.apply_energy(recipient, 1, 'Crowd Support Runner')
        elif event_id == 'EV-018':
            members = self.round_pack_snapshot.get(runner['player_id'], [])
            recipient = target or self.eligible_event_target(runner, event_id)
            beneficiaries = [runner['player_id']] + ([recipient['player_id']] if recipient else [])
            self.apply_energy(runner, 1, 'High Five')
            if recipient:
                self.apply_energy(recipient, 1, 'High Five')
            self.emit('HIGH_FIVE', runner['player_id'], {'pack_snapshot': members,
                      'beneficiaries': beneficiaries, 'timing': 'EFFECT_RESOLUTION'})
        elif event_id == 'EV-020':
            recipient = target or self.beneficial_target(runner)
            if recipient and card.get('runner_moves'):
                return 'staged' if self.stage_other_event(runner, card, recipient) else 'discard'
            if recipient:
                self.apply_energy(recipient, 1, 'Helpful Runner')
                self.emit('EVENT_OTHER_ENERGY', runner['player_id'], {'card': event_id,
                          'recipient': recipient['player_id'], 'amount': 1})
        elif event_id == 'EV-026':
            self.apply_energy(runner, 2, 'Porta-Potty')
        return 'discard'

    def apply_energy(self, runner, amount, source):
        before = runner['energy']
        runner['energy'] = max(0, runner['energy'] + amount)
        delta = runner['energy'] - before
        if delta >= 0:
            runner['stats']['energy_gained'] += delta
        else:
            runner['stats']['energy_spent'] += -delta
        self.emit('ENERGY_CHANGE', runner['player_id'], {'source': source, 'from': before,
                  'to': runner['energy'], 'delta': delta})

    def after_movement_events(self, runner, played, held_states):
        for card in played:
            event_id = card['id']
            if event_id == 'EV-017':
                cycled = tough_decision_cycle(runner['hand'])
                for old in cycled:
                    if old not in runner['hand']:  # already spent by react_prevent on the last draw
                        continue
                    runner['hand'].remove(old)
                    self.discard.append(old)
                    self.draw_one(runner, True)
                self.emit('TOUGH_DECISION', runner['player_id'], {'cycled': [card['id'] for card in cycled]})

    def gut_state(self, runner, mile, allow_will=True):
        thresholds = self.marathon_gut[mile]
        return prepared_gut_check(runner['hand'], runner['active_training'], runner['equipped_gear'],
                                  runner['energy'], thresholds['prepared_effort'],
                                  thresholds['energy'], runner['will_available'] and allow_will)

    def evaluate_gut(self, runner, mile, phase, recovery_turn=0, allow_will=True):
        check = self.gut_state(runner, mile, allow_will)
        if check['will_used']:
            runner['will_available'] = False
            runner['stats']['will_used'] += 1
            if runner.get('gut_stall'):
                runner['gut_stall']['will_used'] = True
            self.emit('WILL_USE', runner['player_id'], {'source': 'Gut Check', 'mile': mile,
                      'shortfall': check['energy_shortfall'], 'stored_energy_after': runner['energy']})
        stall = runner.get('gut_stall')
        self.emit('GUT_EVALUATION', runner['player_id'], {'mile': mile, 'phase': phase,
                  'round': self.round, 'turn': runner['race_turn_number'],
                  'recovery_turn': recovery_turn,
                  'recovery_turns_remaining': max(0, GUT_RECOVERY_TURNS[mile] - recovery_turn),
                  'exchange_used': bool(stall and stall['exchange_used']),
                  'assistance_used': bool(stall and stall['assistance_used']),
                  'fuel_used': bool(stall and stall['fuel_used']), **check})
        if check['passed']:
            if mile not in runner['gut_cleared']:
                runner['gut_cleared'].append(mile)
            if stall:
                runner['gut_history'].append({**stall,
                                              'recovery_turns_used': recovery_turn,
                                              'pass_round': self.round,
                                              'pass_turn': runner['race_turn_number']})
                runner['gut_stall'] = None
                self.emit('GUT_RECOVER', runner['player_id'], {'mile': mile,
                          'recovery_turn': recovery_turn, 'passed': True})
            else:
                runner['gut_history'].append({'mile': mile, 'pass_round': self.round,
                                              'pass_turn': runner['race_turn_number'],
                                              'recovery_turns_used': 0,
                                              'will_used': check['will_used']})
        elif phase == 'crossing':
            runner['gut_stall'] = {'mile': mile, 'recovery_turns_used': 0,
                                   'recovery_turns_allowed': GUT_RECOVERY_TURNS[mile],
                                   'failure_type': check['failure_type'],
                                   'prepared_effort': check['prepared_effort'],
                                   'energy': check['energy'], 'exchange_used': False,
                                   'assistance_used': False, 'fuel_used': False,
                                   'will_used': False, 'arrival_round': self.round,
                                   'arrival_turn': runner['race_turn_number']}
        return check

    def gut_exchange(self, runner, card_id):
        stall = runner.get('gut_stall')
        if stall is None:
            raise ValueError('no active Gut stall')
        if (stall['recovery_turns_used'] != 0 or stall['exchange_used'] or
                len(runner['hand']) != self.cfg['starting_hand']):
            raise ValueError('Gut exchange requires first recovery turn and full hand')
        card = next((c for c in runner['hand'] if c['id'] == card_id), None)
        if card is None:
            raise ValueError('Gut exchange card not in hand')
        before = self.gut_state(runner, stall['mile'])
        runner['hand'].remove(card)
        self.discard.append(card)
        runner['stats']['cards_discarded'] += 1
        stall['exchange_used'] = True
        replacement = self.draw_one(runner, True)
        after = self.gut_state(runner, stall['mile'])
        self.emit('GUT_EXCHANGE', runner['player_id'], {'mile': stall['mile'],
                  'discarded': card['id'], 'replacement': replacement['id'] if replacement else None,
                  'prepared_before': before['prepared_effort'],
                  'prepared_after': after['prepared_effort'], 'energy_before': before['energy'],
                  'energy_after': after['energy'], 'passed_after': after['passed']})

    def request_gut_assistance(self, runner):
        stall = runner['gut_stall']
        mile = stall['mile']
        before = self.gut_state(runner, mile)
        helper, _, _ = self.assistance_helper(runner)
        self.emit('GUT_ASSISTANCE_REQUEST', runner['player_id'], {'mile': mile,
                  'helper': helper['player_id'] if helper else None,
                  'requester_hand': [c['id'] for c in runner['hand']],
                  'treat_prepare_cost': 1, 'card_play_cost': 0})
        candidates = []
        if helper:
            for offered in runner['hand']:
                for received in helper['hand']:
                    updated = [c for c in runner['hand'] if c is not offered] + [received]
                    outcome = prepared_gut_check(updated, runner['active_training'],
                                runner['equipped_gear'], runner['energy'],
                                self.marathon_gut[mile]['prepared_effort'],
                                self.marathon_gut[mile]['energy'], runner['will_available'])
                    # An active helper does not trade away a card that destroys its
                    # own currently viable checkpoint reserve.
                    helper_mile = next((m for m in GUT_RECOVERY_TURNS
                                        if m * 4 > helper['quarter_mile_space'] and
                                        m not in helper['gut_cleared']), None)
                    if helper_mile:
                        helper_before = self.gut_state(helper, helper_mile)['prepared_effort']
                        helper_after = helper_before - received['effort'] + offered['effort']
                        if (helper_before >= self.marathon_gut[helper_mile]['prepared_effort'] >
                                helper_after):
                            continue
                    helper_value = (offered['effort'] - received['effort'] +
                                    (4 if helper['energy'] <= 2 else 1) *
                                    (movement_energy_cost(received) - movement_energy_cost(offered)))
                    if helper_value < 0:
                        continue
                    gain = outcome['prepared_effort'] - before['prepared_effort']
                    if outcome['passed'] and not before['passed'] or gain > 0:
                        candidates.append((outcome['passed'], gain, offered['id'], received['id'],
                                           offered, received, outcome))
        selected = max(candidates, default=None, key=lambda c: (c[0], c[1], c[2], c[3]))
        self.emit('GUT_ASSISTANCE_OPPORTUNITY', runner['player_id'], {'mile': mile,
                  'helper': helper['player_id'] if helper else None,
                  'legal_improving_swaps': len(candidates),
                  'prepared_before': before['prepared_effort'],
                  'energy': before['energy']})
        if selected:
            _, _, _, _, offered, received, outcome = selected
            runner['hand'].remove(offered)
            helper['hand'].remove(received)
            runner['hand'].append(received)
            helper['hand'].append(offered)
            stall['assistance_used'] = True
            self.emit('GUT_ASSISTANCE_SWAP', runner['player_id'], {'mile': mile,
                      'helper': helper['player_id'], 'offered': offered['id'],
                      'received': received['id'], 'prepared_before': before['prepared_effort'],
                      'prepared_after': outcome['prepared_effort'],
                      'energy': outcome['energy'], 'passed_after': outcome['passed']})
            return True
        return False

    def recover_gut(self, runner, script):
        stall = runner['gut_stall']
        mile = stall['mile']
        recovery_turn = stall['recovery_turns_used'] + 1
        self.emit('GUT_RECOVERY_START', runner['player_id'], {'mile': mile,
                  'recovery_turn': recovery_turn, 'allowed': stall['recovery_turns_allowed']})
        check = self.evaluate_gut(runner, mile, 'recovery', recovery_turn, allow_will=False)
        used_plays, used_treat, assistance_attempted = 0, False, False
        if not check['passed']:
            choices = []
            for plan in self.treat_candidates(runner):
                if not plan or not self.legal_treat_prepare(runner, plan):
                    continue
                projected = self.preview_preparation(runner, plan)
                future = self.gut_state(projected, mile, allow_will=False)
                requirement = self.marathon_gut[mile]
                gain = (max(0, requirement['prepared_effort'] - check['prepared_effort']) -
                        max(0, requirement['prepared_effort'] - future['prepared_effort']) +
                        3 * (max(0, requirement['energy'] - check['energy']) -
                             max(0, requirement['energy'] - future['energy'])))
                if future['passed'] or (gain > 0 and not self.gut_state(runner, mile)['passed']):
                    choices.append((future['passed'], gain, str(plan), plan))
            plan = script.get('gut_treat_prepare') if 'gut_treat_prepare' in script else (
                max(choices, default=None) or (None, None, None, None))[3]
            if plan:
                used_plays = self.resolve_treat_prepare(runner, plan)
                used_treat = True
                if plan['action'] == 'fuel':
                    stall['fuel_used'] = True
            check = self.evaluate_gut(runner, mile, 'recovery_after_treat', recovery_turn)
        if not check['passed'] and recovery_turn == 1 and len(runner['hand']) == self.cfg['starting_hand']:
            chosen = (script['gut_exchange'] if 'gut_exchange' in script else
                      min(runner['hand'], key=lambda c: (c['effort'], c['id']))['id'])
            if chosen:
                self.gut_exchange(runner, chosen)
                check = self.evaluate_gut(runner, mile, 'recovery_after_exchange', recovery_turn)
        if not check['passed'] and not used_treat:
            runner['stats']['treat_prepare_actions'] += 1
            used_treat = True
            assistance_attempted = True
            self.emit('TREAT_PREPARE', runner['player_id'], {'action': 'gut_assistance',
                      'card_play_budget': 0, 'helper_action_cost': 0})
            self.request_gut_assistance(runner)
            check = self.evaluate_gut(runner, mile, 'recovery_after_assistance', recovery_turn)
        if check['passed']:
            return used_plays, used_treat, True, assistance_attempted
        stall['recovery_turns_used'] = recovery_turn
        self.emit('GUT_RECOVERY_END', runner['player_id'], {'mile': mile,
                  'recovery_turns_used': recovery_turn,
                  'remaining': stall['recovery_turns_allowed'] - recovery_turn,
                  'failure_type': check['failure_type']})
        if recovery_turn == stall['recovery_turns_allowed']:
            runner.update(race_status='DNF', dnf=True, dnf_reason='failed_gut_check',
                          dnf_round=self.round, dnf_turn=runner['race_turn_number'])
            runner['gut_history'].append({**stall, 'dnf_round': self.round,
                                          'dnf_turn': runner['race_turn_number']})
            self.emit('DNF', runner['player_id'], {'reason': 'failed_gut_check',
                      'mile': mile, 'round': self.round, 'turn': runner['dnf_turn'],
                      'distance': runner['distance_completed']})
        return used_plays, used_treat, False, assistance_attempted

    def resolve_milestones(self, runner, old_space, new_space):
        for mile in range(old_space // 4 + 1, new_space // 4 + 1):
            self.emit('MILE_CROSS', runner['player_id'], {'mile': mile})
            if mile in MILESTONES[self.cfg['race_format']]['Water']:
                for condition in list(runner['active_conditions']):
                    if condition['title'] in self.station_zero_remedies['Water']:
                        self.station_remedy(runner, condition, 'Water')
                for item in runner['equipped_gear']:
                    if item['card']['title'] == 'Hydration Belt':
                        self.apply_energy(runner, 1, 'Hydration Belt at Water')
                self.apply_forecast_at_water(runner, mile)
                self.emit('MILESTONE', runner['player_id'], {'mile': mile, 'kind': 'Water'})
            if mile in MILESTONES[self.cfg['race_format']]['Aid/Fuel']:
                for condition in list(runner['active_conditions']):
                    if (condition['title'] in self.station_zero_remedies['Aid'] or
                            condition['title'] in self.station_aid_reductions):
                        self.station_remedy(runner, condition, 'Aid')
                self.emit('MILESTONE', runner['player_id'], {'mile': mile, 'kind': 'Aid/Fuel'})
            if mile in MILESTONES[self.cfg['race_format']]['Gut Check']:
                if self.cfg['race_format'] == 'marathon':
                    if mile in runner['gut_cleared']:
                        continue
                    runner['quarter_mile_space'] = mile * 4
                    runner['distance_completed'] = mile
                    check = self.evaluate_gut(runner, mile, 'crossing')
                else:
                    check = gut_check(runner['hand'], self.installed_titles(runner, 'training'),
                                      self.installed_titles(runner, 'gear'),
                                      GUT_CHECK_THRESHOLDS['half'][mile])
                    if check['energy_loss']:
                        self.apply_energy(runner, -check['energy_loss'], 'Gut Check failure')
                self.emit('MILESTONE', runner['player_id'], {'mile': mile, 'kind': 'Gut Check',
                                                              'gut_check': check})
                if self.cfg['race_format'] == 'marathon' and not check['passed']:
                    return mile
        return None

    def expire_temporary(self, runner):
        for item in list(runner['active_training']):
            if item['remaining_turns'] is not None:
                item['remaining_turns'] -= 1
                if item['remaining_turns'] <= 0:
                    runner['active_training'].remove(item)
                    self.discard.append(item['card'])
                    self.emit('TRAINING_EXPIRE', runner['player_id'], {'card': item['card']['id']})
        for item in list(runner['equipped_gear']) + list(runner['attached_gear']):
            if item['remaining_turns'] is not None:
                before = item['remaining_turns']
                item['remaining_turns'] -= 1
                self.emit('TEMPORARY_GEAR_TICK', runner['player_id'], {'card': item['card']['id'],
                          'before': before, 'after': item['remaining_turns']})
                if item['remaining_turns'] <= 0:
                    self.remove_gear(runner, item)

    def consume_staged_events(self, runner):
        for event in list(self.active_staged(runner)):
            runner['staged_events'].remove(event)
            self.discard.append(event['card'])
            self.emit('EVENT_EXPIRE', runner['player_id'], {'card': event['card']['id'],
                      'target_lock': False})

    def due_events(self, runner):
        """Events held since an earlier turn: under event_play_by_next_turn they must be played now."""
        if not self.cfg.get('event_play_by_next_turn'):
            return set()
        held = runner.get('event_held_since', {})
        return {card['id'] for card in runner['hand'] if card['family'] == 'Event'
                and held.get(card['id'], runner['race_turn_number']) < runner['race_turn_number']}

    def expire_held_events(self, runner):
        # An Event not played by the turn after it was drawn is discarded unplayed.
        if not self.cfg.get('event_play_by_next_turn'):
            return
        held = runner.get('event_held_since', {})
        for card in list(runner['hand']):
            if card['family'] == 'Event' and held.get(card['id'], runner['race_turn_number']) < runner['race_turn_number'] - 1:
                runner['hand'].remove(card)
                held.pop(card['id'], None)
                self.discard.append(card)
                self.emit('EVENT_HELD_EXPIRE', runner['player_id'], {'card': card['id']})

    def turn(self, runner, script=None):
        script = script or {}
        if runner['finished'] or runner.get('dnf') or runner['finish_pending']:
            return None
        runner['race_turn_number'] += 1
        runner['round'] = self.round
        self.locate(runner)
        self.expire_held_events(runner)
        self.emit('TURN_START', runner['player_id'], {'turn': runner['race_turn_number'],
                  'hand': [card['id'] for card in runner['hand']], 'energy': runner['energy'],
                  'pack': runner['pack_state']}, {'runner': public_runner(runner)})
        self.replenish(runner)
        if self.cfg.get('event_play_by_next_turn'):
            held = runner.setdefault('event_held_since', {})
            ids = {card['id'] for card in runner['hand'] if card['family'] == 'Event'}
            for card_id in list(held):
                if card_id not in ids:
                    del held[card_id]
            for card_id in ids:
                held.setdefault(card_id, runner['race_turn_number'])
        assistance_evaluated = False
        assisted = False
        recovery_plays = 0
        gut_recovered = False
        if runner.get('gut_stall') and self.cfg['race_format'] == 'marathon':
            recovery_plays, assisted, recovered, assistance_evaluated = self.recover_gut(runner, script)
            gut_recovered = recovered
            if not recovered:
                runner['stats']['zero_movement_turns'] += 1
                self.expire_temporary(runner)
                self.consume_staged_events(runner)
                self.locate(runner)
                self.turn_records.append({'round': self.round, 'player_id': runner['player_id'],
                       'movement_quarters': 0, 'movement_result': 0,
                       'converted_movement_quarters': 0, 'finish_discarded_quarters': 0,
                       'gut_movement_lost_quarters': 0,
                       'cards_played': recovery_plays, 'pace': runner['pace'], 'boundaries': [],
                       'hand_size_at_decision': len(runner['hand']),
                       'effort_count': 0, 'energy_effect_count': 0,
                       'gut_recovery_turn': True})
                self.emit('TURN_END', runner['player_id'], {'position': runner['quarter_mile_space'],
                          'energy': runner['energy'], 'hand': [c['id'] for c in runner['hand']],
                          'gut_stall': copy.deepcopy(runner['gut_stall']), 'dnf': runner['dnf']})
                return None
        recovery_phase = runner.get('energy_recovery')
        payment_allow_will = True
        forced_plan = None
        if not runner.get('gut_stall') and not gut_recovered:
            if recovery_phase:
                # A stopped token has no Pace and cannot carry Pack preservation.
                forced_plan = self.ordinary_movement_plan(runner, allow_will=False)
                payment_allow_will = False
                if forced_plan is None and recovery_phase == 'ordinary':
                    forced_plan = self.ordinary_movement_plan(runner, allow_will=True)
                    payment_allow_will = forced_plan is not None
                if forced_plan is None:
                    if recovery_phase == 'assisted_final':
                        self.energy_dnf(runner)
                    else:
                        # The helper must accept a useful legal exchange. The received
                        # card is available on the one subsequent assisted turn.
                        accepted = self.request_assistance(runner, emergency=True,
                            acceptance=script.get('assistance_accept'))
                        if accepted:
                            self.stop_for_energy(runner, 'assisted_final')
                        else:
                            self.energy_dnf(runner)
                    self.end_stopped_turn(runner, recovery_phase)
                    return None
                runner['race_status'] = 'RUNNING'
                runner['energy_recovery'] = None
                runner['pace'] = self.maximum_legal_pace(runner)
                self.emit('ENERGY_RESTART', runner['player_id'], {'after': recovery_phase,
                          'round_start_pace': runner['round_start_pace'],
                          'pack_preservation': False})
            elif not self.ordinary_movement_plan(runner, allow_will=False):
                self.stop_for_energy(runner, 'ordinary')
                self.end_stopped_turn(runner, 'initial')
                return None
        capture = {} if self.ai_rationale_enabled and not script and not forced_plan else None
        ai_plan = (forced_plan if forced_plan and not script else
                   self.choose_turn_plan(runner, capture, allow_treat=not assisted,
                                         card_plays_used=recovery_plays) if not script else None)
        plan = (None if assisted else script['treat_prepare'] if 'treat_prepare' in script else
                None if 'movement_cards' in script else
                ai_plan['treat_prepare'] if ai_plan else self.choose_treat_prepare(runner))
        timing = script.get('treat_timing', 'before') if script else (
            ai_plan.get('treat_timing', 'before') if ai_plan else 'before')
        if timing not in ('before', 'after'):
            raise ValueError('invalid Treat/Prepare timing')
        planned_cards = ai_plan['movement_cards'] if ai_plan else None
        if ai_plan:
            self.emit('AI_TURN_PLAN', runner['player_id'], {'treat_prepare': plan,
                      'treat_timing': timing,
                      'movement_cards': planned_cards, 'predicted_movement_quarters':
                      ai_plan['movement_quarters'], 'score': ai_plan['score'],
                      'card_modes': ai_plan['card_modes'],
                      'card_sources': ai_plan['card_sources'],
                      'movement_energy_cost': ai_plan['movement_energy_cost'],
                      'expected_turns_remaining': ai_plan['expected_turns_remaining']})
            if capture is not None:
                from engine.ai_rationale import describe_decision
                decision = describe_decision(self, runner, capture)
                self.ai_decisions.append(decision)
                self.emit('AI_TURN_RATIONALE', runner['player_id'], copy.deepcopy(decision))
        if assisted and plan:
            raise ValueError('second Treat/Prepare action after assistance')
        if 'movement_cards' in script and not script['movement_cards'] and not gut_recovered:
            raise ValueError('Movement-phase card required')
        used_plays = recovery_plays + (0 if assisted or timing == 'after' else
                                      self.resolve_treat_prepare(runner, plan))
        if 'pace' in script and script['pace'] != runner['pace']:
            raise ValueError('Pace is locked at Round Start')
        available = self.remaining_card_plays(used_plays)
        if 'movement_cards' in script or planned_cards is not None:
            ids = script['movement_cards'] if 'movement_cards' in script else planned_cards
            if len(ids) > available:
                raise ValueError('card-play budget exceeded')
            sources = script.get('card_sources') if script else ai_plan['card_sources']
            if sources is None:
                sources = ['hand' if any(card['id'] == cid for card in runner['hand'])
                           else next((zone for zone in ('active_training', 'equipped_gear')
                                      if any(item['card']['id'] == cid for item in runner[zone])), None)
                           for cid in ids]
            if len(sources) != len(ids):
                raise ValueError('card source count mismatch')
            played = []
            for cid, source in zip(ids, sources):
                if source == 'hand':
                    card = next((card for card in runner['hand'] if card['id'] == cid), None)
                elif source in ('active_training', 'equipped_gear'):
                    entry = next((item for item in runner[source] if item['card']['id'] == cid), None)
                    card = entry['card'] if entry and entry.get('installed_turn') is not None and (
                        runner['race_turn_number'] - entry['installed_turn'] >= 2) else None
                else:
                    card = None
                if card is None:
                    raise ValueError('Movement card not available from eligible zone')
                played.append(card)
            if sum(card['family'] == 'Event' for card in played) > 1:
                raise ValueError('more than one Event played')
            modes = script.get('card_modes', ['MOVEMENT'] * len(played)) if script else ai_plan['card_modes']
        else:
            chosen = self.choose_movement_cards(runner, available)
            modes = [card['use_mode'] for card in chosen]
            sources = [card['source'] for card in chosen]
            played = [next(real for real in runner['hand'] if real['id'] == card['id'])
                      if card['source'] == 'hand' else next(item['card'] for item in runner[card['source']]
                                                           if item['card']['id'] == card['id'])
                      for card in chosen]
        if len(modes) != len(played) or any(mode not in ('MOVEMENT', 'EFFECT') for mode in modes):
            raise ValueError('invalid card use modes')
        if timing == 'after' and plan:
            post_card_plays = 0 if plan['action'] == 'relocate' else 1
            if len(played) + used_plays + post_card_plays > self.cfg['max_voluntary_plays']:
                raise ValueError('card-play budget exceeded by post-Movement Treat/Prepare')
            # Check the proposed card and action now; Conditions, Event Effects,
            # and stations can change eligibility before the action resolves.
            projected = self.preview_slot_sacrifice(runner, [
                {**card, 'source': source} for card, source in zip(played, sources)])
            consumed = {card['id'] for card, source in zip(played, sources) if source == 'hand'}
            projected['hand'] = [card for card in projected['hand'] if card['id'] not in consumed]
            treatment_card = next((card for card in projected['hand']
                                   if card['id'] == plan.get('card_id')), None)
            action = plan['action']
            if not treatment_card or not (
                action == 'fuel' and treatment_card['family'] == 'Fuel' or
                action == 'training' and treatment_card['family'] == 'Training' or
                action == 'gear' and treatment_card['family'] == 'Gear'
                and (treatment_card['title'] not in ATTACHMENT or treatment_card['title'] in DUAL_USE_GEAR) or
                action == 'attach' and treatment_card['family'] == 'Gear'
                and treatment_card['title'] in ATTACHMENT
            ):
                raise ValueError('illegal post-Movement Treat/Prepare')
        if not played and not gut_recovered:
            raise ValueError('Movement-phase card required')
        if any(mode == 'EFFECT' and card['family'] != 'Event' for card, mode in zip(played, modes)):
            raise ValueError('non-Event Effects use Treat/Prepare')
        if any(source != 'hand' and mode != 'MOVEMENT' for source, mode in zip(sources, modes)):
            raise ValueError('slotted card must use Movement mode')
        if len({card['id'] for card in played}) != len(played):
            raise ValueError('duplicate Movement card')
        card_cost = sum(movement_energy_cost(card) for card, mode in zip(played, modes)
                        if mode == 'MOVEMENT')
        preview_cards = [{**card, 'source': source, 'use_mode': mode}
                         for card, source, mode in zip(played, sources, modes)]
        if self.preview_payment(self.preview_slot_sacrifice(runner, preview_cards), card_cost,
                                allow_will=payment_allow_will) is None:
            raise ValueError('Movement Energy unavailable')
        for card, source in zip(played, sources):
            if source != 'hand':
                runner[source].remove(next(item for item in runner[source] if item['card'] is card))
                self.emit('SLOT_SACRIFICE', runner['player_id'], {'card': card['id'],
                          'source': source, 'printed_effort': card['effort'],
                          'effect_ended_before_movement': True})
        # Installed triggers and payment must use the same legal Pace as the AI
        # preview, including Conditions revealed on this turn's draw.
        selected = self.resolve_payment_pace(runner, card_cost, payment_allow_will)
        if selected is None:
            raise ValueError('Movement Energy unavailable')
        runner['pace'] = selected
        self.drop_adjusted_pack(runner, log=True)
        self.apply_installed_energy(runner)
        pace_paid, will_used = self.pay_pace(runner, card_cost, allow_will=payment_allow_will)
        leftover = pace_paid['slot_leftover']
        for card, source in zip(played, sources):
            if source == 'hand':
                runner['hand'].remove(card)
        for card, mode, source in zip(played, modes, sources):
            card['use_mode'] = mode
            if mode == 'MOVEMENT':
                cost = movement_energy_cost(card)
                preserved = min(leftover, cost)
                leftover -= preserved
                cost -= preserved
                before = runner['energy']
                paid = min(before, cost)
                covered = cost - paid
                if covered and not will_used:
                    raise ValueError('Movement Energy unavailable')
                runner['energy'] -= paid
                runner['stats']['energy_spent'] += paid
                self.emit('MOVEMENT_ENERGY_PAYMENT', runner['player_id'],
                          {'card': card['id'], 'printed_effort': card['effort'],
                           'cost': cost, 'paid': paid, 'covered_by_will': covered,
                           'before': before, 'after': runner['energy']})
            runner['stats']['cards_played'] += 1
            runner['stats']['total_effort_used'] += card_effort(card)
            self.emit('PLAY', runner['player_id'], {'card': self.cardview(card), 'mode': mode,
                      'source': source,
                      'movement_energy_cost': movement_energy_cost(card) if mode == 'MOVEMENT' else 0,
                      'effect_active': mode == 'EFFECT'})
        event_cards = [card for card in active_effect_cards(played) if card['family'] == 'Event']
        event_states = {}
        for card in event_cards:
            target = None
            if script.get('event_target'):
                target = next(item for item in self.runners if item['player_id'] == script['event_target'])
            event_states[card['id']] = self.resolve_event_play(runner, card, target)
        course_end = len(self.course) * 4
        at_finish_extension = runner['quarter_mile_space'] >= course_end
        start_index = min(runner['quarter_mile_space'] // 4, len(self.course) - 1)
        segment = self.course[start_index]
        installed_bonus, installed_sources = self.movement_effort_bonus(runner, segment)
        event_effort_bonus, direct, ignore_difficulty = self.event_current_effects(runner, played)
        condition_penalty, condition_direct = self.condition_movement(runner, segment)
        training_titles = self.installed_titles(runner, 'training')
        difficulties = [(0 if ignore_difficulty else effective_difficulty(
            course_segment, runner['active_conditions'], training_titles,
            course_event_bonus(self.course_events, course_segment['mile']))) for course_segment in self.course]
        direct += condition_direct
        effort = sum(card_effort(card) for card in played)
        start_difficulty = 0 if at_finish_extension else difficulties[start_index]
        result_value = (effort + installed_bonus + event_effort_bonus
                        + self.cfg['pace'][runner['pace']]['modifier'] - condition_penalty
                        - start_difficulty)
        old_space = runner['quarter_mile_space']
        resolved = resolve_movement(old_space, result_value, difficulties, len(self.course) * 4,
                                    direct_movement=direct,
                                    quarters_per_space=self.cfg.get('quarters_per_space', 1),
                                    result_per_space=self.cfg.get('movement_result_per_space', 2))
        stopped_at = self.resolve_milestones(runner, old_space, resolved['to_space'])
        if stopped_at is not None:
            original_to = resolved['to_space']
            stop_space = stopped_at * 4
            original_quarters = resolved['quarter_miles']
            resolved['to_space'] = stop_space
            resolved['quarter_miles'] = stop_space - old_space
            resolved['base_quarter_miles'] = min(resolved['base_quarter_miles'], resolved['quarter_miles'])
            resolved['direct_quarter_miles'] = resolved['quarter_miles'] - resolved['base_quarter_miles']
            resolved['boundaries'] = [b for b in resolved['boundaries']
                                      if b['boundary_space'] <= stop_space]
            resolved['positive_finish_movement'] = False
            resolved['finish_discarded_quarters'] = 0
            resolved['gut_movement_lost_quarters'] = original_quarters - resolved['quarter_miles']
            resolved['gut_original_destination'] = original_to
            self.emit('GUT_MOVEMENT_STOP', runner['player_id'], {'mile': stopped_at,
                      'position': stop_space, 'lost_quarters': resolved['gut_movement_lost_quarters'],
                      'original_destination': original_to})
        runner['quarter_mile_space'] = resolved['to_space']
        runner['distance_completed'] = runner['quarter_mile_space'] / 4
        runner['stats']['distance_moved'] += resolved['quarter_miles'] / 4
        if resolved['quarter_miles'] == 0:
            runner['stats']['zero_movement_turns'] += 1
        self.emit('MOVE', runner['player_id'], {'formula': 'Effort + installed/Event/Pace - Condition - Effective Difficulty',
                  'effort_cards': [{'id': card['id'], 'printed_effort': card.get('effort'),
                                    'source': source,
                                    'used_effort': card_effort(card), 'mode': card['use_mode']}
                                   for card, source in zip(played, sources)],
                  'movement_energy_cost': card_cost,
                  'total_effort': effort, 'installed_effort_bonus': installed_bonus,
                  'installed_effort_sources': installed_sources, 'event_effort_bonus': event_effort_bonus,
                  'pace': runner['pace'], 'pace_modifier': self.cfg['pace'][runner['pace']]['modifier'],
                  'condition_penalty': condition_penalty,
                  'starting_printed_difficulty': segment['difficulty'],
                  'starting_effective_difficulty': start_difficulty,
                  'movement_result': result_value, **resolved})
        if ai_plan and capture is not None:
            from engine.ai_rationale import describe_outcome
            outcome = describe_outcome(self.ai_decisions[-1], resolved['quarter_miles'])
            self.ai_decisions[-1]['outcome'] = outcome
            self.emit('AI_TURN_OUTCOME', runner['player_id'], outcome)
        for boundary in resolved['boundaries']:
            self.emit('MOVE_BOUNDARY', runner['player_id'], boundary)
        self.after_movement_events(runner, event_cards, event_states)
        for card in played:
            state = event_states.get(card['id'])
            card.pop('use_mode', None)
            card.pop('choice_paid_energy', None)
            card.pop('self_cost_paid', None)
            if state in ('staged', 'course', 'global', 'transferred'):
                continue
            self.discard.append(card)
            runner['stats']['cards_discarded'] += 1
            self.emit('DISCARD', runner['player_id'], {'card': card['id'], 'reason': 'played'})
        if runner['quarter_mile_space'] >= course_end and resolved['positive_finish_movement']:
            runner['finish_pending'] = True
            runner['finish_round'] = self.round
            runner['finish_turn'] = runner['race_turn_number']
            self.pending_finishers.append(runner)
            self.emit('FINISH_PENDING', runner['player_id'], {'course_endpoint': course_end / 4,
                      'finish_extension': 0.2 if self.cfg['race_format'] == 'marathon' else 0.1,
                      'positive_movement_remaining': True,
                      'hand_effort': sum(card.get('effort') or 0 for card in runner['hand']),
                      'energy': runner['energy'], 'will_available': runner['will_available']})
        elif runner['quarter_mile_space'] >= course_end:
            self.emit('COURSE_ENDPOINT', runner['player_id'], {'finished': False,
                      'reason': 'no positive legal movement remaining for Finish extension'})
        if timing == 'after' and plan and not runner['finish_pending'] and stopped_at is None:
            if self.legal_treat_prepare(runner, plan):
                used_plays += self.resolve_treat_prepare(runner, plan)
                self.emit('POST_MOVEMENT_TREAT', runner['player_id'], {'action': plan['action'],
                          'card': plan.get('card_id'), 'movement_already_resolved': True})
            elif ai_plan:
                # A station or Event can change the target after planning.
                self.emit('POST_MOVEMENT_TREAT_SKIP', runner['player_id'],
                          {'plan': plan, 'reason': 'no_longer_legal'})
            else:
                raise ValueError('post-Movement Treat/Prepare no longer legal')
        self.expire_temporary(runner)
        self.consume_staged_events(runner)
        self.locate(runner)
        self.turn_records.append({'round': self.round, 'player_id': runner['player_id'],
                                  'movement_quarters': resolved['quarter_miles'],
                                  'movement_result': result_value, 'cards_played': len(played) + used_plays,
                                  'converted_movement_quarters': resolved['converted_movement_quarters'],
                                  'finish_discarded_quarters': resolved['finish_discarded_quarters'],
                                  'gut_movement_lost_quarters': resolved.get('gut_movement_lost_quarters', 0),
                                  'pace': runner['pace'], 'boundaries': resolved['boundaries'],
                                  'hand_size_at_decision': len(runner['hand']) + sum(
                                      source == 'hand' for source in sources),
                                  'effort_count': len(played), 'energy_effect_count': 0})
        self.emit('TURN_END', runner['player_id'], {'position': runner['quarter_mile_space'],
                  'energy': runner['energy'], 'hand': [card['id'] for card in runner['hand']],
                  'finish_pending': runner['finish_pending']})
        return resolved

    def resolve_same_round_finishers(self):
        finishers = [runner for runner in self.pending_finishers if runner['finish_round'] == self.round]
        if not finishers:
            return
        groups = collections.defaultdict(list)
        for runner in finishers:
            key = (sum(card.get('effort') or 0 for card in runner['hand']), runner['energy'],
                   1 if runner['will_available'] else 0)
            groups[key].append(runner)
        place = len(self.finish) + 1
        for key in sorted(groups, reverse=True):
            group = groups[key]
            for runner in group:
                runner['finished'] = True
                runner['race_status'] = 'FINISHED'
                runner['finish_pending'] = False
                runner['finish_order'] = place
                self.finish.append(runner['player_id'])
                self.emit('FINISH', runner['player_id'], {'place': place, 'shared': len(group) > 1,
                          'tiebreak': {'hand_effort': key[0], 'energy': key[1], 'will': key[2]}})
            place += len(group)
        self.pending_finishers = [runner for runner in self.pending_finishers if runner not in finishers]

    def end_round(self):
        self.resolve_same_round_finishers()
        expired_course = [event for event in self.course_events if event['remaining_duration'] == 1]
        self.course_events = tick_course_events(self.course_events)
        for event in expired_course:
            self.discard.append(copy.deepcopy(self.card(event['source_card'])))
            self.emit('COURSE_EVENT_EXPIRE', payload=event)
        for event in list(self.global_events):
            if event['expiry_round'] <= self.round:
                self.global_events.remove(event)
                self.discard.append(event['card'])
                self.emit('GLOBAL_EVENT_EXPIRE', payload={'card': event['card']['id']})
        for pack_id in sorted({runner['pack_state'] for runner in self.runners if runner['pack_state']}):
            members = [runner for runner in self.runners if runner['pack_state'] == pack_id
                       and not runner['finished'] and not runner.get('dnf')]
            original_members = [runner['player_id'] for runner in members]
            if members:
                lead_position = max(runner['quarter_mile_space'] for runner in members)
                members = [runner for runner in members if lead_position - runner['quarter_mile_space'] <= 2]
            if len(members) < 2:
                members = []
            member_ids = [runner['player_id'] for runner in members]
            self.emit('PACK_COHESION', payload={'pack': pack_id, 'members': member_ids,
                                                'round_members': original_members,
                                                'dissolved': len(members) < 2,
                                                'membership_rechecks': 'next ROUND_START'})
        self.emit('ROUND_END', payload={'positions': {runner['player_id']: runner['quarter_mile_space']
                                                     for runner in self.runners},
                                        'finishers': [runner['player_id'] for runner in self.runners
                                                      if runner.get('finish_round') == self.round]})

    def run_round(self, scripts=None, scripted_paces=None):
        self.start_round(scripted_paces)
        scripts = scripts or {}
        for runner in self.runners:
            if not runner['finished'] and not runner.get('dnf'):
                self.turn(runner, scripts.get(runner['player_id']))
        self.end_round()

    def forecast_weather_at(self, mile):
        forecast = self.forecast
        if not forecast or not forecast.get('weather'):
            return None
        if mile < forecast.get('start_mile', 0) or mile > forecast.get('end_mile', 10 ** 6):
            return None
        # Playtest option: weather hits only every Nth Water station (N=2 -> miles 4, 12, 20).
        every = self.cfg.get('forecast_weather_every', 1)
        stations = MILESTONES[self.cfg['race_format']]['Water']
        if every > 1 and mile in stations and stations.index(mile) % every:
            return None
        return forecast['weather']

    def forecast_protection(self, runner, weather):
        """Slotted Gear (or a Pack, when the Forecast says so) that blocks this weather's Energy loss."""
        protector = next((entry['card']['title'] for entry in runner['equipped_gear']
                          if any(effect['type'] == 'weather_protection' and weather in effect['weather']
                                 for effect in entry['card'].get('effect_components', []))), None)
        if protector is None and self.forecast.get('pack_shelters') and runner.get('pack_state'):
            protector = 'Pack'
        return protector

    def apply_forecast_at_water(self, runner, mile):
        weather = self.forecast_weather_at(mile)
        if not weather:
            return
        protector = self.forecast_protection(runner, weather)
        before = runner['energy']
        if not protector:
            self.apply_energy(runner, -1, f'{self.forecast["title"]} weather')
        self.emit('FORECAST_WEATHER', runner['player_id'], {'forecast': self.forecast['id'], 'mile': mile,
                  'weather': weather, 'protected_by': protector, 'actual_loss': before - runner['energy']})

    def run(self):
        self.setup()
        if self.forecast:
            self.emit('FORECAST', payload={'card': self.forecast['id'], 'title': self.forecast['title'],
                      'text': self.forecast['text']})
        while len(self.finish) + sum(r.get('dnf', False) for r in self.runners) < len(self.runners):
            if any(runner['race_turn_number'] >= self.cfg['max_turns_per_runner']
                   for runner in self.runners if not runner['finished'] and not runner.get('dnf')):
                raise RuntimeError('turn cap')
            self.run_round()
        self.emit('SIMULATION_END', payload={'finish_order': self.finish,
                  'dnf': [r['player_id'] for r in self.runners if r.get('dnf')],
                  'rounds': self.round})
        return self.events


def render_trace(sim):
    lines = [f"# DRG Simulation Trace\n\nSeed: `{sim.cfg['seed']}`  \nFormat: `{sim.cfg['race_format']}`  \nRunners: `{len(sim.runners)}`\n",
             '## Course generation']
    for segment in sim.course:
        lines.append(f"- Mile {segment['mile']}: {segment['course_card_id']} side {segment['side']} — "
                     f"{segment['setting']}; {segment['surface']} {segment['route']}; "
                     f"{segment['elevation']}; Difficulty {segment['difficulty']}; "
                     f"milestones {', '.join(segment.get('milestones', [])) or 'none'}")
    lines.append('\n## Chronological events')
    for event in sim.events:
        player = f" [{event['player_id']}]" if event['player_id'] else ''
        lines.append(f"\n### {event['event_id']} — {event['type']}{player}\n\n```json\n"
                     f"{json.dumps(event['payload'], indent=2)}\n```")
    return '\n'.join(lines) + '\n'


def diagnostics(sim):
    records = sim.turn_records
    moves = [record['movement_quarters'] / 4 for record in records]
    distribution = collections.Counter(moves)
    boundaries = [boundary for record in records for boundary in record['boundaries']]
    finish_turns = [runner['finish_turn'] for runner in sim.runners if runner['finish_turn'] is not None]
    from engine.ai_rationale import rationale_metrics
    return {'rounds': sim.round, 'turns': len(records),
            'ai_rationale': rationale_metrics(sim.ai_decisions),
            'average_movement': statistics.mean(moves) if moves else 0,
            'median_movement': statistics.median(moves) if moves else 0,
            'maximum_movement': max(moves, default=0),
            'movement_distribution': {f'{quarter:.2f}': count
                                      for quarter, count in sorted(distribution.items())},
            'boundary_crossings': len(boundaries),
            'movement_discarded_at_finish_miles': sum(record['finish_discarded_quarters']
                                                      for record in records) / 4,
            'movement_interrupted_at_gut_miles': sum(record['gut_movement_lost_quarters']
                                                     for record in records) / 4,
            'first_finisher_turn': min(finish_turns) if finish_turns else None,
            'final_finisher_turn': max(finish_turns) if finish_turns else None,
            'finishing_spread_turns': (max(finish_turns) - min(finish_turns)) if finish_turns else None}


def summary(sim):
    lines = [f"# Simulation Summary\n\nSeed: `{sim.cfg['seed']}`\n\nStatus: completed in {sim.round} rounds.\n",
             '## Finish order']
    for runner in sorted((r for r in sim.runners if r['finished']),
                         key=lambda item: (item['finish_order'], item['player_id'])):
        lines.append(f"{runner['finish_order']}. {runner['player_id']} {runner['profile']} — "
                     f"turn {runner['finish_turn']}, Energy {runner['energy']}")
    lines.append('\n## Did Not Finish')
    for runner in (r for r in sim.runners if r.get('dnf')):
        lines.append(f"- {runner['player_id']} {runner['profile']} — round {runner['dnf_round']}, "
                     f"turn {runner['dnf_turn']}, {runner['distance_completed']} miles; "
                     f"{runner['dnf_reason']}")
    from engine.ai_rationale import rationale_metrics
    lines.append('\n## AI decision diagnostics')
    for key, value in rationale_metrics(sim.ai_decisions).items():
        lines.append(f'- {key}: {value}')
    return '\n'.join(lines) + '\n'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--config', default='simulation/config.json')
    parser.add_argument('--output', default='output')
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    cfg = load_json(root / args.config)
    sim = Sim(root, cfg)
    sim.run()
    output = root / args.output
    output.mkdir(exist_ok=True)
    diag = diagnostics(sim)
    metadata = {'seed': cfg['seed'], 'config_hash': digest(cfg),
                'data_hash': digest({'cards': sim.cards, 'course': sim.course_cards}),
                'event_hash': digest(sim.events), 'diagnostics_hash': digest(diag),
                'event_count': len(sim.events)}
    with open(output / 'Simulation-Event-Log.jsonl', 'w') as stream:
        stream.write(json.dumps({'metadata': metadata}) + '\n')
        for event in sim.events:
            stream.write(json.dumps(event, sort_keys=True) + '\n')
    (output / 'Simulation-Trace.md').write_text(render_trace(sim))
    (output / 'Simulation-Summary.md').write_text(summary(sim))
    (output / 'Simulation-Diagnostics.json').write_text(json.dumps(diag, indent=2) + '\n')
    (output / 'Simulation-Metadata.json').write_text(json.dumps(metadata, indent=2) + '\n')
    print(json.dumps(metadata, indent=2))


if __name__ == '__main__':
    main()
