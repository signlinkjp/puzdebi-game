#!/usr/bin/env python3
"""No.011 3D BINGO stage — browser acceptance test (Chromium, HTTP and file://).

What it checks
  1. Loads the built single-file game with zero console errors, page errors and
     failed requests, over HTTP and over file:// (the WKWebView delivery form).
  2. PB3D (the Three.js stage) initialises from local assets only, body.pb3d-on
     is set, and the two 3D canvases sit exactly over the bingo card and the draw
     ball without ever overlapping the 2D puzzle board (portrait 320/375/390/430
     and landscape 844x390).
  3. The original 2D card markup stays in the DOM for screen readers, but paints
     nothing (transparent text/background) once the 3D stage takes over.
  4. The 3D canvases really draw (pixel comparison against the 2D card).
  5. A demo copy (window.TEST exposed, never shipped) forces a draw, chips and a
     completed line: chips pop, the line turns gold, the drawn ball shows G-xx.
  6. WebGL unavailable -> the stage stays off and the original 2D card/ball stay
     visible and playable.
  7. After GAME OVER the render loop stops on its own.

Run (Playwright + Chromium required):
    python3 tests/browser-3d.py

Exit code 0 = all checks passed.
"""
import functools
import http.server
import io
import json
import os
import pathlib
import socketserver
import sys
import tempfile
import threading

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[1]
WWW = ROOT / 'Puzdebi/www'

VIEWPORTS = [
    (320, 568, 'iPhone SE 1st'),
    (375, 667, 'iPhone SE 2/3'),
    (390, 844, 'iPhone 14/15'),
    (430, 932, 'iPhone 15 Pro Max'),
    (844, 390, 'landscape'),
]

fails = []
passes = []


