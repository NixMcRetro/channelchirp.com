#!/usr/bin/env python3
"""Build only the moving-home page, never the historical website."""
from pathlib import Path
from shutil import copyfile
from html.parser import HTMLParser
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
DESTINATION = "https://mcretro.net/chirp/"
OUTPUTS = {
    "index.html": "moving-home/index.html",
    "borbs1.jxl": "moving-home/borbs1.jxl",
    "borbs2.jxl": "moving-home/borbs2.jxl",
    "favicons/apple-touch-icon.png": "favicons/apple-touch-icon.png",
    "favicons/favicon-96x96.png": "favicons/favicon-96x96.png",
    "favicons/favicon.ico": "favicons/favicon.ico",
    "favicons/favicon.svg": "favicons/favicon.svg",
    "favicons/site.webmanifest": "favicons/site.webmanifest",
    "favicons/web-app-manifest-192x192.png": "favicons/web-app-manifest-192x192.png",
    "favicons/web-app-manifest-512x512.png": "favicons/web-app-manifest-512x512.png",
    "CNAME": "CNAME",
}
ASSET_BLOBS = {
    "borbs1.jxl": "51d4cffa2c7acdd6bdd0b598a08876d189a96090",
    "borbs2.jxl": "8556eb3cc802e960b0e992cfe6a3ddc306c70741",
    "favicons/apple-touch-icon.png": "99dbff7b44d8630ec14e7b72b8e2f6631d48a425",
    "favicons/favicon-96x96.png": "4e1b03ed5081fd6c96d1d777931be7273f8bb45d",
    "favicons/favicon.ico": "a157ab37c9e50e35f42aacf07cee03c588c6cf10",
    "favicons/favicon.svg": "a9e0462fd834714ae1f210dd5a310362470e6f19",
    "favicons/site.webmanifest": "e24bdda178c2baf67bc7e570dc5484dbec1a9f50",
    "favicons/web-app-manifest-192x192.png": "7377b370cc7cc0c41a130fa5ec44fd5d5b2534e6",
    "favicons/web-app-manifest-512x512.png": "b151298840a4bf69803971ae17e0a2db8422bf1c",
    "CNAME": "1954fdc78dde9033d862dc4845665c2f1b7cbb4e",
}

class Splash(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.images = []
        self.icons = []
        self.refresh = []
        self.forbidden = []
        self.headings = 0
        self.scripts = 0
        self.in_noscript = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "noscript":
            self.in_noscript = True
        if tag == "script":
            self.scripts += 1
            if a:
                self.forbidden.append(tag)
        if tag in ("iframe", "base", "object", "embed", "footer", "nav") or any(k.startswith("on") for k in a):
            self.forbidden.append(tag)
        if tag == "meta" and a.get("http-equiv", "").lower() == "refresh":
            self.refresh.append(a.get("content"))
            if not self.in_noscript:
                self.forbidden.append("unconditional refresh")
        if tag == "a":
            self.links.append(a.get("href"))
        if tag == "img":
            self.images.append(a)
        if tag == "link":
            self.icons.append(a.get("href"))
        if tag == "h1":
            self.headings += 1

    def handle_endtag(self, tag):
        if tag == "noscript":
            self.in_noscript = False

def build(destination):
    if destination.exists() and (not destination.is_dir() or any(destination.iterdir())):
        raise SystemExit("Refusing to build into a non-empty destination.")
    destination.mkdir(parents=True, exist_ok=True)
    for target, source in OUTPUTS.items():
        path = destination / target
        path.parent.mkdir(parents=True, exist_ok=True)
        copyfile(ROOT / source, path)
    actual = {p.relative_to(destination).as_posix()
              for p in destination.rglob("*") if p.is_file()}
    if actual != set(OUTPUTS):
        raise SystemExit(f"Unexpected published files: {actual}")
    html = (destination / "index.html").read_text(encoding="utf-8")
    if any(chr(c) in html for c in (8211, 8212)):
        raise SystemExit("Long dash punctuation is not allowed.")
    parser = Splash()
    parser.feed(html)
    if (parser.links != [DESTINATION, DESTINATION] or parser.forbidden
            or parser.refresh != ["60; url=" + DESTINATION]
            or parser.icons != ["favicons/favicon-96x96.png", "favicons/favicon.svg",
                                "favicons/favicon.ico", "favicons/apple-touch-icon.png",
                                "favicons/site.webmanifest"]
            or parser.headings != 0 or parser.scripts != 1
            or [i.get("src") for i in parser.images] != ["borbs1.jxl", "borbs2.jxl"]
            or not parser.images[0].get("alt")
            or parser.images[1].get("alt") != ""
            or any(i.get("width") != "1124" or i.get("height") != "1399" for i in parser.images)):
        raise SystemExit("Splash markup does not meet the publication contract.")
    if (destination / "CNAME").read_text().strip() != "channelchirp.com":
        raise SystemExit("Custom domain changed.")
    for target, source in OUTPUTS.items():
        data = (destination / target).read_bytes()
        if data != (ROOT / source).read_bytes():
            raise SystemExit(f"Copied file differs from source: {target}")
        if target in ASSET_BLOBS:
            blob = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
            if blob != ASSET_BLOBS[target]:
                raise SystemExit(f"Original asset differs: {target}")
    manifest = json.loads((destination / "favicons/site.webmanifest").read_text())
    manifest_icons = {icon["src"] for icon in manifest["icons"]}
    if manifest_icons != {"/favicons/web-app-manifest-192x192.png",
                          "/favicons/web-app-manifest-512x512.png"}:
        raise SystemExit("Unexpected manifest icon references.")
    if any(not (destination / src.lstrip("/")).is_file() for src in manifest_icons):
        raise SystemExit("Manifest references a missing icon.")
    print("Verified published files:")
    for name in sorted(actual):
        print(f"  {name}")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 moving-home/build.py DESTINATION")
    build(Path(sys.argv[1]).resolve())
