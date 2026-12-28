#!/usr/bin/env python3
"""
Downloads every image the site loads from the old Systeme.io CDN (cloudfront.net)
into public/assets/img and rewrites the HTML to use the local copies.

Run it once, on your own computer (it needs internet access):

    python3 scripts/localize-images.py

Videos (.mp4) are NOT downloaded. They are too large for a normal Git repo.
Host them on Cloudflare Stream or R2 and swap the URLs by hand.
"""
import re, sys, urllib.request, urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "public"
IMG_DIR = ROOT / "assets" / "img"
PATTERN = re.compile(r'https://d1yei2z3i6k35z\.cloudfront\.net/[^"\')\s]+?\.(?:jpg|jpeg|png|webp|gif)', re.I)

def fetch(url, dest):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r, open(dest, "wb") as f:
        f.write(r.read())

def main():
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    files = list(ROOT.glob("*.html")) + list(ROOT.glob("assets/css/*.css"))
    urls = {}
    for f in files:
        for u in PATTERN.findall(f.read_text(encoding="utf-8")):
            urls[u] = None
    print(f"Found {len(urls)} images")
    for u in urls:
        name = urllib.parse.unquote(u.rsplit("/", 1)[1])
        name = re.sub(r"[^A-Za-z0-9._-]", "_", name)
        dest = IMG_DIR / name
        if not dest.exists():
            try:
                fetch(u, dest)
                print("downloaded", name)
            except Exception as e:
                print("FAILED", u, e)
                continue
        urls[u] = name
    for f in files:
        text = f.read_text(encoding="utf-8")
        prefix = "assets/img/" if f.suffix == ".html" else "../img/"
        for u, name in urls.items():
            if name:
                text = text.replace(u, prefix + name)
        f.write_text(text, encoding="utf-8")
    print("Done. Check the site locally, then commit public/assets/img.")

if __name__ == "__main__":
    sys.exit(main())