def ok(cond, label):
    (passes if cond else fails).append(label)
    print(('  ok   ' if cond else '  FAIL ') + label)
    return cond


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve(directory):
    handler = functools.partial(Quiet, directory=str(directory))
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(('127.0.0.1', 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f'http://127.0.0.1:{srv.server_address[1]}/index.html'


def watch(page):
    errs = []
    page.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    page.on('console', lambda m: errs.append('console.' + m.type + ': ' + m.text) if m.type == 'error' else None)
    page.on('requestfailed', lambda r: errs.append('requestfailed: ' + r.url))
    return errs


def img_colors(png_bytes):
    img = Image.open(io.BytesIO(png_bytes)).convert('RGB')
    w, h = img.size
    px = img.load()
    return len({px[x, y] for y in range(0, h, 3) for x in range(0, w, 3)})


def canvas_stats(page):
    return page.evaluate("""() => {
        const b = document.querySelector('.pb3d-board'), l = document.querySelector('.pb3d-ball');
        const r = e => { const x = e.getBoundingClientRect(); return [x.x, x.y, x.width, x.height]; };
        const card = document.getElementById('card'), ball = document.getElementById('ball');
        const puzzle = document.querySelector('.puzzle');
        const cell = card.querySelector('.number');
        const cs = getComputedStyle(cell);
        return {
            canvases: document.querySelectorAll('.pb3d-canvas').length,
            on: document.body.classList.contains('pb3d-on'),
            board: b ? r(b) : null, ball: l ? r(l) : null,
            card: r(card), ballEl: r(ball), puzzle: r(puzzle),
            cardText: [...card.querySelectorAll('.number')].map(e => e.textContent).join(','),
            numberColor: cs.color, numberBg: cs.backgroundColor,
            ballColor: getComputedStyle(ball).backgroundColor,
            stats: window.PB3D ? PB3D.stats() : null,
            error: window.__pb3dError || null
        };
    }""")


def intersect(a, b):
    return not (a[0] + a[2] <= b[0] or b[0] + b[2] <= a[0] or a[1] + a[3] <= b[1] or b[1] + b[3] <= a[1])


def near(a, b, tol=3):
    return abs(a[0] - b[0]) <= tol and abs(a[1] - b[1]) <= tol and abs(a[2] - b[2]) <= tol and abs(a[3] - b[3]) <= tol


def check_layout(page, label):
    s = canvas_stats(page)
    ok(s['canvases'] == 2 and s['on'], f'{label}: 3D stage active with 2 canvases')
    ok(s['error'] is None, f'{label}: no init error')
    ok(s['stats'] and s['stats']['ready'], f'{label}: PB3D ready')
    ok(near(s['board'], s['card'], 4), f'{label}: board canvas covers #card {s["board"]} vs {s["card"]}')
    ok(near(s['ball'], s['ballEl'], 4), f'{label}: ball canvas covers #ball {s["ball"]} vs {s["ballEl"]}')
    ok(not intersect(s['board'], s['puzzle']), f'{label}: board canvas never overlaps the puzzle')
    ok(not intersect(s['ball'], s['puzzle']), f'{label}: ball canvas never overlaps the puzzle')
    ok(s['board'][3] > 100 and s['board'][2] > 100, f'{label}: board has usable size {s["board"]}')
    ok(len(s['cardText'].split(',')) == 25 and s['cardText'].count('FREE') == 1, f'{label}: 2D card markup intact for screen readers')
    ok(s['numberColor'].startswith('rgba(0, 0, 0, 0') or s['numberColor'] == 'transparent', f'{label}: 2D numbers paint nothing ({s["numberColor"]})')
    ok(len(s['stats']['cells']) == 25 and all(c[0] is not None for c in s['stats']['cells']), f'{label}: 25 3D cells with numbers')
    return s


def run_url(browser, url, tag):
    print(f'[{tag}] {url}')
    for w, h, name in VIEWPORTS:
        page = browser.new_page(viewport={'width': w, 'height': h}, device_scale_factor=2,
                                is_mobile=True, has_touch=True)
        errs = watch(page)
        page.goto(url)
        page.wait_for_timeout(900)
        label = f'{tag} {name}'
        s = check_layout(page, label)
        page.evaluate("document.getElementById('startRun').click()")
        page.wait_for_timeout(1100)
        shot_3d = page.locator('#card').screenshot()
        page.evaluate("document.body.classList.remove('pb3d-on')")
        page.wait_for_timeout(200)
        shot_2d = page.locator('#card').screenshot()
        page.evaluate("document.body.classList.add('pb3d-on')")
        ok(img_colors(shot_3d) > 20 and shot_3d != shot_2d, f'{label}: 3D canvas paints different pixels than the 2D card')
        st = page.evaluate("PB3D.stats()")
        ok(st['stage'] == 'active' and st['running'], f'{label}: render loop runs while playing')
        ok(len(errs) == 0, f'{label}: console/page errors 0' + ('' if not errs else ' -> ' + str(errs[:4])))
        page.close()


def demo_html():
    src = (WWW / 'index.html').read_text(encoding='utf-8')
    export = ("window.TEST={get s(){return s},set s(v){s=v;shown=v.board.slice();buildBoard();render()},"
              "startRun,finishDraw,pump,render,renderSide,endRun,resetCard,cardHoles,celebrate,"
              "syncClock,selectGameMode,goHome,save,get homeView(){return homeView}};})();")
    anchor = '})();</script><script id="three-r147">'
    if anchor not in src:
        raise SystemExit('demo anchor missing')
    demo = src.replace(anchor, export + '</script><script id="three-r147">', 1)
    driver = """
<script>
window.DEMO={
  start(){ TEST.startRun(); },
  draw(n){ const t=TEST; t.s.credit=5; t.s.pending={n:n,remaining:1,due:null}; t.finishDraw(); },
  mark(ns){ for(const n of ns) if(!TEST.s.drawn.includes(n)) TEST.s.drawn.push(n); TEST.renderSide(); }
};
</script>
"""
    return demo.replace('</body></html>', driver + '</body></html>', 1)


def run_states(browser):
    print('[demo state checks]')
    tmp = pathlib.Path(tempfile.mkdtemp(prefix='puzdebi-3d-'))
    (tmp / 'index.html').write_text(demo_html(), encoding='utf-8')
    srv, url = serve(tmp)
    page = browser.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
    errs = watch(page)
    page.goto(url)
    page.wait_for_timeout(700)
    page.evaluate('DEMO.start()')
    page.wait_for_timeout(900)
    before = page.locator('#card').screenshot()
    first = page.evaluate("TEST.s.card.filter(n => n !== 0).slice(0, 9)")
    page.evaluate('(ns) => DEMO.mark(ns)', first)
    page.wait_for_timeout(900)
    st = page.evaluate('PB3D.stats()')
    ok(sum(1 for c in st['cells'] if c[1] == 1) == 10, f'9 chips + FREE are placed ({sum(1 for c in st["cells"] if c[1] == 1)})')
    ok(any(c[4] == 1 for c in st['cells']), 'reach cell highlighted while a line waits for one number')
    after = page.locator('#card').screenshot()
    ok(after != before, 'chip placement repaints the stage')

    # the first row is already complete (gold); now force a fresh draw so the ball drops
    nums = page.evaluate("""() => {
        const t = TEST;
        return t.s.card.find(n => n !== 0 && !t.s.drawn.includes(n)) || null;
    }""")
    ok(nums is not None, 'a number is still available to draw')
    if nums:
        page.evaluate('(n) => DEMO.draw(n)', nums)
    page.wait_for_timeout(1200)
    st = page.evaluate('PB3D.stats()')
    ok(any(c[2] == 1 for c in st['cells']), 'completed line turns its cells gold')
    ok(st['ball'] in ('spin', 'fall', 'rest'), f'drawn ball animates ({st["ball"]})')
    ball_shot = page.locator('#ball').screenshot()
    ok(img_colors(ball_shot) > 12, 'draw ball renders a 3D ball with its label')
    ok(len(errs) == 0, 'demo: console/page errors 0' + ('' if not errs else ' -> ' + str(errs[:4])))

    # loop stops after the run ends
    page.evaluate("TEST.endRun('quit')")
    page.wait_for_timeout(3600)
    st = page.evaluate('PB3D.stats()')
    ok(st['running'] is False, 'render loop stops after GAME OVER')

    # WebGL unavailable -> 2D fallback
    page2 = browser.new_page(viewport={'width': 390, 'height': 844})
    errs2 = watch(page2)
    page2.add_init_script("HTMLCanvasElement.prototype.getContext = function () { return null; };")
    page2.goto(url)
    page2.wait_for_timeout(800)
    s = page2.evaluate("""() => {
        const cell = document.querySelector('#card .number');
        return {on: document.body.classList.contains('pb3d-on'),
                canvases: document.querySelectorAll('.pb3d-canvas').length,
                color: getComputedStyle(cell).color,
                ready: !!(window.PB3D && PB3D.ready())};
    }""")
    ok(not s['on'] and s['canvases'] == 0 and not s['ready'], 'no WebGL: stage stays off')
    ok('rgba(0, 0, 0, 0)' not in s['color'] and s['color'] != 'transparent', f'no WebGL: original 2D card still visible ({s["color"]})')
    ok(len(errs2) == 0, 'no WebGL: no console/page errors')
    page2.close()
    page.close()
    srv.shutdown()


def main():
    srv, http_url = serve(WWW)
    with sync_playwright() as p:
        browser = p.chromium.launch(args=['--no-sandbox', '--enable-unsafe-swiftshader'])
        run_url(browser, http_url, 'http')
        srv.shutdown()
        run_url(browser, 'file://' + str(WWW / 'index.html'), 'file')
        run_states(browser)
        browser.close()
    print(f'\n{len(passes)} passed, {len(fails)} failed')
    if fails:
        print('\n'.join('FAILED: ' + f for f in fails))
        sys.exit(1)


if __name__ == '__main__':
    os.environ.setdefault('PYTHONUNBUFFERED', '1')
    main()
