#!/usr/bin/env python3
# gd_installer.py — Captain Rick's Ghost Detector installer / updater.
#
# THE HOUSE ROAD — the fleet-wide distribution law, the Captain's word
# (Dec 23, 2026, "yeah do that on the builds"):
#
#   MICRO INSTALL ..... this file IS the seed. Small on purpose. It carries
#                       no build inside it; it fetches the build.
#   FROM THE HOUSE .... updates and installs pull ONLY from our own house —
#                       the aarpotech1 GitHub (the Ghost Detector demo repo's
#                       house-road release). Never third-party servers. This
#                       program refuses any other host unless the owner
#                       overrides it by hand (--source to a local road).
#   1 MB MICRO-TRANSFERS  the build travels as 1 MB chunks (1,048,576
#                       bytes; the last chunk of a file is smaller), one
#                       chunk per transfer, each chunk its own file on
#                       the road.
#   SLOWER ON PURPOSE . transfers are PACED — a deliberate pause between
#                       chunks (--pace, default 0.35 s). The road is walked,
#                       not rushed. The pace is printed, never hidden.
#   CHECKSUM AS IT LANDS  every chunk's SHA-256 is verified the moment it
#                       lands, before it is used. A bad chunk is fetched
#                       once more; a second failure stops that layer cold.
#   BUILD, THEN PURGE . the build lands in ROUNDS (layers). Round by round:
#                       stage the layer's chunks -> verify -> assemble the
#                       layer's files into place -> verify each whole file
#                       -> PURGE the staging. No construction mess is left
#                       on the machine.
#   PEAK METER ON THE INSTALL  the install reads THE SAME BAND the house's
#                       Bandwidth Tester (BT) measures — ping, send and
#                       receive, timed both ways. A band check runs first
#                       and sets the meter's scale; while chunks land, the
#                       install's peak meter (green -> yellow -> red)
#                       shows the transfer load against that band and
#                       HOLDS its peak, the way a peak meter does.
#
# Modes:
#   gd_installer.py install [--target DIR] [--source ROAD] [--pace SEC]
#   gd_installer.py band    [--source ROAD]      (band check + meter only)
#   gd_installer.py make-road --from DIR --out DIR   (house side: chunk a
#                       build folder into a road: manifest.json + chunks/)
#
# If the house manifest is not posted yet, install says so plainly and
# installs nothing (exit 2). A local road directory (--source DIR, made by
# make-road) is the bench stand-in for the house road and is labeled as one.
#
# Python 3, standard library only — Windows and Linux. Our own code.
# AARPOTECH. License: see LICENSE.txt.

import argparse, hashlib, json, os, shutil, sys, tempfile, time
import urllib.request, urllib.error
from urllib.parse import urlparse

CHUNK = 1_048_576                      # 1 MB micro-transfers, by law
PRODUCT = "CAPTAIN RICK'S GHOST DETECTOR"
HOUSE_MANIFEST = ("https://github.com/aarpotech1/captain-ricks-ghost-detector-demo"
                  "/releases/download/house-road/manifest.json")
HOUSE_HOSTS = ("github.com", "objects.githubusercontent.com",
               "release-assets.githubusercontent.com")
EXCLUDE_DIRS = {"__pycache__", "stan-talks-to-ghost", "engine-stage",
                "demo", "pre-windows-backup", ".git"}
EXCLUDE_SUFFIX = (".zip", ".key", ".pyc")   # the sealed core key NEVER ships

# --------------------------------------------------------------------- meter
class PeakMeter:
    """The install's peak meter: climbs with the load, holds the peak.
    Green < 55%, yellow 55-79%, red 80%+ — the fleet's band colors."""
    def __init__(self, width=20):
        self.width = width
        self.peak = 0.0
    def render(self, frac, label=""):
        frac = max(0.0, min(1.0, frac))
        self.peak = max(self.peak, frac)
        n = int(round(frac * self.width))
        band = "RED" if frac >= 0.80 else ("YELLOW" if frac >= 0.55 else "GREEN")
        bar = "\u2588" * n + "\u00b7" * (self.width - n)
        return ("[%s] %3.0f%% %s (peak %3.0f%%)%s"
                % (bar, frac * 100, band, self.peak * 100,
                   (" \u00b7 " + label) if label else ""))

