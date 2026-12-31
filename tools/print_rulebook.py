"""Lay out DRG-Rulebook.md as a printable PDF (needs Chrome).  python tools/print_rulebook.py"""
import html
import re
import subprocess

from card_list import CHROME, ROOT

NAME = 'DRG-Rulebook'
# Headings that start a new page, so tables and steps stay with their section.
NEW_PAGE = {'Packs', 'Moving', 'Fuel', 'Events', 'Weather', 'Winning'}
CENTER = {'Severity', 'Movement', 'Energy cost', 'Mile', 'Effort', 'Energy', 'Turns to recover'}
WIDTHS = {'Condition': (17, 9, 25, 21, 28), 'Event': (25, 75), 'Marker': (13, 21, 66), 'Forecast': (31, 27, 42),
          'Weather': (18, 82), 'Play it for': (32, 68)}
NARROW = {'Pace', 'Mile'}
CSS = """@page{size:letter;margin:.6in .65in .65in;@bottom-center{content:"Downtown Run Game rulebook · page " counter(page) " of " counter(pages);font:8pt 'Segoe UI',sans-serif;color:#444}}
*{box-sizing:border-box}body{font:10.4pt/1.33 'Segoe UI','Segoe UI Symbol',sans-serif;color:#111;margin:0}h1{font-size:23pt;line-height:1.15;margin:0 0 4pt}
h2{font-size:15pt;margin:13pt 0 5pt;border-bottom:2pt solid #111;break-after:avoid}h3{font-size:12pt;margin:12pt 0 3pt;break-after:avoid}
.new{break-before:page;margin-top:0}p{margin:5pt 0;orphans:3;widows:3}.lead{break-after:avoid}ul,ol{margin:5pt 0;padding-left:19pt}li{margin:2pt 0;break-inside:avoid}
table{width:100%;border-collapse:collapse;margin:6pt 0;font-size:9.4pt;line-height:1.27}.fixed{table-layout:fixed}.narrow{width:62%}thead{display:table-header-group}tr{break-inside:avoid}.keep{break-inside:avoid}
th,td{text-align:left;padding:3.1pt 6pt;border-bottom:.6pt solid #aaa;vertical-align:top}th{border-bottom:1.2pt solid #111;font-size:9pt;vertical-align:bottom}.c{text-align:center}
.eq{border:1.5pt solid #111;text-align:center;font-size:13pt;padding:7pt;margin:8pt 0;break-inside:avoid}
.ex{background:#f0f0f0;border-left:3pt solid #111;padding:4pt 10pt;margin:9pt 0;break-inside:avoid;font-size:10pt}.ex p{margin:4pt 0}"""


def inline(text):
    text = html.escape(text, quote=False).replace("'", '’')
    text = re.sub(r'"([^"]*)"', r'“\1”', text)
    text = re.sub(r'\[(.+?)\]\(.+?\)', r'\1', text)
    text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
    text = re.sub(r'\*(.+?)\*', r'<i>\1</i>', text)
    text = re.sub(r'(\d) (⚡)', '\\1\u00a0\\2', text)
    text = re.sub(r'(?<=\s|“)-(?=\d|⚡|→)', '−', text)
    return re.sub(r'(?<=\w) (?=−\d|⚡)', '\u00a0', text)


def table(lines):
    cells = [[c.strip() for c in line.strip()[1:-1].split('|')] for line in lines]
    head, body = cells[0], cells[2:]
    row = lambda tag, cs: '<tr>' + ''.join(f'<{tag}{" class=c" if h in CENTER else ""}>{inline(c)}</{tag}>' for h, c in zip(head, cs)) + '</tr>'
    widths = WIDTHS.get(head[0])
    kinds = ' '.join(k for k, on in (('fixed', widths), ('narrow', head[0] in NARROW), ('keep', True)) if on)
    cols = '<colgroup>' + ''.join(f'<col style="width:{w}%">' for w in widths) + '</colgroup>' if widths else ''
    return f'<table class="{kinds}">{cols}<thead>{row("th", head)}</thead><tbody>{"".join(row("td", r) for r in body)}</tbody></table>'


def build():
    source = (ROOT / f'{NAME}.md').read_text(encoding='utf-8').replace('\r\n', '\n')
    body, note = source.split('\n---\n')  # the prototype note is for the makers, not the players
    assert note.rstrip().endswith('This rulebook covers the full marathon only.')
    parts = re.split(r'\n\s*\n', body.strip()) + ['This rulebook covers the full marathon only.']
    out = []
    for i, block in enumerate(parts):
        lines = block.split('\n')
        first = lines[0]
        if m := re.match(r'(#+) (.+)', first):
            level = len(m[1])
            out.append(f'<h{level}{" class=new" if m[2] in NEW_PAGE else ""}>{inline(m[2])}</h{level}>')
        elif first.startswith('|'):
            out.append(table(lines))
        elif first.startswith('>'):
            inner = [p for p in '\n'.join(re.sub(r'^> ?', '', line) for line in lines).split('\n\n') if p.strip()]
            out.append(f'<div class="{"eq" if len(inner) == 1 else "ex"}">' + (inline(inner[0]) if len(inner) == 1 else ''.join(f'<p>{inline(p)}</p>' for p in inner)) + '</div>')
        elif re.match(r'- |\d+\. ', first):
            tag = 'ul' if first.startswith('- ') else 'ol'
            out.append(f'<{tag}>' + ''.join(f'<li>{inline(re.sub(r"^(- |[0-9]+[.] )", "", line))}</li>' for line in lines) + f'</{tag}>')
        else:
            assert len(lines) == 1, block
            lead = i + 1 < len(parts) and re.match(r'\||- |1\. ', parts[i + 1])
            out.append(f'<p{" class=lead" if lead else ""}>{inline(block)}</p>')
    return f'<!doctype html><html lang="en"><meta charset="utf-8"><title>Downtown Run Game: Rulebook</title><style>{CSS}</style>{"".join(out)}</html>'


if __name__ == '__main__':
    path = ROOT / f'{NAME}.html'
    path.write_text(build(), encoding='utf-8')
    path.with_suffix('.pdf').unlink(missing_ok=True)  # fails if it is open elsewhere
    subprocess.run([CHROME, '--headless', '--disable-gpu', '--no-pdf-header-footer',
                    f"--print-to-pdf={ROOT / f'{NAME}.pdf'}", path.as_uri()], check=True, capture_output=True)
