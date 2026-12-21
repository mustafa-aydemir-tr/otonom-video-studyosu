#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Yan Yana Mesafe Aynası (style_mirror.py).

Yeni üretilen anahtar kareleri (--new) son geçmiş videoların anahtar kareleriyle
veya ledger.json içindeki palet/tipografi/eksen özet karolarıyla (swatch tile)
tek bir yüksek çözünürlüklü PNG panoda yan yana koyar.

Kullanım:
  python .agents/skills/video-style-critic/scripts/style_mirror.py \
    --new acilis.png zor_bolum.png \
    --out style_mirror.png \
    [--brief style-brief.json] \
    [--ledger .agents/video-style/ledger.json] \
    [--past eski1.png eski2.png] \
    [--limit 3]
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

ROOT_DIR = Path(__file__).resolve().parents[4]
DEFAULT_LEDGER = ROOT_DIR / ".agents" / "video-style" / "ledger.json"

CANVAS_W = 1920
MARGIN = 28
GUTTER = 24
HEADER_H = 82
TILE_H = 560
CARD_HEADER_H = 50
BG_COLOR = (20, 22, 26)
CARD_BG = (30, 33, 40)
NEW_ACCENT = (255, 222, 67)
PAST_ACCENT = (148, 163, 184)
TEXT_LIGHT = (244, 244, 245)
TEXT_MUTED = (161, 161, 170)