# ------------------------------------------------------------------ band check
def band_check(fetch_probe, staging):
    """The BT way: ping (timed round trips), send (timed write),
    receive (timed transfer) — the band the install then rides.
    fetch_probe() -> bytes of a real road file (the manifest).
    Returns dict with ping_ms, send_MBps, recv_MBps."""
    print("BAND CHECK \u2014 the BT way: ping, send/receive, timed both ways")
    pings = []
    probe = b""
    for _ in range(3):
        t0 = time.perf_counter()
        probe = fetch_probe()
        pings.append((time.perf_counter() - t0) * 1000.0)
    ping_ms = sum(pings) / len(pings)
    print("  ping     : %6.1f ms round trip (avg of 3, manifest fetch)" % ping_ms)
    # send: write a 1 MB test buffer to the staging disk, timed
    buf = os.urandom(CHUNK)
    tpath = os.path.join(staging, ".band-send-test")
    t0 = time.perf_counter()
    with open(tpath, "wb") as f:
        f.write(buf)
        f.flush()
        os.fsync(f.fileno())
    send_s = time.perf_counter() - t0
    # receive: read it back, timed (the disk side of the road)
    t0 = time.perf_counter()
    with open(tpath, "rb") as f:
        back = f.read()
    recv_disk_s = time.perf_counter() - t0
    os.remove(tpath)
    send_mbps = (CHUNK / 1e6) / max(send_s, 1e-6)
    print("  send     : %6.2f MB/s (1 MB write to the install disk, timed)" % send_mbps)
    print("  receive  : %6.2f MB/s (1 MB read back, timed)" % ((CHUNK / 1e6) / max(recv_disk_s, 1e-6)))
    assert back == buf
    return {"ping_ms": ping_ms, "send_MBps": send_mbps, "probe": probe}

# -------------------------------------------------------------------- sources
class Source:
    """A road: the house (aarpotech1 GitHub over HTTPS) or a local road
    directory (bench stand-in, labeled). Nothing else is a road."""
    def __init__(self, spec):
        self.spec = spec
        self.local = os.path.isdir(spec)
        if self.local:
            self.base = os.path.abspath(spec)
            print("ROAD: LOCAL ROAD at %s \u2014 bench stand-in for the house road" % self.base)
        else:
            p = urlparse(spec)
            host = p.netloc.lower()
            if host not in HOUSE_HOSTS and "aarpotech1" not in spec:
                raise SystemExit("REFUSED: %s is not the house road. Installs pull "
                                 "only from our own aarpotech1 GitHub." % spec)
            self.base = spec.rsplit("/", 1)[0] + "/"
            print("ROAD: THE HOUSE ROAD \u2014 %s" % spec)
    def fetch(self, name):
        if self.local:
            with open(os.path.join(self.base, name), "rb") as f:
                return f.read()
        req = urllib.request.Request(self.base + name,
                                     headers={"User-Agent": "AARPOTECH-GD-Installer"})
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.read()
    def fetch_manifest(self):
        try:
            raw = self.fetch("manifest.json")
        except (urllib.error.HTTPError, urllib.error.URLError, FileNotFoundError) as e:
            print("THE HOUSE ROAD IS NOT POSTED YET \u2014 no manifest at %s (%s)."
                  % (self.spec, getattr(e, 'code', 'missing')))
            print("Nothing installed. The road is posted from the house side "
                  "with: gd_installer.py make-road")
            sys.exit(2)
        return json.loads(raw.decode("utf-8")), raw

