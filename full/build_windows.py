#!/usr/bin/env python3
# build_windows.py — Captain Rick's Ghost Detector: WINDOWS + MENUS rebuild.
#
# The Captain's interface law (ruled Dec 23, 2026, after hands-on testing):
#   1. EVERY instrument gets its OWN full window/screen — no stacking tools
#      in one long scroll.
#   2. EVERY instrument's screen carries its OWN nice-sized GRAPH plus its
#      load meters (green -> yellow -> red, the fleet load-meter doctrine).
#   3. Navigation is LAYERED: first screen = INDEX -> menus -> sub-menus ->
#      down the layers -> each tool opens on its own screen. One press back
#      to the INDEX from anywhere. Only the open screen runs live.
#   4. NOTHING is removed: every tool, honesty label, sound and feature of
#      the standing v1.51.2 build is re-housed into windows, word for word.
#      NO cookie cleaner in the Ghost Detector, ever (standing rule).
#
# How it works: this script reads ghost-detector-panel.html, lifts each
# standing block (EMF instrument, each .tool, each .lib) out of the scroll
# UNCHANGED, and re-houses each one inside its own <section class="screen">.
# It adds: a nav bar (INDEX / BACK / title), an INDEX screen, menu screens,
# a per-screen display block (graph canvas + load meter), the window CSS,
# and one new script module (navigation + graphs + load meters + the
# power-saving auto-stop). The panel's own scripts are not edited at all —
# the new module taps the panel's existing hooks (window.GDFieldFeed,
# window.GDSession, window.GDSessionWords) exactly as they were left.
#
# Run:  python3 build_windows.py
# In:   ghost-detector-panel.html  (the standing build, backed up first)
# Out:  ghost-detector-panel.html  (restructured, same file name)
#       pre-windows-backup/ghost-detector-panel-v1512-scroll.html
#
# AARPOTECH — our own code. License: see LICENSE.txt.

import re, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'ghost-detector-panel.html')
BACKUP_DIR = os.path.join(HERE, 'pre-windows-backup')
BACKUP = os.path.join(BACKUP_DIR, 'ghost-detector-panel-v1512-scroll.html')

html = open(SRC, encoding='utf-8').read()
orig_len = len(html)

# ---------------------------------------------------------------- extraction
def div_end(s, start):
    """Index just past the </div> that matches the <div at s[start:]."""
    depth = 0
    for m in re.finditer(r'<div\b[^>]*>|</div>', s[start:]):
        if m.group(0).startswith('</'):
            depth -= 1
        else:
            depth += 1
        if depth == 0:
            return start + m.end()
    raise ValueError('unbalanced <div> at %d' % start)

def block(s, marker):
    i = s.index(marker)
    return s[i:div_end(s, i)]

# Anchor points, in body order.
i_ant   = html.index('<div class="antenna-row">')
i_belt  = html.index('<div class="lib" id="toolBelt">')
i_sound = html.index('<div class="lib" id="soundLib">')
i_word  = html.index('<div class="lib" id="wordLib">')
i_bible = html.index('<div class="lib" id="bibleLib">')
i_ent   = html.index('<div class="lib" id="entityLib">')
i_book  = html.index('<div class="lib" id="bookLib">')
i_upd   = html.index('<div class="lib" id="updatesBox">')
i_hon   = html.index('<div class="honest">')
hon_end = div_end(html, i_hon)

head = html[:i_ant]                    # doctype, CSS, plate, lamp/status row
tail = html[hon_end:]                  # "\n</div>\n<script ..." — .unit close + scripts
assert re.match(r'\s*</div>', tail), 'tail does not start with .unit close'
tail = re.sub(r'^\s*</div>', '', tail, count=1)

emf_seg   = html[i_ant:i_belt]         # antenna, banner, readouts, bar, lights,
                                       # peak meter, tuning, buttons, radar+log
belt_seg  = html[i_belt:i_sound]       # tool belt shell + the nine tools
sound_seg = html[i_sound:i_word]
word_seg  = html[i_word:i_bible]
bible_seg = html[i_bible:i_ent]
ent_seg   = html[i_ent:i_book]
book_seg  = html[i_book:i_upd]
upd_seg   = html[i_upd:i_hon]
hon_seg   = html[i_hon:hon_end]

# The nine tools, lifted whole out of the belt.
TOOL_IDS = ['toolSpiritBox', 'toolRadioBox', 'toolEvpRec', 'toolRemPod',
            'toolDialMeter', 'toolMotion', 'toolGhostLight', 'toolNightVision',
            'toolThermo']
tools = {}
for tid in TOOL_IDS:
    tools[tid] = block(belt_seg, '<div class="tool" id="%s">' % tid)

# The belt's own intro note rides to the INDEX screen — nothing is lost.
belt_note = block(belt_seg, '<div class="note">')

