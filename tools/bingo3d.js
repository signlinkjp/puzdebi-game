/* No.011 — 3D BINGO stage (Three.js r147 inlined above; no network, file:// safe).
   2D puzzle board / UI / home stay untouched. This module only paints the bingo card
   and the draw ball area. If WebGL is unavailable the original 2D DOM stays visible. */
(function () {
  'use strict';
  var THREE = window.THREE;
  if (!THREE || !THREE.WebGLRenderer) return;
  if (THREE.ColorManagement) THREE.ColorManagement.legacyMode = false;
  var doc = document;

  var COLS = ['B', 'I', 'N', 'G', 'O'];
  var CHIP = [0xe8497b, 0x3d8de6, 0x1fa47c, 0xd9862a, 0x8b4bc9];
  var CSS = ['#d83a68', '#246bb9', '#168257', '#a9620e', '#8347ba'];
  /* No.013: a big white printed face with a bold dark letter, so B/I/N/G/O read at a glance */
  var HEADDARK = ['#7d0f33', '#0f3873', '#07523a', '#6b3a04', '#451a70'];
  var HEAD_R = 0.16;         /* header ball radius (was 0.122) */
  var HEAD_FACE = 0.134;     /* white printed face radius in world units (was 0.072) */
  var HEAD_LABEL = 0.28;     /* face texture plane size (was a 0.144 disc) */
  var HEAD_FONT = 170;       /* letter pixels on the 192px texture (was 86) */

  /* ---------- layout constants (board local units) ---------- */
  var PX = 0.465, PY = 0.395;         /* cell pitch */
  var TW = 0.412, TH = 0.338;         /* tile size */
  var ROW0 = 0.60, HEAD_Y = 1.0;      /* first row y, header y */
  var TILE_Z = 0.05;                  /* tile centre z (face front is 0.025) */
  var FRAME_W = 2.56, FRAME_H = 2.44;

  function makeLines() {
    var out = [], r, c, i, a;
    for (r = 0; r < 5; r++) { a = []; for (c = 0; c < 5; c++) a.push(r * 5 + c); out.push(a); }
    for (c = 0; c < 5; c++) { a = []; for (r = 0; r < 5; r++) a.push(r * 5 + c); out.push(a); }
    out.push([0, 6, 12, 18, 24]);
    out.push([4, 8, 12, 16, 20]);
    return out;
  }
  var LINES = makeLines();

  /* ---------- canvas textures ---------- */
  function cv(w, h) { var c = doc.createElement('canvas'); c.width = w; c.height = h; return c; }
  function tx(c) {
    var t = new THREE.CanvasTexture(c);
    t.anisotropy = 4;
    if ('sRGBEncoding' in THREE) t.encoding = THREE.sRGBEncoding;
    t.needsUpdate = true;
    return t;
  }
  function radialTex(inner) {
    var c = cv(128, 128), g = c.getContext('2d');
    var gr = g.createRadialGradient(64, 64, 2, 64, 64, 64);
    gr.addColorStop(0, 'rgba(255,255,255,1)');
    gr.addColorStop(inner || 0.5, 'rgba(255,255,255,.5)');
    gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
    return tx(c);
  }
  function blobTex() {
    var c = cv(128, 64), g = c.getContext('2d');
    var gr = g.createRadialGradient(64, 32, 2, 64, 32, 62);
    gr.addColorStop(0, 'rgba(20,40,70,.55)');
    gr.addColorStop(0.55, 'rgba(20,40,70,.22)');
    gr.addColorStop(1, 'rgba(20,40,70,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 128, 64);
    return tx(c);
  }
  function ringTex() {
    var c = cv(160, 160), g = c.getContext('2d');
    g.clearRect(0, 0, 160, 160);
    g.strokeStyle = 'rgba(255,255,255,.95)'; g.lineWidth = 9;
    g.beginPath(); g.arc(80, 80, 62, 0, 7); g.stroke();
    g.strokeStyle = 'rgba(255,255,255,.30)'; g.lineWidth = 20;
    g.beginPath(); g.arc(80, 80, 62, 0, 7); g.stroke();
    return tx(c);
  }
  function reachTex() {
    var w = 160, h = 132, c = cv(w, h), g = c.getContext('2d');
    g.clearRect(0, 0, w, h);
    var r = 20, x = 6, y = 6, ww = w - 12, hh = h - 12;
    function path() {
      g.beginPath();
      g.moveTo(x + r, y); g.lineTo(x + ww - r, y);
      g.quadraticCurveTo(x + ww, y, x + ww, y + r);
      g.lineTo(x + ww, y + hh - r);
      g.quadraticCurveTo(x + ww, y + hh, x + ww - r, y + hh);
      g.lineTo(x + r, y + hh);
      g.quadraticCurveTo(x, y + hh, x, y + hh - r);
      g.lineTo(x, y + r);
      g.quadraticCurveTo(x, y, x + r, y);
      g.closePath();
    }
    g.fillStyle = 'rgba(255,255,255,.16)'; path(); g.fill();
    g.lineJoin = 'round';
    g.shadowColor = 'rgba(255,255,255,.9)'; g.shadowBlur = 12;
    g.strokeStyle = 'rgba(255,255,255,1)'; g.lineWidth = 13; path(); g.stroke();
    g.shadowBlur = 0; g.lineWidth = 7; path(); g.stroke();
    return tx(c);
  }
  function chipShadowTex() {
    var w = 128, h = 112, c = cv(w, h), g = c.getContext('2d');
    g.clearRect(0, 0, w, h);
    g.shadowColor = 'rgba(40,30,15,.55)'; g.shadowBlur = 9; g.shadowOffsetY = 3;
    g.fillStyle = 'rgba(40,30,15,.5)';
    var r = 16, x = 12, y = 12, ww = w - 24, hh = h - 24;
    g.beginPath();
    g.moveTo(x + r, y); g.lineTo(x + ww - r, y);
    g.quadraticCurveTo(x + ww, y, x + ww, y + r);
    g.lineTo(x + ww, y + hh - r);
    g.quadraticCurveTo(x + ww, y + hh, x + ww - r, y + hh);
    g.lineTo(x + r, y + hh);
    g.quadraticCurveTo(x, y + hh, x, y + hh - r);
    g.lineTo(x, y + r);
    g.quadraticCurveTo(x, y, x + r, y);
    g.closePath(); g.fill();
    return tx(c);
  }
  var HEAD_FONT_CSS = '900 ' + HEAD_FONT + 'px ui-rounded, "Arial Rounded MT Bold", "Hiragino Maru Gothic ProN", "Yu Gothic", Arial, sans-serif';
  /* White printed face + legible bold letter in the column colour (No.013). */
  function headTex(txt, fill, dark) {
    var w = 192, c = cv(w, w), g = c.getContext('2d');
    g.clearRect(0, 0, w, w);
    g.beginPath(); g.arc(w / 2, w / 2, 92, 0, 7);
    g.fillStyle = '#fffdf7'; g.fill();
    g.lineWidth = 5; g.strokeStyle = fill; g.stroke();
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.font = HEAD_FONT_CSS;
    g.lineJoin = 'round'; g.miterLimit = 2;
    g.lineWidth = 12; g.strokeStyle = fill; g.strokeText(txt, w / 2, w / 2 + 6);
    g.fillStyle = dark; g.fillText(txt, w / 2, w / 2 + 6);
    return tx(c);
  }
  /* Letter-only ink box, used by the acceptance test to prove the glyph size. */
  function letterInk(txt) {
    var w = 192, c = cv(w, w), g = c.getContext('2d');
    g.clearRect(0, 0, w, w);
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.font = HEAD_FONT_CSS;
    g.fillStyle = '#000'; g.fillText(txt, w / 2, w / 2 + 6);
    var d = g.getImageData(0, 0, w, w).data;
    var minX = w, maxX = -1, minY = w, maxY = -1;
    for (var y = 0; y < w; y++) {
      for (var x = 0; x < w; x++) {
        if (d[(y * w + x) * 4 + 3] > 40) {
          if (x < minX) minX = x; if (x > maxX) maxX = x;
          if (y < minY) minY = y; if (y > maxY) maxY = y;
        }
      }
    }
    return { h: maxY - minY + 1, w: maxX - minX + 1, canvas: w };
  }
  function numberTex(txt, color, big, outline) {
    var w = 192, h = 160, c = cv(w, h), g = c.getContext('2d');
    g.clearRect(0, 0, w, h);
    var f = txt.length > 3 ? 44 : txt.length > 2 ? 56 : 104;
    g.font = '900 ' + (big === false ? 86 : f) + 'px Arial, "Helvetica Neue", sans-serif';
    g.textAlign = 'center'; g.textBaseline = 'middle';
    if (outline) {
      g.lineWidth = 10; g.strokeStyle = outline; g.lineJoin = 'round';
      g.strokeText(txt, w / 2, h / 2 + 6);
    }
    g.fillStyle = color;
    g.fillText(txt, w / 2, h / 2 + 6);
    return tx(c);
  }

  /* ---------- geometry helpers ---------- */
  function rrect(w, h, r) {
    var s = new THREE.Shape(), x = -w / 2, y = -h / 2;
    s.moveTo(x + r, y);
    s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r);
    s.lineTo(x + w, y + h - r); s.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
    s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r);
    s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y);
    return s;
  }
  function roundedBox(w, h, d, r, mat) {
    var g = new THREE.ExtrudeGeometry(rrect(w, h, r), {
      depth: d, bevelEnabled: true, bevelSize: 0.006, bevelThickness: 0.006,
      bevelSegments: 2, curveSegments: 8
    });
    g.center();
    return new THREE.Mesh(g, mat);
  }
  function easeBack(t) {
    var c1 = 1.9, c3 = c1 + 1;
    return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2);
  }

  /* ---------- board ---------- */
  function Board(canvas) {
    var self = this;
    var r = new THREE.WebGLRenderer({ canvas: canvas, alpha: true, antialias: true });
    r.setClearColor(0x000000, 0);
    r.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
    if ('outputEncoding' in r) r.outputEncoding = THREE.sRGBEncoding;
    this.r = r;
    this.scene = new THREE.Scene();
    this.cam = new THREE.PerspectiveCamera(40, 1, 0.1, 80);
    this.cam.position.set(0, 0.1, 4.05);
    this.cam.lookAt(0, -0.02, 0);

    var sc = this.scene;
    sc.add(new THREE.HemisphereLight(0xffffff, 0xa9c2dd, 0.5));
    var d1 = new THREE.DirectionalLight(0xffffff, 0.6); d1.position.set(-1.7, 3.2, 4.4); sc.add(d1);
    var d2 = new THREE.DirectionalLight(0xffe0b4, 0.2); d2.position.set(2.6, -1.8, 2.4); sc.add(d2);
    var d3 = new THREE.DirectionalLight(0xdcecff, 0.15); d3.position.set(0, 0.4, -3); sc.add(d3);

    var g = this.group = new THREE.Group();
    g.rotation.x = -0.30;
    sc.add(g);

    var shadow = new THREE.Mesh(
      new THREE.PlaneGeometry(3.3, 3.1),
      new THREE.MeshBasicMaterial({ map: radialTex(0.35), color: 0x2c4f7d, transparent: true, opacity: 0.20, depthWrite: false })
    );
    shadow.position.set(0.06, -0.12, -0.34);
    g.add(shadow);

    var frameMat = new THREE.MeshStandardMaterial({ color: 0xf0b451, roughness: 0.48, metalness: 0.06 });
    var frame = roundedBox(FRAME_W, FRAME_H, 0.24, 0.13, frameMat);
    frame.position.z = -0.095;
    g.add(frame);

    var rim = roundedBox(FRAME_W - 0.08, FRAME_H - 0.08, 0.06, 0.1,
      new THREE.MeshStandardMaterial({ color: 0xffd894, roughness: 0.55 }));
    rim.position.z = -0.015;
    g.add(rim);

    var face = roundedBox(FRAME_W - 0.22, FRAME_H - 0.22, 0.06, 0.07,
      new THREE.MeshStandardMaterial({ color: 0xffd79c, roughness: 0.7 }));
    face.position.z = 0.005;
    g.add(face);

    /* header balls B I N G O — No.013: larger ball with a big printed letter face */
    this.heads = [];
    var ballGeo = new THREE.SphereGeometry(HEAD_R, 30, 22);
    /* the printed face sits on the pole plane and always draws over the ball */
    var faceZ = 0.125 + HEAD_R - 0.012;
    for (var hc = 0; hc < 5; hc++) {
      var m = new THREE.Mesh(ballGeo, new THREE.MeshStandardMaterial({ color: CHIP[hc], roughness: 0.28, metalness: 0.06 }));
      m.position.set((hc - 2) * PX, HEAD_Y, 0.125);
      g.add(m);
      var disc = new THREE.Mesh(new THREE.PlaneGeometry(HEAD_LABEL, HEAD_LABEL),
        new THREE.MeshBasicMaterial({ map: headTex(COLS[hc], CSS[hc], HEADDARK[hc]), transparent: true, depthTest: false, depthWrite: false }));
      disc.renderOrder = 4;
      disc.position.set(m.position.x, m.position.y, faceZ);
      g.add(disc);
      var halo = new THREE.Mesh(new THREE.PlaneGeometry(0.44, 0.44),
        new THREE.MeshBasicMaterial({ map: radialTex(0.4), color: CHIP[hc], transparent: true, opacity: 0.35, blending: THREE.AdditiveBlending, depthWrite: false }));
      halo.position.set(m.position.x, m.position.y, 0.02);
      g.add(halo);
      this.heads.push({ ball: m, disc: disc });
    }

    /* tiles + chips */
    this.cells = [];
    var tileMat = new THREE.MeshStandardMaterial({ color: 0xfffdf7, roughness: 0.5, metalness: 0.02 });
    var tileGeo = roundedBox(TW, TH, 0.05, 0.05, tileMat).geometry;
    var reachMap = reachTex();
    var shadowMap = chipShadowTex();
    var planeGeo = new THREE.PlaneGeometry(TW * 1.02, TH * 1.02);

    for (var i = 0; i < 25; i++) {
      var x = (i % 5 - 2) * PX;
      var y = ROW0 - Math.floor(i / 5) * PY;
      var tile = new THREE.Mesh(tileGeo, tileMat);
      tile.position.set(x, y, TILE_Z);
      g.add(tile);

      var numMesh = new THREE.Mesh(new THREE.PlaneGeometry(TW * 0.8, TH * 0.8),
        new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false }));
      numMesh.position.set(x, y, TILE_Z + 0.05);
      g.add(numMesh);

      var reach = new THREE.Mesh(planeGeo,
        new THREE.MeshBasicMaterial({ map: reachMap, color: 0xffa51f, transparent: true, opacity: 0, depthWrite: false }));
      reach.position.set(x, y, TILE_Z + 0.052);
      g.add(reach);

      var chip = new THREE.Group();
      var cast = new THREE.Mesh(new THREE.PlaneGeometry(TW * 1.2, TH * 1.2),
        new THREE.MeshBasicMaterial({ map: shadowMap, transparent: true, opacity: 0.55, depthWrite: false }));
      cast.position.z = 0.006;
      chip.add(cast);
      var puck = roundedBox(TW * 1.04, TH * 1.04, 0.05, 0.06,
        new THREE.MeshStandardMaterial({ color: CHIP[i % 5], roughness: 0.34, metalness: 0.06 }));
      chip.add(puck);
      var label = new THREE.Mesh(new THREE.PlaneGeometry(TW * 0.8, TH * 0.8),
        new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false }));
      label.position.z = 0.04;
      chip.add(label);
      var glow = new THREE.Mesh(new THREE.PlaneGeometry(TW * 1.5, TH * 1.5),
        new THREE.MeshBasicMaterial({ map: ringTex(), color: 0xffd75e, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false }));
      glow.position.z = 0.045;
      chip.add(glow);
      chip.position.set(x, y, TILE_Z + 0.055);
      chip.scale.setScalar(0.0001);
      chip.visible = false;
      g.add(chip);

      this.cells.push({
        i: i, x: x, y: y, tile: tile, numMesh: numMesh, reach: reach,
        chip: chip, puck: puck, label: label, glow: glow,
        num: null, marked: false, popAt: 0, reachOn: false, latestOn: false,
        dealAt: 0, dealT: 1, labelKey: ''
      });
    }

    /* bingo line bars (12) */
    this.bars = [];
    for (var li = 0; li < 12; li++) {
      var line = LINES[li];
      var a = this.cells[line[0]], b = this.cells[line[4]];
      var dx = b.x - a.x, dy = b.y - a.y;
      var len = Math.sqrt(dx * dx + dy * dy) + Math.max(TW, TH) * 0.9;
      var bar = new THREE.Mesh(new THREE.PlaneGeometry(len + 0.08, 0.2),
        new THREE.MeshBasicMaterial({ map: radialTex(0.4), color: 0xffc23c, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false }));
      bar.position.set((a.x + b.x) / 2, (a.y + b.y) / 2, TILE_Z + 0.02);
      bar.rotation.z = Math.atan2(dy, dx);
      bar.visible = false;
      g.add(bar);
      var soft = new THREE.Mesh(new THREE.PlaneGeometry(len + 0.3, 0.5),
        new THREE.MeshBasicMaterial({ map: radialTex(0.42), color: 0xffb02a, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false }));
      soft.position.copy(bar.position);
      soft.position.z -= 0.006;
      soft.rotation.z = bar.rotation.z;
      soft.visible = false;
      g.add(soft);
      this.bars.push({ mesh: bar, soft: soft, on: false, at: 0 });
    }

    /* full-board flash */
    this.flash = new THREE.Mesh(new THREE.PlaneGeometry(FRAME_W, FRAME_H),
      new THREE.MeshBasicMaterial({ map: radialTex(0.42), color: 0xffd76a, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false }));
    this.flash.position.set(0, -0.02, TILE_Z + 0.16);
    g.add(this.flash);

    this.dealStart = 0;
    this.dealDur = 0;
    this.flashAt = 0;
  }

  Board.prototype.setCard = function (card) {
    var now = performance.now();
    this.dealStart = now;
    this.dealDur = 620;
    for (var i = 0; i < 25; i++) {
      var c = this.cells[i], n = card[i] == null ? null : card[i];
      c.num = n;
      c.dealAt = now + (i % 5) * 34 + Math.floor(i / 5) * 26;
      var txt = n === 0 ? 'FREE' : (n == null ? '' : String(n));
      var col = n === 0 ? '#168257' : CSS[i % 5];
      var key = txt + '|' + col;
      if (c.labelKey !== key) {
        c.labelKey = key;
        c.numMesh.material.map = numberTex(txt, col, n !== 0);
        c.numMesh.material.needsUpdate = true;
        c.label.material.map = numberTex(n === 0 ? '\u2726' : txt, '#ffffff', false, 'rgba(60,20,20,.45)');
        c.label.material.needsUpdate = true;
      }
      c.marked = false;
      c.popAt = 0;
      c.chip.visible = false;
      c.chip.scale.setScalar(0.0001);
      c.reachOn = false;
      c.latestOn = false;
      c.glow.material.opacity = 0;
      c.reach.material.opacity = 0;
    }
    for (var bi = 0; bi < 12; bi++) {
      this.bars[bi].on = false;
      this.bars[bi].mesh.visible = false;
      this.bars[bi].soft.visible = false;
    }
    this.flashAt = 0;
  };

  Board.prototype.setLatest = function (n) {
    for (var i = 0; i < 25; i++) {
      var c = this.cells[i];
      var on = n != null && c.num === n && n !== 0;
      c.latestOn = on;
    }
  };

  Board.prototype.tick = function (now, st) {
    var reduced = !!(st && st.reduced);
    var card = (st && st.card) || [];
    var covered = {};
    covered[0] = 1;
    var drawn = (st && st.drawn) || [];
    for (var di = 0; di < drawn.length; di++) covered[drawn[di]] = 1;

    /* deal progress */
    var dealT = this.dealDur ? Math.min(1, (now - this.dealStart) / this.dealDur) : 1;

    /* marks */
    for (var i = 0; i < 25; i++) {
      var c = this.cells[i];
      var marked = covered.hasOwnProperty(c.num) && c.num !== null;
      if (marked && !c.marked) { c.marked = true; c.popAt = now; }
      if (!marked && c.marked) { c.marked = false; c.popAt = 0; }

      /* deal-in per tile */
      var dt = c.dealT === 1 ? 1 : Math.min(1, Math.max(0, (now - c.dealAt) / 380));
      c.dealT = dt;
      var s = dt <= 0 ? 0.0001 : (reduced ? 1 : Math.max(0.0001, easeBack(dt)));
      c.tile.scale.setScalar(s);
      c.numMesh.scale.setScalar(s);
      c.numMesh.visible = s > 0.02 && !c.marked;
      c.reach.scale.setScalar(s);

      /* chip pop */
      if (c.marked && !reduced) {
        var t = c.popAt ? Math.min(1, (now - c.popAt) / 420) : 1;
        c.chip.visible = true;
        c.chip.scale.setScalar(Math.max(0.0001, easeBack(t)));
        c.chip.position.z = TILE_Z + 0.055 + (1 - t) * 0.45;
      } else if (c.marked) {
        c.chip.visible = true;
        c.chip.scale.setScalar(1);
        c.chip.position.z = TILE_Z + 0.055;
      } else {
        c.chip.visible = false;
      }

      /* latest-draw bob */
      if (c.latestOn && c.marked) {
        c.chip.position.y = c.y + Math.sin(now / 220) * 0.012;
        c.chip.rotation.z = Math.sin(now / 340) * 0.06;
        c.glow.material.opacity = 0.32 + Math.sin(now / 200) * 0.16;
      } else {
        c.chip.position.y = c.y;
        c.chip.rotation.z = 0;
        if (!c.marked) c.glow.material.opacity = 0;
      }

      /* reach pulse */
      if (c.reachOn) {
        c.reach.material.opacity = 0.5 + Math.sin(now / 190) * 0.28;
        var rs = 1 + (reduced ? 0 : Math.sin(now / 190) * 0.015);
        c.reach.scale.setScalar(rs * (c.dealT >= 1 ? 1 : Math.max(0.0001, easeBack(c.dealT))));
      } else c.reach.material.opacity = 0;
    }

    /* reach lines: exactly one uncovered cell */
    var reachCell = {};
    for (var li = 0; li < 12; li++) {
      var line = LINES[li], miss = -1, missN = 0;
      for (var k = 0; k < 5; k++) {
        var cell = this.cells[line[k]];
        if (!covered.hasOwnProperty(cell.num)) { miss = line[k]; missN++; }
      }
      if (missN === 1) reachCell[miss] = 1;
    }
    for (var ri = 0; ri < 25; ri++) this.cells[ri].reachOn = !!reachCell[ri];

    /* completed lines */
    var onLine = {};
    for (var b = 0; b < 12; b++) {
      var ln = LINES[b], full = true;
      for (var q = 0; q < 5; q++) if (!covered.hasOwnProperty(this.cells[ln[q]].num)) { full = false; break; }
      var bar = this.bars[b];
      if (full && !bar.on) { bar.on = true; bar.at = now; this.flashAt = now; }
      if (!full && bar.on) bar.on = false;
      if (full) for (var q1 = 0; q1 < 5; q1++) onLine[ln[q1]] = 1;
      if (bar.on) {
        bar.mesh.visible = true; bar.soft.visible = true;
        var pb = Math.min(1, (now - bar.at) / 500);
        var pulse = 0.8 + Math.sin(now / 230) * 0.2;
        bar.mesh.material.opacity = (reduced ? 0.7 : 0.5 + pulse * 0.3) * pb;
        bar.soft.material.opacity = (reduced ? 0.16 : 0.1 + pulse * 0.08) * pb;
        bar.mesh.scale.set(1, 1, 1);
        bar.soft.scale.set(1, 1, 1);
      } else {
        bar.mesh.visible = false; bar.soft.visible = false;
      }
    }
    for (var ci = 0; ci < 25; ci++) {
      var cell = this.cells[ci], want = !!onLine[ci];
      if (want !== cell.lineOn) {
        cell.lineOn = want;
        cell.puck.material.color.setHex(want ? 0xffa81c : CHIP[ci % 5]);
        if (cell.puck.material.emissive) cell.puck.material.emissive.setHex(want ? 0x5a3200 : 0x000000);
      }
    }

    /* full-board flash decays */
    if (this.flashAt) {
      var ft = (now - this.flashAt) / 700;
      this.flash.material.opacity = ft < 1 ? Math.max(0, (1 - ft) * 0.22) : 0;
    } else this.flash.material.opacity = 0;

    /* idle float of the whole board (skipped for reduced motion) */
    var homeIdleStart = this.dealStart + this.dealDur;
    var breathe = reduced ? 0 : Math.sin(now / 900) * 0.012;
    this.group.position.y = breathe;
    this.group.rotation.y = reduced ? 0 : Math.sin(now / 1600) * 0.012;
    this.group.rotation.x = -0.30 + (reduced ? 0 : (1 - dealT) * 0.18);
    this.group.scale.setScalar(1 + (reduced ? 0 : Math.sin(now / 1100) * 0.004));

    /* header bob (ball, face and letter float together) */
    for (var h = 0; h < this.heads.length; h++) {
      var hd = this.heads[h];
      var hy = HEAD_Y + (reduced ? 0 : Math.sin(now / 760 + h * 0.9) * 0.012);
      hd.ball.position.y = hy; hd.disc.position.y = hy;
    }
  };

  Board.prototype.render = function () { this.r.render(this.scene, this.cam); };

  /* ---------- draw ball ---------- */
  function Ball(canvas) {
    var r = new THREE.WebGLRenderer({ canvas: canvas, alpha: true, antialias: true });
    r.setClearColor(0x000000, 0);
    r.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
    if ('outputEncoding' in r) r.outputEncoding = THREE.sRGBEncoding;
    this.r = r;
    this.scene = new THREE.Scene();
    this.cam = new THREE.PerspectiveCamera(30, 1, 0.1, 40);
    this.cam.position.set(0, 0.02, 3.15);
    this.cam.lookAt(0, 0.02, 0);

    var sc = this.scene;
    sc.add(new THREE.HemisphereLight(0xffffff, 0xa9c2dd, 0.7));
    var d = new THREE.DirectionalLight(0xffffff, 0.9); d.position.set(-1.4, 2.2, 2.6); sc.add(d);
    var d2 = new THREE.DirectionalLight(0xffe6c8, 0.35); d2.position.set(1.8, -1.2, 1.6); sc.add(d2);

    var g = this.group = new THREE.Group();
    sc.add(g);

    /* pedestal + soft shadow */
    var ped = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.36, 0.06, 30),
      new THREE.MeshStandardMaterial({ color: 0xc7e2ff, roughness: 0.6 }));
    ped.position.y = -0.6;
    sc.add(ped);
    var pedRim = new THREE.Mesh(new THREE.TorusGeometry(0.31, 0.014, 8, 36),
      new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.4 }));
    pedRim.rotation.x = Math.PI / 2;
    pedRim.position.y = -0.568;
    sc.add(pedRim);
    var shadow = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 0.5),
      new THREE.MeshBasicMaterial({ map: blobTex(), transparent: true, opacity: 0.5, depthWrite: false }));
    shadow.rotation.x = -Math.PI / 2;
    shadow.position.y = -0.575;
    sc.add(shadow);

    /* ball */
    this.sphere = new THREE.Mesh(new THREE.SphereGeometry(0.46, 40, 30),
      new THREE.MeshStandardMaterial({ color: 0x9aa9bd, roughness: 0.22, metalness: 0.05 }));
    g.add(this.sphere);

    /* the printed ball face stays camera-aligned so the number is always readable */
    this.face = new THREE.Mesh(new THREE.CircleGeometry(0.255, 40),
      new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false }));
    sc.add(this.face);

    this.shine = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.22),
      new THREE.MeshBasicMaterial({ map: radialTex(0.3), transparent: true, opacity: 0.4, depthWrite: false }));
    this.shine.position.set(-0.15, 0.19, 0.46);
    g.add(this.shine);

    this.burst = new THREE.Mesh(new THREE.PlaneGeometry(2.0, 2.0),
      new THREE.MeshBasicMaterial({ map: ringTex(), color: 0xfff0b0, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false }));
    this.burst.position.z = 0.2;
    sc.add(this.burst);

    this.sparkles = [];
    var sparkTex = radialTex(0.3);
    for (var i = 0; i < 9; i++) {
      var sp = new THREE.Mesh(new THREE.PlaneGeometry(0.22, 0.22),
        new THREE.MeshBasicMaterial({ map: sparkTex, color: [0xffd75e, 0xff9ec4, 0x9fe8ff, 0xc9a6ff][i % 4], transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false }));
      sp.visible = false;
      sc.add(sp);
      this.sparkles.push({ mesh: sp, at: 0, a: (i / 9) * Math.PI * 2, v: 1.1 + (i % 3) * 0.25 });
    }

    this.faceKey = '';
    this.mode = 'idle';
    this.vy = 0;
    this.landAt = 0;
    this.burstAt = 0;
  }

  Ball.prototype.setFace = function (letter, number, color, unknown) {
    var key = letter + '|' + number + '|' + color + '|' + (unknown ? 'u' : '');
    if (key === this.faceKey) return;
    this.faceKey = key;
    var c = cv(256, 256), g = c.getContext('2d');
    g.clearRect(0, 0, 256, 256);
    g.fillStyle = '#fffdf8';
    g.beginPath(); g.arc(128, 128, 116, 0, 7); g.fill();
    g.strokeStyle = color; g.lineWidth = 10;
    g.beginPath(); g.arc(128, 128, 112, 0, 7); g.stroke();
    g.fillStyle = color;
    g.textAlign = 'center'; g.textBaseline = 'middle';
    if (unknown) {
      g.font = '900 150px Arial, sans-serif';
      g.fillText('?', 128, 140);
    } else {
      g.font = '900 54px Arial, sans-serif';
      g.fillText(letter, 128, 62);
      g.font = '900 116px Arial, sans-serif';
      g.fillText(String(number), 128, 152);
    }
    this.face.material.map = tx(c);
    this.face.material.needsUpdate = true;
    this.face.material.color.set(0xffffff);
  };

  Ball.prototype.setColor = function (hex) {
    this.sphere.material.color.setHex(hex);
  };

  Ball.prototype.spin = function () {
    this.mode = 'spin';
    this.sphere.rotation.set(0, 0, 0);
  };

  Ball.prototype.drop = function (n) {
    var ci = Math.floor((n - 1) / 15);
    this.setColor(CHIP[ci] || 0x3d8de6);
    this.setFace(COLS[ci] || '?', n, CSS[ci] || '#3475df', false);
    this.mode = 'fall';
    this.t0 = performance.now();
    this.group.position.set(-0.12, 1.55, 0);
    this.group.rotation.set(0.3, -0.5, 0.4);
    this.landAt = 0;
    this.burstAt = 0;
  };

  Ball.prototype.clear = function () {
    this.mode = 'idle';
    this.setColor(0xa8bedb);
    this.setFace('AUTO', '?', '#7d93b5', true);
  };

  Ball.prototype.tick = function (now, st, dt) {
    dt = dt || 0.016;
    var reduced = !!(st && st.reduced);
    var g = this.group;
    var settled = this.mode !== 'fall';
    this.face.visible = settled;
    if (settled) {
      this.face.position.set(g.position.x, g.position.y, 0.474);
      var pop = this.labelAt ? Math.min(1, (now - this.labelAt) / 260) : 1;
      this.face.scale.setScalar(0.7 + 0.3 * pop);
      this.face.material.opacity = pop;
    }
    if (this.mode === 'fall') {
      /* deterministic 0.7s drop with two small bounces (frame-rate independent) */
      var ft = Math.min(1, (now - this.t0) / 700);
      var y;
      if (ft < 0.55) { var u1 = ft / 0.55; y = 1.55 - 1.64 * u1 * u1; }
      else if (ft < 0.74) { var u2 = (ft - 0.55) / 0.19; y = -0.09 + Math.sin(u2 * Math.PI) * 0.2 * (1 - u2); }
      else if (ft < 0.88) { var u3 = (ft - 0.74) / 0.14; y = -0.09 + Math.sin(u3 * Math.PI) * 0.09 * (1 - u3); }
      else { var u4 = (ft - 0.88) / 0.12; y = -0.09 + Math.sin(u4 * Math.PI) * 0.035 * (1 - u4); }
      g.position.y = y;
      g.rotation.z = (1 - ft) * 0.55;
      g.rotation.x = (1 - ft) * 0.32;
      g.position.x = -0.12 * (1 - ft);
      if (ft >= 1) {
        this.mode = 'rest';
        g.rotation.set(0, 0, 0);
        g.position.x = 0;
        g.position.y = -0.09;
        this.burstAt = now;
        this.landAt = now;
        this.labelAt = now;
      }
    } else if (this.mode === 'spin' && !reduced) {
      g.rotation.set(0, 0, 0);
      g.position.y = 0.03 + Math.sin(now / 150) * 0.05;
      g.rotation.y += 0.11;
      g.rotation.z = Math.sin(now / 210) * 0.12;
      this.sphere.rotation.set(0, 0, 0);
      this.face.rotation.z = Math.sin(now / 200) * 0.06;
    } else if (this.mode === 'rest') {
      g.position.y = -0.09 + (reduced ? 0 : Math.sin(now / 700) * 0.01);
      g.rotation.set(0, 0, 0);
      this.sphere.rotation.y += 0.004;
    } else {
      g.rotation.set(0, 0, 0);
    }

    if (!reduced && this.mode === 'rest') this.face.rotation.z = Math.sin(now / 900) * 0.03;

    /* burst */
    if (this.burstAt) {
      var t = (now - this.burstAt) / 520;
      if (t < 1) {
        this.burst.material.opacity = (1 - t) * 0.9;
        this.burst.scale.setScalar(0.35 + t * 0.9);
        this.burst.visible = true;
      } else { this.burst.visible = false; this.burstAt = 0; }
    }

    /* sparkles */
    for (var i = 0; i < this.sparkles.length; i++) {
      var s = this.sparkles[i];
      if (!s.at) continue;
      var tt = (now - s.at) / 700;
      if (tt >= 1) { s.mesh.visible = false; s.at = 0; continue; }
      var d = 0.25 + tt * s.v;
      s.mesh.position.set(Math.cos(s.a) * d, Math.sin(s.a) * d * 0.8 - 0.02, 0.3);
      s.mesh.material.opacity = (1 - tt) * 0.95;
      s.mesh.scale.setScalar(0.4 + (1 - tt) * 0.9);
    }
    if (this.landAt) {
      for (var k = 0; k < this.sparkles.length; k++) if (!this.sparkles[k].at) this.sparkles[k].at = this.landAt + k * 16;
      this.landAt = 0;
    }
  };

  Ball.prototype.render = function () { this.r.render(this.scene, this.cam); };

  /* ---------- preflight: never let Three.js log a WebGL failure ---------- */
  function webglAvailable() {
    try {
      var c = doc.createElement('canvas');
      var gl = c.getContext('webgl2') || c.getContext('webgl') || c.getContext('experimental-webgl');
      if (!gl) return false;
      var lose = gl.getExtension('WEBGL_lose_context');
      if (lose) lose.loseContext();
      return true;
    } catch (e) { return false; }
  }

  /* ---------- positioning ---------- */
  function place() {
    var side = doc.querySelector('.side');
    var cardEl = doc.getElementById('card');
    var ballEl = doc.getElementById('ball');
    if (!side || !cardEl || !ballEl || !board || !ball) return;
    var sr = side.getBoundingClientRect();
    var cs = window.getComputedStyle(side);
    var bl = parseFloat(cs.borderLeftWidth) || 0, bt = parseFloat(cs.borderTopWidth) || 0;

    function put(canvas, el, pad) {
      var r = el.getBoundingClientRect();
      var w = Math.max(1, r.width + pad * 2), h = Math.max(1, r.height + pad * 2);
      canvas.style.left = (r.left - sr.left - bl - pad) + 'px';
      canvas.style.top = (r.top - sr.top - bt - pad) + 'px';
      canvas.style.width = w + 'px';
      canvas.style.height = h + 'px';
      return { w: w, h: h };
    }
    var b1 = put(board.r.domElement, cardEl, 2);
    var b2 = put(ball.r.domElement, ballEl, 2);
    board.r.setSize(b1.w, b1.h, false);
    ball.r.setSize(b2.w, b2.h, false);
    board.cam.aspect = b1.w / b1.h;
    board.cam.updateProjectionMatrix();
    ball.cam.aspect = b2.w / b2.h;
    ball.cam.updateProjectionMatrix();
  }

  /* ---------- sync from game state ---------- */
  var S = { st: null, last: null, pending: false, cardKey: '' };

  function sync(st) {
    if (!st) return;
    S.st = st;
    if (!ready) { queued = st; return; }
    var card = st.card || [];
    var key = card.join(',');
    if (key !== S.cardKey) {
      S.cardKey = key;
      board.setCard(card);
      ball.clear();
      S.last = null;
    }
    if (st.last !== S.last) {
      board.setLatest(st.last);
      if (st.last != null) {
        ball.drop(st.last);
        var idx = card.indexOf(st.last);
        if (idx >= 0) {
          var c = board.cells[idx];
          c.popAt = performance.now();
        }
      } else {
        ball.clear();
      }
      S.last = st.last;
    }
    if (!!st.pending !== S.pending) {
      S.pending = !!st.pending;
      if (S.pending) ball.spin();
    }
    wake();
  }

  /* ---------- render loop ---------- */
  var board = null, ball = null;
  var ready = false, queued = null, raf = 0, lastT = 0, lastLoop = 0;
  var IDLE_STOP_MS = 2600;

  function frame(t) {
    raf = 0;
    var st = S.st;
    var now = t || performance.now();
    if (doc.querySelector('dialog[open]')) {
      /* settings/privacy/about open: the game clock is paused, so is the stage */
      raf = requestAnimationFrame(frame);
      return;
    }
    var dt = lastT ? Math.min(0.06, Math.max(0.001, (now - lastT) / 1000)) : 0.016;
    lastT = now;
    board.tick(now, st);
    ball.tick(now, st, dt);
    board.render();
    ball.render();
    var active = !!(st && st.stage === 'active') && doc.visibilityState !== 'hidden';
    if (active) {
      raf = requestAnimationFrame(frame);
    } else if (now - lastLoop < IDLE_STOP_MS) {
      raf = requestAnimationFrame(frame);
    }
  }

  function wake() {
    lastLoop = performance.now();
    lastT = 0;
    if (!raf) raf = requestAnimationFrame(frame);
  }

  function init() {
    var side = doc.querySelector('.side');
    var cardEl = doc.getElementById('card');
    var ballEl = doc.getElementById('ball');
    if (!side || !cardEl || !ballEl) return;

    if (!webglAvailable()) return;

    var cb = doc.createElement('canvas');
    cb.className = 'pb3d-canvas pb3d-board';
    cb.setAttribute('aria-hidden', 'true');
    var cl = doc.createElement('canvas');
    cl.className = 'pb3d-canvas pb3d-ball';
    cl.setAttribute('aria-hidden', 'true');

    try {
      board = new Board(cb);
      ball = new Ball(cl);
    } catch (e) {
      window.__pb3dError = String((e && e.stack) || e);
      return;
    }
    side.appendChild(cb);
    side.appendChild(cl);
    doc.body.classList.add('pb3d-on');
    ready = true;

    var st = window.__pb3dLast || queued;
    if (st) sync(st); else { board.setCard([]); ball.clear(); }
    place();

    if (window.ResizeObserver) {
      var ro = new ResizeObserver(function () { place(); wake(); });
      ro.observe(side);
      ro.observe(cardEl);
      ro.observe(ballEl);
    }
    window.addEventListener('resize', function () { place(); wake(); });
    window.addEventListener('orientationchange', function () { setTimeout(function () { place(); wake(); }, 120); });
    doc.addEventListener('visibilitychange', function () { if (doc.visibilityState === 'visible') wake(); });
    wake();
  }

  window.PB3D = {
    sync: function (st) { sync(st); },
    ready: function () { return ready; },
    refresh: function () { place(); wake(); },
    /* No.013 header letter measurements for the browser acceptance test */
    headMetrics: function () {
      var ink = letterInk('B');
      return {
        radius: HEAD_R, faceRadius: HEAD_FACE, labelSize: HEAD_LABEL, fontPx: HEAD_FONT,
        canvas: ink.canvas, inkHeight: ink.h, inkWidth: ink.w,
        inkHeightPct: +(ink.h / ink.canvas).toFixed(3),
        worldInk: +(HEAD_LABEL * ink.h / ink.canvas).toFixed(3),
        worldFace: +(HEAD_LABEL * 184 / ink.canvas).toFixed(3)
      };
    },
    /* read-only snapshot used by the browser acceptance test */
    stats: function () {
      return {
        ready: ready, stage: S.st && S.st.stage, drawn: S.st ? S.st.drawn.length : 0,
        awarded: S.st ? S.st.awarded.length : 0, ball: ball ? ball.mode : null,

        running: !!raf,
        cells: board ? board.cells.map(function (c) {
          return [c.num, c.marked ? 1 : 0, c.lineOn ? 1 : 0, +c.chip.scale.x.toFixed(2), c.reachOn ? 1 : 0];
        }) : []
      };
    }
  };

  if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', init);
  else init();
})();