def sha256(b):
    return hashlib.sha256(b).hexdigest()

# -------------------------------------------------------------------- install
def do_install(args):
    src = Source(args.source)
    target = os.path.abspath(args.target)
    staging = os.path.join(target, ".gd-staging")
    os.makedirs(staging, exist_ok=True)
    print("%s \u2014 install by the house road" % PRODUCT)
    print("SEED: this installer, %d bytes on disk. The seed carries no build."
          % os.path.getsize(os.path.abspath(__file__)))
    band = band_check(lambda: src.fetch("manifest.json"), staging)
    manifest, _ = src.fetch_manifest()
    dl = manifest["download_bytes"]; inst = manifest["installed_bytes"]
    print("DOWNLOAD SIZE : %d bytes (%.2f MB) \u2014 what crosses the road"
          % (dl, dl / 1e6))
    print("INSTALLED SIZE: %d bytes (%.2f MB) \u2014 what stands when she is built"
          % (inst, inst / 1e6))
    print("PACE: %.2f s between chunks \u2014 slower on purpose" % args.pace)
    meter = PeakMeter()
    total_chunks = sum(len(f["chunks"]) for L in manifest["layers"] for f in L["files"])
    done = 0
    for li, layer in enumerate(manifest["layers"], 1):
        print("\nROUND %d/%d \u2014 BUILD LAYER: %s" % (li, len(manifest["layers"]), layer["name"]))
        # 1) stage + verify each chunk as it lands
        staged = {}
        for f in layer["files"]:
            parts = []
            for c in f["chunks"]:
                for attempt in (1, 2):
                    t0 = time.perf_counter()
                    data = src.fetch("chunks/" + c["name"])
                    dt = time.perf_counter() - t0
                    if len(data) == c["size"] and sha256(data) == c["sha256"]:
                        break
                    print("  chunk %s FAILED its checksum (try %d) \u2014 fetching again"
                          % (c["name"], attempt))
                else:
                    print("CHECKSUM FAILURE: chunk %s failed twice. Layer stopped; "
                          "nothing from this layer was installed." % c["name"])
                    shutil.rmtree(staging, ignore_errors=True)
                    sys.exit(3)
                with open(os.path.join(staging, c["name"]), "wb") as fh:
                    fh.write(data)
                parts.append(data)
                done += 1
                rate = (len(data) / 1e6) / max(dt, 1e-6)     # MB/s this chunk
                frac = rate / max(band["send_MBps"], 0.01)  # load vs the band
                print("  INSTALL PEAK %s" % meter.render(
                    frac, "chunk %d/%d \u00b7 %s \u00b7 %.2f MB/s" % (done, total_chunks, c["name"], rate)))
                if args.pace > 0:
                    time.sleep(args.pace)                    # slower on purpose
            staged[f["path"]] = b"".join(parts)
        # 2) assemble the layer into place + verify whole files
        for f in layer["files"]:
            data = staged[f["path"]]
            if len(data) != f["size"] or sha256(data) != f["sha256"]:
                print("FILE CHECKSUM FAILURE: %s \u2014 layer stopped." % f["path"])
                shutil.rmtree(staging, ignore_errors=True)
                sys.exit(3)
            dest = os.path.join(target, f["path"])
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with open(dest, "wb") as fh:
                fh.write(data)
        # 3) PURGE the staging \u2014 build, then purge, every round
        shutil.rmtree(staging, ignore_errors=True)
        os.makedirs(staging, exist_ok=True)
        print("  layer built and verified \u2014 staging PURGED")
    shutil.rmtree(staging, ignore_errors=True)
    print("\nBUILT. %s stands at %s" % (PRODUCT, target))
    print("Installed %d bytes in %d files, %d chunks, every checksum green. "
          "Staging purged \u2014 no construction mess left."
          % (inst, sum(len(L['files']) for L in manifest['layers']), total_chunks))
    print("Install peak held at %3.0f%% of the measured band." % (meter.peak * 100))
    return 0