# Word library split: the 100,000-word dictionary becomes its own screen.
h3 = '<h3>THE 100,000-WORD DICTIONARY</h3>'
wi = word_seg.index(h3)
word_part = word_seg[:wi].rstrip() + '\n  </div>\n'
dict_inner = word_seg[wi:].rstrip()
assert dict_inner.endswith('</div>')
dict_inner = dict_inner[:-len('</div>')].replace(h3, '', 1).strip()
dict_block = ('<div class="lib" id="dictLib">\n'
              '    <h2>THE 100,000-WORD DICTIONARY</h2>\n'
              '    {DISPLAY}\n' + dict_inner + '\n  </div>')

# ------------------------------------------------------------------- screens
# sid -> (screen title, graph label, graph source note)
SCREENS = {
 'emf':        ('EMF METER — FIELD WATCH',
                'TOTAL FIELD — \u00b5T, LIVE HISTORY',
                'the phone\u2019s real magnetometer, through GDFieldFeed'),
 'dial':       ('DIAL METER',
                'FIELD CHANGE — \u00b5T, THE NEEDLE\u2019S OWN HISTORY',
                'the same real field feed the needle reads'),
 'rem':        ('REM POD — FIELD ALARM',
                'FIELD CHANGE vs THE +12 \u00b5T EVENT LINE',
                'the real field feed the pod watches'),
 'motion':     ('MOTION SENSOR — BUMP WATCH',
                'MOTION MAGNITUDE — m/s\u00b2, WHILE THE WATCH RUNS',
                'this device\u2019s real motion sensors'),
 'thermo':     ('THERMOMETER + COLD SPOT WATCH',
                'OUTDOOR TEMPERATURE — \u00b0F, AS FETCHED',
                'real NWS readings, sampled as they land (cold-spot sparkline below is hers)'),
 'spirit':     ('SPIRIT BOX — SIMULATED SWEEP',
                'SWEEP FRAGMENTS — COUNT AS THEY LAND (SIMULATED SWEEP)',
                'the box\u2019s own fragment counter, GDSession.spiritFrags'),
 'radio':      ("CAPTAIN RICK'S SPIRIT BOX — REAL RADIO",
                'DIAL POSITION — AS THE SWEEP STEPS THE DIAL',
                'the dial readout itself, sampled live'),
 'evp':        ('EVP RECORDER',
                'RECORDER ACTIVITY — RECORD / PLAY, THIS SESSION',
                'the recorder\u2019s own controls, watched as you use them'),
 'ghostlight': ('GHOST LIGHT — STROBE',
                'STROBE PATTERN — FLASHES AT THE SET RATE',
                'drawn from the strobe\u2019s own rate slider and switch'),
 'nv':         ('CAMERA — LENS RACK (NIGHT VISION)',
                'CAMERA FRAME BRIGHTNESS — MEAN LEVEL, LIVE',
                'sampled from the real camera canvas while the camera is open'),
 'word':       ('WORD BANK & SESSION WORDS',
                'SESSION WORDS — COUNT AS THEY LAND',
                'GDSessionWords, the session\u2019s own list'),
 'dict':       ('THE 100,000-WORD DICTIONARY',
                'DICTIONARY SEARCHES — WORDS FOUND, PER SEARCH',
                'the dictionary\u2019s own result counter'),
 'sound':      ('GHOST SOUND LIBRARY',
                'SOUNDS PLAYED — THIS SESSION',
                'the library\u2019s own buttons + EVP example plays (GDSession.evpPlays)'),
 'bible':      ('THE BIBLE — KING JAMES VERSION',
                'READER — VERSES ON THE OPEN CHAPTER',
                'counted from the reader itself, as chapters open'),
 'entity':     ('GHOST & ENTITY LIBRARY — THE CENSUS',
                'THE CENSUS — ENTRIES ON THE GRID',
                'the grid itself, counted as it fills and filters'),
 'book':       ('THE BOOK OF NAMES',
                'NAMES DRAWN FROM THE BOOK — THIS SESSION',
                'the Book\u2019s own drawn-name line, watched as it changes'),
 'updates':    ('UPDATES',
                'PANEL LOAD — THE FLEET METER\u2019S OWN READING, LIVE',
                'the AARPOTECH load meter at the foot of this panel'),
 'honest':     ('HONEST LIMITS',
                'PANEL LOAD — THE FLEET METER\u2019S OWN READING, LIVE',
                'the AARPOTECH load meter at the foot of this panel'),
}

DISPLAY = ('<div class="scr-display">\n'
           '      <div class="scr-graph-lbl"><span>GRAPH \u2014 {label}</span>'
           '<span class="scr-src">{src}</span></div>\n'
           '      <canvas class="scr-graph" id="graph-{sid}" width="640" height="190"></canvas>\n'
           '      <div class="scr-meter-lbl"><span>LOAD</span><span id="loadval-{sid}">\u2014</span></div>\n'
           '      <div class="scr-meter"><i id="load-{sid}"></i></div>\n'
           '    </div>')

def display(sid):
    title, label, src = SCREENS[sid]
    return DISPLAY.format(sid=sid, label=label, src=src)

def after_heading(blk, tag, sid):
    j = blk.index('</%s>' % tag) + len(tag) + 3
    return blk[:j] + '\n    ' + display(sid) + blk[j:]

