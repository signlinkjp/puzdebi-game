#!/usr/bin/env python3
"""No.011/No.013 3D BINGO stage — browser acceptance test (Chromium, HTTP and file://).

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
  5. (No.013) the card starts on the AUTO BINGO row and is bigger than the No.011
     board, the B/I/N/G/O header letters are large enough to read (measured ink),
     the carry note is a high-contrast badge, the puzzle letters are bigger, and the
     pop rounded font stack is in use — all offline.
  6. (No.013) vibration: tap / bingo / game over reach the native `haptic` handler
     when it exists, fall back to navigator.vibrate otherwise, stay silent when the
     settings toggle is off, and the toggle persists across a reload.
  7. A demo copy (window.TEST exposed, never shipped) forces a draw, chips and a
     completed line: chips pop, the line turns gold, the drawn ball shows G-xx.
  8. WebGL unavailable -> the stage stays off and the original 2D card/ball stay
     visible and playable.
  9. After GAME OVER the render loop stops on its own.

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


def luminance(rgb_css):
    """Relative luminance of an 'rgb(r, g, b)' string, 0..1."""
    nums = [int(float(x)) for x in rgb_css[rgb_css.find('(') + 1:rgb_css.find(')')].replace('%', '').split(',')[:3]]
    def ch(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(v) for v in nums)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def check_no013(page, label, w, h):
    """No.013 UI checks: bigger card, readable header letters and carry note, pop fonts."""
    d = page.evaluate("""() => {
        const r = e => { const b = e.getBoundingClientRect(); return [b.x, b.y, b.width, b.height]; };
        const q = s => document.querySelector(s);
        const tile = getComputedStyle(q('.tile'));
        const carry = getComputedStyle(q('#carryInfo'));
        return {
            card: r(q('#card')), sidehead: r(q('.sidehead')), puzzle: r(q('.puzzle')), side: r(q('.side')),
            ball: r(q('#ball')), drawbox: r(q('.drawbox')),
            tileFont: parseFloat(tile.fontSize), tileStroke: parseFloat(tile.webkitTextStrokeWidth||'0'),
            tileShadow: tile.textShadow, bodyFont: getComputedStyle(document.body).fontFamily,
            carryColor: carry.color, carryBg: carry.backgroundImage, carryRadius: carry.borderRadius,
            carryFont: parseFloat(carry.fontSize), carryText: q('#carryInfo').textContent,
            head: window.PB3D ? PB3D.headMetrics() : null
        };
    }""")
    head = d['head'] or {}
    ok(head.get('worldInk', 0) >= 0.15, f'{label}: header letter ink {head.get("worldInk")} board units (No.011 was 0.078)')
    ok(head.get('fontPx', 0) >= 160, f'{label}: header letter drawn at {head.get("fontPx")}px on the face texture')
    ok(head.get('radius', 0) >= 0.15, f'{label}: header ball radius {head.get("radius")} (was 0.122)')
    ok(head.get('worldFace', 0) >= 0.24, f'{label}: white ball face {head.get("worldFace")} wide for contrast')

    portrait = h > w
    card, sidehead, puzzle = d['card'], d['sidehead'], d['puzzle']
    min_w, min_h = (200, 190) if w >= 375 else (168, 165)
    if not portrait:
        min_w, min_h = 205, 170
    ok(card[2] >= min_w and card[3] >= min_h, f'{label}: 3D card enlarged {[round(card[2]), round(card[3])]} >= {min_w}x{min_h}')
    if portrait:
        ok(abs(card[1] - sidehead[1]) <= 10, f'{label}: card starts on the AUTO BINGO row (top gap used) y={round(card[1])} vs {round(sidehead[1])}')
    ok(not intersect(card, puzzle), f'{label}: enlarged card still never overlaps the puzzle')
    ok(d['ball'][2] >= 40, f'{label}: draw ball area {round(d["ball"][2])}px')

    ok(d['tileFont'] >= (26 if w >= 375 else 21) if portrait else 22, f'{label}: puzzle letter size {d["tileFont"]}px')
    ok(d['tileStroke'] >= 0.9 and 'rgba' in d['tileShadow'], f'{label}: puzzle letters keep the pop outline ({d["tileStroke"]}px stroke)')

    ok('Hiragino Maru Gothic ProN' in d['bodyFont'] and 'YuGothic' in d['bodyFont'], f'{label}: rounded pop font stack in use')

    lum = luminance(d['carryColor'])
    ok(lum <= 0.12, f'{label}: carry note text is dark (luminance {lum:.3f}) instead of pale yellow')
    ok('gradient' in d['carryBg'], f'{label}: carry note sits on a light badge background')
    ok(float(d['carryRadius'].split()[0].replace('px', '')) >= 10, f'{label}: carry note badge is rounded ({d["carryRadius"]})')
    ok(d['carryFont'] >= 11, f'{label}: carry note font {d["carryFont"]}px readable')
    ok(d['carryText'].strip() != '', f'{label}: carry note still reports progress ("{d["carryText"][:34]}")')

    # settings: vibration toggle exists, is on by default, and is translated
    page.evaluate("document.getElementById('readySettings').click()")
    page.wait_for_timeout(250)
    s = page.evaluate("""() => {
        const v = document.getElementById('vibrate');
        if (!v) return {missing: true};
        return {checked: v.checked, label: v.closest('label').innerText.replace(/\\s+/g, ' ').trim()};
    }""")
    ok(not s.get('missing') and s.get('checked') is True, f'{label}: settings has a Vibration toggle, on by default')
    ok('バイブ' in s.get('label', '') and '振動' in s.get('label', ''), f'{label}: vibration setting explains itself')
    page.evaluate("document.getElementById('closeSettings').click()")
    page.wait_for_timeout(250)
    return d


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
        check_no013(page, label, w, h)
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
              "syncClock,selectGameMode,goHome,save,playResult,Engine,clearLineFX,get homeView(){return homeView}};})();")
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


def run_haptics(browser):
    """No.013: the vibration setting, the native haptic bridge and the vibrate fallback."""
    print('[No.013 vibration checks]')
    tmp = pathlib.Path(tempfile.mkdtemp(prefix='puzdebi-hap-'))
    (tmp / 'index.html').write_text(demo_html(), encoding='utf-8')
    srv, url = serve(tmp)

    wk_stub = """
    window.__vk = []; window.__vib = [];
    Object.defineProperty(window, 'webkit', { configurable: true, value: {
        messageHandlers: { haptic: { postMessage: function (m) { window.__vk.push(m); } } } } });
    Object.defineProperty(navigator, 'vibrate', { configurable: true, value: function (p) {
        window.__vib.push(p); return true; } });
    """
    vib_only = """
    window.__vk = []; window.__vib = [];
    Object.defineProperty(window, 'webkit', { configurable: true, value: undefined });
    Object.defineProperty(navigator, 'vibrate', { configurable: true, value: function (p) {
        window.__vib.push(p); return true; } });
    """

    def tap_tile(pg):
        pg.locator('#board .tile').nth(0).tap()
        pg.wait_for_timeout(220)

    def force_bingo(pg):
        """Complete the first card row and draw its last number through the real draw path."""
        pg.evaluate("""() => {
            const t = TEST, row = t.s.card.slice(0, 5);
            const need = row.filter(n => n !== 0 && !t.s.drawn.includes(n)).slice(0, 4);
            for (const n of need) if (!t.s.drawn.includes(n)) t.s.drawn.push(n);
            t.renderSide();
            const last = row.find(n => n !== 0 && !t.s.drawn.includes(n));
            window.__need = last;
        }""")
        need = pg.evaluate('window.__need')
        if need:
            pg.evaluate('(n) => DEMO.draw(n)', need)
        pg.wait_for_timeout(700)

    # --- page 1: native handler present ---
    page = browser.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                            is_mobile=True, has_touch=True)
    page.add_init_script(wk_stub)
    errs = watch(page)
    page.goto(url)
    page.wait_for_timeout(700)

    page.evaluate("document.getElementById('readySettings').click()")
    page.wait_for_timeout(250)
    page.evaluate("document.getElementById('vibrate').checked = false; document.getElementById('closeSettings').click()")
    page.wait_for_timeout(300)
    ok(page.evaluate('TEST.s.vibrate') is False, 'settings: turning Vibration off changes the game state')
    prefs = page.evaluate("JSON.parse(localStorage.getItem('puzdebi-ui-preferences-v1'))")
    ok(prefs and prefs.get('vibrate') is False, f'settings: vibration saved to preferences ({prefs})')

    page.evaluate('DEMO.start()')
    page.wait_for_timeout(800)
    page.evaluate('window.__vk.length = 0; window.__vib.length = 0')
    tap_tile(page)
    ok(page.evaluate('window.__vk.length') == 0 and page.evaluate('window.__vib.length') == 0,
       'vibration OFF: tapping a tile stays silent')

    page.evaluate("document.getElementById('settings').click()")
    page.wait_for_timeout(250)
    page.evaluate("document.getElementById('vibrate').checked = true; document.getElementById('closeSettings').click()")
    page.wait_for_timeout(300)
    ok(page.evaluate('TEST.s.vibrate') is True, 'settings: turning Vibration back on changes the game state')
    page.evaluate('window.__vk.length = 0; window.__vib.length = 0')
    tap_tile(page)
    kinds = page.evaluate('window.__vk')
    ok('light' in kinds, f'tap reaches the native haptic handler ({kinds})')
    ok(page.evaluate('window.__vib.length') == 0, 'native handler wins: navigator.vibrate is not called too')

    page.evaluate('window.__vk.length = 0')
    force_bingo(page)
    kinds = page.evaluate('window.__vk')
    ok('success' in kinds, f'bingo line sends a success haptic ({kinds})')
    page.evaluate('window.__vk.length = 0')
    page.evaluate("TEST.endRun('quit')")
    page.wait_for_timeout(400)
    kinds = page.evaluate('window.__vk')
    ok('error' in kinds, f'game over sends an error haptic ({kinds})')

    page.reload()
    page.wait_for_timeout(700)
    prefs = page.evaluate("JSON.parse(localStorage.getItem('puzdebi-ui-preferences-v1'))")
    ok(prefs and prefs.get('vibrate') is True, 'vibration setting survives a reload')
    page.evaluate("document.getElementById('readySettings').click()")
    page.wait_for_timeout(250)
    ok(page.evaluate("document.getElementById('vibrate').checked") is True, 'reloaded settings show Vibration on')
    ok(len(errs) == 0, 'vibration page: console/page errors 0' + ('' if not errs else ' -> ' + str(errs[:3])))
    page.close()

    # --- page 2: no native handler -> navigator.vibrate fallback ---
    page2 = browser.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                             is_mobile=True, has_touch=True)
    page2.add_init_script(vib_only)
    errs2 = watch(page2)
    page2.goto(url)
    page2.wait_for_timeout(700)
    page2.evaluate('DEMO.start()')
    page2.wait_for_timeout(800)
    page2.evaluate('window.__vib.length = 0')
    tap_tile(page2)
    patterns = page2.evaluate('window.__vib')
    ok(any(p == [10] for p in patterns), f'no native handler: tap falls back to navigator.vibrate ({patterns})')
    page2.evaluate('window.__vib.length = 0')
    force_bingo(page2)
    patterns = page2.evaluate('window.__vib')
    ok(any(p == [14, 45, 26] for p in patterns), f'no native handler: bingo uses the success pattern ({patterns})')
    ok(len(errs2) == 0, 'fallback page: console/page errors 0' + ('' if not errs2 else ' -> ' + str(errs2[:3])))
    page2.close()
    srv.shutdown()


def line_stats(page):
    return page.evaluate("""() => {
        const board = document.getElementById('board').getBoundingClientRect();
        const cells = [...document.querySelectorAll('#board .tile')].map(e => {
            const r = e.getBoundingClientRect();
            return [r.x + r.width / 2, r.y + r.height / 2, r.width];
        });
        const marks = document.querySelectorAll('.tile.pb-clear').length;
        return [...document.querySelectorAll('#lineLayer .pb-line')].map(l => {
            const rail = l.querySelector('.pb-rail'), arrow = l.querySelector('.pb-arrow');
            const rr = rail.getBoundingClientRect(), ar = arrow.getBoundingClientRect();
            const cs = getComputedStyle(rail), as = getComputedStyle(arrow);
            return {
                cls: l.className, angle: l.style.transform, board: [board.x, board.y, board.width, board.height],
                origin: [parseFloat(l.style.left), parseFloat(l.style.top)], width: parseFloat(l.style.width),
                angleDeg: parseFloat(l.style.transform.split('rotate(')[1]),
                rail: [rr.x, rr.y, rr.width, rr.height], arrow: [ar.x, ar.y, ar.width, ar.height],
                bg: cs.backgroundImage, shadow: cs.boxShadow, transform: cs.transform,
                height: parseFloat(cs.height), arrowOpacity: parseFloat(as.opacity), arrowStyle: parseFloat(as.width), cells, marks
            };
        });
    }""")


def perp_to_line(line, cx, cy):
    """Distance from a cell centre to the beam's axis, in px (the beam passes the cell centres)."""
    import math
    angle = math.radians(line['angleDeg'])
    x1, y1 = line['board'][0] + line['origin'][0], line['board'][1] + line['origin'][1]
    dx, dy = math.cos(angle), math.sin(angle)
    return abs((cx - x1) * dy - (cy - y1) * dx)