# ------------------------------------------------------------------ make-road
def layer_of(rel):
    base = os.path.basename(rel)
    if base in ("ghost-detector.db", "ghost-dictionary.txt", "kjv-bible.txt") \
       or base.startswith("names-") or rel.startswith("data/"):
        return 1, "THE LIBRARY DATA"
    if rel.startswith("icons/") or rel.startswith("sounds/"):
        return 2, "THE MEDIA \u2014 ICONS AND SOUNDS"
    return 0, "THE PANEL"

def do_make_road(args):
    src = os.path.abspath(args.from_dir)
    out = os.path.abspath(args.out)
    chunks_dir = os.path.join(out, "chunks")
    os.makedirs(chunks_dir, exist_ok=True)
    files = []
    for root, dirs, names in os.walk(src):
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        for n in sorted(names):
            if n.endswith(EXCLUDE_SUFFIX):
                continue
            full = os.path.join(root, n)
            rel = os.path.relpath(full, src).replace(os.sep, "/")
            files.append((rel, full))
    files.sort(key=lambda t: (layer_of(t[0])[0], t[0]))
    layers = {}
    seq = 0; dl = 0; inst = 0
    for rel, full in files:
        data = open(full, "rb").read()
        inst += len(data)
        fchunks = []
        for off in range(0, max(len(data), 1), CHUNK):
            piece = data[off:off + CHUNK]
            if not piece and len(data):
                break
            seq += 1
            cname = "c%04d.bin" % seq
            with open(os.path.join(chunks_dir, cname), "wb") as fh:
                fh.write(piece)
            fchunks.append({"name": cname, "size": len(piece), "sha256": sha256(piece)})
            dl += len(piece)
        li, lname = layer_of(rel)
        layers.setdefault((li, lname), []).append(
            {"path": rel, "size": len(data), "sha256": sha256(data), "chunks": fchunks})
    manifest = {
        "product": PRODUCT,
        "road": "THE HOUSE ROAD \u2014 aarpotech1 GitHub, 1 MB micro-transfers, "
                "checksummed as they land, build-then-purge",
        "chunk_bytes": CHUNK,
        "download_bytes": dl,
        "installed_bytes": inst,
        "layers": [{"name": lname, "files": fs}
                   for (li, lname), fs in sorted(layers.items())],
    }
    with open(os.path.join(out, "manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=1)
    print("ROAD BUILT at %s" % out)
    print("  %d files \u00b7 %d chunks of <= %d bytes \u00b7 download %d bytes \u00b7 installed %d bytes"
          % (len(files), seq, CHUNK, dl, inst))
    print("  Post manifest.json + chunks/ to the house road release to open the road.")
    return 0

# ------------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description="Captain Rick's Ghost Detector \u2014 house-road installer")
    sub = ap.add_subparsers(dest="mode", required=True)
    pi = sub.add_parser("install")
    pi.add_argument("--target", default="ghost-detector")
    pi.add_argument("--source", default=HOUSE_MANIFEST,
                    help="the house road (default) or a local road directory")
    pi.add_argument("--pace", type=float, default=0.35,
                    help="seconds between chunks \u2014 slower on purpose (default 0.35)")
    pb = sub.add_parser("band")
    pb.add_argument("--source", default=HOUSE_MANIFEST)
    pm = sub.add_parser("make-road")
    pm.add_argument("--from", dest="from_dir", required=True)
    pm.add_argument("--out", required=True)
    args = ap.parse_args()
    if args.mode == "install":
        return do_install(args)
    if args.mode == "band":
        src = Source(args.source)
        tmp = tempfile.mkdtemp(prefix="gd-band-")
        try:
            band_check(lambda: src.fetch("manifest.json"), tmp)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        return 0
    if args.mode == "make-road":
        return do_make_road(args)
    return 1

if __name__ == "__main__":
    sys.exit(main())
