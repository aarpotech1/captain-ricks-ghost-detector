# TESTING — Captain Rick's Ghost Detector (DEMO)

Testers wanted. Captain Rick's invitation: **test it, break it, and work on it with us.**

## How to run it

1. Download `ghost-detector-panel.html` from this repo (or clone the repo).
2. Open it in a browser — no install, no server, no network calls. Everything runs on your device.
3. Best test device: an Android phone with Chrome (its browser can expose the magnetometer). On browsers without sensor access (notably iPhone Safari), the panel says so plainly and offers a clearly labeled SIMULATED sweep — you can still test everything else.

## What to test

- **EMF meter** — total field strength in microtesla, the segmented meter, and the classic 5-light EMF scale. Walk it past speakers, appliances, wiring — does the reading move the way you'd expect?
- **CALIBRATE** — set the room's resting baseline in a quiet spot, then move somewhere with a stronger field. Do spike events log with time, peak strength, and bearing?
- **Ghost radar sweep** — do logged events plot blips on the radar?
- **Simulated sweep** (no-sensor browsers) — is it clearly labeled SIMULATED, and never passed off as a real reading?
- **Readability** — big buttons, readable in the dark, works one-handed?
- **Anything that breaks** — layout on your screen size, buttons that don't respond, text that overflows.

## How to report

- Open an **Issue** in this repo: say what device and browser you used, what you did, and what happened.
- Want to fix or improve something yourself? **Pull requests are welcome** — fork it, make your change, and send it back. Work on it with AARPOTECH.

Thank you for testing. — Captain Rick, AARPOTECH (2026-12-23)
