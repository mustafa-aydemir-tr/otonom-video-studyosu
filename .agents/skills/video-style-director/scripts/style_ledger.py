#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Style ledger: remembers what every past video looked like so the next one cannot quietly repeat it.

  python .agents/skills/video-style-director/scripts/style_ledger.py suggest [--seed N]
  python .agents/skills/video-style-director/scripts/style_ledger.py check brief.json
  python .agents/skills/video-style-director/scripts/style_ledger.py add brief.json
  python .agents/skills/video-style-director/scripts/style_ledger.py list

Ledger path: .agents/video-style/ledger.json (override with --ledger).
Threshold default 0.55 against EACH of the last 5 videos.
"""
import argparse
import collections
import colorsys
import json
import os
import random
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

ROOT_DIR = Path(__file__).resolve().parents[4]
DEFAULT_LEDGER = str(ROOT_DIR / ".agents" / "video-style" / "ledger.json")

# Düşünce liderliği, B2B, strateji ve görsel deneme ağırlığına yakışan 18 rafine dünya ailesi
AXES = {
    "world_family": [
        "paper-craft", "print-press", "technical-drawing", "cartography",
        "lab-specimen", "architectural-model", "stage-theatre", "broadcast-tv",
        "textile-stitch", "archive-logbook", "darkroom-photo", "music-notation",
        "wayfinding-signage", "packaging-label", "comic-panel", "courtroom-legal",
        "editorial-illustration", "typography-poster"
    ],
    "layout_system": [
        "swiss-grid", "radial-orbital", "timeline-axis", "asymmetric-collage",
        "stacked-strips", "map-with-pins", "split-duality", "long-canvas-pan",
        "layered-parallax", "node-edge-diagram", "full-bleed-type", "frame-in-frame",
        "table-ledger", "single-object-stage"
    ],
    "type_class": [
        "neo-grotesque-heavy", "high-contrast-serif", "slab", "mono",
        "handwritten", "condensed-display", "rounded", "stencil",
        "ornamental", "geometric-sans", "typewriter", "brush"
    ],
    "palette_logic": [
        "mono-plus-signal", "complementary-duo", "analogous-glow", "paper-ink-spot",
        "dark-neon", "muted-pastel", "primary-chroma", "duotone",
        "earth-natural", "high-key-white"
    ],
    "motion_personality": [
        "stepped-low-fps", "smooth-camera", "crisp-snap", "mechanical-linear",
        "drawn-on-stroke", "typographic-slam", "liquid-morph", "beat-cut",
        "stamp-impact", "tear-and-reveal"
    ],
    "texture": [
        "flat-clean", "paper-grain", "halftone", "photocopy-noise",
        "glass-blur", "film-grain", "cloth-wood", "ink-bleed"
    ],
    "depth_model": [
        "flat-2d", "parallax-layers", "isometric", "3d-orbit",
        "perspective-floor", "tilt-shift", "cutout-stack"
    ],
    "iconography": [
        "type-only", "pictogram-line", "flat-illustration", "photo-cutout",
        "geometric-abstract", "hand-doodle", "data-glyph", "object-render"
    ],
}

WEIGHTS = {
    "world_family": 2.0,
    "layout_system": 1.5,
    "type_class": 1.0,
    "palette_logic": 1.0,
    "motion_personality": 1.0,
    "texture": 0.7,
    "depth_model": 0.8,
    "iconography": 0.8,
}


def load(p):
    if not os.path.exists(p):
        return {"videos": []}
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def hue(hexc):
    h = hexc.lstrip("#")
    r, g, b = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    hh, l, s = colorsys.rgb_to_hls(r, g, b)
    return hh, s


def distance(a, b):
    tot = sum(WEIGHTS.values())
    d = sum(w for k, w in WEIGHTS.items() if a["axes"].get(k) != b["axes"].get(k)) / tot
    try:
        ha, sa = hue(a["palette_accent"])
        hb, sb = hue(b["palette_accent"])
        dh = min(abs(ha - hb), 1.0 - abs(ha - hb)) * 2.0
        if min(sa, sb) < 0.15:
            dh = 0.3
    except Exception:
        dh = 0.5
    return round(0.85 * d + 0.15 * dh, 3)


def validate(brief):
    return [f"{k}={brief['axes'].get(k)!r}" for k in AXES if brief["axes"].get(k) not in AXES[k]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["suggest", "check", "add", "list"])
    ap.add_argument("brief", nargs="?")
    ap.add_argument("--ledger", default=DEFAULT_LEDGER)
    ap.add_argument("--seed", type=int)
    ap.add_argument("--threshold", type=float, default=0.55)
    ap.add_argument("--window", type=int, default=5)
    a = ap.parse_args()

    led = load(a.ledger)
    vids = led.get("videos", [])

    if a.cmd == "suggest":
        rnd = random.Random(a.seed)
        recent_worlds = {v["axes"].get("world_family") for v in vids[-a.window:]}
        out = {}
        for k, vals in AXES.items():
            pool = [x for x in vals if x not in recent_worlds] if k == "world_family" else vals
            if not pool:
                pool = vals
            c = collections.Counter(v["axes"].get(k) for v in vids)
            m = min(c.get(x, 0) for x in pool)
            out[k] = rnd.choice([x for x in pool if c.get(x, 0) == m])
        forced = rnd.sample(list(AXES), 2)
        print(json.dumps({
            "least_used_per_axis": out,
            "banned_recent_worlds": sorted(w for w in recent_worlds if w),
            "forced_constraints_use_these_two": {k: out[k] for k in forced},
            "note": "Zorunlu 2 eksen 6 adayın en az 2'sinde kullanılmalıdır; yalnızca yazılı içerik gerekçesiyle esnetilebilir."
        }, ensure_ascii=False, indent=2))
        return

    if a.cmd == "list":
        if not vids:
            print("Ledger boş (henüz kayıtlı video yok).")
            return
        for v in vids:
            print(v["video_id"], "|", v.get("title", ""), "|", {k: v["axes"][k] for k in ("world_family", "layout_system", "palette_logic")})
        return

    if not a.brief:
        print("HATA: check veya add komutu için brief.json yolu gerekli.", file=sys.stderr)
        sys.exit(2)

    with open(a.brief, "r", encoding="utf-8") as bf:
        brief = json.load(bf)
    bad = validate(brief)
    if bad:
        print("GEÇERSİZ eksen değerleri (style_ledger.py AXES listesini kullanın):", ", ".join(bad))
        sys.exit(2)

    if a.cmd == "check":
        recent = vids[-a.window:]
        if not recent:
            print("Ledger boş: yenilik (novelty) kontrolü GEÇTİ.")
            return
        ok = True
        for v in recent:
            d = distance(brief, v)
            status = "OK" if d >= a.threshold else "TOO CLOSE"
            print(f"vs {v['video_id']:<24} distance {d:.3f}  {status}")
            if d < a.threshold:
                ok = False
        sys.exit(0 if ok else 1)

    if a.cmd == "add":
        # Aynı video_id varsa güncelle, yoksa ekle
        vids = [v for v in vids if v.get("video_id") != brief.get("video_id")]
        vids.append(brief)
        led["videos"] = vids
        os.makedirs(os.path.dirname(os.path.abspath(a.ledger)), exist_ok=True)
        with open(a.ledger, "w", encoding="utf-8") as lf:
            json.dump(led, lf, ensure_ascii=False, indent=2)
        print("Ledger'a kaydedildi:", brief["video_id"])


if __name__ == "__main__":
    main()
