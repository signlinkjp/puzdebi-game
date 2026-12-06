#!/usr/bin/env python3
"""Rebuild Puzdebi/www/index.html with the No.011 3D bingo stage.

The built index.html is committed; run this only when editingtools/bingo3d.js.
The script refuses to run twice on an already-built file (git checkout it first).

- inlines three.js r147 UMD (MIT) so the page stays a single offline HTML
- adds the PB3D module and its CSS
- adds the one-line sync hook inside renderSide()
Idempotent: refuses to run twice on an already-built file.
"""
import sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
HTML = ROOT / 'Puzdebi/www/index.html'
TOOLS = ROOT / 'tools'

css = """<style id="pb3d-stage">
/* No.011: 3D bingo stage (Three.js, inlined). 2D puzzle, HUD, buttons and home are untouched. */
body.pb3d-on .side{position:relative}
.pb3d-canvas{position:absolute;display:none;pointer-events:none;z-index:3}
body.pb3d-on .pb3d-canvas{display:block}
body.pb3d-on #card{background:none!important;border-color:transparent!important;box-shadow:none!important}
body.pb3d-on #card .number{background:none!important;border-color:transparent!important;box-shadow:none!important;color:transparent!important;outline:none!important;text-shadow:none!important}
body.pb3d-on #card .cardhead{color:transparent!important;text-shadow:none!important}
body.pb3d-on #ball{background:none!important;box-shadow:none!important;border-color:transparent!important;animation:none!important}
body.pb3d-on #ball span{background:none!important;color:transparent!important;box-shadow:none!important}
body.pb3d-on #ball b,body.pb3d-on #ball small{color:transparent!important}
</style></head>"""

hook_old = "if(s.stage!=='active')$('drawstatus').textContent=T(s.stage==='over'?'GAME OVER':'スタート待ち')}"
hook_new = "if(s.stage!=='active')$('drawstatus').textContent=T(s.stage==='over'?'GAME OVER':'スタート待ち');try{if(window.PB3D)window.PB3D.sync(s);else window.__pb3dLast=s}catch(e){}}"


def main():
    html = HTML.read_text(encoding='utf-8')
    if 'id="pb3d-stage"' in html:
        sys.exit('already built')
    three = (TOOLS / 'three147.min.js').read_text(encoding='utf-8')
    mod = (TOOLS / 'bingo3d.js').read_text(encoding='utf-8')
    assert hook_old in html, 'renderSide hook anchor missing'

    html = html.replace('</head>', css, 1)
    html = html.replace(hook_old, hook_new, 1)
    block = ('<script id="three-r147">\n' + three + '\n</script>\n'
             '<script id="bingo3d">\n' + mod + '\n</script>\n')
    assert html.rstrip().endswith('</body></html>'), html[-80:]
    html = html.replace('</body></html>', block + '</body></html>', 1)
    HTML.write_text(html, encoding='utf-8')
    print('built', HTML, len(html))


if __name__ == '__main__':
    main()
