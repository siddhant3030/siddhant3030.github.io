#!/usr/bin/env python3
"""Builds index.html from template.html and posts.json. Run: python3 build.py"""
import json, html
from itertools import groupby
from pathlib import Path

HERE = Path(__file__).parent
esc = html.escape
MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
TOPICS = {'ai': 'AI agents', 'data': 'Data engineering', 'backend': 'Backend', 'field': 'Field notes', 'personal': 'Personal'}

# id of the section it opens, name, date, position on the wide map, line, label side
STATIONS = [
    ('backend', 'Aplomb Tech', '2019', 60, 350, 'backend', 'below'),
    ('backend', 'Functionary Labs', '2020', 235, 350, 'backend', 'below'),
    ('backend', 'Zuppler', '2021', 355, 350, 'backend', 'below'),
    ('backend', 'Glific', '2022', 460, 350, 'change', 'below'),
    ('data', 'First connector', '2022', 655, 230, 'data', 'below'),
    ('data', 'Team lead', '2022', 758, 230, 'data', 'below'),
    ('data', 'Technical advisor', '2025', 870, 230, 'change', 'below'),
    ('ai', 'Chat with Data', '2026', 1010, 110, 'ai', 'above'),
    ('ai', 'Sangam', '2026', 1115, 110, 'ai', 'above'),
]

def dot(x, y, line):
    r = 13 if line == 'change' else 9
    return f'<circle class="stop {line}" cx="{x}" cy="{y}" r="{r}"/>'

def label(x, y, name, when, anchor):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}"><tspan class="n">{esc(name)}</tspan><tspan class="w" x="{x}" dy="20">{when}</tspan></text>'

def wide():
    route = 'M60 350H460L580 230H870L990 110H1115'
    o = ['<svg class="map wide" viewBox="46 30 1204 380" role="group" aria-label="Career map: backend, then data engineering, then AI agents">',
         '<path class="plan" d="M60 110H1235"/>',
         '<path class="l-backend" d="M60 350H460"/><path class="l-data" d="M460 350L580 230H870"/><path class="l-ai" d="M870 230L990 110H1115"/>',
         f'<circle class="train" r="5"><animateMotion dur="16s" repeatCount="indefinite" path="{route}"/></circle>',
         '<text class="line" x="50" y="318">Backend</text><text class="line" x="592" y="198">Data engineering</text><text class="line" x="996" y="152">AI agents</text>',
         '<circle class="stop plan-stop" cx="60" cy="110" r="9"/>' + label(50, 60, 'Astrophysics', 'the first plan', 'start'),
         '<circle class="stop plan-stop" cx="1235" cy="110" r="9"/>' + label(1245, 60, 'AI research', 'next', 'end')]
    for sec, name, when, x, y, line, side in STATIONS:
        first = x == 60
        o.append(f'<a href="#{sec}">{dot(x, y, line)}{label(50 if first else x, y + 38 if side == "below" else y - 50, name, when, "start" if first else "middle")}</a>')
    return ''.join(o) + '</svg>'

def tall():
    X = {'backend': 28, 'data': 78, 'ai': 128}
    ys = [130 + i * 62 for i in range(len(STATIONS))]
    end = ys[-1] + 70
    o = [f'<svg class="map tall" viewBox="0 0 360 {end + 36}" role="group" aria-label="Career map: backend, then data engineering, then AI agents">',
         f'<path class="plan" d="M128 40V{end}"/>',
         f'<path class="l-backend" d="M28 {ys[0]}V{ys[3]}"/><path class="l-data" d="M28 {ys[3]}L78 {ys[3]+50}V{ys[6]}"/><path class="l-ai" d="M78 {ys[6]}L128 {ys[6]+50}V{ys[8]}"/>',
         '<circle class="stop plan-stop" cx="128" cy="40" r="9"/>' + label(160, 38, 'Astrophysics', 'the first plan', 'start'),
         f'<circle class="stop plan-stop" cx="128" cy="{end}" r="9"/>' + label(160, end - 2, 'AI research', 'next', 'start')]
    for (sec, name, when, _, _, line, _), y, i in zip(STATIONS, ys, range(9)):
        x = X['backend'] if i < 4 else X['data'] if i < 7 else X['ai']
        o.append(f'<a href="#{sec}">{dot(x, y, line)}{label(160, y - 2, name, when, "start")}</a>')
    return ''.join(o) + '</svg>'

def posts():
    items = sorted(json.loads((HERE / 'posts.json').read_text()), key=lambda p: p['date'], reverse=True)
    o = []
    for year, group in groupby(items, key=lambda p: p['date'][:4]):
        group = list(group)
        rows = ''
        for p in group:
            (src, url), *also = p['links']
            extra = ''.join(f' and <a href="{esc(u)}">{esc(s)}</a>' for s, u in also)
            rows += (f'<li data-t="{p["topic"]}"><time datetime="{p["date"]}">{int(p["date"][8:])} {MONTHS[int(p["date"][5:7]) - 1]}</time>'
                     f'<div><a class="t" href="{esc(url)}">{esc(p["title"])}</a><small>{TOPICS[p["topic"]]}, on {esc(src)}{extra}</small></div></li>')
        o.append(f'<section class="year"><h3>{year}</h3><ul>{rows}</ul></section>')
    chips = '<button type="button" id="f-all" data-f="" aria-pressed="true">All ' + str(len(items)) + '</button>' + ''.join(
        f'<button type="button" id="f-{k}" data-f="{k}" aria-pressed="false">{v} {sum(p["topic"] == k for p in items)}</button>' for k, v in TOPICS.items())
    return ''.join(o), chips, str(len(items))

if __name__ == '__main__':
    page = (HERE / 'template.html').read_text()
    rows, chips, n = posts()
    for key, val in {'MAP': wide() + tall(), 'POSTS': rows, 'CHIPS': chips, 'COUNT': n}.items():
        assert '{{' + key + '}}' in page, key
        page = page.replace('{{' + key + '}}', val)
    (HERE / 'index.html').write_text(page)
    print(f'index.html built with {n} posts')