def screen(sid, inner):
    return ('<section class="screen" id="scr-%s" data-title="%s">\n%s\n  </section>'
            % (sid, SCREENS[sid][0], inner))

# EMF screen: heading + display before the radar/log row.
emf_inner = ('<h2 class="scr-h">EMF METER \u2014 FIELD WATCH</h2>\n  ' +
             emf_seg.replace('<div class="mid">',
                             display('emf') + '\n  <div class="mid">', 1))

screens = {}
screens['emf']    = screen('emf', emf_inner.rstrip())
screens['dial']   = screen('dial',   after_heading(tools['toolDialMeter'], 'h3', 'dial'))
screens['rem']    = screen('rem',    after_heading(tools['toolRemPod'], 'h3', 'rem'))
screens['motion'] = screen('motion', after_heading(tools['toolMotion'], 'h3', 'motion'))
screens['thermo'] = screen('thermo', after_heading(tools['toolThermo'], 'h3', 'thermo'))
screens['spirit'] = screen('spirit', after_heading(tools['toolSpiritBox'], 'h3', 'spirit'))
screens['radio']  = screen('radio',  after_heading(tools['toolRadioBox'], 'h3', 'radio'))
screens['evp']    = screen('evp',    after_heading(tools['toolEvpRec'], 'h3', 'evp'))
screens['ghostlight'] = screen('ghostlight', after_heading(tools['toolGhostLight'], 'h3', 'ghostlight'))
screens['nv']     = screen('nv',     after_heading(tools['toolNightVision'], 'h3', 'nv'))
screens['word']   = screen('word',   after_heading(word_part, 'h2', 'word'))
screens['dict']   = screen('dict',   dict_block.replace('{DISPLAY}', display('dict')))
screens['sound']  = screen('sound',  after_heading(sound_seg.rstrip(), 'h2', 'sound'))
screens['bible']  = screen('bible',  after_heading(bible_seg.rstrip(), 'h2', 'bible'))
screens['entity'] = screen('entity', after_heading(ent_seg.rstrip(), 'h2', 'entity'))
screens['book']   = screen('book',   after_heading(book_seg.rstrip(), 'h2', 'book'))
screens['updates'] = screen('updates', after_heading(upd_seg.rstrip(), 'h2', 'updates'))
screens['honest'] = screen('honest',
    '<h2 class="scr-h">HONEST LIMITS \u2014 STATED PLAIN</h2>\n    ' +
    display('honest') + '\n  ' + hon_seg.strip())

# --------------------------------------------------------------------- menus
def menubtn(go, label, sub=''):
    s = ('\n      <button class="menubtn" data-go="%s">%s' % (go, label))
    if sub:
        s += '<small>%s</small>' % sub
    return s + '</button>'

def menuscreen(sid, title, note, buttons):
    b = ''.join(menubtn(g, l, s) for g, l, s in buttons)
    return ('<section class="screen menuscreen" id="scr-%s" data-title="%s">\n'
            '    <h2 class="scr-h">%s</h2>\n'
            '    <div class="note">%s</div>\n'
            '    <div class="menulist">%s\n    </div>\n  </section>'
            % (sid, title, title, note, b))

index_screen = menuscreen('index', 'INDEX \u2014 EVERY INSTRUMENT IN ITS OWN WINDOW',
    belt_note_inner if False else
    'Every instrument on this panel has its own window, its own graph and '
    'its own load meter. Pick a shelf, then pick the instrument \u2014 one '
    'press on INDEX brings you back here from anywhere. Only the open '
    'window runs live; leaving a window puts its tool to rest.',
    [('scr-menu-detectors', 'DETECTORS', 'EMF \u00b7 dial \u00b7 REM pod \u00b7 motion \u00b7 thermometer'),
     ('scr-menu-boxes', 'SPIRIT BOXES', 'the simulated sweep \u00b7 the real radio sweep'),
     ('scr-menu-record', 'RECORD &amp; LIGHT', 'EVP recorder \u00b7 ghost light \u00b7 camera lens rack'),
     ('scr-menu-library', 'THE LIBRARY', 'words \u00b7 dictionary \u00b7 sounds \u00b7 Bible \u00b7 census \u00b7 names'),
     ('scr-menu-about', 'ABOUT THIS INSTRUMENT', 'updates \u00b7 honest limits')])
# The belt's own note rides under the index buttons — word for word.
index_screen = index_screen.replace('</section>',
    '\n    ' + belt_note.strip() + '\n  </section>')

menu_detectors = menuscreen('menu-detectors', 'DETECTORS',
    'The sensing shelf. The EMF meter is the heart \u2014 her field feed '
    'drives the dial meter and the REM pod too.',
    [('scr-emf', 'EMF METER \u2014 FIELD WATCH', 'total field \u00b7 5-light scale \u00b7 peak meter \u00b7 radar \u00b7 event log'),
     ('scr-dial', 'DIAL METER', 'the needle gauge on the real magnetometer'),
     ('scr-rem', 'REM POD \u2014 FIELD ALARM', 'lights and sounds when the field jumps +12 \u00b5T'),
     ('scr-motion', 'MOTION SENSOR \u2014 BUMP WATCH', 'set her down; she calls out a bump'),
     ('scr-thermo', 'THERMOMETER + COLD SPOT WATCH', 'real NWS outdoor \u00b7 simulated cold-spot trend')])

