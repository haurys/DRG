"""Write DRG-Card-Wording.md: every Race Card's current text beside the proposed standard text."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NEW = {
    'Long Run': '▶▶: No -⚡; Prevent Nausea; Treat Dead Legs -2', 'Base Miles': '▶: +⚡; Treat Dead Legs or Tight Calf -1',
    'Hill Repeats': 'Incline: Difficulty -2; Steep Incline: Difficulty -1',
    'Downhill Practice': 'Descent: Difficulty -2; Steep Descent: Difficulty -1',
    'Strength Training': 'Gut Check: Effort +1; Treat Cramp or Tight Calf -1',
    'Pace Practice': '▶: No -⚡; Prevent Side Stitch; Treat Side Stitch -2',
    'Form Drills': 'Flat: +⚡; Treat Hot Spot or Sore Feet -1', 'Mental Toughness': 'Gut Check: Effort +3',
    'Pace Band': 'Gut Check: Effort +2', 'Running Socks': 'Prevent Blister; or Treat Blister -2',
    'All-Weather Cap': 'Heat/Rain: No -⚡; Prevent Heat Exhaustion', 'Tech Shirt': 'Heat/Cold: No -⚡; Prevent Cold Chills',
    'Glare Shades': 'Sun: No -⚡; Prevent Gashed Knee', 'Singlet': 'Heat: No -⚡; Prevent Heat Exhaustion',
    'Weather Shell': 'Cold/Rain/Wind: No -⚡; Prevent Cold Chills; or Treat Cold Chills -2',
    'Tempo Trainers': '▶/▶▶: +⚡ (5 turns)', 'Carbon Racers': '▶▶/▶▶▶: +⚡⚡ (3 turns)', 'Pace Watch': '+⚡ (2 turns)',
    'Hydration Belt': 'Water: +⚡; Prevent Dehydrated', 'Anti-Chafe': 'Prevent Hot Spot; or Treat Hot Spot -2',
    'Elastic Wrap': 'Prevent Twisted Ankle and Gashed Knee; or Treat either one -2',
    'Compression Sleeves': 'Prevent Cramp and Tight Calf; or Treat Tight Calf -2',
    'Support Insoles': 'Concrete: +⚡; Prevent Sore Feet; or Treat Sore Feet -2',
    'Energy Chews': '+⚡⚡; or Treat Dead Legs -2', 'Banana': '+⚡⚡; or Treat Tight Calf -2',
    'Water Bottle': '+⚡⚡; or Treat Heat Exhaustion -2', 'Sports Drink': '+⚡⚡; or Remedy Side Stitch',
    'Electrolytes': '+⚡⚡; or Remedy Dehydrated', 'Salt Tabs': '+⚡⚡; or Remedy Cramp', 'Orange Slice': '+⚡⚡; or Remedy Nausea',
    'Headwind': 'Runner -→→→ next round', 'Potholes': 'Runner -⚡⚡; or Runner -→→→ next round',
    'Wild Goose Chase': 'Runner -⚡⚡; or Runner -→→→ next round', 'Untied Lace': 'Runner -→→ and No Pack next round',
    'Sudden Rain': 'Your next mile: Difficulty +1 (4 rounds)', 'Hot Spell': 'Heat: Everyone -⚡ next round',
    'Cold Snap': 'Cold: Everyone -⚡ next round', 'Congestion': 'Everyone -→ next round',
    'Friendly Rival': '+→; Runner +→ next round', 'Helpful Runner': 'Runner +→ next round',
    'Tough Decision': 'After you move: discard 2 cards, draw 2', 'Perfect Rhythm': '+→→',
    'Hot Spot': '(blank: Severity only)', 'Sore Feet': 'Concrete: Difficulty +2', 'Nausea': 'No Fuel Effects except Remedy Nausea',
    'Gashed Knee': 'Trail/Descent: Difficulty +2', 'Twisted Ankle': 'No ▶▶/▶▶▶', 'Heat Exhaustion': 'No ▶▶/▶▶▶',
}
RULES = """# Card wording standard (proposal)

Nothing here changes how a card plays. The right-hand column is a proposal and isn't on the cards yet.

## What the old convention got right (keep)

- `→` movement, `⚡` Energy, `▶` Steady, `▶▶` Race, `▶▶▶` Push.
- `Runner` is another player; with no name in front, it's you.
- `No -⚡` stops an Energy loss. `Prevent` stops a Condition. `Remedy` takes a Condition to 0.

## What needs to change

| Old | Problem | Standard |
|---|---|---|
| `++→` | Attack cards use `-→→→`, so there are two ways to count | One sign, then one symbol per point: `+→→` |
| `Dead Legs: -2` and `Incline: -2` | One is Severity and the other Difficulty, but they look the same | `Treat Dead Legs -2` and `Incline: Difficulty -2` |
| `Gut Check: +3` | Doesn't say what goes up | `Gut Check: Effort +3` |
| `Steady: +⚡` | Every other card uses the symbol | `▶: +⚡` |
| `No -⚡ Heat/Rain`, `+⚡ at Water` | The trigger comes last here and first everywhere else | Trigger first: `Heat/Rain: No -⚡`, `Water: +⚡` |
| `Slotted: Prevent...` | On 6 of the 15 Prevent cards, though Prevent always means slotted | Drop `Slotted:` |
| `;` | Means "and" on some cards and "choose one" on others | `;` means and. `; or` means choose one |
| `(3 Rounds)` | Gear counts your turns; Sudden Rain counts rounds | `(3 turns)` for you, `(4 rounds)` for the table |
| No word for the whole table | Hot Spell, Cold Snap and Congestion now need one | `Everyone`, which includes you |
| Attack timing isn't printed | Players can't tell now from next round | `next round` |
| `Max ▶` and `No ▶▶▶` | Two ways to limit Pace | `No ▶▶/▶▶▶` |
| `Cycle 2 Cards` | Undefined word | `discard 2 cards, draw 2` |

**Word order:** Who (if not you), when, what, how long. Example: `Trigger: Runner -→→ (2 turns)`.

## Every card

"Same" means the card already follows the standard.
"""
if __name__ == '__main__':
    out, seen, changed, total = [RULES], set(), 0, 0
    family = None
    for card in json.loads((ROOT / 'simulation/variants/race_cards-draft.json').read_text(encoding='utf-8')):
        if card['family'] != family:
            family = card['family']
            out.append(f'\n### {family}\n\n| Card | Now | Standard |\n|---|---|---|')
        new = NEW.get(card['title'])
        total += 1
        changed += bool(new) and new != card['effect_text']
        if card['title'] not in seen:
            seen.add(card['title'])
            out.append(f"| {card['title']} | {card['effect_text']} | {new if new and new != card['effect_text'] else 'Same'} |")
    assert set(NEW) <= seen, set(NEW) - seen
    (ROOT / 'DRG-Card-Wording.md').write_text('\n'.join(out) + '\n', encoding='utf-8')
    print(changed, 'of', total, 'cards change;', len([t for t in seen if t in NEW]), 'of', len(seen), 'titles')
