#!/usr/bin/env python3
"""Build CrazyGames web packages of the Mushtari HTML5 games.

The source folders in games/ are never changed: every game is COPIED into an output folder and only the copies are
transformed (CrazyGames SDK v3 adapter, local three.js and fonts, no APK / update / website links, tile packing so a
game stays under the 1500-file limit). Then each folder is zipped.

    python3 games/tools/build_web.py                      # build everything
    python3 games/tools/build_web.py mushtari-racer pinball   # only some games
    python3 games/tools/build_web.py --out /some/dir      # other output folder
    python3 games/tools/build_web.py --list               # show the game names

Output: <out>/<game>/ (unzipped, for testing) and <out>/<game>.zip (upload this). <out>/build_report.json has the
numbers per game (files, bytes, removed items, non-English text estimate, warnings).
Test with: node games/tools/test_web.js <out> [game ...] [--shots] [--nosdk]
Covers:    node games/tools/test_web.js <out> --shots (big games) and node games/tools/covers.js <out> (mini-games),
           then python3 games/tools/build_web.py --covers  -> <out>/covers/<game>-cover-1920x1080.png
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import html as htmlmod
import zipfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
GAMES = TOOLS.parent
FONTS = TOOLS / 'web_fonts'
I18N = TOOLS / 'i18n'                 # English UI dictionaries (web builds only; the Android apps keep Roman Urdu)
I18N_TOOL = TOOLS / 'i18n_tool.js'
I18N_RUNTIME = TOOLS / 'i18n_runtime.js'
I18N_TAG = '<script src="i18n.js"></script>\n'
DEFAULT_OUT = Path('/tmp/claude-0/s/466858583335/scratchpad/crazygames')
SDK_URL = 'https://sdk.crazygames.com/crazygames-sdk-v3.js'
THREE_CDN = 'https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js'
MAX_FILES = 1500
FILE_BUDGET = 1400          # tile packing grows the pack size until a game is under this
SKIP_NAMES = {'android', 'README.md', '.git', '.DS_Store', 'Thumbs.db', '__pycache__'}
SKIP_SUFFIX = ('.apk', '.idsig', '.keystore', '.jks')

# ----------------------------------------------------------------------------------------------- runtime files
CG_JS = r"""/* cg.js: CrazyGames HTML5 SDK v3 adapter for the web build (not part of the Android app).
   The game must work without the SDK (offline, blocked, local file): every call is guarded and queued until
   SDK.init() resolves; if the SDK never loads, the calls are simply dropped.
   Game state is read from the page (which panels are visible) by small per-game rules in window.CG_CONFIG,
   so the game code itself is not changed:
     loadingStart()  when this file runs             loadingStop()  when CG_CONFIG.loaded() becomes true
     gameplayStart() while CG_CONFIG.playing() is true and the tab is visible, gameplayStop() otherwise
     happytime()     when CG_CONFIG.win() becomes true (a won race / match / mission) */
(function () {
  'use strict';
  var CFG = window.CG_CONFIG || {};
  var sdk = null, ready = false, failed = false, queue = [];
  var st = { loading: false, loadDone: false, playing: false, won: false, input: false };
  var log = [];
  function sdkCall(name) {
    if (failed) return;
    if (!ready) { if (queue.length < 64) queue.push(name); return; }
    try {
      var g = sdk && sdk.game;
      if (g && typeof g[name] === 'function') { var r = g[name](); if (r && typeof r.catch === 'function') r.catch(function () {}); }
    } catch (e) {}
  }
  function call(name) { log.push([name, Date.now()]); if (log.length > 200) log.shift(); sdkCall(name); }
  function fail() { failed = true; queue = []; }
  function init() {
    if (ready || failed) return;
    try {
      var S = window.CrazyGames && window.CrazyGames.SDK;
      if (!S || typeof S.init !== 'function') { fail(); return; }
      Promise.resolve(S.init()).then(function () {
        sdk = S; ready = true; var q = queue; queue = []; q.forEach(sdkCall);
      }, fail);
    } catch (e) { fail(); }
  }
  // the SDK <script async> tag is right before this file; listen to it, or load it if the tag is missing
  (function () {
    var tag = document.getElementById('cg-sdk');
    if (window.CrazyGames && window.CrazyGames.SDK) { init(); return; }
    try {
      if (!tag) { tag = document.createElement('script'); tag.src = '""" + SDK_URL + r"""'; tag.async = true; (document.head || document.documentElement).appendChild(tag); }
      tag.addEventListener('load', init); tag.addEventListener('error', fail);
    } catch (e) { fail(); }
    setTimeout(function () { if (!ready && !failed && window.CrazyGames && window.CrazyGames.SDK) init(); }, 4000);
  })();

  var CG = window.CG = {
    loadingStart: function () { if (!st.loading && !st.loadDone) { st.loading = true; call('loadingStart'); } },
    loadingStop: function () { if (st.loading) { st.loading = false; st.loadDone = true; call('loadingStop'); } else st.loadDone = true; },
    gameplayStart: function () { if (!st.playing) { if (!st.loadDone) CG.loadingStop(); st.playing = true; call('gameplayStart'); } },
    gameplayStop: function () { if (st.playing) { st.playing = false; call('gameplayStop'); } },
    happytime: function () { call('happytime'); },
    get playing() { return st.playing; },
    get loaded() { return st.loadDone; },
    get sdkReady() { return ready; },
    get sdkFailed() { return failed; },
    get sdk() { return sdk; },
    log: log
  };
  // small helpers for the per-game rules
  var H = CG.h = {
    $: function (s) { return document.querySelector(s); },
    vis: function (s) {
      var e = typeof s === 'string' ? document.querySelector(s) : s; if (!e || e.hidden) return false;
      var cs = getComputedStyle(e); if (cs.display === 'none' || cs.visibility === 'hidden') return false;
      var r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0;
    },
    text: function (s) { var e = document.querySelector(s); return e ? (e.textContent || '') : ''; },
    body: function (c) { return !!document.body && document.body.classList.contains(c); },
    get input() { return st.input; }
  };
  ['pointerdown', 'keydown', 'touchstart'].forEach(function (ev) {
    window.addEventListener(ev, function () { st.input = true; }, { capture: true, passive: true });
  });
  CG.loadingStart();
  var hooked = !CFG.hook;
  function tick() {
    try {
      if (!hooked) hooked = !!CFG.hook(CG, H);
      if (!st.loadDone && (CFG.loaded ? CFG.loaded(H) : document.readyState === 'complete')) CG.loadingStop();
      var p = !document.hidden && (CFG.playing ? !!CFG.playing(H) : st.input && st.loadDone);
      if (p) CG.gameplayStart(); else CG.gameplayStop();
      var w = !!(CFG.win && CFG.win(H));
      if (w && !st.won) CG.happytime();
      st.won = w;
    } catch (e) {}
  }
  setInterval(tick, 250);
  document.addEventListener('visibilitychange', tick);
  window.addEventListener('pagehide', function () { CG.gameplayStop(); });
})();
"""

# Tile packs: many small kdata/<dir>/<x>_<z>.js files are merged into packs of NxN tiles. The game still asks for the
# single tile with a <script> tag; this hook answers from the pack, so the game code is unchanged.
KPACK_JS = r"""/* kpack.js (web build): answers the game's per-tile <script src="DIR/X_Z.js"> requests from packed files
   DIR/pX_Z.js that hold NxN tiles each (CrazyGames allows at most 1500 files per game). */