menu_boxes = menuscreen('menu-boxes', 'SPIRIT BOXES',
    'Two boxes, two kinds of sweep. The simulated box is labeled SIMULATED; '
    'the Captain\u2019s box sweeps real live radio.',
    [('scr-spirit', 'SPIRIT BOX \u2014 SIMULATED SWEEP', 'labeled simulated wherever it appears'),
     ('scr-radio', "CAPTAIN RICK'S SPIRIT BOX \u2014 REAL RADIO SWEEP", '13 verified live feeds \u00b7 the frequency changer lives here')])

menu_record = menuscreen('menu-record', 'RECORD &amp; LIGHT',
    'The microphone, the strobe, and the camera shelf.',
    [('scr-evp', 'EVP RECORDER', 'real microphone, raw room \u2014 playback and slow playback'),
     ('scr-ghostlight', 'GHOST LIGHT \u2014 STROBE', 'the strobe some investigators swear by'),
     ('scr-nv', 'CAMERA \u2014 LENS RACK (NIGHT VISION)', '5 labeled EFFECT lenses on the real camera feed')])

menu_library = menuscreen('menu-library', 'THE LIBRARY',
    'Everything she carries to read, hear and look up.',
    [('scr-word', 'WORD BANK &amp; SESSION WORDS', 'the 307-word bank \u00b7 draw a word \u00b7 session words save to your phone'),
     ('scr-dict', 'THE 100,000-WORD DICTIONARY', 'the full SCOWL dictionary, searchable'),
     ('scr-sound', 'GHOST SOUND LIBRARY', 'ghost sounds \u00b7 EVP examples, labeled simulated'),
     ('scr-bible', 'THE BIBLE \u2014 KING JAMES VERSION', 'all 66 books \u00b7 listen \u00b7 search \u00b7 ask'),
     ('scr-entity', 'GHOST &amp; ENTITY LIBRARY \u2014 THE CENSUS', 'the folklore census \u00b7 SENSE match'),
     ('scr-book', 'THE BOOK OF NAMES', "the spirit box's name store \u00b7 draw a name")])

menu_about = menuscreen('menu-about', 'ABOUT THIS INSTRUMENT',
    'The program\u2019s own links, and her limits stated plain.',
    [('scr-updates', 'UPDATES', "this program's own links \u00b7 check for updates"),
     ('scr-honest', 'HONEST LIMITS', 'what she can and cannot truly sense, stated plain')])

NAV = ('\n  <div class="gdnav">\n'
       '    <button id="gdNavIndex">\u2630 INDEX</button>\n'
       '    <button id="gdNavBack">\u2190 BACK</button>\n'
       '    <span id="gdNavTitle">INDEX</span>\n'
       '  </div>\n')

order = [index_screen, menu_detectors, menu_boxes, menu_record, menu_library,
         menu_about,
         screens['emf'], screens['dial'], screens['rem'], screens['motion'],
         screens['thermo'], screens['spirit'], screens['radio'],
         screens['evp'], screens['ghostlight'], screens['nv'],
         screens['word'], screens['dict'], screens['sound'], screens['bible'],
         screens['entity'], screens['book'], screens['updates'],
         screens['honest']]
body_screens = '\n\n  '.join(order)

# ------------------------------------------------------------------ CSS + JS
CSS = """
  /* ===== WINDOWS + MENUS rebuild (Dec 23, 2026) — the Captain's law =====
     Every instrument in its own window; layered menus; a graph and a load
     meter on every instrument's screen; only the open screen runs live. */
  .gdnav{position:sticky;top:0;z-index:60;display:flex;gap:8px;align-items:center;
         background:#101410;border:1px solid var(--edge);border-radius:8px;
         padding:8px;margin:12px 0 4px}
  .gdnav button{flex:0 0 auto;padding:10px 14px;font-size:13px}
  #gdNavTitle{flex:1;text-align:right;font-family:var(--mono);font-size:12px;
              letter-spacing:.14em;color:var(--phos);text-transform:uppercase;
              overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
  .screen{display:none}
  .screen.active{display:block}
  .scr-h{font-family:var(--mono);color:var(--phos);letter-spacing:.18em;
         font-size:17px;margin:16px 0 10px}
  .menulist{display:flex;flex-direction:column;gap:10px;margin-top:12px}
  .menubtn{display:block;width:100%;text-align:left;padding:16px 16px;
           font-size:15px;letter-spacing:.1em;line-height:1.35}
  .menubtn small{display:block;margin-top:4px;font-size:11.5px;letter-spacing:.04em;
                 color:#8b968c;text-transform:none}
  .scr-display{border:1px solid var(--edge);border-radius:8px;background:#0b0f0a;
               padding:10px 12px;margin:12px 0}
  .scr-graph-lbl{display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;
                 font-family:var(--mono);font-size:11px;letter-spacing:.14em;
                 color:var(--phos);margin-bottom:6px}
  .scr-graph-lbl .scr-src{color:#8b968c;letter-spacing:.03em;text-transform:none}
  canvas.scr-graph{width:100%;height:150px;display:block;background:#070a07;
                   border:1px solid #1d2a1e;border-radius:6px}
  .scr-meter-lbl{display:flex;justify-content:space-between;font-family:var(--mono);
                 font-size:11px;letter-spacing:.14em;color:#8b968c;margin:8px 0 4px}
  .scr-meter{height:14px;background:#141a14;border:1px solid var(--edge);
             border-radius:7px;overflow:hidden}
  .scr-meter i{display:block;height:100%;width:0%;background:#3ddc74;
               transition:width .45s ease,background .45s ease}
  .scr-meter i.y{background:#ffc93c}
  .scr-meter i.r{background:#ff5347}
"""

