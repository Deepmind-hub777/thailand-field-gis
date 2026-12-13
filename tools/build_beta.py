"""Promote the review layout to the public beta labels without writing the live site."""
from pathlib import Path
import argparse
from build_review_v04 import render_review
from validate import ROOT, require


def beta():
    html = render_review()
    for old, new, n in (
        ('0.4 · 候选', 'v0.4 测试版', 2),
        ('0.4 · Candidate', 'v0.4 Beta', 2),
        ('<title>泰国宣教地理信息系统</title>', '<title>泰国宣教地理信息系统 · v0.4 测试版</title>', 1),
        ('document.title = $("title").textContent = tr("thailandMissionAtlas");',
         '$("title").textContent = tr("thailandMissionAtlas");\n  document.title = $("title").textContent + (en ? " · v0.4 Beta" : " · v0.4 测试版");', 1),
        ('· Wambacher · geoBoundaries 2017 ·',
         '· Wambacher · <a href="https://github.com/Deepmind-hub777/thailand-field-gis/blob/25af82b474f6dd4842a802c8b9e4c9ed034fd78f/data/geography/provinces.geojson" target="_blank" rel="noopener noreferrer">geoBoundaries 2017</a> ·', 1),
    ):
        require(html.count(old) == n, 'Unexpected release template')
        html = html.replace(old, new)
    return html


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    path = parser.parse_args().output
    require(path.resolve() != (ROOT / 'index.html').resolve(), 'Keep the tracked baseline intact')
    path.write_text(beta(), encoding='utf8')
