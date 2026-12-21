#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Frame linter for HTML/GSAP/HyperFrames video compositions (Windows + GSAP Timeline Aware).

Usage:
  python .agents/skills/video-style-critic/scripts/frame_lint.py comp.html [--seek-ratio 0.75] [--png-dir shots/]
  python .agents/skills/video-style-critic/scripts/frame_lint.py comp.html --frames "#a,#b" [--out report.json]

Checks per frame (exit code 1 if any FAIL):
  CARD_REPEAT  >=3 similar-size filled/bordered/rounded text containers (the "box problem")
  CARD_COVER   card-like containers cover > 45% of the frame area
  DARK_BOX     rounded dark SaaS slab (#0F172A / #1E293B + border-radius >= 10px)
  MIN_FONT     text smaller than --min-font px (default 24 at 1080p; labels/kickers >= 20px)
  OVERFLOW     text clipped by its container
  OVERLAP      two text blocks overlap (WARN only: confirm on the PNG)
  CONTRAST     text colour vs nearest solid background below 4.5:1 (WARN)
  HAIRLINE     visible SVG stroke thinner than 1.8px (YouTube compression risk, WARN)
  UI_ZONE      leaf text inside bottom player/UI zone (10% horizontal / 15% vertical, WARN)
  LANG         <html lang="tr"> missing
"""
import argparse
import asyncio
import json
import os
import sys
from pathlib import Path
from playwright.async_api import async_playwright

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

SEEK_JS = r"""
(ratio) => {
  try {
    if (window.__timelines && window.__timelines.main) {
      const tl = window.__timelines.main;
      const dur = (typeof tl.duration === 'function') ? tl.duration() : 5.0;
      tl.seek(Math.max(0.1, dur * ratio));
      return { sought: true, t: dur * ratio, dur };
    }
    const root = document.getElementById('root');
    if (root && window.gsap && window.gsap.globalTimeline) {
      const dur = parseFloat(root.getAttribute('data-duration') || '5');
      window.gsap.globalTimeline.seek(dur * ratio);
      return { sought: true, t: dur * ratio, dur };
    }
  } catch (e) {
    return { sought: false, err: String(e) };
  }
  return { sought: false };
}
"""

JS = r"""
(sel) => {
  const root = sel ? document.querySelector(sel) : (document.getElementById('root') || document.body);
  const rb = root.getBoundingClientRect();
  const parse = c => {
    const m = c && c.match(/rgba?\(([^)]+)\)/);
    if (!m) return null;
    const p = m[1].split(',').map(Number);
    return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 };
  };
  const lum = c => {
    const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b);
  };
  const cr = (a, b) => {
    const la = lum(a), lb = lum(b);
    return (Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05);
  };
  const all = [...root.querySelectorAll('*')].filter(e => {
    const s = getComputedStyle(e);
    return s.display !== 'none' && s.visibility !== 'hidden' && parseFloat(s.opacity) > 0.05;
  });
  const hasText = e => [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 0);
  const textOwn = e => [...e.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent.trim()).join(' ');
  const cards = [], darkBoxes = [], texts = [], fonts = [], overflow = [], contrast = [], hairlines = [], uiZone = [];

  for (const e of all) {
    const s = getComputedStyle(e), r = e.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) continue;
    const bg = parse(s.backgroundColor);
    const filled = bg && bg.a > 0.5;
    const bordered = ['Top', 'Right', 'Bottom', 'Left'].every(k => parseFloat(s['border' + k + 'Width']) >= 2 && s['border' + k + 'Style'] !== 'none');
    const radius = parseFloat(s.borderTopLeftRadius) || 0;
    const rounded = radius > 0;
    const shadow = s.boxShadow !== 'none';
    const inner = e.innerText ? e.innerText.trim().length : 0;
    const area = r.width * r.height;
    const cls = (e.className && e.className.toString()) || '';

    if (!cls.includes('author-badge') && !cls.includes('section-pill') && e.id !== 'root' && e.tagName !== 'BODY') {
      if ((filled || bordered) && (rounded || shadow || bordered) && inner > 0 && area > 20000 && area < rb.width * rb.height * 0.75) {
        cards.push({ w: Math.round(r.width), h: Math.round(r.height), x: Math.round(r.x - rb.x), y: Math.round(r.y - rb.y), area, cls: cls.slice(0, 30) });
      }
      if (filled && radius >= 10 && area > 45000 && lum(bg) < 0.06) {
        darkBoxes.push({ w: Math.round(r.width), h: Math.round(r.height), radius: Math.round(radius), cls: cls.slice(0, 30) });
      }
    }

    if (hasText(e)) {
      const fs = parseFloat(s.fontSize);
      const t = textOwn(e);
      const rg = document.createRange();
      let u = null;
      for (const n of e.childNodes) {
        if (n.nodeType !== 3 || !n.textContent.trim()) continue;
        rg.selectNodeContents(n);
        for (const q of rg.getClientRects()) {
          if (q.width < 1) continue;
          u = u ? { l: Math.min(u.l, q.left), t: Math.min(u.t, q.top), r: Math.max(u.r, q.right), b: Math.max(u.b, q.bottom) }
                : { l: q.left, t: q.top, r: q.right, b: q.bottom };
        }
      }
      if (u) {
        texts.push({ t: t.slice(0, 40), x: u.l - rb.x, y: u.t - rb.y, w: u.r - u.l, h: u.b - u.t, fs, el: e });
        const uiLimit = (rb.width >= rb.height) ? rb.height * 0.90 : rb.height * 0.85;
        const inBadge = cls.includes('uzman-rozeti') || e.closest('.uzman-rozeti') || cls.includes('author-badge') || e.closest('.author-badge');
        if (!inBadge && (u.b - rb.y) > uiLimit) {
          uiZone.push(t.slice(0, 32));
        }
      }
      fonts.push({ t: t.slice(0, 40), fs });
      if (e.scrollWidth > e.clientWidth + 4 && s.overflow !== 'visible') overflow.push(t.slice(0, 40));

      let p = e, bgc = null, grad = false;
      while (p && p !== document.documentElement) {
        const ps = getComputedStyle(p);
        if (ps.backgroundImage !== 'none') { grad = true; break; }
        const c = parse(ps.backgroundColor);
        if (c && c.a > 0.9) { bgc = c; break; }
        p = p.parentElement;
      }
      const fg = parse(s.color);
      if (bgc && fg && !grad && fg.a > 0.5) {
        const ratio = cr(fg, bgc);
        if (ratio < 4.5) contrast.push({ t: t.slice(0, 30), ratio: Math.round(ratio * 10) / 10 });
      }
    }
  }

  const leaf = texts.filter(t => t.w > 0 && t.h > 0);
  const overlaps = [];
  for (let i = 0; i < leaf.length; i++) {
    for (let j = i + 1; j < leaf.length; j++) {
      const a = leaf[i], b = leaf[j];
      if (a.el.contains(b.el) || b.el.contains(a.el)) continue;
      const ox = Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x);
      const oy = Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y);
      if (ox > 4 && oy > 4) {
        const ov = ox * oy, m = Math.min(a.w * a.h, b.w * b.h);
        if (ov / m > 0.3) overlaps.push([a.t, b.t]);
      }
    }
  }
  const svgShapes = root.querySelectorAll('svg path, svg line, svg rect, svg circle, svg ellipse, svg polyline, svg polygon');
  for (const el of svgShapes) {
    const s = getComputedStyle(el);
    if (s.display === 'none' || s.visibility === 'hidden' || parseFloat(s.opacity) <= 0.05) continue;
    const stroke = s.stroke;
    const sw = parseFloat(s.strokeWidth);
    const sop = parseFloat(s.strokeOpacity);
    if (!stroke || stroke === 'none' || stroke === 'rgba(0, 0, 0, 0)') continue;
    if (!(sop > 0.1) || !(sw > 0 && sw < 1.8)) continue;
    const r = el.getBoundingClientRect();
    if (Math.max(r.width, r.height) >= 24) {
      hairlines.push({ tag: el.tagName.toLowerCase(), sw: Math.round(sw * 100) / 100, size: Math.round(Math.max(r.width, r.height)) });
    }
  }

  return { W: rb.width, H: rb.height, cards, darkBoxes, fonts, overflow, contrast, overlaps, hairlines, uiZone, lang: document.documentElement.lang };
}
"""


def group_similar(cards, tol=0.14):
    groups = []
    for c in cards:
        for g in groups:
            if abs(c["w"] - g[0]["w"]) <= tol * g[0]["w"] and abs(c["h"] - g[0]["h"]) <= tol * g[0]["h"]:
                g.append(c)
                break
        else:
            groups.append([c])
    return groups


async def main(a):
    res = []
    fail = False
    file_uri = Path(a.file).resolve().as_uri()
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 1920, "height": 1080})
        await pg.goto(file_uri)
        await pg.wait_for_load_state("networkidle")
        await pg.evaluate("document.fonts.ready")
        dims = await pg.evaluate("""() => {
            const r = document.getElementById('root');
            const w = parseInt(r && r.getAttribute('data-width') || '1920', 10);
            const h = parseInt(r && r.getAttribute('data-height') || '1080', 10);
            return { w: Number.isFinite(w) ? w : 1920, h: Number.isFinite(h) ? h : 1080 };
        }""")
        if dims["w"] != 1920 or dims["h"] != 1080:
            await pg.set_viewport_size({"width": dims["w"], "height": dims["h"]})
        await pg.evaluate(SEEK_JS, a.seek_ratio)
        await pg.wait_for_timeout(350)

        frames = [f.strip() for f in a.frames.split(",")] if a.frames else [None]
        for sel in frames:
            d = await pg.evaluate(JS, sel)
            issues = []
            area = max(1.0, d["W"] * d["H"])
            g = max(group_similar(d["cards"]), key=len, default=[])
            if len(g) >= 3:
                issues.append(("FAIL", "CARD_REPEAT", f"{len(g)} adet eş boyutlu kutu tekrarı (~{g[0]['w']}x{g[0]['h']}px)"))
            cover = sum(c["area"] for c in d["cards"]) / area
            if cover > 0.45:
                issues.append(("FAIL", "CARD_COVER", f"Kutular ekranın %{int(cover * 100)}'ini kaplıyor (sınır %45)"))
            if d["darkBoxes"]:
                db = d["darkBoxes"][0]
                issues.append(("FAIL", "DARK_BOX", f"Yuvarlak köşeli koyu SaaS kutusu yasak ({db['w']}x{db['h']}px, radius={db['radius']}px, .{db['cls']})"))
            small = [f for f in d["fonts"] if f["fs"] < a.min_font]
            if small:
                issues.append(("FAIL", "MIN_FONT", f"{len(small)} metin {a.min_font}px altında, örn. '{small[0]['t']}' ({small[0]['fs']}px)"))
            if d["overflow"]:
                issues.append(("FAIL", "OVERFLOW", ", ".join(d["overflow"][:3])))
            if d["overlaps"]:
                issues.append(("WARN", "OVERLAP", " | ".join(f"{x} x {y}" for x, y in d["overlaps"][:3])))
            if d["contrast"]:
                issues.append(("WARN", "CONTRAST", ", ".join(f"{c['t']} ({c['ratio']}:1)" for c in d["contrast"][:3])))
            if d.get("hairlines"):
                sample_sw = d["hairlines"][0]["sw"]
                issues.append(("WARN", "HAIRLINE", f"{len(d['hairlines'])} adet <1.8px ince SVG çizgisi (örn. {sample_sw}px; YouTube sıkıştırmasında silikleşebilir, >=2px kullanın)"))
            if d.get("uiZone"):
                issues.append(("WARN", "UI_ZONE", f"Alt oynatıcı/UI güvenli bölgesine taşan metin: {', '.join(d['uiZone'][:3])}"))
            if not d["lang"] or not d["lang"].lower().startswith("tr"):
                issues.append(("WARN", "LANG", '<html lang="tr"> eksik'))
            if any(i[0] == "FAIL" for i in issues):
                fail = True

            name = sel or Path(a.file).stem
            res.append({"frame": name, "issues": [{"level": l, "code": c, "detail": t} for l, c, t in issues]})
            if a.png_dir:
                os.makedirs(a.png_dir, exist_ok=True)
                loc = pg.locator(sel) if sel else pg.locator("body")
                out_png = os.path.join(a.png_dir, f"{name.strip('#.')}.png")
                await loc.screenshot(path=out_png)
        await b.close()

    for r in res:
        print(f"[{r['frame']}] " + ("GEÇTİ (OK)" if not r["issues"] else ""))
        for i in r["issues"]:
            print(f"  {i['level']} {i['code']}: {i['detail']}")
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=2)
    sys.exit(1 if fail else 0)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--frames")
    ap.add_argument("--out")
    ap.add_argument("--png-dir")
    ap.add_argument("--min-font", type=float, default=24.0)
    ap.add_argument("--seek-ratio", type=float, default=0.75, help="GSAP timeline seek ratio (0.0-1.0) to inspect peak frame")
    asyncio.run(main(ap.parse_args()))