(function () {
  'use strict';
  var M = __MANIFEST__;   // dir -> { n: pack size, packs: {packId:1} }
  var packs = {}, cache = {};
  var RE = /^(?:\.\/)?(.+\/)(-?\d+)_(-?\d+)\.js(?:\?.*)?$/;
  function later(f) { setTimeout(f, 0); }
  function fire(el, type) { try { el.dispatchEvent(new Event(type)); } catch (e) {} }   // runs el.onload / el.onerror too
  window.__KP = function (dir, id, list) {
    for (var i = 0; i < list.length; i++) cache[dir + list[i][0]] = list[i];
    var p = packs[dir + id]; if (p) { p.st = 2; var w = p.w; p.w = []; w.forEach(function (f) { f(); }); }
  };
  function loadPack(dir, id, cb) {
    var k = dir + id, p = packs[k] || (packs[k] = { st: 0, w: [] });
    p.w.push(cb); if (p.st === 1) return;
    p.st = 1;
    var s = document.createElement('script'); s.src = dir + 'p' + id + '.js'; s.async = true;
    s.onload = function () { s.remove(); if (p.st === 1) { p.st = 2; var w = p.w; p.w = []; w.forEach(function (f) { f(); }); } };
    s.onerror = function () { s.remove(); p.st = 9; var w = p.w; p.w = []; w.forEach(function (f) { f(); }); };
    ORIG.call(document.head, s);
  }
  function handle(el, dir, x, z) {
    var m = M[dir], n = m.n, id = Math.floor(x / n) + '_' + Math.floor(z / n), key = x + '_' + z;
    if (!m.packs[id]) { later(function () { fire(el, 'error'); }); return; }
    function deliver(retry) {
      var t = cache[dir + key];
      if (t) {
        delete cache[dir + key];
        try { var f = window[t[1]]; if (typeof f === 'function') f(t[0], t[2]); } catch (e) { console.error(e); }
        fire(el, 'load'); return;
      }
      var p = packs[dir + id];
      if (retry && p && p.st === 2) { p.st = 0; loadPack(dir, id, function () { deliver(false); }); return; }  // pack used up earlier: load it again (browser cache)
      fire(el, 'error');
    }
    var p = packs[dir + id];
    if (p && p.st === 2) later(function () { deliver(true); });
    else loadPack(dir, id, function () { deliver(false); });
  }
  var ORIG = Node.prototype.appendChild;
  Node.prototype.appendChild = function (el) {
    if (el && el.tagName === 'SCRIPT') {
      var src = el.getAttribute('src'), m = src && RE.exec(src);
      if (m && M[m[1]]) { handle(el, m[1], +m[2], +m[3]); return el; }
    }
    return ORIG.apply(this, arguments);
  };
})();
"""

HIDE_CSS = ('#dl,#upd,#updBox,#ucheck,#umsg,#site,.site,.cg-hide{display:none!important}'
            '.cg-en{font:600 13px/1.3 Rajdhani,"Segoe UI",system-ui,sans-serif;letter-spacing:.4px;opacity:.85;margin:4px 0 6px;text-align:center}')

# ----------------------------------------------------------------------------------------------- game rules
# CG_CONFIG rules (JS) per game. H.vis(sel) = element shown, H.body(cls) = class on <body>.
CFG_RACER = """{
  loaded: function (H) { return document.readyState === 'complete' && H.vis('#menu'); },
  playing: function (H) { return !H.vis('#menu') && !H.vis('#pause') && !H.vis('#over') && !H.vis('#gres') && (H.vis('#hud') || H.vis('#ghud')); },
  win: function (H) { return H.vis('#gres') && /^\\s*1|YOU WIN/i.test(H.text('#r-t')); }
}"""
CFG_DANGAL = """{
  loaded: function (H) { return document.readyState === 'complete' && !H.vis('#load'); },
  playing: function (H) { return H.body('fighting') && !H.vis('#pausep') && !H.vis('#over') && !H.vis('#start'); },
  win: function (H) { return H.vis('#over') && /jeet|champion|you won/i.test(H.text('#oT')); }
}"""
CFG_FLIGHT = """{
  loaded: function (H) { return document.readyState === 'complete' && !H.vis('#load'); },
  playing: function (H) { return H.body('flying') && !H.vis('#start') && !H.vis('#pauseP') && !H.vis('#crash') && !H.vis('#res') && !H.vis('#mapP') && !H.vis('#fres') && !H.vis('#fmis'); },
  win: function (H) { return (H.vis('#res') && !/nakaam|fail/i.test(H.text('#rT'))) || (H.vis('#fres') && /kamyab|complete/i.test(H.text('#frT'))); }
}"""
CFG_KARACHI = """{
  loaded: function (H) { return document.readyState === 'complete' && !H.vis('#load'); },
  playing: function (H) { return H.body('playing') && !H.vis('#start') && !H.vis('#load') && !H.vis('#fmap') && !H.vis('#mlist') && !H.vis('#res'); },
  win: function (H) { var r = H.$('#res'); return !!r && H.vis(r) && r.classList.contains('win'); }
}"""
CFG_HUB = """{
  loaded: function (H) { return document.readyState === 'complete' && !!window.__mg && !H.vis('#load'); },
  playing: function (H) { var m = window.__mg; return !!m && m.state === 'game' && !H.vis('#ov') && !H.vis('#load'); },
  hook: function (CG) {
    var m = window.__mg; if (!m || !m.MG) return false;
    var MG = m.MG, over = MG.over;
    MG.over = function (o) { try { if (o && o.win && m.state !== 'over') CG.happytime(); } catch (e) {} return over.apply(this, arguments); };
    return true;
  }
}"""

COMMON_SUBS = []   # (regex, replacement, label) applied to every index.html (see web_transform)

BIG = {
    'mushtari-racer': dict(
        title='Mushtari Racer', cfg=CFG_RACER, three='three.min.js', i18n_js=['cars.js'],
        subs=[
            ('<div id="site">mushtaritrader.com</div>', '<div id="site"></div>', 'website name in the HUD corner'),
            ('<br>mushtaritrader.com</div>', '</div>', 'website name under the street-run help'),
            ("x.fillText('mushtaritrader.com',", "x.fillText('MUSHTARI RACER',", 'website name painted on a roadside billboard -> MUSHTARI RACER'),
        ],
        subtitle=(r'(<div class="t3" id="t3">.*?</div>)', 'Motorway Grand Prix and night street racing'),
    ),
    'mushtari-dangal': dict(
        title='Mushtari Fight', cfg=CFG_DANGAL, three='vendor/three.min.js', copy_three=False,
        subs=[("'MUSHTARITRADER.COM'", "'MUSHTARI FIGHT'", 'MUSHTARITRADER.COM on the arena LED ribbon -> MUSHTARI FIGHT')],
        subtitle=(r'(<div class="ur">[^<]*</div>)', 'Cartoon wrestling tournament: win the champion belt'),
    ),
    'mushtari-flight': dict(
        title='Mushtari Flight Simulator', cfg=CFG_FLIGHT, three='three.min.js', packs=['kdata/t'],
        subtitle=(r'(<h1>MUSHTARI<span>FLIGHT SIMULATOR</span></h1>)', 'Fly over Karachi and all of Pakistan'),
    ),
    'mushtari-fight': dict(
        title='Mushtari Jet Fighter', cfg=CFG_FLIGHT, three='three.min.js', packs=['kdata/t'],
        subtitle=None,   # the mission heading itself is translated to English (i18n/mushtari-fight.json)
    ),
    'mushtari-karachi': dict(
        title='Mushtari Karachi', cfg=CFG_KARACHI, three='three.min.js', packs=['kdata/t', 'kdata/b'],
        subtitle=(r'(<h1>MUSHTARI KARACHI</h1>)', 'Open-world city adventure on the real map of Karachi'),
    ),
}

HUB = 'mushtari-games'
HUB_TITLES = {   # id -> (web title, english subtitle for <meta description>)
    'pinball': ('Mushtari Pinball', 'Neon pinball with Jupiter bumpers, drop targets and a jackpot.'),
    'puzzle': ('Jodo Puzzle', 'Sliding-tile picture puzzle in 3x3, 4x4 or 5x5.'),
    'solitaire': ('Mushtari Solitaire', 'Classic Klondike solitaire, draw 1 or draw 3.'),
    'roller': ('Gola Daud', '3D ball rolling on an endless sky track.'),
    'splitter': ('Do Hisse', 'Split falling balls into their two colours and drop each half into its gate.'),
    'fruit': ('Phal Kaato', 'Swipe to slice fruit, avoid the rotten tomatoes.'),
    'kitchen': ('Ammi ka Kitchen', 'Time-management cooking with 26 desi dishes.'),
    'ludo': ('Mushtari Ludo', 'Classic Ludo against the computer or pass-and-play.'),
    'blocks': ('Mushtari Blocks', '8x8 block puzzle: fill rows and columns to clear them.'),
    'rung': ('Mushtari Rung', 'Court Piece (Rung) card game with a partner against two computer players.'),
    'moti': ('Mushtari Moti', 'Marble-chain shooter with 35 levels.'),
    'lafz': ('Mushtari Lafz', 'Word search in English and Roman Urdu.'),
    'bhaag': ('Mushtari Bhaag', '3D endless runner through a busy bazaar.'),
}

# Roman Urdu marker words (shared with i18n_tool.js / test_web.js): a UI string with any of these is counted as non-English
_UW = json.loads((Path(__file__).resolve().parent / 'i18n' / 'urdu_words.json').read_text(encoding='utf-8'))
URDU = set(_UW['words'])


# ----------------------------------------------------------------------------------------------- helpers
def log(*a):
    print(*a, flush=True)


def ignore_names(_dir, names):
    return [n for n in names if n in SKIP_NAMES or n.endswith(SKIP_SUFFIX)]


def copy_game(src: Path, dst: Path, skip_dirs=()):
    if dst.exists():
        shutil.rmtree(dst)
    skip = {(src / d).resolve() for d in skip_dirs}

    def ign(d, names):
        out = ignore_names(d, names)
        out += [n for n in names if (Path(d) / n).resolve() in skip]
        return out
    shutil.copytree(src, dst, ignore=ign)


def copy_fonts(dst: Path, html=''):
    if 'fonts.googleapis.com/css2' not in html or not (FONTS / 'fonts.css').exists():
        return False
    fd = dst / 'fonts'
    fd.mkdir(exist_ok=True)
    for f in FONTS.iterdir():
        if f.suffix in ('.woff2', '.css', '.txt'):
            shutil.copy2(f, fd / f.name)
    return True


def sub_once(html, old, new, label, removed, warnings, regex=False):
    if regex:
        html2, n = re.subn(old, new, html, count=1, flags=re.S)
    else:
        n = html.count(old)
        html2 = html.replace(old, new)
    if n:
        removed.append(label)
    else:
        warnings.append('not found (source changed?): ' + label)
    return html2


def web_transform(html, title, cfg_js, three_path, subs, subtitle, removed, warnings, fonts_ok, extra_head=''):
    # 1. strip the search meta (mentions the Android app)
    html, n = re.subn(r'\s*<meta name="claude:search"[^>]*>', '', html)
    if n: removed.append('meta claude:search (Android app text)')
    # 2. fonts: Google Fonts -> local copy (fonts/fonts.css, SIL OFL)
    html, n1 = re.subn(r'\s*<link rel="preconnect" href="https://fonts\.(?:googleapis|gstatic)\.com"[^>]*>', '', html)
    html, n2 = re.subn(r'<link[^>]+href="https://fonts\.googleapis\.com/css2[^"]*"[^>]*>',
                       '<link rel="stylesheet" href="fonts/fonts.css">' if fonts_ok else '', html)
    if n2: removed.append('Google Fonts CDN link (fonts bundled locally)' if fonts_ok else 'Google Fonts CDN link (system fonts)')
    # 3. three.js from cdnjs -> local copy
    n = html.count(THREE_CDN)
    if n:
        html = html.replace(THREE_CDN, three_path)
        removed.append('three.js r128 from cdnjs -> local %s' % three_path)
    # 4. app update check: it only runs when the user agent has MGVC/<versionCode> (Android app); make it never match
    n = html.count('MGVC\\/(\\d+)')
    if n:
        html = html.replace('MGVC\\/(\\d+)', 'MGVC_WEB_BUILD_OFF\\/(\\d+)')
        removed.append('in-app update check (disabled, %d place%s)' % (n, 's' if n > 1 else ''))
    html, n = re.subn(r"https://mushtaritrader\.com[^'\"`\s]*", '', html)
    if n: removed.append('mushtaritrader.com update URLs (%d)' % n)
    # 5. APK download links -> empty hidden placeholder that keeps the id for the game script
    def apk(m):
        idm = re.search(r'\bid="([^"]+)"', m.group(0))
        return '<a%s class="cg-hide" aria-hidden="true" tabindex="-1"></a>' % (' id="%s"' % idm.group(1) if idm else '')
    html, n = re.subn(r'<a\b[^>]*href="https?://[^"]*\.apk"[^>]*>.*?</a>', apk, html, flags=re.S)
    if n: removed.append('"Download APK" button (%d)' % n)
    # 6. per-game text
    for old, new, label in subs:
        html = sub_once(html, old, new, label, removed, warnings)
    if re.search(r'mushtaritrader', html, re.I):
        n = len(re.findall(r'mushtaritrader\.com', html, re.I))
        html = re.sub(r'mushtaritrader\.com', title.upper(), html, flags=re.I)
        removed.append('other website-name text -> %s (%d)' % (title.upper(), n))
    if subtitle:
        pat, text = subtitle
        html = sub_once(html, pat, r'\1<div class="cg-en">%s</div>' % text, 'English subtitle on the title screen: "%s"' % text,
                        [], warnings, regex=True)
    # 7. head: hide CSS, CG config, SDK tag, adapter
    head = ('\n<style id="cg-web">%s</style>\n<script>window.CG_CONFIG = %s;</script>\n'
            '<script async id="cg-sdk" src="%s"></script>\n<script src="cg.js"></script>\n%s'
            % (HIDE_CSS, cfg_js, SDK_URL, extra_head))
    m = re.search(r'<meta charset="[^"]*">', html, re.I)
    if not m:
        m = re.search(r'<head[^>]*>', html, re.I)
    html = html[:m.end()] + head + html[m.end():]
    return html


def pack_tiles(game_src: Path, dst: Path, dirs, budget_other):
    """Merge kdata/<dir>/X_Z.js tiles into pX_Z.js packs. Returns (manifest, info, loose_count)."""
    R = re.compile(r'^\s*([A-Za-z_$][\w$]*)\(\s*"([^"\\]*)"\s*,\s*"([^"\\]*)"\s*\)\s*;?\s*$', re.S)
    tiles = {}
    loose = {}
    for d in dirs:
        tiles[d] = []
        loose[d] = []
        for f in sorted((game_src / d).iterdir()):
            mm = re.fullmatch(r'(-?\d+)_(-?\d+)\.js', f.name)
            s = f.read_text(encoding='utf-8', errors='strict') if mm else None
            m = R.match(s) if s is not None else None
            if mm and m and m.group(2) + '.js' == f.name:
                tiles[d].append((int(mm.group(1)), int(mm.group(2)), m.group(2), m.group(1), m.group(3)))
            else:
                loose[d].append(f)
    n = 2
    while True:
        cnt = sum(len({(x // n, z // n) for x, z, *_ in tiles[d]}) for d in dirs)
        if cnt + budget_other <= FILE_BUDGET or n >= 16:
            break
        n += 1
    manifest, info = {}, {}
    for d in dirs:
        out = dst / d
        out.mkdir(parents=True, exist_ok=True)
        groups = {}
        for x, z, key, fn, data in tiles[d]:
            groups.setdefault('%d_%d' % (x // n, z // n), []).append([key, fn, data])
        for pid, lst in groups.items():
            js = '__KP(%s,%s,%s);\n' % (json.dumps(d + '/'), json.dumps(pid), json.dumps(lst, separators=(',', ':')))
            (out / ('p%s.js' % pid)).write_text(js, encoding='utf-8')
        for f in loose[d]:
            shutil.copy2(f, out / f.name)
        manifest[d + '/'] = {'n': n, 'packs': {p: 1 for p in groups}}
        info[d] = '%d tiles -> %d packs of up to %dx%d' % (len(tiles[d]), len(groups), n, n)
    return manifest, info, sum(len(v) for v in loose.values())


def count_files(d: Path):
    files = [p for p in d.rglob('*') if p.is_file()]
    return len(files), sum(p.stat().st_size for p in files)


def zip_dir(d: Path, zpath: Path):
    if zpath.exists():
        zpath.unlink()
    with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p in sorted(d.rglob('*')):
            if p.is_file():
                z.write(p, p.relative_to(d).as_posix())
    return zpath.stat().st_size


def lang_report(html_paths, js_paths):
    """Rough estimate of how much UI text is Roman Urdu: HTML text nodes + JS string literals that look like UI text."""
    segs = []
    for p in html_paths:
        s = p.read_text(encoding='utf-8', errors='ignore')
        s = re.sub(r'<script\b.*?</script>|<style\b.*?</style>|<!--.*?-->', ' ', s, flags=re.S | re.I)
        for t in re.findall(r'>([^<>]+)<', s):
            t = re.sub(r'&[a-z#0-9]+;', ' ', t).strip()
            if re.search(r'[A-Za-z]{2,}', t):
                segs.append(t)
    code = ''
    for p in html_paths:
        code += '\n'.join(re.findall(r'<script\b[^>]*>(.*?)</script>', p.read_text(encoding='utf-8', errors='ignore'), flags=re.S))
    for p in js_paths:
        if p.stat().st_size < 400_000:
            code += '\n' + p.read_text(encoding='utf-8', errors='ignore')
    for q, body in re.findall(r"(['`])((?:(?!\1)[^\\\n]|\\.){6,160}?)\1", code):
        t = re.sub(r'\$\{[^}]*\}|<[^>]+>', ' ', body)
        words = re.findall(r"[A-Za-z']+", t)
        if len(words) >= 2 and ' ' in t and not re.search(r'[{};=()]|^\s*[\w-]+:\s|#[0-9a-f]{3}|px\b|rgba?\(', t):
            segs.append(t.strip())
    seen, uniq = set(), []
    for t in segs:
        if t not in seen:
            seen.add(t); uniq.append(t)
    keep = re.compile(r'\b(' + '|'.join(re.escape(k) for k in _UW['keep']) + r')\b', re.I)
    urdu = [t for t in uniq if re.search(r'[\u0600-\u06ff]', t) or any(w.lower().strip("'") in URDU for w in re.findall(r"[A-Za-z']+", keep.sub(' ', t)))]
    words_all = sum(len(re.findall(r'[A-Za-z]+', t)) for t in uniq)
    words_ur = sum(len(re.findall(r'[A-Za-z]+', t)) for t in urdu)
    return {'ui_strings': len(uniq), 'roman_urdu_strings': len(urdu),
            'roman_urdu_pct': round(100 * len(urdu) / max(1, len(uniq))),
            'words': words_all, 'roman_urdu_words_pct': round(100 * words_ur / max(1, words_all)),
            'examples': urdu[:6]}


def final_scan(d: Path):
    """Things that must not be in a CrazyGames build."""
    bad = []
    for p in d.rglob('*'):
        if not p.is_file() or p.suffix not in ('.html', '.js', '.css'):
            continue
        s = p.read_text(encoding='utf-8', errors='ignore')
        rel = p.relative_to(d).as_posix()
        if p.name in ('three.min.js', 'FastNoiseLite.js', 'GLTFLoader.js') or rel.startswith('kdata/') and p.name != 'kpack.js':
            continue
        for pat, what in [(r'mushtaritrader', 'website name'), (r'/[\w.-]+\.apk\b', 'APK file link'),
                          (r'cdnjs\.cloudflare|fonts\.googleapis|fonts\.gstatic|unpkg\.com|jsdelivr', 'CDN'),
                          (r'href="https?://', 'external href'), (r'raw\.githubusercontent|github\.com/mushtari1', 'repo link')]:
            for m in re.finditer(pat, s, re.I):
                line = s.count('\n', 0, m.start()) + 1
                ctx = s[max(0, m.start() - 60): m.end() + 60].replace('\n', ' ')
                bad.append('%s:%d %s: ...%s...' % (rel, line, what, ctx))
    return bad



# ----------------------------------------------------------------------------------------------- English UI
def load_dicts(paths):
    d = {}
    for p in paths:
        if p.exists():
            d.update(json.loads(p.read_text(encoding='utf-8')))
    return d


def translate(name, dst: Path, files, dict_paths, removed, warnings):
    """English UI: replace whole Roman Urdu string literals / text nodes in the copied files (i18n_tool.js), and write
    i18n.js, the runtime fallback (exact-text map for DOM text nodes and canvas text) that index.html loads first."""
    dict_paths = [p for p in dict_paths if p.exists()]
    if not dict_paths:
        warnings.append('no English dictionary (i18n/%s.json)' % name)
        return {}
    rep_path = dst / '.i18n_report.json'
    cmd = ['node', str(I18N_TOOL), 'apply', '--dict', ','.join(str(p) for p in dict_paths), '--report', str(rep_path)] + [str(f) for f in files]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        warnings.append('i18n_tool failed: ' + (r.stderr or r.stdout)[-400:])
        return {}
    rep = json.loads(rep_path.read_text(encoding='utf-8'))
    rep_path.unlink()
    d = load_dicts(dict_paths)
    keep = set(d.get('@keep', []))
    rt = {}
    for k, v in d.items():
        if k.startswith('@') or k.startswith('_') or '<' in k or '${' in k or not isinstance(v, str):
            continue
        k2, v2 = ' '.join(htmlmod.unescape(k).split()), htmlmod.unescape(v)
        if k2 and k2 != v2 and '<' not in v2:
            rt[k2] = v2
    for k in list(rt):           # no chains (A -> B -> C)
        if rt[k] in rt:
            del rt[k]
    (dst / 'i18n.js').write_text(I18N_RUNTIME.read_text(encoding='utf-8').replace('__DICT__', json.dumps(rt, ensure_ascii=False, separators=(',', ':'))), encoding='utf-8')
    script = lambda t: re.search(r'[\u0600-\u06ff]', t) and not re.search(r'[A-Za-z]{3}', t)
    left = {f: [t for t in l if t not in keep and not script(t)] for f, l in rep['leftovers'].items()}
    left = {f: l for f, l in left.items() if l}
    decor = sorted({t for l in rep['leftovers'].values() for t in l if script(t)})
    nleft = sum(len(l) for l in left.values())
    removed.append('English UI: %d text replacements (%d dictionary entries used), runtime fallback i18n.js (%d entries)'
                   % (rep['replacements'], rep['translated_keys'], len(rt)))
    if rep['unused_raw']:
        warnings.append('i18n raw patches not found (source changed?): %s' % rep['unused_raw'])
    if rep['errors']:
        warnings.append('i18n parse errors: %s' % rep['errors'][:3])
    return dict(replacements=rep['replacements'], translated_keys=rep['translated_keys'], runtime_entries=len(rt),
                leftovers=nleft, leftover_text=left, urdu_script_text=decor, skipped_id_like=rep['skipped'][:40], comparisons=rep['cmp'][:40])

# ----------------------------------------------------------------------------------------------- builders
def build_big(name, cfgd, out: Path):
    src = GAMES / name
    dst = out / name
    removed, warnings = [], []
    packs = cfgd.get('packs', [])
    copy_game(src, dst, skip_dirs=packs)
    fonts_ok = copy_fonts(dst, (src / 'index.html').read_text(encoding='utf-8'))
    if cfgd.get('copy_three', True):
        shutil.copy2(src / 'android' / 'three.min.js', dst / 'three.min.js')
    (dst / 'cg.js').write_text(CG_JS, encoding='utf-8')
    extra = I18N_TAG
    info = {}
    if packs:
        other, _ = count_files(dst)
        manifest, info, nloose = pack_tiles(src, dst, packs, other + 2)
        (dst / 'kpack.js').write_text(KPACK_JS.replace('__MANIFEST__', json.dumps(manifest, separators=(',', ':'))), encoding='utf-8')
        extra += '<script src="kpack.js"></script>\n'
        for d, s in info.items():
            removed.append('packed %s: %s' % (d, s))
        if nloose:
            warnings.append('%d tile files could not be packed (copied as they are)' % nloose)
    html = (src / 'index.html').read_text(encoding='utf-8')
    html = web_transform(html, cfgd['title'], cfgd['cfg'], cfgd['three'], cfgd.get('subs', []), cfgd.get('subtitle'),
                         removed, warnings, fonts_ok, extra)
    (dst / 'index.html').write_text(html, encoding='utf-8')
    # brand text in other first-party js (e.g. cars.js); data and vendor files are left alone
    for p in dst.glob('*.js'):
        if p.name in ('three.min.js', 'cg.js', 'kpack.js'):
            continue
        s = p.read_text(encoding='utf-8', errors='ignore')
        if re.search(r'mushtaritrader\.com', s, re.I):
            p.write_text(re.sub(r'mushtaritrader\.com', cfgd['title'].upper(), s, flags=re.I), encoding='utf-8')
            removed.append('website name in %s' % p.name)
    tr = translate(name, dst, [dst / 'index.html'] + [dst / f for f in cfgd.get('i18n_js', [])], [I18N / (name + '.json')], removed, warnings)
    js = [p for p in dst.glob('*.js') if p.name not in ('three.min.js', 'cg.js', 'kpack.js', 'carbodies.js', 'i18n.js', 'vehicles.js')]
    return finish(name, cfgd['title'], dst, out, removed, warnings, lang_report([dst / 'index.html'], js), tr)


def hub_games():
    """id -> js file, read from the hub's js/*.js (MG.register({ id: '...' }))."""
    res = {}
    srcs = {p.name: p.read_text(encoding='utf-8', errors='ignore') for p in sorted((GAMES / HUB / 'js').glob('*.js'))
            if p.name != 'bhaag_models.js'}
    # globals one game file shares with others (window.MG_SPARKLE = ... in puzzle.js is used by fruit.js)
    exports = {}
    for f, s in srcs.items():
        for name in re.findall(r'window\.([A-Z][A-Z0-9_]{2,})\s*=', s):
            exports[name] = f
    for f, s in srcs.items():
        m = re.search(r"MG\.register\(\{\s*id:\s*'(\w+)'\s*,\s*name:\s*'([^']+)'(.*?)\n", s, re.S)
        if m:
            deps = sorted({ef for name, ef in exports.items() if ef != f and re.search(r'(?<![\w.])' + name + r'\b', s)})
            res[m.group(1)] = dict(file=f, name=m.group(2), need3d='need3d: true' in m.group(3), deps=deps,
                                   cards='CARDS' in s, gltf='GLTFLoader' in s, models='bhaag_models' in s)
    return res


