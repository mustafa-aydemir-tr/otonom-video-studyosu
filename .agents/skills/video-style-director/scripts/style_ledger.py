#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Style ledger: remembers what every past video looked like so the next one cannot quietly repeat it.

  python .agents/skills/video-style-director/scripts/style_ledger.py suggest [--seed N]
  python .agents/skills/video-style-director/scripts/style_ledger.py check brief.json [--allow-same-polarity]
  python .agents/skills/video-style-director/scripts/style_ledger.py add brief.json [--keyframe path.png]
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
    "ground_polarity": [
        "light-warm", "light-cool", "dark-ink",
        "saturated-color", "blueprint-deep", "monochrome-1bit"
    ],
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
        "stamp-impact", "tear-and-reveal",
        "one-line-continuous", "invert-snap", "panel-zoom-pan", "scan-ring"
    ],
    "texture": [
        "flat-clean", "paper-grain", "halftone", "photocopy-noise",
        "film-grain", "cloth-wood", "ink-bleed",
        "cyanotype", "risograph-overprint", "grainy-gradient", "chalk-dust",
        "dither-1bit"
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
    "ground_polarity": 1.8,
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


def _hex_rgb(hexc):
    if not hexc or not isinstance(hexc, str):
        return None
    h = hexc.lstrip("#").strip()
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    if len(h) != 6:
        return None
    try:
        return (int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0)
    except ValueError:
        return None


def _luminance(rgb):
    r, g, b = rgb
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _infer_ground_polarity(brief):
    explicit = brief.get("axes", {}).get("ground_polarity")
    if explicit in AXES["ground_polarity"]:
        return explicit
    base = brief.get("palette", {}).get("base")
    rgb = _hex_rgb(base)
    if rgb is None:
        return "light-warm"
    r, g, b = rgb
    lum = _luminance(rgb)
    hh, ll, sat = colorsys.rgb_to_hls(r, g, b)
    if sat < 0.06 and (lum < 0.08 or lum > 0.96):
        return "monochrome-1bit"
    if lum < 0.35:
        if b > r + 0.12 and b > 0.25:
            return "blueprint-deep"
        return "dark-ink"
    if lum > 0.75:
        return "light-cool" if b > r + 0.02 else "light-warm"
    if sat > 0.35:
        return "saturated-color"
    return "light-warm" if r >= b else "light-cool"


def _base_color_distance(hex_a, hex_b):
    rgb_a = _hex_rgb(hex_a)
    rgb_b = _hex_rgb(hex_b)
    if rgb_a is None or rgb_b is None:
        return 0.5
    lum_diff = abs(_luminance(rgb_a) - _luminance(rgb_b))
    rgb_euclid = sum((ca - cb) ** 2 for ca, cb in zip(rgb_a, rgb_b)) ** 0.5 / (3.0 ** 0.5)
    return 0.5 * lum_diff + 0.5 * rgb_euclid


def _primary_font(brief, role):
    fonts = brief.get("fonts") or {}
    raw = fonts.get(role) or ""
    if not raw and role == "body":
        raw = fonts.get("sans_structural") or ""
    if not isinstance(raw, str):
        return ""
    first = raw.split("/")[0].split("(")[0].split(",")[0].strip().strip("\"'").lower()
    return first


def hue(hexc):
    h = hexc.lstrip("#")
    r, g, b = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    hh, l, s = colorsys.rgb_to_hls(r, g, b)
    return hh, s


def distance(a, b):
    tot = sum(WEIGHTS.values())
    axes_a = dict(a.get("axes", {}))
    axes_b = dict(b.get("axes", {}))
    axes_a.setdefault("ground_polarity", _infer_ground_polarity(a))
    axes_b.setdefault("ground_polarity", _infer_ground_polarity(b))
    d_axes = sum(w for k, w in WEIGHTS.items() if axes_a.get(k) != axes_b.get(k)) / tot

    d_base = _base_color_distance(
        (a.get("palette") or {}).get("base"),
        (b.get("palette") or {}).get("base"),
    )

    try:
        ha, sa = hue(a["palette_accent"])
        hb, sb = hue(b["palette_accent"])
        d_accent = min(abs(ha - hb), 1.0 - abs(ha - hb)) * 2.0
        if min(sa, sb) < 0.15:
            d_accent = 0.3
    except Exception:
        d_accent = 0.5

    font_penalty = 0.0
    disp_a, disp_b = _primary_font(a, "display"), _primary_font(b, "display")
    if disp_a and disp_b and disp_a == disp_b:
        font_penalty += 0.08
    body_a, body_b = _primary_font(a, "body"), _primary_font(b, "body")
    if body_a and body_b and body_a == body_b:
        font_penalty += 0.03

    score = 0.72 * d_axes + 0.16 * d_base + 0.12 * d_accent - font_penalty
    return round(max(0.0, min(1.0, score)), 3)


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
    ap.add_argument("--allow-same-polarity", action="store_true", help="Son videoyla aynı ground_polarity değerine izin ver")
    ap.add_argument("--keyframe", help="add komutu için açılış anahtar karesi PNG yolu")
    a = ap.parse_args()

    led = load(a.ledger)
    vids = led.get("videos", [])

    if a.cmd == "suggest":
        rnd = random.Random(a.seed)
        recent_vids = vids[-a.window:]
        recent_worlds = {v["axes"].get("world_family") for v in recent_vids}
        banned_last_polarity = _infer_ground_polarity(vids[-1]) if vids else None
        recent_display_fonts = sorted({f for f in (_primary_font(v, "display") for v in recent_vids) if f})
        out = {}
        for k, vals in AXES.items():
            if k == "world_family":
                pool = [x for x in vals if x not in recent_worlds]
            elif k == "ground_polarity" and banned_last_polarity:
                pool = [x for x in vals if x != banned_last_polarity]
            else:
                pool = vals
            if not pool:
                pool = vals
            if k == "ground_polarity":
                c = collections.Counter(_infer_ground_polarity(v) for v in vids)
            else:
                c = collections.Counter(v["axes"].get(k) for v in vids)
            m = min(c.get(x, 0) for x in pool)
            out[k] = rnd.choice([x for x in pool if c.get(x, 0) == m])
        forced = rnd.sample(list(AXES), 2)
        print(json.dumps({
            "least_used_per_axis": out,
            "banned_recent_worlds": sorted(w for w in recent_worlds if w),
            "banned_last_polarity": banned_last_polarity,
            "recommended_ground_polarity": out["ground_polarity"],
            "recent_display_fonts": recent_display_fonts,
            "forced_constraints_use_these_two": {k: out[k] for k in forced},
            "note": "Zorunlu 2 eksen 6 adayın en az 2'sinde kullanılmalıdır; son videoyla aynı ground_polarity yasaktır."
        }, ensure_ascii=False, indent=2))
        return

    if a.cmd == "list":
        if not vids:
            print("Ledger boş (henüz kayıtlı video yok).")
            return
        for v in vids:
            pol = _infer_ground_polarity(v)
            base_hex = (v.get("palette") or {}).get("base", "-")
            summary = {
                "ground_polarity": pol,
                "world_family": v["axes"].get("world_family"),
                "layout_system": v["axes"].get("layout_system"),
                "palette_logic": v["axes"].get("palette_logic"),
                "base": base_hex,
            }
            print(v["video_id"], "|", v.get("title", ""), "|", summary)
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
        brief_pol = _infer_ground_polarity(brief)
        last_vid = vids[-1]
        last_pol = _infer_ground_polarity(last_vid)
        for v in recent:
            d = distance(brief, v)
            v_pol = _infer_ground_polarity(v)
            status = "OK" if d >= a.threshold else "TOO CLOSE"
            print(f"vs {v['video_id']:<42} distance {d:.3f}  [{v_pol}]  {status}")
            if d < a.threshold:
                ok = False
        if brief_pol == last_pol and not a.allow_same_polarity:
            print(
                f"FAIL POLARITY_REPEAT: son video ({last_vid['video_id']}) ile aynı ground_polarity='{brief_pol}'. "
                f"Farklı bir zemin polaritesi seçin veya gerekçeyle --allow-same-polarity kullanın."
            )
            ok = False
        sys.exit(0 if ok else 1)

    if a.cmd == "add":
        if a.keyframe:
            brief["keyframe_path"] = str(Path(a.keyframe))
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
