---
name: finn-vox-maps
description: >-
  Build broadcast-grade Vox / Johnny Harris style documentary map explainers
  (1080p 30fps MP4 with synced narration, warm editorial music bed, and sound
  design) using pure code: Three.js WebGL 3D tilted satellite maps, real Esri
  World Imagery & Shaded Relief hillshading, Wikimedia Commons archival photo
  insets, word-by-word kinetic highlight typography, and FFmpeg — zero Blender
  and zero AI video-gen credits required.
---

# Vox Map Explainer Studio (`/finn-vox-maps`)

Generate studio-grade **Vox / Johnny Harris style map documentaries** from a single topic prompt. Every video renders deterministically at `1920×1080` `30fps` (H.264/AAC) using real cartography, real 3D WebGL camera sweeps, real printed-atlas hillshading, archival photography, and millisecond-synced narration.

---

## Core Visual Grammar (The 5 Authentic Vox Modes)

Never linger on one flat map for 8+ seconds and never add cheesy sci-fi HUDs, fake clocks, or corner coordinates. Real Vox cuts cleanly every **2.5 to 5.5 seconds** across these 5 visual modes:

1. **Mode A — 3D Tilted Satellite + Shallow Depth-of-Field (`Vox Borders` look)**
   - Real **Esri `World_Imagery`** tiles rendered on a Three.js WebGL plane with `anisotropy = 16` and `LinearMipmapLinearFilter`.
   - Steep 3D camera pitch (`36°–50°`) + top/bottom CSS `backdrop-filter: blur(6px)` tilt-shift masks so the middle focal band is razor-sharp while the horizon and near edge fall softly out of focus.
   - Crisp glowing warm-amber/cream median borders (`#f97316` glow + `#fffbeb` core) and upright illustrated landmark pins (`Vector3.project(camera)` -> `0.0px` drift).

2. **Mode B — Printed-Atlas Ivory Paper Cartography + Real Mountain Hillshade**
   - Soft pale-blue ocean (`#d9e3eb`), warm ivory paper land (`#f2efe7`), and muted gouache editorial fills (terracotta `#c96c4c`, sage-olive `#91ad61`, cobalt `#4d67ba`).
   - **Critical Realism Rule:** Multiply real **Esri `World_Shaded_Relief`** hillshade at `0.32–0.38` opacity over the colored vector polygons so mountain ranges and coastlines look like an authentic printed atlas — never flat PowerPoint fills.
   - Bold condensed ALL-CAPS white typography inside slightly tilted black strips (`CHINA`, `TAIWAN`, `MARYLAND`).
   - For scale comparisons, project the comparison polygon at the target latitude using `lonScale = cos(srcLat) / cos(dstLat)` so surface area is geographically honest.

3. **Mode C — Archival Photo Split-Screen + Word-by-Word Kinetic Highlights**
   - Desaturated/color-washed satellite terrain behind the frame (warm crimson `rgba(145,42,36,0.82)` or dark charcoal `rgba(14,19,26,0.78)`).
   - Left half: a real **Wikimedia Commons** documentary photograph inside a crisp `6px` ivory frame (`#f4f1ea`) with a subtle Ken Burns `scale(1.02 → 1.11)` drift and bottom-left editorial caption strip.
   - Right half: bold `Helvetica Neue Bold` (`64px`) text appearing **word-by-word on exact narration timestamps**, snapping key stats and nouns into inverted ivory boxes with crimson text (`92%`, `most advanced`, `microchips.`).

4. **Mode D — Desaturated Monochrome Relief + Fine Glowing White Routes (`Ancient Silk Road` look)**
   - High-contrast desaturated satellite map (`grayscale(0.92) contrast(1.28) brightness(0.74)`), Georgia Italic Serif header at top.
   - **Crisp Architectural Lines Only:** Keep route cores thin (`2.4–2.8px` solid white) with subtle `8px` outer glow — never thick blurry neon noodles.
   - Upright city pins pop on the exact millisecond each destination is spoken.

5. **Mode E — Massive Editorial Climax Typography (`$4–8 trillion` look)**
   - Crimson-washed tilted 3D satellite zoom + pulsing dashed exclusion/impact ring.
   - Giant `210px+` `Helvetica Neue 900` white headline centered over the terrain (`$10 trillion`), flanked by crisp boxed source/context tags (`Bloomberg Economics`, `10% of global GDP wiped out`, `almost overnight.`).

---

## Step-by-Step Production Pipeline

### Step 1 — Write a Tight Vox Script (65–95 words for ~30–35s)
- Calm, curious, journalistic tone — zero YouTube hype, zero exclamation marks.
- Structure into **5–8 crisp visual beats** (`Opening Hook → Geography/Scale Contrast → Ground-Level Zoom → Archival Proof & Key Stat → Global Trade/Impact Corridors → Tension Cut → Climax Number`).
- Read aloud: aim for **150–160 WPM** with clear 0.25–0.45s breath pauses between clauses.

### Step 2 — Generate Narration + Extract Exact Millisecond Timestamps (CRITICAL!)
1. Generate speech using **ElevenLabs** (`eleven_v4` or `eleven_multilingual_v2`) with a calm, composed American narrative voice (e.g., `Ash - Calm & Magnetic Narrative`, `Brian - Calm & Steady`, or `Ryan Wells`). If the user has no ElevenLabs key, allow any local/provided `.mp3`/`.wav`.
2. Polish narration to broadcast Vox pace (`atempo=1.12–1.15`, `highpass=f=75`, `+2dB` presence at `3.2kHz`, gentle `2.5:1` compression, `-15 LUFS` loudnorm).
3. **NEVER guess timestamps.** Run `scripts/mix_vox_audio.py --analyze <vo_paced.wav>` (which runs `ffmpeg silencedetect` with the exact `180ms` intro delay included) to get every phrase start/end down to `0.01s`.
4. Divide multi-word clauses proportionally by syllable count so **every hard cut, country stamp, pin pop, word box, and climax boom hits on the exact spoken syllable** (`±0.05s`).