def gid_of(js_file):
    for g, m in hub_games().items():
        if m['file'] == js_file:
            return g
    return Path(js_file).stem


def build_hub_game(gid, meta, out: Path):
    src = GAMES / HUB
    name = 'mushtari-' + gid
    dst = out / name
    if dst.exists():
        shutil.rmtree(dst)
    dst.mkdir(parents=True)
    removed, warnings = [], []
    title, desc = HUB_TITLES.get(gid, (meta['name'], meta['name']))
    (dst / 'js').mkdir()
    html = (src / 'index.html').read_text(encoding='utf-8')
    # shared helper files (no MG.register, e.g. fx.js, cards.js) are always kept; of the game files only this one
    tagged = re.findall(r'<script src="js/([\w]+\.js)"></script>', html)
    shared = [f for f in tagged if (src / 'js' / f).exists() and 'MG.register' not in (src / 'js' / f).read_text(encoding='utf-8', errors='ignore')]
    files = shared + meta['deps'] + [meta['file']]
    if meta['deps']:
        removed.append('kept %s because %s uses its shared drawing helpers (its game stays unreachable)' % (', '.join(meta['deps']), meta['file']))
    if meta['models']:
        files.append('bhaag_models.js')
    for f in files:
        shutil.copy2(src / 'js' / f, dst / 'js' / f)
    if meta['gltf']:
        shutil.copytree(src / 'js' / 'vendor', dst / 'js' / 'vendor')
    if meta['need3d']:
        shutil.copy2(src / 'android' / 'three.min.js', dst / 'three.min.js')
    for ic in ('icon-192.png',):
        if (src / ic).exists():
            shutil.copy2(src / ic, dst / ic)
    fonts_ok = copy_fonts(dst, html)
    (dst / 'cg.js').write_text(CG_JS, encoding='utf-8')
    # keep only this game's script tags
    keep = set(['js/' + f for f in files if f != 'bhaag_models.js'])
    def scr(m):
        return m.group(0) if m.group(1) in keep else ''
    html, n = re.subn(r'<script src="(js/[\w]+\.js)"></script>\n?', scr, html)
    removed.append('hub menu with the other 12 games (only %s%s is included)' % (meta['file'], (' + shared ' + ', '.join(shared)) if shared else ''))
    html = sub_once(html, '<div id="menu">', '<div id="menu" class="hide">', 'hub menu hidden', [], warnings)
    html = sub_once(html, "const g = QS.get('g');", "const g = QS.get('g') || %s;" % json.dumps(gid), 'auto-start', [], warnings)
    html = sub_once(html, 'function goMenu() {',
                    'function goMenu() {\n  { const one = GAMES.find(x => x.id === %s); if (one && !QS.get(\'icon\')) { hidePanel(); $(\'menu\').classList.add(\'hide\'); startGame(one); return; } }' % json.dumps(gid),
                    'Home goes back to the start of this game instead of the hub menu', [], warnings)
    html = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % title, html, count=1)
    html = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % desc, html, count=1)
    html, n = re.subn(r'<div class="foot">[^<]*</div>', '', html)
    if n: removed.append('"Koi ads nahi" footer text')
    subs = [('<div class="site">mushtaritrader.com</div>', '', 'website name under the hub menu')]
    html = web_transform(html, title, CFG_HUB, 'three.min.js', subs, None, removed, warnings, fonts_ok, I18N_TAG)
    (dst / 'index.html').write_text(html, encoding='utf-8')
    for p in (dst / 'js').glob('*.js'):
        s = p.read_text(encoding='utf-8', errors='ignore')
        if re.search(r'mushtaritrader\.com', s, re.I):
            p.write_text(re.sub(r'mushtaritrader\.com', title.upper(), s, flags=re.I), encoding='utf-8')
            removed.append('website name drawn in the game (%s) -> %s' % (p.name, title.upper()))
    tr = translate(name, dst, [dst / 'index.html'] + [dst / 'js' / f for f in files if f != 'bhaag_models.js'],
                   [I18N / 'common.json', I18N / (name + '.json')] + [I18N / ('mushtari-%s.json' % gid_of(f)) for f in meta['deps']], removed, warnings)
    js = [dst / 'js' / meta['file']]
    return finish(name, title, dst, out, removed, warnings, lang_report([dst / 'index.html'], js), tr)


