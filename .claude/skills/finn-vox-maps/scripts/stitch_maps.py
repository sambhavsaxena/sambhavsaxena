#!/usr/bin/env python3
"""
Wide-bleed Esri World_Imagery & World_Shaded_Relief tile stitcher + Natural Earth 50m GeoJSON compiler.
Usage:
  python3 scripts/stitch_maps.py --config maps.json --out ./assets
"""
import argparse, json, math, os, shutil, subprocess, tempfile, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

def deg2tile(lat, lon, z):
    lat_r = math.radians(lat)
    n = 2 ** z
    x = int((lon + 180.0) / 360.0 * n)
    y = int((1.0 - math.asinh(math.tan(lat_r)) / math.pi) / 2.0 * n)
    return x, y

def dl_factory(service):
    def dl(args):
        z, x, y, dst = args
        n = 2 ** z
        url = f"https://server.arcgisonline.com/ArcGIS/rest/services/{service}/MapServer/tile/{z}/{y}/{x % n}"
        for attempt in range(4):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=15) as r:
                    with open(dst, "wb") as f:
                        f.write(r.read())
                return
            except Exception:
                time.sleep(0.4 * (attempt + 1))
        raise RuntimeError(f"Failed to download tile: {url}")
    return dl

def stitch_map(out_dir, name, service, z, lon_min, lon_max, lat_min, lat_max):
    n = 2 ** z
    x0 = int((lon_min + 180.0) / 360.0 * n)
    x1 = int((lon_max + 180.0) / 360.0 * n)
    _, y0 = deg2tile(lat_max, lon_min, z)
    _, y1 = deg2tile(lat_min, lon_min, z)
    cols, rows = x1 - x0 + 1, y1 - y0 + 1
    out_path = os.path.join(out_dir, f"{name}.jpg")
    print(f"Stitching {name} ({service}): z={z} {cols}x{rows} ({cols*256}x{rows*256})")
    with tempfile.TemporaryDirectory() as td:
        jobs, idx = [], 0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                jobs.append((z, x, y, os.path.join(td, f"t_{idx:04d}.jpg")))
                idx += 1
        with ThreadPoolExecutor(max_workers=4) as ex:
            list(ex.map(dl_factory(service), jobs))
        subprocess.run([
            FFMPEG, "-y", "-v", "error",
            "-framerate", "1", "-i", os.path.join(td, "t_%04d.jpg"),
            "-vf", f"tile={cols}x{rows}", "-q:v", "2", "-frames:v", "1", out_path
        ], check=True)
    return {"file": f"./assets/{name}.jpg", "w": cols*256, "h": rows*256, "z": z, "x0": x0, "x1": x1+1, "y0": y0, "y1": y1+1, "n": n}

def build_world_geo(out_dir):
    out_js = os.path.join(out_dir, "world_data.js")
    if os.path.exists(out_js):
        return
    url = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson"
    print("Downloading Natural Earth 50m world countries GeoJSON...")
    with urllib.request.urlopen(url, timeout=30) as r:
        data = json.load(r)
    def rnd(coords):
        if isinstance(coords[0], (int, float)):
            return [round(coords[0], 2), round(coords[1], 2)]
        return [rnd(c) for c in coords]
    out = [{"n": f["properties"].get("ADMIN", ""), "i": f["properties"].get("ISO_A3", ""), "t": f["geometry"]["type"], "c": rnd(f["geometry"]["coordinates"])}
           for f in data["features"] if f.get("geometry")]
    with open(out_js, "w") as fp:
        fp.write("window.WORLD_GEO = " + json.dumps(out, separators=(",", ":")) + ";")
    print(f"Wrote {len(out)} country polygons -> {out_js}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True, help="JSON dict of map specs: {key: {service, z, lon_min, lon_max, lat_min, lat_max}}")
    ap.add_argument("--out", default="./assets")
    ap.add_argument("--world-geo", action="store_true", help="Also download & compile Natural Earth 50m countries")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    cfg = json.load(open(args.config))
    metas = {}
    for key, spec in cfg.items():
        metas[key] = stitch_map(args.out, key, spec.get("service", "World_Imagery"),
                                spec["z"], spec["lon_min"], spec["lon_max"], spec["lat_min"], spec["lat_max"])
    with open(os.path.join(args.out, "sat_meta_v3.js"), "w") as fp:
        fp.write("window.SAT_META_V3 = " + json.dumps(metas) + ";")
    if args.world_geo:
        build_world_geo(args.out)
    print("Done ->", os.path.join(args.out, "sat_meta_v3.js"))
