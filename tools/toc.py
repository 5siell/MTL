"""Single source of truth for the guide's table of contents.

Edit CATEGORIES, then run:  python3 tools/toc.py
It rewrites the table of contents on index.html and the "Jump to Chapter"
dropdown on every page, so the two always match.
"""
import glob, html, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Chapters that were never written are left out; their files are still in the repo.
CATEGORIES = [
    ("General Information", [
        ("00Abstract.html", "Abstract"),
        ("01Introduction.html", "Introduction"),
        ("02UsefulLinks.html", "Useful Links"),
        ("03GeneralThings.html", "General Things regarding the MTL"),
        ("04MoveOrder.html", "Move Order"),
        ("04PickingPhase.html", "Picking Phase"),
        ("04TurnPhases.html", "Turn Phases"),
        ("05GeneralGameplay.html", "General Gameplay"),
        ("06Rounding.html", "Rounding"),
        ("07CardSettings.html", "Card Settings"),
        ("08SpecificTricks.html", "Specific Tricks"),
    ]),
    ("Weighted Random", [
        ("09WRIntroduction.html", "WR Introduction"),
        ("10WRKillRates.html", "WR Kill Rates"),
        ("11Belarus.html", "Belarus"),
        ("15StratME.html", "Strat ME"),
        ("20PangeaUltima.html", "Pangea Ultima"),
    ]),
    ("Local Deployment", [
        ("54_SuccessionWars.html", "Succession Wars"),
    ]),
    ("Vanilla - 3 armies per initial territory - 3 income", [
        ("88__Australia.html", "Australia"),
    ]),
    ("Vanilla - 2 armies per initial territory", [
        ("90__SlowBurn.html", "Slow Burn"),
    ]),
]

# Old URLs kept only as redirects to their new pages (not listed in the TOC)
REDIRECTS = {"04MoveOrderandPickingPhase.html"}

e = lambda s: html.escape(s, quote=False)
attr = lambda s: html.escape(s, quote=True)


def toc_html():
    out = ['        <h2>Table of Contents</h2>', '        <div class="toc">']
    for cat, pages in CATEGORIES:
        out.append('            <div class="toc-group">')
        out.append(f'                <h3>{e(cat)}</h3>')
        out.append('                <ul>')
        for href, label in pages:
            out.append(f'                    <li><a href="{attr(href)}">{e(label)}</a></li>')
        out.append('                </ul>')
        out.append('            </div>')
    out.append('        </div>')
    return '\n'.join(out) + '\n'


def select_html():
    out = ["<select onchange='if(this.value) window.location.href=this.value'>",
           "            <option value=''>-- Jump to Chapter --</option>"]
    for cat, pages in CATEGORIES:
        out.append(f'            <optgroup label="{attr(cat)}">')
        for href, label in pages:
            out.append(f'                <option value="{attr(href)}">{e(label)}</option>')
        out.append('            </optgroup>')
    out.append('        </select>')
    return '\n'.join(out)


def rw(path, fn):
    raw = open(path, 'rb').read()
    bom = raw.startswith(b'\xef\xbb\xbf')
    s = raw.decode('utf-8-sig')
    n = fn(s)
    if n != s:
        open(path, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + n.encode('utf-8'))


def main():
    os.chdir(ROOT)
    listed = [h for _, ps in CATEGORIES for h, _ in ps]
    missing = [h for h in listed if not os.path.exists(h)]
    unlisted = sorted(set(glob.glob('*.html')) - set(listed) - {'index.html'} - REDIRECTS)
    if missing: raise SystemExit(f'Listed but missing: {missing}')
    if unlisted: print('Note - pages not in the table of contents:', unlisted)

    rw('index.html', lambda s: re.sub(
        r'[ \t]*<h2>Table of Contents</h2>.*?(?=\s*</main>)', lambda _: toc_html().rstrip('\n'), s, flags=re.S))
    sel = select_html()
    for p in set(glob.glob('*.html')) - REDIRECTS:
        rw(p, lambda s: re.sub(r'<select\b.*?</select>', lambda _: sel, s, count=1, flags=re.S))
    print(f'Updated index and dropdowns: {len(CATEGORIES)} categories, {len(listed)} pages.')


if __name__ == '__main__':
    main()
