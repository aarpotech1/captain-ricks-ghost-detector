CAPTAIN RICK'S GHOST DETECTOR — by AARPOTECH
"You got a ghost — we'll make it toast."

FULL BUILD — $2.99
Theirs: $299 — ours: $2.99. You can't beat that deal anywhere.
(The DEMO is free and carries the EMF meter only.)

WHAT IT IS
A ghost-hunting instrument panel that runs in a web page. Since
v1.2 the panel is lean and its library lives in a database beside
it — ghost-detector.db — which the panel queries as needed (the
panel loads its files from beside itself, so open her from her
page or server). Tools that read a real sensor say so. Anything
a phone cannot truly sense is labeled SIMULATED, never dressed
as real.

v1.2 — THE RESTRUCTURE, AND WHAT CAME WITH IT
- THE DATABASE — the 100,000-word dictionary (now from SCOWL
  2020.12.07), the whole KJV Bible, the word bank, the EVP
  examples, the hunt shelf and the ask topics all live in
  ghost-detector.db, built by build_database.py and queried in
  the browser by sql.js (MIT). The panel went from 2,326,099
  bytes to 121,363.
- THE ANTENNA — a named part on the face: the phone's built-in
  magnetometer is her antenna. Up (green) while the real scan
  runs, amber on the demo sweep, resting when no scan runs.
- PEAK METER — climbs with the field and HOLDS the highest hit,
  after the Captain's Original Peak Meter, with a reset.
- CAMERA LENS RACK — NV GREEN, THERMAL, NEGATIVE, SPECTRAL and
  EDGE lenses over the live camera feed, all labeled EFFECTS
  (a phone camera is not infrared). Snapshot keeps the lens.
- CAPTAIN RICK'S SPIRIT BOX — our own spirit box on REAL radio:
  a verified bank of 13 live feeds — 11 stations, a maritime VHF
  feed, and WXK81 weather radio — swept with static between
  hops, speed and direction controls. No ham radio (the
  Captain's word). A labeled link to Fire Utils' free live
  sweep rides along as a companion — another maker's tool.
  The feeds are live public streams, linked and played only —
  no feed content is copied or redistributed (see the streams
  note in BUILD-NOTES.txt). All third-party permissions and
  notices ride inside the package (sql.js MIT license, SCOWL
  copyright notice), so the shipped build is clean: open it
  and hit GO.
- CODE IN THE PROGRAM — the package carries its written code:
  panel source, the Python build script, the sql.js library
  with its license, and the database's text build inputs.
  Nothing minified, nothing hidden.

v1.51 — THE CENSUS, THE DIAL, THE THERMOMETER, AND SOUND FOR
EVERYTHING (Rick's stamp, 2026-12-23)
- GHOST & ENTITY LIBRARY — THE CENSUS. Stated plain: there is
  NO official national database of ghosts — we checked through
  our own search engine; governments keep no such registry,
  only private directories of haunted places. So we built our
  own census from public folklore: 39 entries in 7 categories,
  each with its own icon (game-icons.net, CC BY 3.0; Tabler,
  MIT — ICON-CREDITS.txt), a paragraph, a little story, the
  signs hunters watch for, and detector notes. Search "ghost"
  — see a little ghost. SENSE reads this session's signs (EMF
  events and peak, EVP/spirit-box activity, motion hits, REM
  hits, cold drops) and names the entry whose signs match
  best — a folklore match, never a proof.
- DIAL METER — an analog needle gauge on the REAL magnetometer
  (canvas-gauges, MIT, with a hand-drawn fallback needle), and
  a RANGE DIAL: ×1 / ×2 / ×5 / ×10 detents rescale the needle,
  plus an Ω detent labeled SIMULATED — a phone cannot measure
  circuit resistance and this meter does not pretend to.
- MAGNETIC TUNING, AUTO + MANUAL — one pattern on the EMF
  meter and the Dial Meter: AUTO hunts the levels and settles
  where the needle is most alive; MANUAL steps by hand. The
  FREQUENCY BAND (RAW / SMOOTH / DEEP) is the tuning band —
  the sensor reads the field; the dial sets the tuning. Spike
  detection and the peak meter always read the raw field.
- FREQUENCY CHANGER — Captain Rick's Spirit Box now steps its
  bank BY FREQUENCY: real dial numbers where they are real
  (WXK81 162.400 MHz, WNYC 93.9 FM, LBC 97.3 FM, LBC News
  1152 AM, Capital 95.8 FM, Heart 106.2 FM, Smooth 102.2 FM,
  KEXP 90.3 FM); every other feed is labeled STREAM, never
  given a fake frequency. FREQ −/+ dwells where you set it;
  AUTO runs the dial.
- THERMOMETER — two parts, labeled: OUTDOOR is REAL, the live
  National Weather Service reading for your location or ZIP;
  COLD SPOT WATCH is a SIMULATED room trend (a browser cannot
  read room air temperature), and a sharp fall fires a DROP
  ALERT that points into the census — a cold drop is a sign,
  and the library says whose.
- SOUND FOR EVERYTHING — every button and toggle clicks:
  Kenney's Interface Sounds (CC0 — sounds/kenney/, license in
  the package) with synthesized clicks as the fallback, so no
  control is ever silent. A BACKGROUND AMBIENCE — a soft
  synthesized deep-space hum — runs behind the panel behind
  its own switch. Sound starts on your first tap, per
  browser rules.
