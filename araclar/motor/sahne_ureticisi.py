#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
Otonom Video Stüdyosu — Deterministik Sahne Üreticisi & Kelime-Kilitli GSAP Fabrikası (v2.2)
Dosya: araclar/motor/sahne_ureticisi.py

GÖREVİ:
1. 'visual_manifest.json' dosyasındaki her sahneye atanmış olan motoru çalıştırmak
   (STOK_VIDEO, ARSIV_BELGESI, CANLI_EDITOR, FINANSAL_GRAFIK, YIRTIK_KAGIT_KART,
   ESKIZ_SUTUN_GRAFIK, IKON_INSAN_ORANI, BASAMAK_MERDIVEN, NEDENSELLIK_KOPRUSU, G1_DEV_YAZI).
2. Çevrimdışı GSAP & Tipografi Desteği:
   - Yerel 'araclar/motor/vendor/gsap.min.js' (veya node_modules/hyperframes kopyasını)
     proje altındaki '_vendor/gsap.min.js' konumuna kopyalar ve göreceli <script> etiketi kullanır.
   - Google Fonts CDN bağlantısı kullanmaz; Türkçe glif destekli yerel font yığınları tanımlar.
3. 16:9 ve 9:16 Çözünürlük + 'style-brief.json' Tema Desteği:
   - Manifest/sahne 'aspect_ratio' veya 'width'/'height' alanlarını okur; dikey 9:16 güvenli alanlarını uygular.
   - Proje klasöründeki 'style-brief.json' (veya manifest 'theme'/'palette') renk ve font tokenlarını yükler.
4. Kelime Zamanlarına Kilitli Animasyon Adımları (Türkçe Sınır-Duyarlı Eşleme):
   - Açık zaman şemasını destekler: 'beats_goreceli', 'zamanlar_mutlak', 'beats' (göreceli), 'zamanlar' (legacy).
"""

from __future__ import annotations

import glob
import html
import json
import os
import re
import shutil
import subprocess
import sys
from typing import Any

if sys.stdout.encoding != "utf-8":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

PROJ_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ARACLAR = os.path.join(PROJ_ROOT, "araclar")
STOK_BUL = os.path.join(ARACLAR, "stok", "stok_bul.py")
GECIS_YAP = os.path.join(ARACLAR, "gecisler", "gecis_yap.py")
SFX_URET = os.path.join(ARACLAR, "sfx", "sfx_uret.py")
SAHNE_DENETLE = os.path.join(ARACLAR, "denetim", "sahne_denetle.py")

CDN_GSAP_FALLBACK = "https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"

DEFAULT_STYLE_TOKENS: dict[str, str] = {
    "bg": "#F4F6F9",
    "ink": "#0F172A",
    "accent": "#065F46",
    "accent2": "#D97706",
    "danger": "#DC2626",
    "highlight": "#FFDE43",
    "muted": "#475569",
    "blue": "#2563EB",
    "display_font": '"Segoe UI", "Inter", "Liberation Sans", "DejaVu Sans", Arial, sans-serif',
    "body_font": '"Segoe UI", "Inter", "Liberation Sans", "DejaVu Sans", -apple-system, sans-serif',
    "hand_font": '"Georgia", "Liberation Serif", "DejaVu Serif", serif',
}

_SAFE_COLOR_RE = re.compile(r"^#[0-9A-Fa-f]{3,8}$")
_SAFE_FONT_RE = re.compile(r'^[A-Za-z0-9\s,\-"\'çÇğĞıİöÖşŞüÜ]+$')
_PUNCT_STRIP = ".,!?;:'\"()[]{}…“”‘’–—"


def esc(val: Any) -> str:
    """HTML metin interpolasyonları için güvenli kaçış uygular."""
    return html.escape(str(val if val is not None else ""), quote=True)


def require_param(params: dict[str, Any], key: str, sid: str, arch: str) -> Any:
    """Zorunlu sahne parametresi yoksa uydurma varsayılan basmak yerine hata fırlatır."""
    val = params.get(key)
    if val is None or val == "" or (isinstance(val, (list, dict)) and not val):
        raise ValueError(
            f"Sahne {sid} ({arch}): '{key}' parametresi zorunludur (uydurma varsayılan veri basılamaz)."
        )
    return val


def _tr_lower(text: str) -> str:
    """Türkçe büyük/küçük harf dönüşümü (İ->i, I->ı)."""
    return str(text or "").replace("İ", "i").replace("I", "ı").lower()


def _turkce_kelime_eslesir_mi(hedef: str, kelime: str) -> bool:
    """
    Türkçe sondan eklemeli yapıya duyarlı kelime eşlemesi.
    - <= 3 karakterlik kısa kelimelerde yalnızca tam eşleşme veya kesme işareti gövdesi eşleşir.
    - >= 4 karakterlik kelimelerde tam eşleşme, kesme gövdesi veya önek eşleşmesi kabul edilir.
    """
    h = _tr_lower(hedef).strip(_PUNCT_STRIP)
    w = _tr_lower(kelime).strip(_PUNCT_STRIP)
    if not h or not w:
        return False
    govde = re.split(r"['’]", w, maxsplit=1)[0]
    if w == h or govde == h:
        return True
    if len(h) >= 4 and (w.startswith(h) or govde.startswith(h)):
        return True
    return False


def find_system_font() -> str | None:
    """İşletim sistemine uygun ilk mevcut sans-serif yazı tipini FFmpeg drawtext biçiminde döndürür."""
    candidates = [
        "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return path.replace(":", "\\:")
    return None


def escape_ffmpeg_drawtext(text: Any) -> str:
    """FFmpeg drawtext filtresi için özel karakterleri güvenli biçimde kaçışlar."""
    s = str(text or "")
    s = s.replace("\\", "\\\\")
    s = s.replace("'", "\\'")
    s = s.replace(":", "\\:")
    s = s.replace("%", "\\%")
    s = s.replace(",", "\\,")
    s = s.replace(";", "\\;")
    s = s.replace("[", "\\[")
    s = s.replace("]", "\\]")
    return s


def resolve_dimensions(data: dict[str, Any] | None = None, scene: dict[str, Any] | None = None) -> tuple[int, int]:
    """
    Manifest ve sahne üstverisinden (genislik, yukseklik) piksel boyutunu çözer.
    Varsayılan 16:9 (1920, 1080); '9:16', 'vertical', 'reels', 'shorts' için (1080, 1920).
    """
    d = data or {}
    s = scene or {}

    w_raw = s.get("width") if s.get("width") is not None else d.get("width")
    h_raw = s.get("height") if s.get("height") is not None else d.get("height")
    if w_raw is not None and h_raw is not None:
        w, h = int(w_raw), int(h_raw)
        if w > 0 and h > 0:
            return (w, h)

    aspect = str(s.get("aspect_ratio") or d.get("aspect_ratio") or "16:9").strip().lower()
    if aspect in ("9:16", "vertical", "reels", "shorts", "dikey"):
        return (1080, 1920)
    if aspect in ("1:1", "square", "kare"):
        return (1080, 1080)
    return (1920, 1080)


def _sanitize_color(val: Any, fallback: str) -> str:
    if isinstance(val, str) and _SAFE_COLOR_RE.match(val.strip()):
        return val.strip()
    return fallback


def _sanitize_font(val: Any, fallback: str) -> str:
    if isinstance(val, str) and _SAFE_FONT_RE.match(val.strip()):
        return val.strip()
    return fallback


def load_style_tokens(out_dir: str, data: dict[str, Any] | None = None) -> dict[str, str]:
    """
    Proje dizinindeki 'style-brief.json' veya manifest içindeki 'theme'/'palette' alanlarından
    tema renk ve yazı tipi tokenlarını okur; eksik alanları açık editoryal varsayılanlarla doldurur.
    """
    tokens = dict(DEFAULT_STYLE_TOKENS)
    sources: list[dict[str, Any]] = []

    brief_path = os.path.join(out_dir, "style-brief.json")
    if os.path.exists(brief_path):
        try:
            with open(brief_path, "r", encoding="utf-8") as f:
                brief = json.load(f)
            if isinstance(brief, dict):
                sources.append(brief)
                if isinstance(brief.get("palette"), dict):
                    sources.append(brief["palette"])
                if isinstance(brief.get("colors"), dict):
                    sources.append(brief["colors"])
                if isinstance(brief.get("theme"), dict):
                    sources.append(brief["theme"])
                if isinstance(brief.get("typography"), dict):
                    sources.append(brief["typography"])
        except Exception as exc:
            print(f"⚠️ style-brief.json okunamadı ({exc}); varsayılan açık tema kullanılıyor.")

    if isinstance(data, dict):
        for key in ("theme", "palette", "style_tokens"):
            if isinstance(data.get(key), dict):
                sources.append(data[key])

    color_keys = ("bg", "ink", "accent", "accent2", "danger", "highlight", "muted", "blue")
    font_keys = ("display_font", "body_font", "hand_font")

    for src in sources:
        for ck in color_keys:
            if ck in src:
                tokens[ck] = _sanitize_color(src[ck], tokens[ck])
        if "background" in src:
            tokens["bg"] = _sanitize_color(src["background"], tokens["bg"])
        if "text" in src:
            tokens["ink"] = _sanitize_color(src["text"], tokens["ink"])
        if "primary" in src:
            tokens["accent"] = _sanitize_color(src["primary"], tokens["accent"])
        for fk in font_keys:
            if fk in src:
                tokens[fk] = _sanitize_font(src[fk], tokens[fk])

    return tokens


def _find_local_gsap(out_dir: str) -> str | None:
    """Yerel vendor klasörü veya node_modules içindeki gsap.min.js yolunu arar."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    direct_candidates = [
        os.path.join(script_dir, "vendor", "gsap.min.js"),
        os.path.join(out_dir, "_vendor", "gsap.min.js"),
        os.path.join(PROJ_ROOT, "varliklar", "gsap.min.js"),
    ]
    for cand in direct_candidates:
        if os.path.isfile(cand) and os.path.getsize(cand) > 1000:
            return cand

    glob_patterns = [
        os.path.join(out_dir, "node_modules", "hyperframes", "dist", "vendor", "npm", "gsap*", "dist", "gsap.min.js"),
        os.path.join(PROJ_ROOT, "node_modules", "hyperframes", "dist", "vendor", "npm", "gsap*", "dist", "gsap.min.js"),
        os.path.join(PROJ_ROOT, "uretimler", "*", "hyperframes_motion", "node_modules", "hyperframes", "dist", "vendor", "npm", "gsap*", "dist", "gsap.min.js"),
        os.path.join(PROJ_ROOT, "uretimler", "*", "*", "node_modules", "hyperframes", "dist", "vendor", "npm", "gsap*", "dist", "gsap.min.js"),
    ]
    for pattern in glob_patterns:
        matches = sorted(glob.glob(pattern))
        for m in matches:
            if os.path.isfile(m) and os.path.getsize(m) > 1000:
                return m
    return None