JS = r"""
<script>
/* =====================================================================
   WINDOWS + MENUS module — Captain Rick's Ghost Detector (Dec 23, 2026).
   The Captain's law: every instrument in its own window; layered menus
   (INDEX -> menus -> screens); every instrument's screen carries its own
   graph and its own load meter (green -> yellow -> red); only the open
   screen runs live — leaving a window puts its heavy tools to rest
   through their own OFF switches (spirit boxes, strobe, motion watch,
   cold watch, camera, recorder, word mode). The EMF sensor / demo sweep
   stay as they are: they are the panel's shared field feed, and the
   dial meter and REM pod drink from it (window.GDFieldFeed).
   This module only TAPS the panel's standing hooks — GDFieldFeed is
   wrapped, never replaced; GDSession / GDSessionWords are read, never
   written. Our own code. AARPOTECH.
   ===================================================================== */
(function(){
'use strict';
var $ = function(id){ return document.getElementById(id); };

/* ---------- navigation ---------- */
var PARENT = {
  'scr-menu-detectors':'scr-index','scr-menu-boxes':'scr-index',
  'scr-menu-record':'scr-index','scr-menu-library':'scr-index',
  'scr-menu-about':'scr-index',
  'scr-emf':'scr-menu-detectors','scr-dial':'scr-menu-detectors',
  'scr-rem':'scr-menu-detectors','scr-motion':'scr-menu-detectors',
  'scr-thermo':'scr-menu-detectors',
  'scr-spirit':'scr-menu-boxes','scr-radio':'scr-menu-boxes',
  'scr-evp':'scr-menu-record','scr-ghostlight':'scr-menu-record',
  'scr-nv':'scr-menu-record',
  'scr-word':'scr-menu-library','scr-dict':'scr-menu-library',
  'scr-sound':'scr-menu-library','scr-bible':'scr-menu-library',
  'scr-entity':'scr-menu-library','scr-book':'scr-menu-library',
  'scr-updates':'scr-menu-about','scr-honest':'scr-menu-about'
};
/* Leaving a window clicks these tools' own OFF switches (power saving). */
var REST = {
  'scr-spirit':['btnSpiritBox'], 'scr-radio':['btnRadioBox'],
  'scr-ghostlight':['btnGhostLight'], 'scr-motion':['btnMotion'],
  'scr-thermo':['btnColdWatch'], 'scr-nv':['btnNv'],
  'scr-evp':['btnRec'], 'scr-word':['btnWordMode']
};
var active = 'scr-index';
function restScreen(sid){
  var ids = REST[sid] || [];
  for (var i=0;i<ids.length;i++){
    var b = $(ids[i]);
    if (b && b.getAttribute('aria-pressed') === 'true') b.click();
  }
}
function show(sid){
  if (!$(sid)) sid = 'scr-index';
  if (sid !== active) restScreen(active);
  var all = document.querySelectorAll('.screen');
  for (var i=0;i<all.length;i++) all[i].classList.remove('active');
  $(sid).classList.add('active');
  active = sid;
  var t = $(sid).getAttribute('data-title') || 'INDEX';
  $('gdNavTitle').textContent = t;
  var u = document.querySelector('.unit');
  if (u && u.scrollIntoView) u.scrollIntoView();
  window.scrollTo(0, 0);
  paintActive(true);
}
document.addEventListener('click', function(e){
  var b = e.target && e.target.closest ? e.target.closest('[data-go]') : null;
  if (b) show(b.getAttribute('data-go'));
});
$('gdNavIndex').addEventListener('click', function(){ show('scr-index'); });
$('gdNavBack').addEventListener('click', function(){
  show(PARENT[active] || 'scr-index');
});

/* ---------- shared history buffers ---------- */
var CAP = 140;
function buf(){ return []; }
function push(b, v){ b.push(v); if (b.length > CAP) b.shift(); }
var bMag = buf(), bDelta = buf(), bMotion = buf(), bSpirit = buf(),
    bRadio = buf(), bThermo = buf(), bWord = buf(), bDict = buf(),
    bSound = buf(), bBible = buf(), bEntity = buf(), bBook = buf(),
    bLoad = buf(), bNv = buf(), bEvp = buf();
var lastFeedPush = 0;
var origFeed = window.GDFieldFeed;
window.GDFieldFeed = function(mag, delta, sim){
  if (origFeed) origFeed(mag, delta, sim);
  var now = Date.now();
  if (now - lastFeedPush >= 150){
    lastFeedPush = now;
    if (typeof mag === 'number' && isFinite(mag)) push(bMag, mag);
    if (typeof delta === 'number' && isFinite(delta)) push(bDelta, delta);
  }
};
var lastMotion = null;
window.addEventListener('devicemotion', function(e){
  var a = e.accelerationIncludingGravity;
  if (!a) return;
  var m = Math.sqrt((a.x||0)*(a.x||0) + (a.y||0)*(a.y||0) + (a.z||0)*(a.z||0));
  lastMotion = Math.abs(m - 9.8);
});
var soundActs = [];   /* timestamps of sound-library plays */
document.addEventListener('click', function(e){
  var sl = $('soundLib');
  if (sl && e.target && sl.contains(e.target) && e.target.closest('button'))
    soundActs.push(Date.now());
});
var bookDraws = 0;
function watchBook(){
  var bn = $('bookName');
  if (bn && window.MutationObserver){
    new MutationObserver(function(){
      if (bn.textContent && bn.textContent !== '\u2014') bookDraws++;
    }).observe(bn, { childList:true, characterData:true, subtree:true });
  }
}
watchBook();

/* ---------- samplers (500 ms): read the panel's own state ---------- */
var lastFrags = 0, lastStops = 0;
function num(txt){ if (!txt) return null;
  var m = String(txt).replace(/,/g, '').match(/-?\d+(\.\d+)?/);
  return m ? parseFloat(m[0]) : null; }
function pressed(id){ var b = $(id); return b && b.getAttribute('aria-pressed') === 'true'; }
function sample(){
  var S = window.GDSession || {};
  if (typeof S.spiritFrags === 'number'){
    push(bSpirit, Math.max(0, S.spiritFrags - lastFrags)); lastFrags = S.spiritFrags;
  }
  var rf = $('radioFreq'); var rv = rf ? num(rf.textContent) : null;
  if (rv !== null) push(bRadio, rv);
  var th = $('thermoOut'); var tv = th ? num(th.textContent) : null;
  if (tv !== null) push(bThermo, tv);
  if (window.GDSessionWords && GDSessionWords.list)
    push(bWord, GDSessionWords.list().length);
  var dc = $('dictCount'); var dv = dc ? num(dc.textContent) : null;
  if (dv !== null) push(bDict, dv);
  var evpPlays = (typeof S.evpPlays === 'number') ? S.evpPlays : 0;
  push(bSound, soundActs.length + evpPlays);
  var vn = document.querySelectorAll('.bible-reader .vnum').length;
  if (vn) push(bBible, vn);
  var eg = $('entGrid'); if (eg) push(bEntity, eg.children.length);
  push(bBook, bookDraws);
  var lp = $('aarpotech-load-pct'); var lv = lp ? num(lp.textContent) : null;
  if (lv !== null) push(bLoad, lv);
  if (pressed('btnMotion') && lastMotion !== null) push(bMotion, lastMotion);
  var rec = pressed('btnRec');
  var rs = $('recStat');
  var playing = rs && /^Playing/.test(rs.textContent || '');
  push(bEvp, rec ? 1 : (playing ? 0.6 : 0.08));
  if (active === 'scr-nv'){
    try {
      var cv = $('nvCanvas');
      if (cv && cv.width){
        var c2 = cv.getContext('2d');
        if (c2){
          var img = c2.getImageData(0, 0, cv.width, cv.height).data, sum = 0, n = 0;
          for (var p = 0; p < img.length; p += 64){ sum += img[p]; n++; }
          if (n) push(bNv, sum / n);
        }
      }
    } catch (err) { /* canvas not readable on this device — graph waits */ }
  }
}

/* ---------- load meters: each screen's own working load, 0..100 ------ */
function fsMax(){ return (window.GDTune && GDTune.fs) ? GDTune.fs() : 50; }
function lastDelta(){
  var el = $('deltaUt'); var v = el ? num(el.textContent) : null;
  return (v === null) ? 0 : Math.abs(v);
}
function rateOf(b, k){ var s = 0; for (var i = Math.max(0, b.length - k); i < b.length; i++) s += b[i]; return s; }
var LOADS = {
  'emf':   function(){ return Math.min(100, lastDelta() / fsMax() * 100) || 4; },
  'dial':  function(){ return Math.min(100, lastDelta() / fsMax() * 100) || 4; },
  'rem':   function(){ return pressed('btnRemArm') ? Math.min(100, lastDelta() / 12 * 100) : 3; },
  'motion':function(){ return pressed('btnMotion') ? Math.min(100, (lastMotion || 0) / 3 * 100) : 3; },
  'thermo':function(){ return pressed('btnColdWatch') ? 48 : (bThermo.length ? 16 : 3); },
  'spirit':function(){ return pressed('btnSpiritBox') ? Math.min(100, 34 + rateOf(bSpirit, 6) * 8) : 3; },
  'radio': function(){ return pressed('btnRadioBox') ? 55 : 3; },
  'evp':   function(){ return pressed('btnRec') ? 88 : (bEvp.length && bEvp[bEvp.length-1] > 0.3 ? 55 : 4); },
  'ghostlight': function(){ var r = $('strobeRate'); return pressed('btnGhostLight') ? (r ? (parseFloat(r.value) / 12 * 100) : 40) : 3; },
  'nv':    function(){ return pressed('btnNv') ? 62 : 3; },
  'word':  function(){ return pressed('btnWordMode') ? Math.min(100, 30 + rateOf(bWord, 1) * 2) : 4; },
  'dict':  function(){ var v = bDict.length ? bDict[bDict.length-1] : 0; return v ? Math.min(90, 18 + v / 40) : 4; },
  'sound': function(){ var c = 0, now = Date.now(); for (var i = 0; i < soundActs.length; i++) if (now - soundActs[i] < 4000) c++; return Math.min(100, 6 + c * 22); },
  'bible': function(){ return (window.speechSynthesis && speechSynthesis.speaking) ? 60 : (bBible.length ? 25 : 4); },
  'entity':function(){ var v = bEntity.length ? bEntity[bEntity.length-1] : 0; return v ? Math.min(80, 18 + v) : 5; },
  'book':  function(){ return Math.min(90, (pressed('btnBookSweep') ? 26 : 5) + bookDraws * 4); },
  'updates': function(){ return bLoad.length ? bLoad[bLoad.length-1] : 4; },
  'honest':  function(){ return bLoad.length ? bLoad[bLoad.length-1] : 4; }
};
function paintMeter(sid){
  var fn = LOADS[sid]; if (!fn) return;
  var v = Math.max(0, Math.min(100, fn()));
  var bar = $('load-' + sid), val = $('loadval-' + sid);
  if (bar){ bar.style.width = v.toFixed(0) + '%';
    bar.className = v >= 80 ? 'r' : (v >= 55 ? 'y' : ''); }
  if (val) val.textContent = v.toFixed(0) + '%';
}

/* ---------- graph painting: only the open screen ---------- */
function linePlot(cv, data, opt){
  var ctx = cv.getContext && cv.getContext('2d');
  if (!ctx) return;
  var W = cv.width, H = cv.height;
  ctx.clearRect(0, 0, W, H);
  ctx.strokeStyle = 'rgba(125,255,154,.14)'; ctx.lineWidth = 1;
  for (var gy = 1; gy <= 3; gy++){ ctx.beginPath(); ctx.moveTo(0, H * gy / 4); ctx.lineTo(W, H * gy / 4); ctx.stroke(); }
  if (!data.length){
    ctx.fillStyle = '#667066'; ctx.font = '13px monospace';
    ctx.fillText(opt && opt.empty ? opt.empty : 'waiting for the first reading\u2026', 12, H / 2);
    return;
  }
  var min = Math.min.apply(null, data), max = Math.max.apply(null, data);
  if (opt && typeof opt.min === 'number') min = opt.min;
  if (opt && typeof opt.max === 'number') max = opt.max;
  if (max - min < 1e-9){ max += 0.5; min -= 0.5; }
  var pad = (max - min) * 0.12; max += pad; min -= pad;
  function X(i){ return data.length === 1 ? W / 2 : (i / (CAP - 1)) * (W - 8) + 4; }
  function Y(v){ return H - 8 - ((v - min) / (max - min)) * (H - 22); }
  if (opt && typeof opt.threshold === 'number' && opt.threshold >= min && opt.threshold <= max){
    ctx.strokeStyle = '#ff5347'; ctx.setLineDash([5, 4]);
    ctx.beginPath(); ctx.moveTo(0, Y(opt.threshold)); ctx.lineTo(W, Y(opt.threshold)); ctx.stroke();
    ctx.setLineDash([]);
    ctx.fillStyle = '#ff8a80'; ctx.font = '11px monospace';
    ctx.fillText(opt.thresholdLabel || '', 8, Y(opt.threshold) - 5);
  }
  ctx.strokeStyle = '#8dff9e'; ctx.lineWidth = 2; ctx.beginPath();
  for (var i = 0; i < data.length; i++){
    var x = X(i + (CAP - data.length)), y = Y(data[i]);
    if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
  }
  ctx.stroke();
  ctx.fillStyle = '#8b968c'; ctx.font = '11px monospace';
  ctx.fillText((opt && opt.fmt ? opt.fmt(max - pad) : (max - pad).toFixed(1)), 6, 13);
  ctx.fillText((opt && opt.fmt ? opt.fmt(min + pad) : (min + pad).toFixed(1)), 6, H - 4);
}
function strobePlot(cv){
  var ctx = cv.getContext && cv.getContext('2d');
  if (!ctx) return;
  var W = cv.width, H = cv.height;
  ctx.clearRect(0, 0, W, H);
  var on = pressed('btnGhostLight');
  var r = $('strobeRate'); var rate = r ? parseFloat(r.value) : 4;
  ctx.strokeStyle = '#8dff9e'; ctx.lineWidth = 2; ctx.beginPath();
  var phase = (Date.now() / 1000 * rate) % 1;
  for (var x = 0; x <= W; x += 4){
    var ph = ((x / W) * 3 + phase) % 1;
    var y = !on ? H - 14 : (ph < 0.5 ? 18 : H - 18);
    if (x === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
  }
  ctx.stroke();
  ctx.fillStyle = '#667066'; ctx.font = '12px monospace';
  ctx.fillText(on ? ('flashing at ' + rate + ' per second') : 'strobe off \u2014 pattern waits', 10, H - 26);
}
var PAINT = {
  'emf':   function(cv){ linePlot(cv, bMag, { empty: 'start the sensor (or DEMO SWEEP) and the field draws here' }); },
  'dial':  function(cv){ linePlot(cv, bDelta, { empty: 'the needle\u2019s history draws once the field is live' }); },
  'rem':   function(cv){ linePlot(cv, bDelta, { threshold: 12, thresholdLabel: '+12 \u00b5T \u2014 EVENT LINE', empty: 'arm the pod and start the field feed' }); },
  'motion':function(cv){ linePlot(cv, bMotion, { min: 0, empty: 'start the motion watch and set her down' }); },
  'thermo':function(cv){ linePlot(cv, bThermo, { empty: 'fetch the outdoor temperature and her readings draw here' }); },
  'spirit':function(cv){ linePlot(cv, bSpirit, { min: 0, empty: 'start the spirit box \u2014 fragments are counted here (simulated sweep)' }); },
  'radio': function(cv){ linePlot(cv, bRadio, { empty: 'start the radio sweep and the dial draws her road' }); },
  'evp':   function(cv){ linePlot(cv, bEvp, { min: 0, max: 1.1, empty: 'record or play a take and the activity draws here' }); },
  'ghostlight': function(cv){ strobePlot(cv); },
  'nv':    function(cv){ linePlot(cv, bNv, { min: 0, max: 255, empty: 'open the camera and frame brightness draws here' }); },
  'word':  function(cv){ linePlot(cv, bWord, { min: 0, empty: 'words land here as the hunt speaks them' }); },
  'dict':  function(cv){ linePlot(cv, bDict, { min: 0, empty: 'search the dictionary and the finds draw here' }); },
  'sound': function(cv){ linePlot(cv, bSound, { min: 0, empty: 'play a sound and the plays draw here' }); },
  'bible': function(cv){ linePlot(cv, bBible, { min: 0, empty: 'open a chapter and its verse count draws here' }); },
  'entity':function(cv){ linePlot(cv, bEntity, { min: 0, empty: 'the census grid fills and its count draws here' }); },
  'book':  function(cv){ linePlot(cv, bBook, { min: 0, empty: 'draw a name from the Book and the draws draw here' }); },
  'updates': function(cv){ linePlot(cv, bLoad, { min: 0, max: 100, empty: 'the fleet load meter draws here' }); },
  'honest':  function(cv){ linePlot(cv, bLoad, { min: 0, max: 100, empty: 'the fleet load meter draws here' }); }
};
function paintActive(){
  if (!active || active.indexOf('scr-') !== 0) return;
  var sid = active.slice(4);
  var cv = $('graph-' + sid);
  if (cv && PAINT[sid]) PAINT[sid](cv);
  paintMeter(sid);
}
setInterval(function(){ sample(); paintActive(); }, 500);
show('scr-index');
window.GDWindows = { show: show, active: function(){ return active; } };
})();
</script>
"""

# ------------------------------------------------------------------ assemble
css_at = html.index('</style>')
new_html = html[:css_at] + CSS + html[css_at:]
# head (with new CSS) ends where the antenna row began — recompute on new_html:
i_ant2 = new_html.index('<div class="antenna-row">')
head2 = new_html[:i_ant2]
# tail comes from the ORIGINAL html (scripts unchanged), minus .unit close;
# the new module goes in before </body>, never after </html>.
assert '</body>' in tail
tail = tail.replace('</body>', '\n' + JS + '\n</body>', 1)
out = (head2 + NAV + '\n  ' + body_screens + '\n</div>' + tail + '\n')

os.makedirs(BACKUP_DIR, exist_ok=True)
if not os.path.exists(BACKUP):
    shutil.copyfile(SRC, BACKUP)
open(SRC, 'w', encoding='utf-8').write(out)
print('backup : %s (%d bytes)' % (BACKUP, orig_len))
print('rebuilt: %s (%d bytes, was %d)' % (SRC, len(out), orig_len))
print('screens: %d (index + 5 menus + %d instrument/about windows)'
      % (len(order), len(screens)))