def run_clear_line(browser):
    """No.014: every cleared line is drawn as a bright beam ending in an arrow."""
    print('[No.014 clear-line checks]')
    tmp = pathlib.Path(tempfile.mkdtemp(prefix='puzdebi-line-'))
    (tmp / 'index.html').write_text(demo_html(), encoding='utf-8')
    srv, url = serve(tmp)

    def open_page(reduced=False):
        ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                                  reduced_motion='reduce' if reduced else 'no-preference')
        pg = ctx.new_page()
        errs = watch(pg)
        pg.goto(url)
        pg.wait_for_timeout(700)
        pg.evaluate('DEMO.start()')
        pg.wait_for_timeout(2100)   # let the opening overlay finish (paused() would skip the animation)
        return ctx, pg, errs

    def play(pg, board):
        return pg.evaluate("""(b) => { const r = TEST.Engine.turn(b); TEST.playResult(r);
            return {frames: r.frames.length, lines: r.frames.length ? r.frames[0].lines : 0}; }""", board)

    def grab(pg, ms=1200):
        """Wait for beams and return their measurements in the same evaluation."""
        for _ in range(int(ms / 25)):
            d = line_stats(pg)
            if d:
                return d
            pg.wait_for_timeout(25)
        return []

    def settle(pg):
        pg.wait_for_timeout(3200)
        return pg.evaluate("document.querySelectorAll('#lineLayer .pb-line').length")

    def flat(rows):
        return [c for row in rows for c in row]

    o = 'N'   # filler: BINGO needs B-I-N-G-O in order; N cannot start it and never ends a run

    # --- 1. one horizontal line (the swapped board the game resolves) ---
    ctx, pg, errs = open_page()
    swapped = flat(['BINGOBB'] + ['B' * 7] * 6)
    got = play(pg, swapped)
    ls = grab(pg)
    ok(len(ls) >= 1, f'clear: a beam marks the matched line ({len(ls)})')
    if ls:
        ln = ls[0]
        ok(ln['height'] >= 8, f'clear: beam is thick ({ln["height"]:.1f}px)')
        ok('gradient' in ln['bg'] and ln['shadow'] != 'none', 'clear: beam has a bright gradient and a glow')
        ok(ln['arrowStyle'] >= 12 and ln['arrowOpacity'] >= 0.5,
           f'clear: line ends in a visible arrow ({ln["arrowStyle"]}px, opacity {ln["arrowOpacity"]:.2f})')
        far = max(range(5), key=lambda k: abs(ln['cells'][k][0] - ln['cells'][0][0]))
        ok(perp_to_line(ln, ln['cells'][far][0], ln['cells'][far][1]) <= 4,
           'clear: the beam runs through the cleared cells')
        bx, by, bw, bh = ln['board']
        ok(bx <= ln['arrow'][0] <= bx + bw + 12, f'clear: arrow sits at the line end ({ln["arrow"][0]:.0f})')
        ok('pb-line' in ln['cls'] and 'calm' not in ln['cls'], 'clear: normal mode uses the animated beam')
    ok(settle(pg) == 0, 'clear: the beam is removed once the board refills')
    ok(len(errs) == 0, 'clear: console/page errors 0' + ('' if not errs else ' -> ' + str(errs[:3])))
    ctx.close()

    # --- 2. diagonal line ---
    ctx, pg, errs = open_page()
    rows = [[o] * 7 for _ in range(7)]
    for k, ch in enumerate('BINGO'):
        rows[k][k] = ch
    got = play(pg, flat(rows))
    ls = grab(pg)
    ok(len(ls) == 1 and got['lines'] == 1, f'diagonal: one beam for one diagonal BINGO ({len(ls)} beams, {got})')
    if ls:
        ln = ls[0]
        ang = float(ln['angle'].split('rotate(')[1].split('deg')[0])
        ok(40 <= abs(ang) <= 50, f'diagonal: beam is rotated along the diagonal ({ang:.1f}deg)')
        ok(perp_to_line(ln, *ln['cells'][24][:2]) <= 5, 'diagonal: beam passes through the far cell')
        ok(ln['arrowStyle'] >= 12, f'diagonal: arrow drawn at the diagonal end ({ln["arrowStyle"]}px)')
    settle(pg)
    ctx.close()

    # --- 3. two lines at once ---
    ctx, pg, errs = open_page()
    rows = [[o] * 7 for _ in range(7)]
    rows[0][:5] = list('BINGO')
    rows[6][:5] = list('BINGO')
    got = play(pg, flat(rows))
    ls = grab(pg)
    ok(len(ls) == 2 and got['lines'] == 2, f'combo: both cleared lines get their own beam ({len(ls)} beams, {got})')
    if len(ls) == 2:
        ok(abs(ls[0]['origin'][1] - ls[1]['origin'][1]) > 100, 'combo: the two beams sit on different rows')
        ok(all(l['arrowStyle'] >= 12 for l in ls), 'combo: every beam ends in an arrow')
    settle(pg)
    ctx.close()

    # --- 4. reduced motion / 「演出を減らす」: the line must still be shown ---
    ctx, pg, errs = open_page(reduced=True)
    rows = [[o] * 7 for _ in range(7)]
    for k, ch in enumerate('BINGO'):
        rows[k][k] = ch
    play(pg, flat(rows))
    ls = grab(pg)
    ok(len(ls) == 1, f'calm: the beam is still drawn with reduced motion ({len(ls)})')
    if ls:
        ln = ls[0]
        ok('calm' in ln['cls'], 'calm: beam uses the still variant')
        ok(ln['height'] >= 8 and ln['arrowStyle'] >= 12 and ln['arrowOpacity'] >= 0.9,
           f'calm: full-thickness beam and arrow without animation ({ln["height"]:.1f}px)')
        ok('matrix(1,' in ln['transform'], f'calm: beam is drawn at full length ({ln["transform"]})')
        ok(ln['marks'] >= 4, f'calm: cleared cells keep a static highlight ({ln["marks"]})')
    ok(settle(pg) == 0, 'calm: beam cleaned up after the refill')
    ok(len(errs) == 0, 'clear page: console/page errors 0' + ('' if not errs else ' -> ' + str(errs[:3])))
    ctx.close()
    srv.shutdown()