def prepare_local_gsap(out_dir: str) -> str:
    """
    Yerel GSAP paketini out_dir/_vendor/gsap.min.js içine kopyalar (gerekliyse) ve
    <script> etiketini döndürür. Yerel kopya yoksa uyarı vererek CDN fallback döndürür.
    """
    src = _find_local_gsap(out_dir)
    if src:
        vendor_dir = os.path.join(out_dir, "_vendor")
        os.makedirs(vendor_dir, exist_ok=True)
        dst = os.path.join(vendor_dir, "gsap.min.js")
        if os.path.abspath(src) != os.path.abspath(dst):
            needs_copy = (not os.path.exists(dst)) or (os.path.getsize(dst) != os.path.getsize(src))
            if needs_copy:
                shutil.copy2(src, dst)
        return '<script src="./_vendor/gsap.min.js"></script>'

    print("⚠️ [GSAP]: Yerel 'gsap.min.js' bulunamadı; CDN fallback kullanılıyor.")
    return f'<script src="{CDN_GSAP_FALLBACK}"></script>'


def _build_base_css(dims: tuple[int, int], style_tokens: dict[str, str] | None, pad_h: int = 120, pad_v: int = 80) -> str:
    """16:9 / 9:16 uyumlu ortak kutusuz (Zero-Box) açık tuval CSS başlangıcını döndürür."""
    w, h = dims
    is_vertical = h > w
    t = dict(DEFAULT_STYLE_TOKENS)
    if style_tokens:
        t.update(style_tokens)

    root_pad = "180px 140px 280px 72px" if is_vertical else f"{pad_v}px {pad_h}px"
    return f"""
    :root {{
      --bg: {t["bg"]};
      --ink: {t["ink"]};
      --accent: {t["accent"]};
      --accent2: {t["accent2"]};
      --danger: {t["danger"]};
      --highlight: {t["highlight"]};
      --muted: {t["muted"]};
      --blue: {t["blue"]};
      --font-display: {t["display_font"]};
      --font-sans: {t["body_font"]};
      --font-hand: {t["hand_font"]};
    }}
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{
      width: {w}px; height: {h}px; overflow: hidden;
      background-color: var(--bg);
      background-image: linear-gradient(to right, rgba(15,23,42,0.045) 1px, transparent 1px),
                        linear-gradient(to bottom, rgba(15,23,42,0.045) 1px, transparent 1px);
      background-size: 36px 36px;
      font-family: var(--font-sans); color: var(--ink);
    }}
    #root {{
      width: {w}px; height: {h}px; padding: {root_pad};
      display: flex; flex-direction: column; justify-content: center;
    }}"""


def _write_and_render(
    out_dir: str,
    out_html: str,
    out_mp4: str,
    dur: float,
    html_content: str,
    label: str,
    sid: str,
    extra: str = "",
) -> str:
    with open(out_html, "w", encoding="utf-8") as f:
        f.write(html_content)
    run_hyperframes_render(out_dir, out_html, out_mp4, dur)
    suffix = f", {extra}" if extra else ""
    print(f"{label} {sid}.mp4 ({dur:.2f}s{suffix})")
    return out_mp4


