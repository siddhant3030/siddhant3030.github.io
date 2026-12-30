#!/usr/bin/env python3
"""Builds index.html from template.html and posts.json. Run: python3 build.py"""
import json, html
from itertools import groupby
from math import sin
from pathlib import Path

HERE = Path(__file__).parent
esc = html.escape
MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
TOPICS = {'ai': 'AI agents', 'data': 'Data engineering', 'backend': 'Backend', 'field': 'Field notes', 'personal': 'Personal'}

def rows(items):
    o, i = [], 0
    for year, group in groupby(items, key=lambda p: p['date'][:4]):
        li = ''
        for p in group:
            (src, url), *also = p['links']
            extra = ''.join(f' and <a href="{esc(u)}">{esc(s)}</a>' for s, u in also)
            li += (f'<li class="{p["topic"]}" data-t="{p["topic"]}" data-i="{i}"><time datetime="{p["date"]}">{int(p["date"][8:])} {MONTHS[int(p["date"][5:7]) - 1]}</time>'
                   f'<div><a class="t" href="{esc(url)}">{esc(p["title"])}</a><small>{TOPICS[p["topic"]]}, on {esc(src)}{extra}</small></div></li>')
            i += 1
        o.append(f'<section class="year"><h3>{year}</h3><ul>{li}</ul></section>')
    return ''.join(o)

def beads(items):
    """One thread per topic, one bead per post, oldest on the left."""
    left, right, top, gap = 150, 1262, 34, 56
    step = (right - left) / (len(items) - 1)
    line = lambda row, x: top + row * gap + 9 * sin(x / 95 + row * 1.7)
    o = ['<svg class="beads" viewBox="0 0 1280 312" role="group" aria-label="Posts by topic, oldest to newest">']
    for r, (k, name) in enumerate(TOPICS.items()):
        pts = ' '.join(f'{x},{line(r, x):.1f}' for x in range(left - 14, right + 15, 6))
        o.append(f'<g class="{k}"><path d="M{pts.replace(" ", "L")}" style="stroke:var(--t)"/><text x="0" y="{line(r, left - 14) + 5:.0f}">{name}</text></g>')
    seen = None
    for n, (i, p) in enumerate(reversed(list(enumerate(items)))):
        x, year = left + n * step, p['date'][:4]
        if year != seen:
            seen = year
            if year != '2019':
                o.append(f'<text x="{x:.0f}" y="308" text-anchor="middle">{year}</text>')
        y = line(list(TOPICS).index(p['topic']), x)
        o.append(f'<a class="bead {p["topic"]}" data-i="{i}" href="{esc(p["links"][0][1])}" aria-label="{esc(p["title"])}, {year}"><circle class="hit" cx="{x:.1f}" cy="{y:.1f}" r="13"/><circle class="dot" cx="{x:.1f}" cy="{y:.1f}" r="5.5" style="fill:var(--t)"/></a>')
    return ''.join(o) + '</svg>'

if __name__ == '__main__':
    items = sorted(json.loads((HERE / 'posts.json').read_text()), key=lambda p: p['date'], reverse=True)
    page = (HERE / 'template.html').read_text()
    chips = '<button type="button" id="f-all" data-f="" aria-pressed="true">All</button>' + ''.join(
        f'<button type="button" id="f-{k}" data-f="{k}" aria-pressed="false">{v}</button>' for k, v in TOPICS.items())
    parts = {'POSTS': rows(items), 'CHIPS': chips, 'COUNT': str(len(items)), 'BEADS': beads(items),
             'LATEST': f'<a href="{esc(items[0]["links"][0][1])}">{esc(items[0]["title"])}</a>'}
    for key, val in parts.items():
        assert '{{' + key + '}}' in page, key
        page = page.replace('{{' + key + '}}', val)
    (HERE / 'index.html').write_text(page)
    print(f'index.html built with {len(items)} posts')
