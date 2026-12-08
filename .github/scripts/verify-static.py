#!/usr/bin/env python3
"""Verify the static farewell website in place; never build or deploy it."""
from pathlib import Path
from html.parser import HTMLParser
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]
DESTINATION = "https://mcretro.net/chirp/"
OUTPUTS = {
    "index.html": "index.html",
    "borbs1.jxl": "borbs1.jxl",
    "borbs2.jxl": "borbs2.jxl",
    "favicons/apple-touch-icon.png": "favicons/apple-touch-icon.png",
    "favicons/favicon-96x96.png": "favicons/favicon-96x96.png",
    "favicons/favicon.ico": "favicons/favicon.ico",
    "favicons/favicon.svg": "favicons/favicon.svg",
    "favicons/site.webmanifest": "favicons/site.webmanifest",
    "favicons/web-app-manifest-192x192.png": "favicons/web-app-manifest-192x192.png",
    "favicons/web-app-manifest-512x512.png": "favicons/web-app-manifest-512x512.png",
}
ASSET_BLOBS = {
    # Farewell layout centred on roomy desktops; retain exact-byte verification.
    "index.html": "96dca04c132cc22733a10d57a7b96ab10ba183a1",
    "borbs1.jxl": "51d4cffa2c7acdd6bdd0b598a08876d189a96090",
    "borbs2.jxl": "8556eb3cc802e960b0e992cfe6a3ddc306c70741",
    "favicons/apple-touch-icon.png": "99dbff7b44d8630ec14e7b72b8e2f6631d48a425",
    "favicons/favicon-96x96.png": "4e1b03ed5081fd6c96d1d777931be7273f8bb45d",
    "favicons/favicon.ico": "a157ab37c9e50e35f42aacf07cee03c588c6cf10",
    "favicons/favicon.svg": "a9e0462fd834714ae1f210dd5a310362470e6f19",
    "favicons/site.webmanifest": "e24bdda178c2baf67bc7e570dc5484dbec1a9f50",
    "favicons/web-app-manifest-192x192.png": "7377b370cc7cc0c41a130fa5ec44fd5d5b2534e6",
    "favicons/web-app-manifest-512x512.png": "b151298840a4bf69803971ae17e0a2db8422bf1c",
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

def verify(destination):
    if not (destination / ".nojekyll").is_file():
        raise SystemExit("Missing .nojekyll.")
    expected = set(OUTPUTS)
    if any(not (destination / p).is_file() for p in expected):
        raise SystemExit("Missing website file.")
    if set(p.name for p in (destination / "favicons").iterdir()) != {p.split("/")[1] for p in expected if p.startswith("favicons/")}:
        raise SystemExit("Unexpected favicon files.")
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
    cname = destination / "CNAME"
    if not cname.is_file() or cname.read_bytes() not in (b"channelchirp.com", b"channelchirp.com\n"):
        raise SystemExit("Missing or unexpected custom domain.")
    for target, source in OUTPUTS.items():
        data = (destination / target).read_bytes()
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
    for name in sorted(expected):
        print(f"  {name}")

if __name__ == "__main__":
    verify(ROOT)
