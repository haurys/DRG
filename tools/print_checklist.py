"""Lay out DRG-Playtest-Checklist.md (exported from the shared checklist) as a 6-page printable PDF (needs Chrome).

python tools/print_checklist.py
Pages 1-4 are for the observer, one set per game. Pages 5-6 are one player's feedback form, front and back.
"""
import html
import re
import subprocess
from pathlib import Path

from card_list import CHROME, ROOT

NAME = 'DRG-Playtest-Checklist'
WIDTHS = {'Item': (42, 58), 'Place': (7, 23, 11, 11, 11, 13, 11, 13), 'Seen': (7, 23, 38, 32),
          'Round': (8, 18, 32, 30, 12), 'Statement': (68, 32)}
# Print order: the rules log shares a page with the Pace log, so the checklist gets two facing pages.
ORDER = ['How to use this form', 'Game record', 'PACE', 'Rules questions and confusing cards', 'Observer checklist', 'Player feedback form']
NEW_PAGE = {'PACE', 'Observer checklist', 'Player feedback form'}
CSS = """@page{size:letter;margin:.5in .5in .6in;@bottom-center{content:"Downtown Run Game playtest · page " counter(page) " of " counter(pages);font:8pt 'Segoe UI',sans-serif;color:#444}}
*{box-sizing:border-box}body{font:10pt/1.35 'Segoe UI','Segoe UI Symbol',sans-serif;color:#111;margin:0}h1{font-size:19pt;margin:0 0 6pt}
h2{font-size:14pt;margin:14pt 0 5pt;border-bottom:2pt solid #111;break-after:avoid}.new{break-before:page}.new h2:first-child{margin-top:0}
h3{font-size:11pt;margin:11pt 0 3pt;break-after:avoid}p{margin:5pt 0}ol{margin:5pt 0;padding-left:18pt}li{margin:2pt 0}
table{width:100%;border-collapse:collapse;table-layout:fixed;margin:5pt 0}thead{display:table-header-group}tr{break-inside:avoid}
th,td{border:.6pt solid #888;padding:3pt 5pt;text-align:left;vertical-align:middle}th{background:#eee;font-size:8.5pt;line-height:1.2}
.Item td{height:27pt}.Place td{height:25pt}.Round td{height:25pt}.Seen td{height:28pt;font-size:9pt;line-height:1.2;padding:1.5pt 5pt}.Seen td:first-child{text-align:center;font-size:14pt}
.Seen td:nth-child(2){font-weight:600}.Statement td{height:30pt}.Statement td:last-child,.Statement th:last-child{text-align:center;white-space:nowrap}.Statement td:last-child{font-size:11pt;word-spacing:7pt}
.line{display:inline-block;border-bottom:.7pt solid #111;height:11pt}.write{margin:0;padding:0;list-style:none}.write div{border-bottom:.7pt solid #888;height:25pt}.write li{margin:0 0 13pt;break-inside:avoid}"""


def inline(text):
    text = html.escape(text, quote=False).replace('\\_', '_')
    text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
    return re.sub(r'_{4,}', lambda m: f'<span class="line" style="width:{min(330, len(m[0]) * 6)}pt"></span>', text)


def table(rows):
    cells = [[c.strip() for c in re.split(r'(?<!\\)\|', r.strip()[1:-1])] for r in rows]
    head, body = cells[0], cells[2:]
    row = lambda tag, cs: '<tr>' + ''.join(f'<{tag}>{inline(c)}</{tag}>' for c in cs) + '</tr>'
    return (f'<table class="{head[0]}"><colgroup>' + ''.join(f'<col style="width:{w}%">' for w in WIDTHS[head[0]])
            + f'</colgroup><thead>{row("th", head)}</thead><tbody>{"".join(row("td", r) for r in body)}</tbody></table>')


def blocks(text):
    out = []
    for block in re.split(r'\n\s*\n', text.strip()):
        lines = block.split('\n')
        if lines[0].startswith('|'):
            out.append(table(lines))
        elif lines[0].startswith('### '):
            # The second checklist page starts here.
            new = ' class="new"' if lines[0] == '### Conditions and cards' else ''
            out.append(f'<h3{new}>{inline(lines[0][4:])}</h3>')
        elif re.match(r'\d+\. ', lines[0]):
            out.append('<ol>' + ''.join(f'<li>{inline(line.split(". ", 1)[1])}</li>' for line in lines) + '</ol>')
        else:
            out.append(f'<p>{inline(" ".join(lines))}</p>')
    return ''.join(out)


def build():
    source = (ROOT / f'{NAME}.md').read_text(encoding='utf-8')
    title = re.match(r'# (.+)', source)[1]
    sections = dict(re.findall(r'^## (.+?)\n(.*?)(?=^## |\Z)', source, re.S | re.M))
    record, pace = sections['Game record'].split('**Finish and Pace log.**')
    sections.update({'Game record': record, 'PACE': pace})
    assert set(sections) == set(ORDER), set(sections) ^ set(ORDER)
    page = ''
    for name in ORDER:
        text, extra = sections[name], ''
        if name == 'Player feedback form':
            text, more = text.split('**Tell us more**')
            questions = re.findall(r'^\d+\. (.+)', more, re.M)
            assert len(questions) == 6
            extra = ('<div class="new"><h2>Tell us more</h2><ol class="write">'
                     + ''.join(f'<li><b>{i}. {inline(q)}</b><div></div><div></div><div></div></li>' for i, q in enumerate(questions, 1)) + '</ol></div>')
        heading = 'Finish and Pace log' if name == 'PACE' else name
        page += f'<section{" class=new" if name in NEW_PAGE else ""}><h2>{heading}</h2>{blocks(text)}</section>{extra}'
    return f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{title}</title><style>{CSS}</style><h1>{title}</h1>{page}</html>'


if __name__ == '__main__':
    path = ROOT / f'{NAME}.html'
    path.write_text(build(), encoding='utf-8')
    path.with_suffix('.pdf').unlink(missing_ok=True)  # fails if it is open elsewhere
    subprocess.run([CHROME, '--headless', '--disable-gpu', '--no-pdf-header-footer',
                    f"--print-to-pdf={ROOT / f'{NAME}.pdf'}", path.as_uri()], check=True, capture_output=True)