### Step 3 — Stitch Wide-Bleed Real Esri Satellite & Shaded Relief Maps
Run `scripts/stitch_maps.py` with a JSON config specifying bounding boxes for each scene.

**Non-Negotiable Anti-Slop Engineering Rules:**
- **Wide Bleed Padding:** Pad every satellite bounding box by at least `+6°` to `+15°` beyond the focal region (and `-24°` to `+72°N` for ocean-wide shots) so steep 3D camera pitch **NEVER** exposes a tile boundary, top horizon seam, or black sky edge.
- **Pacific Wrap:** For trans-Pacific routes (Asia → US), pass `lon_max > 180` (e.g., `75` to `290`); the stitcher wraps `x % (2^z)` seamlessly across the antimeridian.
- **Throttle Gently:** Use `max_workers=4` with retry backoff so ArcGIS tile servers never return `Connection refused`.
- **Natural Earth 50m GeoJSON:** Download `ne_50m_admin_0_countries.geojson` once and compile to a compact JS module (`world_data.js`) for crisp vector borders in Mode B.

### Step 4 — Fetch 2–3 Real Archival Documentary Photos
Run `scripts/fetch_archival.py` to pull high-res (`>= 800px`) public-domain / CC photos from Wikimedia Commons matching the script's concrete subjects (factories, ships, wafers, landmarks, infrastructure). Always visually verify downloaded photos before rendering.

### Step 5 — Build the Deterministic Three.js + Canvas Scene HTML
Start from `templates/vox_scene_template.html` and adapt the 8 cuts to your topic & exact millisecond beat table.

**Project layout:** put `scene.html` next to an `assets/` folder. Copy the vendored `templates/assets/three.min.js` (three.js r150.1, global build) and `templates/assets/maryland.js` (`window.MARYLAND_GEO`) into that `assets/` folder. `stitch_maps.py --out <project>/assets` writes the map JPGs plus `sat_meta_v3.js` there, and `fetch_archival.py --out <project>/assets` writes the photos. If the topic needs a different comparison silhouette than Maryland, build an equivalent module from a US states / Natural Earth GeoJSON.

**Mandatory WebGL Rules (Prevent Black Frames & Pin Drift):**
1. **Strict Power-of-Two Texture (`2048×2048`):** WebGL1 renders solid black when `LinearMipmapLinearFilter` is used on non-POT textures (like `2048×1536`). Always use `TEX_W = 2048, TEX_H = 2048` and scale the 3D `earthPlane` mesh dynamically to `meta.h / meta.w` for true aspect ratio.
2. **Serve over Local HTTP (`127.0.0.1`), NEVER `file://`:** Drawing local `<img>` elements into a 2D canvas under `file://` taints the canvas and causes WebGL `texImage2D` to fail silently with black frames. Always serve the project directory via local HTTP during capture.
3. **Exact `0.0px` Pin Locking:** Never approximate CSS `rotateX` pin coordinates. Project every `(lon, lat)` onto the 3D plane (`llToWorld(lon, lat)`) and call `vec3.clone().project(camera)` to position upright HTML pins with **zero pixel drift** at any pitch, yaw, or zoom.
4. **Always Run an Instant 8-Cut Pre-Render Audit:** Before rendering 1,000+ frames, capture 1 frame per cut (~3 seconds total) into a 4×2 contact sheet and visually inspect every cut for horizon seams, text clipping, pin overlap, or broken photos.

### Step 6 — Synthesize Editorial Music Bed + Mix Audio
Run `scripts/mix_vox_audio.py` to generate a restrained **102 BPM warm Rhodes / marimba minor-9th editorial progression** + subtle brush ticks + beat-synced paper flips, pin ticks, and a single restrained sub-boom on the climax stat — mixed cleanly underneath the narration (`bed` at ~`-10dB` to `-14dB` relative to voice, soft-limited at `0.95`).

### Step 7 — Render Deterministic `1080p 30fps` Master MP4
Run `scripts/render_video.mjs` (Puppeteer + local Chrome with Metal/ANGLE WebGL enabled) piping JPEG/PNG frames directly into `ffmpeg` (`libx264`, `-crf 16`, `-pix_fmt yuv420p`, `aac 192k`, `-movflags +faststart`).

---

## Bundled Files
- `scripts/stitch_maps.py` — Wide-bleed Esri `World_Imagery` + `World_Shaded_Relief` tile stitcher + GeoJSON compiler
- `scripts/fetch_archival.py` — Wikimedia Commons high-res documentary photo fetcher
- `scripts/mix_vox_audio.py` — Broadcast VO pacing, `silencedetect` beat analyzer, and Vox editorial music/foley mixer
- `scripts/render_video.mjs` — Local HTTP server + instant `--audit` 8-cut sheet mode + full deterministic `1080p 30fps` FFmpeg render pipeline
- `templates/assets/three.min.js`, `templates/assets/maryland.js` — Vendored scene dependencies to copy into each project's `assets/`
- `templates/vox_scene_template.html` — Complete 8-cut Three.js WebGL + Hillshade Paper Atlas + Photo Split + Climax reference implementation