def check_sources():
    """Static wiring checks that a browser cannot prove (Swift bridge, marker ids, offline)."""
    print('[source checks]')
    swift = (ROOT / 'Puzdebi/PuzdebiApp.swift').read_text(encoding='utf-8')
    html = (WWW / 'index.html').read_text(encoding='utf-8')
    ok('WKScriptMessageHandler' in swift, 'Swift: the bridge implements WKScriptMessageHandler')
    ok('static let handlerName = "haptic"' in swift, 'Swift: handler name is "haptic"')
    ok('add(context.coordinator.haptics, name: HapticBridge.handlerName)' in swift,
       'Swift: the handler is registered on the web view configuration (no missing hook)')
    ok('UIImpactFeedbackGenerator' in swift and 'UINotificationFeedbackGenerator' in swift,
       'Swift: impact and notification feedback generators are used')
    ok('func userContentController(_ userContentController: WKUserContentController' in swift,
       'Swift: userContentController(_:didReceive:) is implemented')
    ok('messageHandlers.haptic' in html, 'Web: the page posts to window.webkit.messageHandlers.haptic')
    ok('navigator.vibrate' in html, 'Web: navigator.vibrate fallback present in the page')
    ok('id="vibrate"' in html, 'Web: the settings dialog has the vibration toggle')
    ok('vibrate:s.vibrate' in html and 'vibrate:true' in html, 'Web: vibration is a saved preference with an on default')
    ok('id="pb3d-stage"' in html and 'id="bingo3d"' in html and 'id="three-r147"' in html,
       'Bundle: 3D stage, module and three.js are inlined')
    remote = [u for u in ('src="http', 'href="http', 'url(http', '@import') if u in html]
    ok(not remote, f'Bundle: no remote resource reference ({remote})')


def main():
    srv, http_url = serve(WWW)
    with sync_playwright() as p:
        browser = p.chromium.launch(args=['--no-sandbox', '--enable-unsafe-swiftshader'])
        run_url(browser, http_url, 'http')
        srv.shutdown()
        run_url(browser, 'file://' + str(WWW / 'index.html'), 'file')
        run_states(browser)
        run_haptics(browser)
        run_clear_line(browser)
        check_sources()
        browser.close()
    print(f'\n{len(passes)} passed, {len(fails)} failed')
    if fails:
        print('\n'.join('FAILED: ' + f for f in fails))
        sys.exit(1)


if __name__ == '__main__':
    os.environ.setdefault('PYTHONUNBUFFERED', '1')
    main()