def run_hyperframes_render(out_dir: str, out_html: str, out_mp4: str, dur: float) -> subprocess.CompletedProcess[str]:
    """Platformdan bağımsız biçimde shell=True olmadan HyperFrames render çalıştırır."""
    npx_bin = shutil.which("npx")
    if not npx_bin:
        raise RuntimeError(
            "Node.js / 'npx' bulunamadı! Lütfen https://nodejs.org/ üzerinden LTS sürümünü kurun."
        )
    cmd = [npx_bin, "hyperframes", "render", out_dir, "-c", out_html, "-o", out_mp4, "-t", f"{dur:.2f}"]
    res = subprocess.run(cmd, check=False, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(
            f"HyperFrames render başarısız ({os.path.basename(out_html)}):\n"
            f"STDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}"
        )
    return res


def kelime_zamanlarini_coz(scene: dict[str, Any], kelimeler: list[dict[str, Any]], sahne_bas_sn: float) -> list[float]:
    """
    Sahnedeki zaman alanlarını veya 'vurgu_kelimeleri' dizisini kelimeler.json ile eşleştirerek
    sahne başlangıcına göre göreceli saniye dizisi (beats) döndürür.

    Öncelik sırası (belirsizliği önlemek için açık şema):
      1. 'beats_goreceli' -> doğrudan sahne-içi göreceli saniyeler
      2. 'zamanlar_mutlak' -> mutlak saniyeden sahne_bas_sn çıkarılır
      3. 'beats' -> sahne-içi göreceli saniyeler (çıkarma yapılmaz)
      4. 'zamanlar' -> geriye uyumlu mutlak zaman heuristiği
      5. 'vurgu_kelimeleri' -> Türkçe sınır-duyarlı kelime eşlemesi
    """
    dur = float(scene.get("duration", 5.0))
    sahne_son_sn = sahne_bas_sn + dur

    # 1. Açık sahne-içi göreceli zamanlar
    beats_goreceli = scene.get("beats_goreceli")
    if beats_goreceli:
        return [round(max(0.05, float(b)), 2) for b in beats_goreceli]

    # 2. Açık mutlak zamanlar
    zamanlar_mutlak = scene.get("zamanlar_mutlak")
    if zamanlar_mutlak:
        return [round(max(0.05, float(z) - sahne_bas_sn), 2) for z in zamanlar_mutlak]

    # 3. 'beats' alanı her zaman sahne-içi göreceli saniye kabul edilir
    beats_raw = scene.get("beats")
    if beats_raw:
        return [round(max(0.05, float(b)), 2) for b in beats_raw]

    # 4. Geriye uyumlu 'zamanlar' alanı
    zamanlar_legacy = scene.get("zamanlar")
    if zamanlar_legacy:
        return [
            round(max(0.05, (float(z) - sahne_bas_sn) if float(z) >= sahne_bas_sn else float(z)), 2)
            for z in zamanlar_legacy
        ]

    # 5. 'vurgu_kelimeleri' verilmişse ve kelimeler.json mevcutsa Türkçe sınır-duyarlı eşleştirme yap
    arananlar = [_tr_lower(k).strip(_PUNCT_STRIP) for k in scene.get("vurgu_kelimeleri", []) if str(k).strip()]
    if arananlar and kelimeler:
        bulunan: list[float] = []
        for w in kelimeler:
            bas = float(w.get("bas", -999.0))
            if sahne_bas_sn - 0.2 <= bas <= sahne_son_sn + 0.2:
                kelime_txt = str(w.get("k", ""))
                if any(_turkce_kelime_eslesir_mi(hedef, kelime_txt) for hedef in arananlar):
                    bulunan.append(round(max(0.05, bas - sahne_bas_sn), 2))
        if bulunan:
            mutlak = [round(sahne_bas_sn + b, 2) for b in bulunan]
            scene["beats_goreceli"] = list(bulunan)
            scene["zamanlar_mutlak"] = mutlak
            scene["zamanlar"] = list(mutlak)
            return bulunan

    # 6. Varsayılan: sahne süresine dengeli yayılmış 2 adım (kelimeler.json yoksa manifesti kilitleme)
    return [0.25, round(min(dur * 0.48, 2.2), 2)]


def render_stok_video(
    scene: dict[str, Any],
    out_dir: str,
    dims: tuple[int, int] = (1920, 1080),
) -> str:
    sid = str(scene["id"])
    dur = float(scene["duration"])
    w, h = dims
    is_vertical = h > w
    params = scene.get("params", {})
    query = str(params.get("query", "business office typing"))
    headline = str(params.get("headline", ""))
    out_mp4 = os.path.join(out_dir, f"{sid}.mp4")

    stok_dir = os.path.join(out_dir, "stok_medya", sid)
    os.makedirs(stok_dir, exist_ok=True)
    video_file = params.get("video_file")

    if not video_file or not os.path.exists(str(video_file)):
        cmd = [sys.executable, STOK_BUL, "--sorgu", query, "--tur", "video", "--hedef", stok_dir, "--sayi", "1"]
        stok_res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if stok_res.returncode != 0:
            print(f"⚠️ [{sid}] stok_bul.py uyarı/hata ({stok_res.returncode}): {stok_res.stderr.strip()}")
        found = sorted(os.path.join(stok_dir, f) for f in os.listdir(stok_dir) if f.endswith((".mp4", ".mov")))
        if found:
            video_file = found[-1]
        else:
            yedek_adaylar = [
                os.path.join(PROJ_ROOT, "varliklar", "ornek_arkaplan.mp4"),
                            ]
            for yedek in yedek_adaylar:
                if os.path.exists(yedek):
                    video_file = yedek
                    break

    if not video_file or not os.path.exists(str(video_file)):
        raise RuntimeError(f"Sahne {sid}: Stok video temin edilemedi!")

    vf_filters = [
        f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}",
        "fps=30",
        "format=yuv420p",
    ]

    if headline:
        safe_hl = escape_ffmpeg_drawtext(headline)
        font_esc = find_system_font()
        font_arg = f"fontfile='{font_esc}':" if font_esc else ""
        box_h = 300 if is_vertical else 260
        box_y = (h - 280 - box_h) if is_vertical else (h - box_h)
        font_sz = 58 if is_vertical else 72
        text_x = 72 if is_vertical else 120
        text_y = box_y + int(box_h * 0.34)
        vf_filters.append(f"drawbox=x=0:y={box_y}:w={w}:h={box_h}:color=black@0.70:t=fill")
        vf_filters.append(f"drawtext={font_arg}text='{safe_hl}':fontcolor=white:fontsize={font_sz}:x={text_x}:y={text_y}:bold=1")

    vf = ",".join(vf_filters)
    cmd = [
        "ffmpeg", "-y", "-stream_loop", "-1", "-i", str(video_file),
        "-vf", vf,
        "-c:v", "libx264", "-preset", "fast", "-crf", "18",
        "-t", f"{dur:.2f}",
        out_mp4,
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    print(f"🎬 [ÜRETİLDİ - STOK_VIDEO] {sid}.mp4 ({dur:.2f}s, {w}x{h})")
    return out_mp4


def render_arsiv_belgesi(
    scene: dict[str, Any],
    out_dir: str,
    dims: tuple[int, int] = (1920, 1080),
) -> str:
    sid = str(scene["id"])
    dur = float(scene["duration"])
    w, h = dims
    is_vertical = h > w
    params = scene.get("params", {})
    img_file = str(require_param(params, "image_file", sid, "ARSIV_BELGESI"))
    headline = str(params.get("headline", ""))
    out_mp4 = os.path.join(out_dir, f"{sid}.mp4")

    fps = 30
    total_frames = int(dur * fps)
    safe_hl = escape_ffmpeg_drawtext(headline)
    font_esc = find_system_font()
    font_arg = f"fontfile='{font_esc}':" if font_esc else ""
    vf_parts = [
        f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=#F4F6F9",
        f"zoompan=z='min(zoom+0.0008,1.15)':d={total_frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={w}x{h}:fps={fps}",
    ]
    if headline:
        box_h = 280 if is_vertical else 240
        box_y = (h - 280 - box_h) if is_vertical else (h - box_h)
        font_sz = 56 if is_vertical else 72
        text_x = 72 if is_vertical else 120
        text_y = box_y + int(box_h * 0.34)
        vf_parts.append(f"drawbox=x=0:y={box_y}:w={w}:h={box_h}:color=black@0.75:t=fill")
        vf_parts.append(f"drawtext={font_arg}text='{safe_hl}':fontcolor=white:fontsize={font_sz}:x={text_x}:y={text_y}:bold=1")
    vf = ",".join(vf_parts)

    cmd = [
        "ffmpeg", "-y", "-loop", "1", "-i", img_file,
        "-vf", vf,
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-t", f"{dur:.2f}",
        out_mp4,
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    print(f"📜 [ÜRETİLDİ - ARSİV_BELGESİ] {sid}.mp4 ({dur:.2f}s, {w}x{h})")
    return out_mp4


def render_canli_editor(
    scene: dict[str, Any],
    out_dir: str,
    beats: list[float],
    dims: tuple[int, int] = (1920, 1080),
    style_tokens: dict[str, str] | None = None,
) -> str:
    sid = str(scene["id"])
    dur = float(scene["duration"])
    w, h = dims
    is_vertical = h > w
    params = scene.get("params", {})
    old_text = esc(require_param(params, "old_text", sid, "CANLI_EDITOR"))
    new_text = esc(require_param(params, "new_text", sid, "CANLI_EDITOR"))
    out_html = os.path.join(out_dir, f"{sid}.html")
    out_mp4 = os.path.join(out_dir, f"{sid}.mp4")

    gsap_tag = prepare_local_gsap(out_dir)
    base_css = _build_base_css(dims, style_tokens, pad_h=140, pad_v=90)
    b0 = beats[0] if len(beats) > 0 else 0.3
    b1 = beats[1] if len(beats) > 1 else 1.2
    font_sz = 54 if is_vertical else 68

    html_content = f"""<!doctype html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width={w}, height={h}" />
  {gsap_tag}
  <style>{base_css}
    #root {{ align-items: center; }}
    .editor-canvas {{
      width: 100%; max-width: {"860px" if is_vertical else "1560px"};
      display: flex; flex-direction: column; gap: {"48px" if is_vertical else "56px"};
    }}
    .line-old {{
      color: var(--danger); padding: 12px 0 12px 36px; border-left: 10px solid var(--danger);
      text-decoration: line-through; font-size: {font_sz}px; font-weight: 800; line-height: 1.22;
    }}
    .line-new {{
      color: var(--accent); padding: 12px 0 12px 36px; border-left: 10px solid var(--accent);
      font-size: {font_sz}px; font-weight: 800; line-height: 1.22; opacity: 0; transform: translateY(24px);
    }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-width="{w}" data-height="{h}" data-fps="30">
    <div class="editor-canvas">
      <div class="line-old" id="oldLine">{old_text}</div>
      <div class="line-new" id="newLine">{new_text}</div>
    </div>
  </div>
  <script>
    window.__sceneBeats = {json.dumps(beats)};
    const tl = gsap.timeline({{ paused: true }});
    tl.to("#oldLine", {{ opacity: 0.45, duration: 0.45, ease: "power4.out" }}, {b0});
    tl.to("#newLine", {{ opacity: 1, y: 0, duration: 0.65, ease: "power4.out" }}, {b1});
    tl.to({{}}, {{ duration: 0.01 }}, {dur:.2f});
    window.__timelines = window.__timelines || {{}};
    window.__timelines["main"] = tl;
    tl.seek(0);
  </script>
</body>
</html>"""
    return _write_and_render(out_dir, out_html, out_mp4, dur, html_content, "💻 [ÜRETİLDİ - CANLI_EDITOR]", sid, f"{w}x{h}, adımlar: {beats}")


def render_finansal_grafik(
    scene: dict[str, Any],
    out_dir: str,
    beats: list[float],
    dims: tuple[int, int] = (1920, 1080),
    style_tokens: dict[str, str] | None = None,
) -> str:
    sid = str(scene["id"])
    dur = float(scene["duration"])
    w, h = dims
    is_vertical = h > w
    params = scene.get("params", {})
    metric_title = esc(require_param(params, "title", sid, "FINANSAL_GRAFIK"))
    target_val = esc(require_param(params, "target_number", sid, "FINANSAL_GRAFIK"))
    fill_ratio = max(0.05, min(1.0, float(params.get("fill_ratio", 0.85))))
    out_html = os.path.join(out_dir, f"{sid}.html")
    out_mp4 = os.path.join(out_dir, f"{sid}.mp4")

    gsap_tag = prepare_local_gsap(out_dir)
    base_css = _build_base_css(dims, style_tokens, pad_h=140, pad_v=90)
    b0 = beats[0] if len(beats) > 0 else 0.25
    b1 = beats[1] if len(beats) > 1 else 0.95

    html_content = f"""<!doctype html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width={w}, height={h}" />
  {gsap_tag}
  <style>{base_css}
    #root {{ align-items: center; }}
    .chart-canvas {{
      width: 100%; max-width: {"860px" if is_vertical else "1560px"};
      display: flex; flex-direction: column; gap: {"36px" if is_vertical else "44px"};
      border-left: 10px solid var(--ink); padding-left: {"36px" if is_vertical else "52px"};
    }}
    .title {{ font-size: {56 if is_vertical else 72}px; font-weight: 800; color: var(--ink); line-height: 1.15; }}
    .card-value {{ font-size: {140 if is_vertical else 196}px; font-weight: 900; color: var(--accent); line-height: 1.0; }}
    .chart-bar-wrap {{
      width: 100%; height: 28px; background: rgba(15, 23, 42, 0.12); overflow: hidden;
    }}
    .chart-bar-fill {{
      width: 100%; height: 100%; background: var(--accent);
      transform-origin: left center; transform: scaleX(0);
    }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-width="{w}" data-height="{h}" data-fps="30">
    <div class="chart-canvas">
      <div class="title">{metric_title}</div>
      <div class="card-value" id="targetVal">{target_val}</div>
      <div class="chart-bar-wrap"><div class="chart-bar-fill" id="barFill"></div></div>
    </div>
  </div>
  <script>
    window.__sceneBeats = {json.dumps(beats)};
    const tl = gsap.timeline({{ paused: true }});
    tl.from("#targetVal", {{ scale: 0.85, opacity: 0, duration: 0.55, ease: "power4.out" }}, {b0});
    tl.to("#barFill", {{ scaleX: {fill_ratio:.3f}, duration: 1.1, ease: "power4.out" }}, {b1});
    tl.to({{}}, {{ duration: 0.01 }}, {dur:.2f});
    window.__timelines = window.__timelines || {{}};
    window.__timelines["main"] = tl;
    tl.seek(0);
  </script>
</body>
</html>"""
    return _write_and_render(out_dir, out_html, out_mp4, dur, html_content, "📊 [ÜRETİLDİ - FINANSAL_GRAFIK]", sid, f"{w}x{h}, adımlar: {beats}")


ORTAK_KURUMSAL_HIBRIT_SVG = """
  <svg width="0" height="0" style="position:absolute">
    <defs>
      <pattern id="hatch-blue" width="12" height="12" patternTransform="rotate(45 0 0)" patternUnits="userSpaceOnUse">
        <line x1="0" y1="0" x2="0" y2="12" stroke="#2563EB" stroke-width="4.5" />
      </pattern>
      <pattern id="hatch-red" width="12" height="12" patternTransform="rotate(45 0 0)" patternUnits="userSpaceOnUse">
        <line x1="0" y1="0" x2="0" y2="12" stroke="#DC2626" stroke-width="4.5" />
      </pattern>
      <pattern id="hatch-green" width="12" height="12" patternTransform="rotate(45 0 0)" patternUnits="userSpaceOnUse">
        <line x1="0" y1="0" x2="0" y2="12" stroke="#065F46" stroke-width="4.5" />
      </pattern>
    </defs>
  </svg>
"""


def render_yirtik_kagit_kart(
    scene: dict[str, Any],
    out_dir: str,
    beats: list[float],
    dims: tuple[int, int] = (1920, 1080),
    style_tokens: dict[str, str] | None = None,
) -> str:
    """
    Zero-Box Açık Tuval — Kutusuz tipografik karşılaştırma sütunları (üst kılavuz + kalın mürekkep çizgi).
    """
    sid = str(scene["id"])
    dur = float(scene.get("duration", 5.0))
    w, h = dims
    is_vertical = h > w
    params = scene.get("params", {})
    badge = esc(params.get("badge", "VERİ ANALİZİ"))
    title = esc(require_param(params, "title", sid, "YIRTIK_KAGIT_KART"))
    cards = require_param(params, "cards", sid, "YIRTIK_KAGIT_KART")

    out_html = os.path.join(out_dir, f"{sid}.html")
    out_mp4 = os.path.join(out_dir, f"{sid}.mp4")
    gsap_tag = prepare_local_gsap(out_dir)
    base_css = _build_base_css(dims, style_tokens, pad_h=120, pad_v=80)
    b0 = beats[0] if len(beats) > 0 else 0.20
    b1 = beats[1] if len(beats) > 1 else 0.85

    cols_html = []
    for idx, c in enumerate(cards[:3]):
        cols_html.append(f"""
        <div class="metric-col" id="col{idx}">
          <div class="metric-big">{esc(c.get("value", ""))}</div>
          <div class="metric-label">{esc(c.get("label", ""))}</div>
          <div class="metric-note">{esc(c.get("note", ""))}</div>
        </div>""")

    html_content = f"""<!doctype html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width={w}, height={h}" />
  {gsap_tag}
  <style>{base_css}
    #root {{ gap: {"52px" if is_vertical else "64px"}; align-items: flex-start; }}
    .hdr-block {{
      border-left: 10px solid var(--ink); padding-left: 34px;
      display: flex; flex-direction: column; gap: 8px;
    }}
    .badge {{
      color: var(--accent2); font-size: 22px; font-weight: 800;
      letter-spacing: 1.5px; text-transform: uppercase;
    }}
    .main-title {{
      font-family: var(--font-display); font-size: {50 if is_vertical else 60}px;
      font-weight: 900; color: var(--ink); line-height: 1.08; text-transform: uppercase;
    }}
    .metrics-row {{
      width: 100%; display: flex;
      flex-direction: {"column" if is_vertical else "row"};
      gap: {"44px" if is_vertical else "64px"};
      align-items: flex-start;
    }}
    .metric-col {{
      flex: 1; border-top: 6px solid var(--ink); padding-top: 24px;
      display: flex; flex-direction: column; gap: 14px;
      {"width: 100%;" if is_vertical else ""}
    }}
    .metric-big {{
      font-family: var(--font-display); font-size: {84 if is_vertical else 108}px;
      font-weight: 900; color: var(--ink); line-height: 0.96;
    }}
    .metric-label {{
      font-family: var(--font-display); font-size: {30 if is_vertical else 34}px;
      font-weight: 800; color: var(--blue); letter-spacing: 0.5px;
    }}
    .metric-note {{
      font-family: var(--font-hand); font-size: {28 if is_vertical else 32}px; font-style: italic;
      font-weight: 700; color: var(--ink);
      border-bottom: 5px solid var(--highlight); padding-bottom: 4px; width: fit-content;
    }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-width="{w}" data-height="{h}" data-fps="30">
    <div class="hdr-block" id="hdr">
      <div class="badge">{badge}</div>
      <div class="main-title">{title}</div>
    </div>
    <div class="metrics-row">
      {"".join(cols_html)}
    </div>
  </div>
  <script>
    window.__sceneBeats = {json.dumps(beats)};
    const tl = gsap.timeline({{ paused: true }});
    tl.from("#hdr", {{ y: -24, opacity: 0, duration: 0.45, ease: "power4.out" }}, {b0});
    tl.from(".metric-col", {{ y: 36, opacity: 0, stagger: 0.18, duration: 0.55, ease: "power4.out" }}, {b1});
    tl.to({{}}, {{ duration: 0.01 }}, {dur:.2f});
    window.__timelines = window.__timelines || {{}};
    window.__timelines["main"] = tl;
    tl.seek(0);
  </script>
</body>
</html>"""
    return _write_and_render(out_dir, out_html, out_mp4, dur, html_content, "🗂️ [ÜRETİLDİ - YIRTIK_KAGIT_KART]", sid, f"{w}x{h}")


def render_eskiz_sutun_grafik(
    scene: dict[str, Any],
    out_dir: str,
    beats: list[float],
    dims: tuple[int, int] = (1920, 1080),
    style_tokens: dict[str, str] | None = None,
) -> str:
    """
    Zero-Box Açık Tuval — 45° Diyagonal Tarama Dolgulu Sütun Grafiği + El Çizimi Kırmızı Çember.
    """
    sid = str(scene["id"])
    dur = float(scene.get("duration", 6.0))
    w, h = dims
    is_vertical = h > w
    params = scene.get("params", {})
    badge = esc(params.get("badge", "VERİ DAĞILIMI"))
    title = esc(require_param(params, "title", sid, "ESKIZ_SUTUN_GRAFIK"))
    avg_label = esc(params.get("avg_label", ""))
    peak_title = esc(params.get("peak_title", ""))
    peak_sub = esc(params.get("peak_sub", ""))
    hand_note = esc(params.get("hand_note", ""))
    bars = require_param(params, "bars", sid, "ESKIZ_SUTUN_GRAFIK")
    side_cards = params.get("side_cards", [])

    out_html = os.path.join(out_dir, f"{sid}.html")
    out_mp4 = os.path.join(out_dir, f"{sid}.mp4")
    gsap_tag = prepare_local_gsap(out_dir)
    base_css = _build_base_css(dims, style_tokens, pad_h=110, pad_v=72)
    b0 = beats[0] if len(beats) > 0 else 0.25
    b1 = beats[1] if len(beats) > 1 else 1.10

    bars_html = []
    for b in bars:
        fill_url = "url(#hatch-red)" if b.get("highlight") else "url(#hatch-blue)"
        val_color = "color:var(--danger);" if b.get("highlight") else ""
        bar_h = max(32, min(380 if is_vertical else 420, int(b.get("h", 100))))
        bars_html.append(f"""
        <div class="bar-col">
          <div class="bar-val" style="{val_color}">{esc(b.get("val", ""))}</div>
          <svg class="bar-rect" height="{bar_h}"><rect width="100%" height="100%" fill="{fill_url}"/></svg>
          <div class="bar-label">{esc(b.get("label", ""))}</div>
        </div>""")

    side_html = []
    for sc in side_cards[:2]:
        side_html.append(f"""
        <div class="side-metric">
          <div class="stat-big">{esc(sc.get("value", ""))}</div>
          <div class="stat-label">{esc(sc.get("label", ""))}</div>
          <div class="stat-desc">{esc(sc.get("note", ""))}</div>
        </div>""")
    side_block = f'<div class="side-notes">{"".join(side_html)}</div>' if side_html else ""
    avg_block = f'<div class="avg-line"><div class="avg-title">{avg_label}</div></div>' if avg_label else ""

    html_content = f"""<!doctype html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width={w}, height={h}" />
  {gsap_tag}
  <style>{base_css}
    #root {{ gap: {"40px" if is_vertical else "48px"}; }}
    .hdr-block {{
      border-left: 10px solid var(--ink); padding-left: 32px;
      display: flex; flex-direction: column; gap: 6px;
    }}
    .badge-tag {{
      font-size: 20px; font-weight: 800; letter-spacing: 1.5px;
      color: var(--accent2); text-transform: uppercase;
    }}
    .main-title {{
      font-family: var(--font-display); font-size: {46 if is_vertical else 54}px;
      font-weight: 900; text-transform: uppercase; line-height: 1.08;
    }}
    .mid-section {{
      display: flex; flex-direction: {"column" if is_vertical else "row"};
      align-items: {"stretch" if is_vertical else "flex-end"};
      justify-content: space-between; gap: {"48px" if is_vertical else "56px"};
    }}
    .chart-area {{
      flex: 1.45; height: {460 if is_vertical else 500}px; position: relative;
      display: flex; align-items: flex-end; justify-content: space-around;
      padding: 0 20px 56px 20px; border-bottom: 5px solid var(--ink);
    }}
    .bar-col {{ display: flex; flex-direction: column; align-items: center; position: relative; width: {88 if is_vertical else 110}px; }}
    .bar-val {{ font-family: var(--font-display); font-size: {28 if is_vertical else 32}px; font-weight: 900; margin-bottom: 8px; }}
    .bar-rect {{ width: {72 if is_vertical else 92}px; border: 4px solid var(--ink); border-bottom: none; }}
    .bar-label {{ position: absolute; bottom: -46px; font-family: var(--font-display); font-size: {22 if is_vertical else 24}px; font-weight: 800; white-space: nowrap; }}
    .avg-line {{ position: absolute; left: 56%; bottom: 0; height: {390 if is_vertical else 430}px; border-left: 4px dashed var(--ink); }}
    .avg-title {{
      position: absolute; top: -44px; left: -110px; font-family: var(--font-display);
      font-size: 26px; font-weight: 800; color: var(--ink);
      border-bottom: 5px solid var(--highlight); padding: 2px 10px; white-space: nowrap;
    }}
    .hand-circle {{ position: absolute; left: 100px; bottom: -20px; width: 160px; height: 440px; pointer-events: none; }}
    .peak-callout {{ position: absolute; left: {"230px" if is_vertical else "290px"}; top: 64px; display: flex; flex-direction: column; }}
    .peak-tag {{ font-family: var(--font-display); font-size: {36 if is_vertical else 44}px; font-weight: 900; color: var(--danger); }}
    .peak-sub {{ font-family: var(--font-display); font-size: {28 if is_vertical else 34}px; font-weight: 800; }}
    .hand-note {{
      position: absolute; right: 20px; top: 180px;
      font-family: var(--font-hand); font-style: italic; font-size: 34px; font-weight: 700; color: var(--danger);
    }}
    .side-notes {{
      flex: 0.75; display: flex;
      flex-direction: {"row" if is_vertical else "column"}; gap: 32px;
    }}
    .side-metric {{
      flex: 1; border-left: 6px solid var(--blue); padding-left: 24px;
      display: flex; flex-direction: column; gap: 6px;
    }}
    .stat-big {{ font-family: var(--font-display); font-size: {60 if is_vertical else 76}px; font-weight: 900; line-height: 0.95; }}
    .stat-label {{ font-family: var(--font-display); font-size: 28px; font-weight: 800; color: var(--blue); }}
    .stat-desc {{
      font-family: var(--font-hand); font-style: italic; font-size: 28px; font-weight: 700;
      border-bottom: 4px solid var(--highlight); color: var(--ink); padding-bottom: 2px; width: fit-content;
    }}
  </style>
</head>
<body>
  {ORTAK_KURUMSAL_HIBRIT_SVG}
  <div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-width="{w}" data-height="{h}" data-fps="30">
    <div class="hdr-block">
      <div class="badge-tag">{badge}</div>
      <div class="main-title">{title}</div>
    </div>
    <div class="mid-section">
      <div class="chart-area">
        {"".join(bars_html)}
        {avg_block}
        <svg class="hand-circle" id="handCircle" viewBox="0 0 170 500" fill="none">
          <path d="M85 10 C135 12, 158 110, 155 255 C152 405, 128 488, 82 490 C35 492, 12 400, 15 250 C18 95, 42 15, 92 14"
                stroke="#DC2626" stroke-width="5" stroke-linecap="round" stroke-dasharray="6 2"/>
        </svg>
        <div class="peak-callout" id="peakCallout">
          <div class="peak-tag">{peak_title}</div>
          <div class="peak-sub">{peak_sub}</div>
        </div>
        <div class="hand-note">{hand_note}</div>
      </div>
      {side_block}
    </div>
  </div>
  <script>
    window.__sceneBeats = {json.dumps(beats)};
    const tl = gsap.timeline({{ paused: true }});
    tl.from(".bar-col", {{ y: 30, opacity: 0, stagger: 0.06, duration: 0.45, ease: "power4.out" }}, {b0});
    tl.from("#handCircle, #peakCallout", {{ scale: 0.88, opacity: 0, duration: 0.45, ease: "power4.out" }}, {b1});
    tl.to({{}}, {{ duration: 0.01 }}, {dur:.2f});
    window.__timelines = window.__timelines || {{}};
    window.__timelines["main"] = tl;
    tl.seek(0);
  </script>
</body>
</html>"""
    return _write_and_render(out_dir, out_html, out_mp4, dur, html_content, "📈 [ÜRETİLDİ - ESKIZ_SUTUN_GRAFIK]", sid, f"{w}x{h}")


def render_ikon_insan_orani(
    scene: dict[str, Any],
    out_dir: str,
    beats: list[float],
    dims: tuple[int, int] = (1920, 1080),
    style_tokens: dict[str, str] | None = None,
) -> str:
    """
    Zero-Box Açık Tuval — İnsan Piktogram Dizilimi (Isotype Grid) + Kutusuz Büyük Oran Vurgusu.
    """
    sid = str(scene["id"])
    dur = float(scene.get("duration", 5.0))
    w, h = dims
    is_vertical = h > w
    params = scene.get("params", {})
    badge = esc(params.get("badge", "ORAN ANALİZİ"))
    title = esc(require_param(params, "title", sid, "IKON_INSAN_ORANI"))
    total_icons = int(params.get("total_icons", 20))
    highlight_icons = int(params.get("highlight_icons", 0))
    big_stat = esc(require_param(params, "big_stat", sid, "IKON_INSAN_ORANI"))
    sub_note = esc(params.get("sub_note", ""))

    out_html = os.path.join(out_dir, f"{sid}.html")
    out_mp4 = os.path.join(out_dir, f"{sid}.mp4")
    gsap_tag = prepare_local_gsap(out_dir)
    base_css = _build_base_css(dims, style_tokens, pad_h=120, pad_v=80)
    b0 = beats[0] if len(beats) > 0 else 0.25
    b1 = beats[1] if len(beats) > 1 else 0.90

    icons_html = []
    for i in range(total_icons):
        f = "url(#hatch-red)" if i < highlight_icons else "url(#hatch-blue)"
        icons_html.append(f"""
        <svg class="person-svg" viewBox="0 0 44 64">
          <circle cx="22" cy="14" r="10" fill="{f}" stroke="#0F172A" stroke-width="3.5"/>
          <path d="M4 58 C4 38, 40 38, 40 58 Z" fill="{f}" stroke="#0F172A" stroke-width="3.5" stroke-linejoin="round"/>
        </svg>""")

    cols_count = 5 if is_vertical else 10
    html_content = f"""<!doctype html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width={w}, height={h}" />
  {gsap_tag}
  <style>{base_css}
    #root {{
      flex-direction: {"column" if is_vertical else "row"};
      align-items: center; gap: {"56px" if is_vertical else "72px"};
    }}
    .isotype-stage {{ flex: 1.25; width: 100%; }}
    .stage-title {{
      font-family: var(--font-display); font-size: {40 if is_vertical else 46}px;
      font-weight: 900; color: var(--ink); margin-bottom: 28px;
    }}
    .grid-icons {{
      display: grid; grid-template-columns: repeat({cols_count}, 1fr);
      gap: 24px 16px;
    }}
    .person-svg {{ width: 56px; height: 80px; }}
    .stat-stage {{
      flex: 0.85; width: 100%;
      border-left: {"none" if is_vertical else "10px solid var(--ink)"};
      border-top: {"8px solid var(--ink)" if is_vertical else "none"};
      padding: {"32px 0 0 0" if is_vertical else "12px 0 12px 48px"};
      display: flex; flex-direction: column; gap: 18px;
    }}
    .badge {{
      color: var(--accent2); font-size: 22px; font-weight: 800;
      letter-spacing: 1.5px; text-transform: uppercase;
    }}
    .big-stat {{
      font-family: var(--font-display); font-size: {88 if is_vertical else 104}px;
      font-weight: 900; color: var(--danger); line-height: 1;
    }}
    .hand-note {{
      font-family: var(--font-hand); font-style: italic; font-size: {32 if is_vertical else 38}px;
      font-weight: 700; color: var(--ink);
      border-bottom: 5px solid var(--highlight); padding-bottom: 4px; width: fit-content;
    }}
  </style>
</head>
<body>
  {ORTAK_KURUMSAL_HIBRIT_SVG}
  <div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-width="{w}" data-height="{h}" data-fps="30">
    <div class="isotype-stage">
      <div class="stage-title">{title}</div>
      <div class="grid-icons">
        {"".join(icons_html)}
      </div>
    </div>
    <div class="stat-stage" id="statStage">
      <div class="badge">{badge}</div>
      <div class="big-stat">{big_stat}</div>
      <div class="hand-note">{sub_note}</div>
    </div>
  </div>
  <script>
    window.__sceneBeats = {json.dumps(beats)};
    const tl = gsap.timeline({{ paused: true }});
    tl.from(".person-svg", {{ scale: 0.6, opacity: 0, stagger: 0.02, duration: 0.35, ease: "power4.out" }}, {b0});
    tl.from("#statStage", {{ x: 40, opacity: 0, duration: 0.55, ease: "power4.out" }}, {b1});
    tl.to({{}}, {{ duration: 0.01 }}, {dur:.2f});
    window.__timelines = window.__timelines || {{}};
    window.__timelines["main"] = tl;
    tl.seek(0);
  </script>
</body>
</html>"""
    return _write_and_render(out_dir, out_html, out_mp4, dur, html_content, "👥 [ÜRETİLDİ - IKON_INSAN_ORANI]", sid, f"{w}x{h}")


def render_basamak_merdiven(
    scene: dict[str, Any],
    out_dir: str,
    beats: list[float],
    dims: tuple[int, int] = (1920, 1080),
    style_tokens: dict[str, str] | None = None,
) -> str:
    """
    Zero-Box Açık Tuval — Aşamalı Basamak / Baraj Merdiveni + Kırılma Noktası.
    """
    sid = str(scene["id"])
    dur = float(scene.get("duration", 5.5))
    w, h = dims
    is_vertical = h > w
    params = scene.get("params", {})
    badge = esc(params.get("badge", "AŞAMALI SÜREÇ"))
    title = esc(require_param(params, "title", sid, "BASAMAK_MERDIVEN"))
    steps = require_param(params, "steps", sid, "BASAMAK_MERDIVEN")
    warning_text = esc(params.get("warning_text", ""))

    out_html = os.path.join(out_dir, f"{sid}.html")
    out_mp4 = os.path.join(out_dir, f"{sid}.mp4")
    gsap_tag = prepare_local_gsap(out_dir)
    base_css = _build_base_css(dims, style_tokens, pad_h=120, pad_v=80)
    b0 = beats[0] if len(beats) > 0 else 0.25
    b1 = beats[1] if len(beats) > 1 else 0.95

    steps_html = []
    for i, st in enumerate(steps):
        st_str = str(st)
        is_baraj = "BARAJ" in st_str.upper()
        hl_style = "border-bottom: 5px solid var(--highlight);" if is_baraj else ""
        if is_vertical:
            indent = i * 48
            steps_html.append(f"""
            <div class="stair-step-v" style="margin-left:{indent}px;">
              <div class="step-label" style="{hl_style}">{esc(st_str)}</div>
              <div class="step-bar"></div>
            </div>""")
        else:
            bottom_px = i * 58
            left_px = i * 195
            steps_html.append(f"""
            <div class="stair-step" style="left:{left_px}px; bottom:{bottom_px}px;">
              <div class="step-label" style="{hl_style}">{esc(st_str)}</div>
              <div class="step-horiz"></div>
              <div class="step-vert"></div>
            </div>""")

    warn_html = f'<div class="warn-callout" id="warnBox">{warning_text}</div>' if warning_text else ""

    html_content = f"""<!doctype html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width={w}, height={h}" />
  {gsap_tag}
  <style>{base_css}
    #root {{ gap: 48px; align-items: flex-start; }}
    .hdr-block {{
      border-left: 10px solid var(--ink); padding-left: 32px;
      display: flex; flex-direction: column; gap: 6px;
    }}
    .badge {{
      color: var(--accent2); font-size: 20px; font-weight: 800;
      letter-spacing: 1.5px; text-transform: uppercase;
    }}
    .main-title {{
      font-family: var(--font-display); font-size: {46 if is_vertical else 54}px;
      font-weight: 900; line-height: 1.08;
    }}
    .stairs-stage {{
      position: relative; width: {"100%" if is_vertical else "1520px"};
      {"display:flex; flex-direction:column; gap:36px;" if is_vertical else "height: 480px; margin: 0 auto;"}
    }}
    .stair-step {{ position: absolute; width: 200px; height: 62px; }}
    .stair-step-v {{ width: 100%; max-width: 680px; }}
    .step-bar {{ width: 100%; height: 6px; background: var(--ink); margin-top: 8px; }}
    .step-label {{
      font-family: var(--font-display); font-size: {30 if is_vertical else 28}px;
      font-weight: 800; margin-bottom: 8px; white-space: nowrap; width: fit-content;
    }}
    .step-horiz {{ width: 200px; height: 6px; background: var(--ink); }}
    .step-vert {{ width: 6px; height: 62px; background: var(--ink); }}
    .warn-callout {{
      {"margin-top: 16px;" if is_vertical else "position: absolute; left: 740px; bottom: 130px;"}
      font-family: var(--font-hand); font-style: italic; font-size: {38 if is_vertical else 44}px;
      font-weight: 700; color: var(--danger);
      border-left: 6px solid var(--danger); padding-left: 20px;
    }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-width="{w}" data-height="{h}" data-fps="30">
    <div class="hdr-block">
      <div class="badge">{badge}</div>
      <div class="main-title">{title}</div>
    </div>
    <div class="stairs-stage">
      {"".join(steps_html)}
      {warn_html}
    </div>
  </div>
  <script>
    window.__sceneBeats = {json.dumps(beats)};
    const tl = gsap.timeline({{ paused: true }});
    tl.from(".stair-step, .stair-step-v", {{ y: 25, opacity: 0, stagger: 0.08, duration: 0.4, ease: "power4.out" }}, {b0});
    {"tl.from('#warnBox', { scale: 0.9, opacity: 0, duration: 0.5, ease: 'power4.out' }, " + str(b1) + ");" if warning_text else ""}
    tl.to({{}}, {{ duration: 0.01 }}, {dur:.2f});
    window.__timelines = window.__timelines || {{}};
    window.__timelines["main"] = tl;
    tl.seek(0);
  </script>
</body>
</html>"""
    return _write_and_render(out_dir, out_html, out_mp4, dur, html_content, "🪜 [ÜRETİLDİ - BASAMAK_MERDIVEN]", sid, f"{w}x{h}")


def render_nedensellik_koprusu(
    scene: dict[str, Any],
    out_dir: str,
    beats: list[float],
    dims: tuple[int, int] = (1920, 1080),
    style_tokens: dict[str, str] | None = None,
) -> str:
    """
    Zero-Box Açık Tuval — İki Tipografik Kavram Arası Kavisli El Çizimi Ok + Alt Adım Doğrusu.
    """
    sid = str(scene["id"])
    dur = float(scene.get("duration", 5.0))
    w, h = dims
    is_vertical = h > w
    params = scene.get("params", {})
    left_title = esc(require_param(params, "left_title", sid, "NEDENSELLIK_KOPRUSU"))
    left_sub = esc(params.get("left_sub", ""))
    right_title = esc(require_param(params, "right_title", sid, "NEDENSELLIK_KOPRUSU"))
    right_sub = esc(params.get("right_sub", ""))
    bridge_question = esc(params.get("bridge_question", "? NEDENSEL İLİŞKİ"))

    out_html = os.path.join(out_dir, f"{sid}.html")
    out_mp4 = os.path.join(out_dir, f"{sid}.mp4")
    gsap_tag = prepare_local_gsap(out_dir)
    base_css = _build_base_css(dims, style_tokens, pad_h=120, pad_v=90)
    b0 = beats[0] if len(beats) > 0 else 0.25
    b1 = beats[1] if len(beats) > 1 else 0.90

    step_count = 6 if is_vertical else 12
    nodes_html = []
    for i in range(1, step_count + 1):
        act = "active" if i in (2, 4, 6) or (not is_vertical and i in (3, 7, 10)) else ""
        nodes_html.append(f"""
        <div class="step-node">
          <div class="node-circle {act}"></div>
          <div class="node-num">{i}. ADIM</div>
        </div>""")

    arrow_svg = (
        """<svg width="80" height="160" viewBox="0 0 80 160" fill="none">
          <path d="M40 12 C62 55, 62 105, 40 146" stroke="#0F172A" stroke-width="5" stroke-linecap="round"/>
          <path d="M24 128 L40 148 L56 128" stroke="#0F172A" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>"""
        if is_vertical
        else """<svg width="340" height="80" viewBox="0 0 340 80" fill="none">
          <path d="M12 60 C110 10, 230 10, 325 55" stroke="#0F172A" stroke-width="5" stroke-linecap="round"/>
          <path d="M302 36 L328 56 L298 68" stroke="#0F172A" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>"""
    )

    html_content = f"""<!doctype html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width={w}, height={h}" />
  {gsap_tag}
  <style>{base_css}
    #root {{ gap: {"56px" if is_vertical else "90px"}; }}
    .bridge-row {{
      display: flex; flex-direction: {"column" if is_vertical else "row"};
      align-items: center; justify-content: space-between; gap: {"32px" if is_vertical else "40px"};
    }}
    .concept-anchor {{
      flex: 1; width: 100%; border-left: 10px solid var(--ink); padding: 12px 0 12px 34px;
      display: flex; flex-direction: column; gap: 14px;
    }}
    .concept-anchor.right {{ border-left-color: var(--blue); }}
    .k-title {{ font-family: var(--font-display); font-size: {48 if is_vertical else 58}px; font-weight: 900; line-height: 1.05; }}
    .k-sub {{
      font-family: var(--font-hand); font-style: italic; font-size: {30 if is_vertical else 34}px;
      font-weight: 700; color: var(--ink);
      border-bottom: 5px solid var(--highlight); padding-bottom: 4px; width: fit-content;
    }}
    .arrow-center {{
      display: flex; flex-direction: column; align-items: center; gap: 12px;
      width: {"100%" if is_vertical else "360px"};
    }}
    .q-badge {{
      font-family: var(--font-display); font-size: {32 if is_vertical else 36}px;
      font-weight: 900; color: var(--danger); letter-spacing: 0.8px; text-align: center;
    }}
    .step-track {{
      display: flex; align-items: center; width: 100%; position: relative; justify-content: space-between;
    }}
    .step-line {{
      position: absolute; left: 0; right: 0; top: 15px; height: 4px; background: var(--ink); z-index: 1;
    }}
    .step-node {{ position: relative; z-index: 2; display: flex; flex-direction: column; align-items: center; gap: 10px; }}
    .node-circle {{ width: 32px; height: 32px; border-radius: 50%; border: 4px solid var(--ink); background: var(--bg); }}
    .node-circle.active {{ background: var(--highlight); transform: scale(1.25); }}
    .node-num {{ font-family: var(--font-display); font-size: 20px; font-weight: 800; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-width="{w}" data-height="{h}" data-fps="30">
    <div class="bridge-row">
      <div class="concept-anchor left" id="leftK">
        <div class="k-title">{left_title}</div>
        <div class="k-sub">{left_sub}</div>
      </div>
      <div class="arrow-center" id="midArrow">
        <div class="q-badge">{bridge_question}</div>
        {arrow_svg}
      </div>
      <div class="concept-anchor right" id="rightK">
        <div class="k-title" style="color:var(--blue);">{right_title}</div>
        <div class="k-sub">{right_sub}</div>
      </div>
    </div>
    <div class="step-track">
      <div class="step-line"></div>
      {"".join(nodes_html)}
    </div>
  </div>
  <script>
    window.__sceneBeats = {json.dumps(beats)};
    const tl = gsap.timeline({{ paused: true }});
    tl.from("#leftK", {{ x: -40, opacity: 0, duration: 0.45, ease: "power4.out" }}, {b0});
    tl.from("#midArrow, #rightK", {{ x: 35, opacity: 0, stagger: 0.15, duration: 0.5, ease: "power4.out" }}, {b1});
    tl.to({{}}, {{ duration: 0.01 }}, {dur:.2f});
    window.__timelines = window.__timelines || {{}};
    window.__timelines["main"] = tl;
    tl.seek(0);
  </script>
</body>
</html>"""
    return _write_and_render(out_dir, out_html, out_mp4, dur, html_content, "🔗 [ÜRETİLDİ - NEDENSELLIK_KOPRUSU]", sid, f"{w}x{h}")


def render_g1_dev_yazi(
    scene: dict[str, Any],
    out_dir: str,
    beats: list[float],
    dims: tuple[int, int] = (1920, 1080),
    style_tokens: dict[str, str] | None = None,
) -> str:
    """
    Zero-Box Editoryal Dev Tipografi — Kutusuz açık mikro-grid tuval üzerinde dev başlık ve alt vurgu.
    """
    sid = str(scene["id"])
    dur = float(scene.get("duration", 5.0))
    w, h = dims
    is_vertical = h > w
    params = scene.get("params", {})
    title = esc(require_param(params, "title", sid, "G1_DEV_YAZI"))
    subtitle = esc(params.get("subtitle", ""))
    kicker = esc(params.get("kicker", ""))

    out_html = os.path.join(out_dir, f"{sid}.html")
    out_mp4 = os.path.join(out_dir, f"{sid}.mp4")
    gsap_tag = prepare_local_gsap(out_dir)
    base_css = _build_base_css(dims, style_tokens, pad_h=150, pad_v=90)
    b0 = beats[0] if len(beats) > 0 else 0.20
    b1 = beats[1] if len(beats) > 1 else 0.90

    kicker_html = f'<div class="kicker" id="kickerEl">{kicker}</div>' if kicker else ""
    sub_html = f'<div class="sub-line" id="subEl">{subtitle}</div>' if subtitle else ""

    html_content = f"""<!doctype html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width={w}, height={h}" />
  {gsap_tag}
  <style>{base_css}
    #root {{ align-items: center; }}
    .type-stage {{
      width: 100%; border-left: 12px solid var(--accent2); padding-left: {"36px" if is_vertical else "56px"};
      display: flex; flex-direction: column; gap: 28px;
    }}
    .kicker {{
      font-size: {22 if is_vertical else 26}px; font-weight: 800; letter-spacing: 2px;
      text-transform: uppercase; color: var(--accent);
    }}
    .main-head {{
      font-family: var(--font-display); font-size: {72 if is_vertical else 92}px;
      font-weight: 900; line-height: 1.08; color: var(--ink); letter-spacing: -0.02em;
    }}
    .sub-line {{
      font-size: {34 if is_vertical else 42}px; font-weight: 700; color: var(--accent2); line-height: 1.3;
    }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-width="{w}" data-height="{h}" data-fps="30">
    <div class="type-stage">
      {kicker_html}
      <div class="main-head" id="headEl">{title}</div>
      {sub_html}
    </div>
  </div>
  <script>
    window.__sceneBeats = {json.dumps(beats)};
    const tl = gsap.timeline({{ paused: true }});
    tl.from("#headEl", {{ y: 28, opacity: 0, duration: 0.55, ease: "power4.out" }}, {b0});
    {"tl.from('#subEl', { y: 20, opacity: 0, duration: 0.45, ease: 'power4.out' }, " + str(b1) + ");" if subtitle else ""}
    tl.to({{}}, {{ duration: 0.01 }}, {dur:.2f});
    window.__timelines = window.__timelines || {{}};
    window.__timelines["main"] = tl;
    tl.seek(0);
  </script>
</body>
</html>"""
    return _write_and_render(out_dir, out_html, out_mp4, dur, html_content, "✒️ [ÜRETİLDİ - G1_DEV_YAZI]", sid, f"{w}x{h}")


def main() -> None:
    if len(sys.argv) < 2:
        print("Kullanım: python sahne_ureticisi.py <proje_dizini_veya_manifest.json>")
        sys.exit(1)

    target = sys.argv[1]
    if os.path.isdir(target):
        manifest_path = os.path.join(target, "visual_manifest.json")
        out_dir = target
    else:
        manifest_path = target
        out_dir = os.path.dirname(target)

    with open(manifest_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    style_tokens = load_style_tokens(out_dir, data)

    # Kelimeler.json varsa oku ve sahne adımlarını (beats/zamanlar) konuşma kelimelerine kilitle
    kelimeler_yol = os.path.join(out_dir, "kelimeler.json")
    kelimeler: list[dict[str, Any]] = []
    if os.path.exists(kelimeler_yol):
        with open(kelimeler_yol, "r", encoding="utf-8") as kf:
            kelimeler = json.load(kf)
        print(f"🔗 [KELİME KİLİDİ AKTİF]: {len(kelimeler)} kelimelik zaman tablosu sahnelere bağlanıyor...")

    scenes = data.get("scenes", [])
    cur_t = 0.0
    for s in scenes:
        dur = float(s.get("duration", 5.0))
        bas_t = float(s.get("start_time", cur_t))
        s["start_time"] = round(bas_t, 2)
        kelime_zamanlarini_coz(s, kelimeler, bas_t)
        cur_t = bas_t + dur

    # Güncellenmiş zaman/beats verisini manifest'e geri yaz
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    # 1. Ön Linter Denetimini Çalıştır (Kutu & küçük punto yasağı kapısı)
    check_res = subprocess.run([sys.executable, SAHNE_DENETLE, manifest_path], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check_res.returncode != 0:
        print(check_res.stdout)
        print("❌ [BLOKAJ]: Denetim kapısı geçilemedi! Üretim durduruldu.")
        sys.exit(1)

    print(f"🚀 [FABRİKA BAŞLADI]: Toplam {len(scenes)} sahne özel motorlarla üretiliyor...")

    for s in scenes:
        arch = s.get("archetype")
        sid = s.get("id")
        bas_t = float(s.get("start_time", 0.0))
        beats = kelime_zamanlarini_coz(s, kelimeler, bas_t)
        dims = resolve_dimensions(data, s)

        if arch in ["AVATAR_INTRO", "OUTRO"]:
            print(f"⏩ [{arch}] {sid} atlandı (Konuşmacı sahnesi).")
            continue
        elif arch == "STOK_VIDEO":
            render_stok_video(s, out_dir, dims=dims)
        elif arch == "ARSIV_BELGESI":
            render_arsiv_belgesi(s, out_dir, dims=dims)
        elif arch == "CANLI_EDITOR":
            render_canli_editor(s, out_dir, beats, dims=dims, style_tokens=style_tokens)
        elif arch == "FINANSAL_GRAFIK":
            render_finansal_grafik(s, out_dir, beats, dims=dims, style_tokens=style_tokens)
        elif arch == "YIRTIK_KAGIT_KART":
            render_yirtik_kagit_kart(s, out_dir, beats, dims=dims, style_tokens=style_tokens)
        elif arch == "ESKIZ_SUTUN_GRAFIK":
            render_eskiz_sutun_grafik(s, out_dir, beats, dims=dims, style_tokens=style_tokens)
        elif arch == "IKON_INSAN_ORANI":
            render_ikon_insan_orani(s, out_dir, beats, dims=dims, style_tokens=style_tokens)
        elif arch == "BASAMAK_MERDIVEN":
            render_basamak_merdiven(s, out_dir, beats, dims=dims, style_tokens=style_tokens)
        elif arch == "NEDENSELLIK_KOPRUSU":
            render_nedensellik_koprusu(s, out_dir, beats, dims=dims, style_tokens=style_tokens)
        elif arch == "G1_DEV_YAZI":
            render_g1_dev_yazi(s, out_dir, beats, dims=dims, style_tokens=style_tokens)
        else:
            print(f"⚠️ [{arch}] {sid}: Özel HTML/GSAP sahnesi denetleniyor...")

    # 2. Otomatik Kareye Kilitli SFX Üretimi
    sfx_cikti = os.path.join(out_dir, "sfx_auto.wav")
    subprocess.run([sys.executable, SFX_URET, "--manifest", manifest_path, sfx_cikti], check=True)

    # 3. Son Render Çıktısı & Merkezleme Denetimi (Eksik MP4 dahil)
    son_denetim = subprocess.run([sys.executable, SAHNE_DENETLE, manifest_path, "--render-sonrasi"])
    if son_denetim.returncode != 0:
        sys.exit(1)

    print("🏁 [TÜM SAHNELER, OTOMATİK SFX VE SON DENETİM BAŞARIYLA TAMAMLANDI]")


if __name__ == "__main__":
    main()