- AUDIO, UP TO DATE — the EVP recorder now takes the
  microphone RAW (echo cancellation, noise suppression and
  auto-gain OFF — voice processing smears the faint sounds
  EVP work listens for), on the current getUserMedia/Web
  Audio path with the older-Safari fallbacks kept.
- SOURCEFORGE SWEEP — Rick's standing source was dug for
  scanner sounds, gauges, icons and buttons: its shelves hold
  sound-effect SOFTWARE and mirrors of icon sets we already
  carry, but no shippable scanner-sound packs and no web
  gauge library. Nothing was taken; the picks stand —
  canvas-gauges (MIT), game-icons/Tabler icons, Kenney CC0
  sounds, and our own synthesized set.

v1.51.1 — SESSION WORDS (Rick's word, 2026-12-23)
- ONE LIST FOR EVERY WORD SHE SPEAKS. Word-scan spike draws,
  spirit-box sweep fragments, hand draws, and words tapped in
  the bank or the dictionary all land in one session list, in
  order, each with its time and the tool that spoke it. One
  file holds 20 words; at 20 she tells you to save or discard.
- YOURS, NOT OURS. SAVE SESSION TO MY PHONE draws the session
  as a card and downloads it to YOUR phone — then this panel
  wipes its copy on the spot. Discard wipes it too. Stated on
  her face: "Your words save to your phone. We keep no copy."
  No word is ever sent anywhere.

v1.51.2 — THE BOOK OF NAMES (Rick's word, 2026-12-23)
- THE SPIRIT BOX'S NAME STORE. Rick asked for a database of the
  deceased — national, worldwide, all the dead in history. No
  such stored database exists or could fit in a program, and
  the Book says so on its face. It works the honest way: LINKS
  out to the great records, and GENERATION from the great rolls.
- THE LINK SHELF — FamilySearch (billions of deceased persons'
  records, free), Find a Grave (300M+ memorials), BillionGraves
  (GPS-linked graves, worldwide), the U.S. National Archives
  Catalog, and Chronicling America (historic newspapers — where
  the obituaries live). All five links checked live 2026-12-23.
  The program stores none of them; it shakes their hand.
- THE ROLLS — in the database: 100,364 given names (the Social
  Security Administration's rolls, every distinct name since
  1880) and 162,253 surnames (the Census Bureau's 2010 rolls).
  Both U.S. federal public domain — see NAMES-CREDITS.txt.
  A spoken name is FIRST x MIDDLE x LAST: 100,364 x 100,364 x
  162,253 = 1,634,363,516,273,488 combinations. Rick asked for
  two million names; the Book clears it with room to spare,
  counted exactly from the database itself.
- THE BOOK BELONGS TO THE SPIRIT BOX ALONE. Its names ride the
  spirit-box sweep's fragments and the word-scan's name draws,
  and its own DRAW A NAME button — no other tool generates
  names from it. Spoken names join the one session list under
  the tool label THE BOOK OF NAMES, like every word she speaks.

THE KIT
- EMF METER — the real magnetometer in your device, where the
  browser exposes it: total field, per-axis readouts, a segmented
  meter, the classic 5-light EMF scale, CALIBRATE for the room's
  resting baseline, spike events logged with time, peak and
  bearing, and a ghost radar that plots each event. Where the
  browser exposes no sensor (notably iPhone Safari) the panel
  says so plainly and offers a clearly labeled SIMULATED sweep.
- GHOST SOUND LIBRARY — 17 sound effects synthesized live in the
  page with WebAudio: whispers and voices, knocks and footsteps,
  house sounds, chimes and a music box. No audio files.
- EVP EXAMPLES — six SIMULATED examples ("GET OUT", "I'M COLD",
  "BEHIND YOU", "HELP ME", "DON'T GO", "I SEE YOU"): whispered
  phrases synthesized from filtered noise, with BACKWARDS and
  SLOW re-listen toggles. They are not real spirit recordings.
- WORD LIBRARY + WORD MODE — a 307-word categorized quick bank
  (names, feelings, places, actions, objects, warnings, family,
  answers & time), browsable and searchable — and the full
  100,000-word dictionary below. With WORD MODE on, a field spike
  draws a word at random, shows it big, and speaks it. A drawn
  word is the device's random pick, never a proven message.
- TOOL BELT — SPIRIT BOX (SIMULATED radio sweep: synthesized
  static bursts plus fragments from the word bank — a web page
  has no radio receiver), EVP RECORDER (records real room audio
  through the microphone; play back, or play slow), REM POD
  (field alarm on the meter's feed, lights and tone until reset),
  MOTION SENSOR (bump watch on the device's motion sensors where
  exposed), GHOST LIGHT (strobe panel — with a flashing-light
  caution).
- NIGHT VISION — a night-vision STYLE camera view: your phone's
  ordinary camera with a green-phosphor low-light effect and a
  snapshot button. A phone camera is not true infrared, and the
  panel says so.
- THE BIBLE — the complete King James Version (public domain),
  all 66 books: a reader with book/chapter navigation, a LISTEN
  mode that reads chapters and passages aloud in the device
  speech voice (its own PLAY / PAUSE / STOP buttons), a
  "Verses for the Hunt" protection shelf (Psalm 91, Psalm 23 and
  more) that can be played as a spoken set, a quote search with
  its own SEARCH THE BIBLE button, and ASK THE BIBLE — plain-word
  questions answered with the Bible's own verses, found by topic
  and by the words in the question.

THE 100,000-WORD DICTIONARY
Selected from the public dwyl english-words list (words_alpha,
370,105 words): cleaned to plain a–z words, deduplicated,
sorted, and an even alphabetical spread of exactly 100,000
distinct words taken — counted and verified. The list ships as
ghost-dictionary.txt and is also embedded in the panel in
compressed form, so the dictionary works either way. WORD MODE
draws from it; the panel's dictionary search shows matching
words with a live match count.

THE BIBLE TEXT
King James Version, public domain. Prepared from the structured
KJV dataset published by Thiago Bodruk
(github.com/thiagobodruk/bible), converted to the shipped
kjv-bible.txt: 66 books, 1,189 chapters, 31,102 verses — counted
from the shipped text itself. The text ships as kjv-bible.txt
and is embedded in the panel in compressed form.

WHAT'S IN THE PACKAGE
DEMO (public): the EMF meter only — ghost-detector-panel.html.
FULL (private): everything above, plus the build notes and the
dictionary and Bible text files.

BROWSERS
Runs in every modern browser — Chrome, Edge, Firefox, Safari
(desktop, Android, iPhone). Where a browser does not expose
the magnetometer (notably iPhone Safari and Firefox), the
panel says so plainly and offers the labeled SIMULATED sweep;
where a tool's API is missing (an older browser's recorder,
a camera, a speech voice), that tool states it plainly
instead of failing. The dictionary and Bible unpack in the
page where the browser supports it, and load from the text
files beside the panel where it does not. The full
per-browser account is in BUILD-NOTES.txt.

UPDATES
The panel carries an UPDATES box with this program's own
links — the public demo repo
(github.com/aarpotech1/captain-ricks-ghost-detector-demo),
its releases page and README, and the full build's private
repo — plus a CHECK FOR UPDATES button that asks GitHub
whether a newer build is posted, and says so when one is.

Licensed under the AARPOTECH Attribution License — see
LICENSE.txt. The AARPOTECH name rides on the work.

Built at Captain Rick's word, 2026-12-23.
Price set by Rick, 2026-12-23: FULL build $2.99.

----------------------------------------------------------------
FINE PRINT
----------------------------------------------------------------
        ******************************************
        *      AARPOTECH · SEAL OF INTEGRITY      *
        ******************************************
        True words in the papers. Honest counts
        on the bench. Nothing forced on anybody.

Everything we sell is a program that we package.

FCC NOTICE — RECEIVE-ONLY SOFTWARE. This program is software only. It contains no radio transmitter and no radio receiver, it emits no radio-frequency energy, and it is not a radio frequency device under 47 CFR 2.801 or 47 CFR Part 15; no FCC equipment authorization is required for this software, none is held for it, and AARPOTECH claims no FCC certification, approval, or endorsement for it. The program reads data published for the public (such as USGS and NASA feeds) and plays, by link, the streams that licensed stations publish for the public, over your own device's internet connection; the stations — not this program — hold the FCC licenses for their transmissions. Any radio hardware you use with this program (your telephone, or a receiver or antenna you supply) is the equipment of its own manufacturer, which is responsible for that hardware's compliance with Part 15 of the FCC Rules; the maker of this software is not the manufacturer of your hardware. Operation of any radio frequency device is subject to the condition that it must not cause harmful interference (47 CFR 15.5). This software is not designed or marketed to receive cellular telephone frequencies, and it must not be used to intercept private communications (47 CFR 15.9 and 15.121; 18 U.S.C. 2511; 47 U.S.C. 605).


THE CAPTAIN'S COMPILED NOTES
----------------------------
The Captain's own notes for this build — compiled and edited
from the note papers in this folder — stand in COMPILED-NOTES.txt,
distributed with her papers under the house Notes Law
(December 23, 2026).

v1.61.1 — THE +0.1 NOTES & CREDITS UPDATE (Dec 23, 2026): her compiled notes and credits folded into her papers; no behavior changes.


=====================================================================
TESTERS WANTED — CAPTAIN RICK'S GHOST DETECTOR
=====================================================================
The Captain is asking for testers, and for design help, to bring
her up to par.

What to test: the gauges and dials; the Spirit Box and its name rolls; the library windows; and the sound — on phone and computer.

How to report: open an Issue on her GitHub repo and say what you
pressed, what happened, and your device and browser. Design help
is welcome by the same road.

THE CAPTAIN'S PROMISE: testers and design helpers whose work lands
in the build will be mentioned in the final build for their
attributes — your name in her credits, for what you gave.

