#!/usr/bin/env python3
"""
Fetch high-resolution (>=800px) public-domain / CC archival photos from Wikimedia Commons
for Vox-style framed documentary split-screens.
Usage:
  python3 scripts/fetch_archival.py --out ./assets "TSMC fab night:photo_fab.jpg" "Silicon wafer:photo_wafer.jpg"
"""
import argparse, json, os, urllib.parse, urllib.request

def fetch_wiki(query, dst_path):
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({
        "action": "query", "generator": "search", "gsrnamespace": 6,
        "gsrsearch": query, "gsrlimit": 8, "prop": "imageinfo",
        "iiprop": "url|mime|size", "iiurlwidth": 1280, "format": "json"
    })
    req = urllib.request.Request(url, headers={"User-Agent": "VoxMapStudio/1.0"})
    with urllib.request.urlopen(req, timeout=15) as r:
        data = json.load(r)
    for p in data.get("query", {}).get("pages", {}).values():
        ii = (p.get("imageinfo") or [{}])[0]
        if ii.get("mime") in ("image/jpeg", "image/png") and ii.get("width", 0) >= 800:
            img_url = ii.get("thumburl") or ii.get("url")
            r2 = urllib.request.Request(img_url, headers={"User-Agent": "VoxMapStudio/1.0"})
            with urllib.request.urlopen(r2, timeout=20) as resp:
                with open(dst_path, "wb") as f:
                    f.write(resp.read())
            print(f"SAVED {dst_path} <- {p.get('title')} ({ii.get('width')}x{ii.get('height')})")
            return True
    print(f"NO MATCH for query: {query}")
    return False

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="./assets")
    ap.add_argument("pairs", nargs="+", help="Pairs of 'search query:filename.jpg'")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    for item in args.pairs:
        query, fname = item.split(":", 1)
        fetch_wiki(query.strip(), os.path.join(args.out, fname.strip()))