def finish(name, title, dst, out, removed, warnings, lang, i18n=None):
    nfiles, nbytes = count_files(dst)
    bad = final_scan(dst)
    if nfiles > MAX_FILES:
        warnings.append('TOO MANY FILES: %d > %d' % (nfiles, MAX_FILES))
    if nbytes > 250 * 1024 * 1024:
        warnings.append('TOO BIG: %.1f MB > 250 MB' % (nbytes / 1048576))
    if not (dst / 'index.html').exists():
        warnings.append('no index.html at the root')
    zsize = zip_dir(dst, out / (name + '.zip'))
    rep = dict(game=name, title=title, folder=str(dst), zip=str(out / (name + '.zip')), zip_bytes=zsize,
               files=nfiles, bytes=nbytes, removed=removed, warnings=warnings, scan=bad, lang=lang, i18n=i18n or {})
    log('%-22s %4d files  %6.1f MB  zip %6.1f MB  EN %4d repl, %3d left  %s%s' % (name, nfiles, nbytes / 1048576, zsize / 1048576,
        (i18n or {}).get('replacements', 0), (i18n or {}).get('leftovers', 0),
        ('WARN %d ' % len(warnings)) if warnings else '', ('SCAN %d' % len(bad)) if bad else ''))
    return rep


def make_covers(out: Path, names, reports):
    """1920x1080 cover candidates: a real in-game screenshot with the title on top."""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    cdir = out / 'covers'
    cdir.mkdir(exist_ok=True)
    font_path = FONTS / 'RussoOne-Regular.ttf'
    made = []
    for n in names:
        shots = out / 'shots'
        src = next((p for p in (shots / (n + '-play.png'), shots / (n + '.png')) if p.exists()), None)
        if not src:
            log('no screenshot for', n); continue
        title = reports.get(n, {}).get('title') or n
        im = Image.open(src).convert('RGB').resize((1920, 1080), Image.LANCZOS)
        ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for y in range(620, 1080):   # dark band at the bottom so the title reads on any picture
            d.line([(0, y), (1920, y)], fill=(6, 8, 24, int(215 * min(1, (y - 620) / 300))))
        im = Image.alpha_composite(im.convert('RGBA'), ov)
        words = title.upper().split(' ', 1)
        size = 150 if len(title) <= 16 else 120 if len(title) <= 22 else 100
        f1 = ImageFont.truetype(str(font_path), size) if font_path.exists() else ImageFont.load_default()
        f0 = ImageFont.truetype(str(font_path), int(size * .5)) if font_path.exists() else f1
        d = ImageDraw.Draw(im)
        x, y = 90, 1080 - 90
        line2 = words[1] if len(words) > 1 else words[0]
        line1 = words[0] if len(words) > 1 else ''
        bb = d.textbbox((0, 0), line2, font=f1)
        y2 = y - (bb[3] - bb[1])
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
        if line1:
            sd.text((x + 6, y2 - int(size * .72) + 6), line1, font=f0, fill=(0, 0, 0, 200))
        sd.text((x + 8, y2 - bb[1] + 8), line2, font=f1, fill=(0, 0, 0, 220))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(6)))
        d = ImageDraw.Draw(im)
        if line1:
            d.text((x, y2 - int(size * .72)), line1, font=f0, fill=(255, 210, 74, 255))
        d.text((x, y2 - bb[1]), line2, font=f1, fill=(255, 255, 255, 255), stroke_width=4, stroke_fill=(120, 40, 0, 255))
        dst = cdir / (n + '-cover-1920x1080.png')
        im.convert('RGB').save(dst, optimize=True)
        for i, sp in enumerate([p for p in (shots / (n + '-play.png'), shots / (n + '.png'), shots / (n + '-menu.png')) if p.exists()], 1):
            Image.open(sp).convert('RGB').resize((1920, 1080), Image.LANCZOS).save(cdir / ('%s-screenshot-%d.png' % (n, i)), optimize=True)
        made.append(str(dst))
    log('covers:', len(made), 'in', cdir)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('games', nargs='*', help='game folder names (mushtari-racer) or hub game ids (pinball); default all')
    ap.add_argument('--out', default=str(DEFAULT_OUT))
    ap.add_argument('--list', action='store_true')
    ap.add_argument('--covers', action='store_true', help='only make cover PNGs from <out>/shots (no build)')
    a = ap.parse_args()
    hub = hub_games()
    names = list(BIG) + ['mushtari-' + g for g in hub]
    if a.list:
        print('\n'.join(names)); return
    want = a.games or names
    want = [w if w.startswith('mushtari-') else 'mushtari-' + w for w in want]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    repf = out / 'build_report.json'
    reports = json.loads(repf.read_text()) if repf.exists() else {}
    if a.covers:
        make_covers(out, want, reports); return
    for w in want:
        if w in BIG:
            reports[w] = build_big(w, BIG[w], out)
        elif w[len('mushtari-'):] in hub:
            reports[w] = build_hub_game(w[len('mushtari-'):], hub[w[len('mushtari-'):]], out)
        else:
            log('unknown game:', w); sys.exit(2)
    repf.write_text(json.dumps(reports, indent=1, ensure_ascii=False))
    for r in (reports[w] for w in want):
        for x in r['warnings']:
            log('  [%s] WARNING %s' % (r['game'], x))
        for x in r['scan'][:8]:
            log('  [%s] SCAN %s' % (r['game'], x))
    log('report:', repf)


if __name__ == '__main__':
    main()