def _find_font(bold: bool = False) -> str | None:
    cands = (
        [
            r"C:\Windows\Fonts\segoeuib.ttf",
            r"C:\Windows\Fonts\arialbd.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ]
        if bold
        else [
            r"C:\Windows\Fonts\segoeui.ttf",
            r"C:\Windows\Fonts\arial.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
    )
    for c in cands:
        if os.path.exists(c):
            return c
    return None


def _load_font(size: int, bold: bool = False) -> ImageFont.ImageFont:
    p = _find_font(bold=bold)
    if p:
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            pass
    return ImageFont.load_default()


def _hex_to_rgb(hexc: str | None, fallback: tuple[int, int, int]) -> tuple[int, int, int]:
    if not hexc or not isinstance(hexc, str):
        return fallback
    h = hexc.lstrip("#").strip()
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    if len(h) != 6:
        return fallback
    try:
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    except ValueError:
        return fallback


def _fit_image(img: Image.Image, box_w: int, box_h: int) -> Image.Image:
    """En-boy oranını koruyarak kırpmadan (aspect-fit) kutuya yerleştirir."""
    canvas = Image.new("RGB", (box_w, box_h), (16, 18, 22))
    src = img.convert("RGB")
    sw, sh = src.size
    if sw <= 0 or sh <= 0:
        return canvas
    scale = min(box_w / sw, box_h / sh)
    nw, nh = max(1, int(sw * scale)), max(1, int(sh * scale))
    resized = src.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas.paste(resized, ((box_w - nw) // 2, (box_h - nh) // 2))
    return canvas


def _truncate(text: str, max_len: int) -> str:
    text = (text or "").strip()
    if len(text) <= max_len:
        return text
    return text[: max_len - 1].rstrip() + "…"


def _contrast_text(bg: tuple[int, int, int]) -> tuple[int, int, int]:
    lum = 0.2126 * bg[0] + 0.7152 * bg[1] + 0.0722 * bg[2]
    return (18, 20, 24) if lum > 150 else (246, 246, 244)


def _render_swatch_tile(entry: dict, w: int, h: int) -> Image.Image:
    """keyframe_path yoksa ledger kaydından görsel palet + tipografi özet karosu üretir."""
    pal = entry.get("palette") or {}
    base_hex = pal.get("base") or "#EFE9DC"
    ink_hex = pal.get("ink") or "#191715"
    sig_hex = pal.get("signal") or entry.get("palette_accent") or "#C83228"
    support = pal.get("support") or []
    axes = entry.get("axes") or {}
    fonts = entry.get("fonts") or {}

    base_rgb = _hex_to_rgb(base_hex, (239, 233, 220))
    ink_rgb = _hex_to_rgb(ink_hex, (25, 23, 21))
    sig_rgb = _hex_to_rgb(sig_hex, (200, 50, 40))

    tile = Image.new("RGB", (w, h), base_rgb)
    draw = ImageDraw.Draw(tile)
    fg = _contrast_text(base_rgb)

    f_tag = _load_font(20, bold=True)
    f_big = _load_font(44, bold=True)
    f_med = _load_font(24, bold=False)
    f_sm = _load_font(19, bold=False)
    f_sw = _load_font(15, bold=False)

    draw.rectangle([0, 0, w, 10], fill=sig_rgb)

    pad = 36
    draw.text((pad, 28), "PALET / TİPOGRAFİ ÖZETİ  (keyframe_path yok)", fill=sig_rgb, font=f_tag)

    title = _truncate(entry.get("title") or entry.get("video_id") or "Geçmiş Video", 34)
    draw.text((pad, 78), title, fill=fg, font=f_big)

    pol = axes.get("ground_polarity") or "belirtilmedi"
    world = axes.get("world_family") or "-"
    layout = axes.get("layout_system") or "-"
    disp_font = _truncate(fonts.get("display") or "-", 36)
    body_font = _truncate(fonts.get("body") or fonts.get("sans_structural") or "-", 36)

    draw.text((pad, 152), f"Polarite: {pol}   |   Dünya: {world}", fill=fg, font=f_med)
    draw.text((pad, 190), f"Yerleşim: {layout}", fill=fg, font=f_sm)
    draw.text((pad, 224), f"Display: {disp_font}", fill=fg, font=f_sm)
    draw.text((pad, 254), f"Body: {body_font}", fill=fg, font=f_sm)

    swatches = [("BASE", base_hex, base_rgb), ("INK", ink_hex, ink_rgb), ("SIGNAL", sig_hex, sig_rgb)]
    for i, s_hex in enumerate(support[:3]):
        swatches.append((f"SUP {i + 1}", s_hex, _hex_to_rgb(s_hex, (100, 116, 139))))

    bar_y = h - 165
    bar_h = 92
    gap = 14
    sw_w = (w - 2 * pad - gap * (len(swatches) - 1)) // len(swatches)
    border_col = (0, 0, 0) if _contrast_text(base_rgb)[0] < 100 else (255, 255, 255)
    for idx, (label, hx, col) in enumerate(swatches):
        x0 = pad + idx * (sw_w + gap)
        x1 = x0 + sw_w
        draw.rectangle([x0, bar_y, x1, bar_y + bar_h], fill=col, outline=border_col, width=2)
        draw.text((x0, bar_y + bar_h + 8), label, fill=fg, font=f_sw)
        draw.text((x0, bar_y + bar_h + 28), hx, fill=fg, font=f_sw)

    return tile


def _build_card(label: str, subtitle: str, content: Image.Image, tile_w: int, tile_h: int, is_new: bool) -> Image.Image:
    card = Image.new("RGB", (tile_w, tile_h), CARD_BG)
    draw = ImageDraw.Draw(card)
    accent = NEW_ACCENT if is_new else PAST_ACCENT
    draw.rectangle([0, 0, tile_w, 6], fill=accent)

    f_lbl = _load_font(22, bold=True)
    f_sub = _load_font(18, bold=False)
    draw.text((16, 13), _truncate(label, 44), fill=accent, font=f_lbl)
    if subtitle:
        sub_txt = _truncate(subtitle, 52)
        bbox = draw.textbbox((0, 0), sub_txt, font=f_sub)
        sw = bbox[2] - bbox[0]
        draw.text((max(240, tile_w - sw - 16), 17), sub_txt, fill=TEXT_MUTED, font=f_sub)

    fitted = _fit_image(content, tile_w - 16, tile_h - CARD_HEADER_H - 12)
    card.paste(fitted, (8, CARD_HEADER_H + 4))
    return card


def main() -> int:
    ap = argparse.ArgumentParser(description="Yeni anahtar kareleri geçmiş videolarla yan yana kıyaslar.")
    ap.add_argument("--new", nargs="+", required=True, help="Yeni aday anahtar kare PNG yolları")
    ap.add_argument("--out", required=True, help="Çıktı PNG yolu")
    ap.add_argument("--brief", help="Yeni videonun style-brief.json dosyası (etiketleme için)")
    ap.add_argument("--ledger", default=str(DEFAULT_LEDGER), help="ledger.json yolu")
    ap.add_argument("--past", nargs="*", default=[], help="Açıkça verilecek geçmiş PNG yolları")
    ap.add_argument("--limit", type=int, default=3, help="ledger.json'dan alınacak son video sayısı")
    args = ap.parse_args()

    brief_info = None
    brief_sub = ""
    if args.brief and os.path.exists(args.brief):
        with open(args.brief, "r", encoding="utf-8") as f:
            brief_info = json.load(f)
        ax = brief_info.get("axes") or {}
        brief_sub = f"{ax.get('ground_polarity', '-')} · {ax.get('world_family', '-')}"

    cards: list[tuple[str, str, Image.Image, bool]] = []
    sources_log: list[str] = []

    for idx, np_str in enumerate(args.new, 1):
        np_path = Path(np_str)
        if not np_path.exists():
            print(f"HATA: Yeni kare bulunamadı: {np_path}", file=sys.stderr)
            return 1
        img = Image.open(np_path)
        lbl = f"YENİ ADAY #{idx}: {np_path.name}"
        cards.append((lbl, brief_sub, img, True))
        sources_log.append(f"NEW  -> {np_path}")

    for pp_str in args.past:
        pp_path = Path(pp_str)
        if not pp_path.exists():
            print(f"UYARI: Geçmiş PNG atlandı (yok): {pp_path}", file=sys.stderr)
            continue
        cards.append((f"GEÇMİŞ: {pp_path.stem}", "elle verildi", Image.open(pp_path), False))
        sources_log.append(f"PAST -> {pp_path}")

    ledger_path = Path(args.ledger)
    if args.limit > 0 and ledger_path.exists():
        try:
            led = json.loads(ledger_path.read_text(encoding="utf-8"))
            vids = led.get("videos") or []
            exclude_id = (brief_info or {}).get("video_id")
            filtered = [v for v in vids if v.get("video_id") != exclude_id]
            for v in filtered[-args.limit:]:
                vid = v.get("video_id") or "video"
                ax = v.get("axes") or {}
                sub = f"{ax.get('ground_polarity', '-')} · {ax.get('world_family', '-')}"
                kf = v.get("keyframe_path") or ""
                if kf and os.path.exists(kf):
                    cards.append((f"GEÇMİŞ: {vid}", sub, Image.open(kf), False))
                    sources_log.append(f"LEDGER(PNG)    -> {vid} ({kf})")
                else:
                    swatch = _render_swatch_tile(v, 916, TILE_H - CARD_HEADER_H - 12)
                    cards.append((f"GEÇMİŞ: {vid}", sub, swatch, False))
                    sources_log.append(f"LEDGER(SWATCH) -> {vid}")
        except Exception as exc:
            print(f"UYARI: Ledger okunamadı ({ledger_path}): {exc}", file=sys.stderr)

    cols = 2
    rows = max(1, math.ceil(len(cards) / cols))
    tile_w = (CANVAS_W - 2 * MARGIN - (cols - 1) * GUTTER) // cols
    canvas_h = HEADER_H + rows * TILE_H + (rows - 1) * GUTTER + MARGIN

    sheet = Image.new("RGB", (CANVAS_W, canvas_h), BG_COLOR)
    draw = ImageDraw.Draw(sheet)

    f_title = _load_font(28, bold=True)
    f_meta = _load_font(18, bold=False)
    draw.text((MARGIN, 14), "YAN YANA MESAFE AYNASI (style_mirror.py)", fill=TEXT_LIGHT, font=f_title)
    draw.text(
        (MARGIN, 49),
        "Sayısal mesafe >= 0.55 olsa bile gözle bak: Yeni aday eski videolarla aynı görünüyor mu? Benziyorsa yönü değiştir.",
        fill=TEXT_MUTED,
        font=f_meta,
    )

    for i, (lbl, sub, content, is_new) in enumerate(cards):
        r = i // cols
        c = i % cols
        x = MARGIN + c * (tile_w + GUTTER)
        y = HEADER_H + 10 + r * (TILE_H + GUTTER)
        card = _build_card(lbl, sub, content, tile_w, TILE_H, is_new=is_new)
        sheet.paste(card, (x, y))

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")

    print(f"Style mirror oluşturuldu: {out_path} ({sheet.size[0]}x{sheet.size[1]}, {len(cards)} karo)")
    for line in sources_log:
        print("  ", line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
