"""Read the marathon deck PDFs (one per race) into major_courses.json for the simulator.

python simulation/courses/build_major_courses.py "<folder with the '* Marathon Deck.pdf' files>"

Needs pdftotext on the PATH. Each deck gives a terrain and a 1-6 Difficulty per mile but no surface or
route. Surface is read from the mile's description when it names one, else Asphalt. No mile is a Trail.
"Drop, then climb" is treated as an Incline, because the decks rate it like a climb.
"""
import collections
import json
import re
import subprocess
import sys
from pathlib import Path

TERRAIN = {'Steep downhill': 'Steep Descent', 'Downhill': 'Descent', 'Flat': 'Flat', 'Rolling': 'Rolling',
           'Climb': 'Incline', 'Steep climb': 'Steep Incline', 'Drop, then climb': 'Incline'}
END = re.compile(r'(OUTBOUND|RETURN) END \((?:UPRIGHT|UPSIDE DOWN)\)[^\n]*\n(.*?)(?=OUTBOUND END|RETURN END|\nCARD \d+|\Z)', re.S)


def expected(mile, terrain):
    """The rule printed on every deck, used to check the extraction."""
    base = 1 if mile <= 8 else 2 if mile <= 14 else 3 if mile <= 19 else 4
    return base + (1 if terrain in ('Climb', 'Drop, then climb') else 2 if terrain == 'Steep climb' else
                   1 if terrain == 'Steep downhill' and mile > 15 else 0)


def surface(text):
    # Only phrases about the running surface itself, not buildings or walls.
    t = re.sub(r'\s+', ' ', text.lower())
    if re.search(r'cobble\w*[ -](?:street|road|lane|stretch|avenue|surface|climb)|(?:street|road|lane) of cobble', t):
        return 'Cobblestone'
    if re.search(r'concrete (?:road|roadway|surface|deck|bridge|highway|slab|street|expressway|path|viaduct|flyover)', t):
        return 'Concrete'
    return 'Asphalt'


def read_deck(pdf):
    text = subprocess.run(['pdftotext', '-layout', '-enc', 'UTF-8', str(pdf), '-'], check=True,
                          capture_output=True).stdout.decode('utf-8').replace('\f', '\n')
    # Ratings are taken in page order: the layout can print one end's rating beside the other end.
    ratings = [int(n) for n in re.findall(r'(\d)/6', text)]
    assert len(ratings) == 26, (pdf.name, len(ratings))
    miles = []
    for match in END.finditer(text):
        block = match.group(2)
        mile = int(re.search(r'^\s*(\d+)(?:\.2)?\s', block, re.M).group(1))
        name = re.search(r'^\s*\d+(?:\.2)?\s+(.*?)\s*(?:DIFFICULTY|\d/6|$)', block, re.M).group(1)
        terrain = next(k for k in sorted(TERRAIN, key=len, reverse=True)
                       if re.search(r'(?:vv|v\^|\^\^|v|\^|~|--)\s+' + re.escape(k), block))
        difficulty = ratings[len(miles)]
        miles.append({'mile': mile, 'name': name, 'terrain': terrain, 'elevation': TERRAIN[terrain],
                      'difficulty': difficulty, 'surface': surface(block), 'route': 'Road',
                      'text': re.sub(r'\s+(?:\d/6\s+)?', ' ', block.split('Landmarks:', 1)[1]).strip()})
    return sorted(miles, key=lambda m: m['mile'])


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    out = {}
    for pdf in sorted(folder.glob('* Marathon Deck.pdf')):
        race = pdf.name.replace(' Marathon Deck.pdf', '')
        miles = read_deck(pdf)
        assert [m['mile'] for m in miles] == list(range(1, 27)), (race, [m['mile'] for m in miles])
        for m in miles:
            if m['difficulty'] != expected(m['mile'], m['terrain']):
                print('RULE MISMATCH', race, m['mile'], m['name'], m['terrain'], m['difficulty'],
                      'rule says', expected(m['mile'], m['terrain']))
        out[race] = miles
        print(f"{race:14} total {sum(m['difficulty'] for m in miles):3}",
              dict(collections.Counter(m['terrain'] for m in miles)),
              {k: v for k, v in collections.Counter(m['surface'] for m in miles).items() if k != 'Asphalt'})
    path = Path(__file__).with_name('major_courses.json')
    path.write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
