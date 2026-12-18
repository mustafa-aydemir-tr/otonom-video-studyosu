#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
Otonom Video Stüdyosu — Deterministik Sahne Üreticisi & Kelime-Kilitli GSAP Fabrikası (Multi-Engine Factory v2)
Dosya: araclar\motor\sahne_ureticisi.py

GÖREVİ:
1. 'visual_manifest.json' dosyasındaki her sahneye atanmış olan ÖZEL MOTORU (STOK_VIDEO, CANLI_EDITOR,
   CHATGPT_EXCHANGE, FINANSAL_GRAFIK, ARSIV_BELGESI, SEMATIK_CIZIM, BOOK_FLIP) çalıştırmak.
2. Kelime Zamanlarına Kilitli Animasyon Adımları (Beats / Zamanlar Köprüsü):
   - Proje klasöründe 'kelimeler.json' (ses_analiz.py çıktısı) varsa, sahnede belirtilen 'vurgu_kelimeleri'
     veya 'zamanlar' dizisini milisaniyelik konuşma anlarına kilitler ve GSAP timeline'ına enjekte eder.
3. Otomatik Kareye Kilitli SFX ve Kontak Sayfası Üretimi:
   - Tüm sahneler render edildikten sonra otomatik olarak 'sfx_uret.py --manifest' çalıştırarak çakışmasız
     'sfx_auto.wav' dosyasını üretir ve 'sahne_denetle.py' ile '_onizleme_sayfasi.png' kontak sayfasını mühürler.
"""

import os
import sys
import html
import json
import platform
import subprocess
import shutil

if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

PROJ_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ARACLAR = os.path.join(PROJ_ROOT, "araclar")
STOK_BUL = os.path.join(ARACLAR, "stok", "stok_bul.py")
GECIS_YAP = os.path.join(ARACLAR, "gecisler", "gecis_yap.py")
SFX_URET = os.path.join(ARACLAR, "sfx", "sfx_uret.py")
SAHNE_DENETLE = os.path.join(ARACLAR, "denetim", "sahne_denetle.py")


def esc(val):
    """HTML metin interpolasyonları için güvenli kaçış uygular."""
    return html.escape(str(val if val is not None else ""), quote=True)


def require_param(params, key, sid, arch):
    """Zorunlu sahne parametresi yoksa uydurma varsayılan basmak yerine hata fırlatır."""
    val = params.get(key)
    if val is None or val == "" or (isinstance(val, (list, dict)) and not val):
        raise ValueError(
            f"Sahne {sid} ({arch}): '{key}' parametresi zorunludur (uydurma varsayılan veri basılamaz)."
        )
    return val


def find_system_font():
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


def escape_ffmpeg_drawtext(text):
    """FFmpeg drawtext filtresi için özel karakterleri güvenli biçimde kaçışlar."""
    s = str(text or "")
    s = s.replace("\\", "\\\\")
    s = s.replace("'", "\\'")
    s = s.replace(":", "\\:")
    s = s.replace("%", "\\%")
    s = s.replace(",", "\\,")
    s = s.replace(";", "\\;")
    return s


def run_hyperframes_render(out_dir, out_html, out_mp4, dur):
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


def kelime_zamanlarini_coz(scene, kelimeler, sahne_bas_sn):
    """
    Sahnedeki 'zamanlar' (beats) veya 'vurgu_kelimeleri' alanlarını kelimeler.json ile eşleştirerek
    sahne başlangıcına göre göreceli saniye dizisi (beats) döndürür.
    """
    dur = float(scene.get("duration", 5.0))
    sahne_son_sn = sahne_bas_sn + dur

    # 1. Doğrudan sayısal 'zamanlar' veya 'beats' verilmişse
    verilen = scene.get("zamanlar") or scene.get("beats") or []
    if verilen:
        goreceli = [round(max(0.05, (z - sahne_bas_sn) if z >= sahne_bas_sn else z), 2) for z in verilen]
        return goreceli

    # 2. 'vurgu_kelimeleri' verilmişse ve kelimeler.json mevcutsa konuşmadan bul
    arananlar = [k.lower() for k in scene.get("vurgu_kelimeleri", [])]
    if arananlar and kelimeler:
        bulunan = []
        for w in kelimeler:
            if sahne_bas_sn - 0.2 <= w["bas"] <= sahne_son_sn + 0.2:
                temiz_w = w["k"].lower().strip(".,!?;:'\"()")
                if any(a in temiz_w for a in arananlar):
                    bulunan.append(round(max(0.05, w["bas"] - sahne_bas_sn), 2))
        if bulunan:
            scene["zamanlar"] = [round(sahne_bas_sn + b, 2) for b in bulunan]
            return bulunan

    # 3. Varsayılan: sahne süresine dengeli yayılmış 2 adım (kelimeler.json yoksa manifesti kilitleme)
    varsayilan = [0.25, round(min(dur * 0.48, 2.2), 2)]
    return varsayilan


def render_stok_video(scene, out_dir):
    sid = scene["id"]
    dur = scene["duration"]
    params = scene.get("params", {})
    query = params.get("query", "business office typing")
    headline = params.get("headline", "")
    out_mp4 = os.path.join(out_dir, f"{sid}.mp4")

    stok_dir = os.path.join(out_dir, "stok_medya", sid)
    os.makedirs(stok_dir, exist_ok=True)
    video_file = params.get("video_file")

    if not video_file or not os.path.exists(video_file):
        cmd = [sys.executable, STOK_BUL, "--sorgu", query, "--tur", "video", "--hedef", stok_dir, "--sayi", "1"]
        stok_res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if stok_res.returncode != 0:
            print(f"⚠️ [{sid}] stok_bul.py uyarı/hata ({stok_res.returncode}): {stok_res.stderr.strip()}")
        found = sorted(os.path.join(stok_dir, f) for f in os.listdir(stok_dir) if f.endswith((".mp4", ".mov")))
        if found:
            video_file = found[-1]
        else:
            yedek = os.path.join(PROJ_ROOT, "varliklar", "ornek_arkaplan.mp4")
            if os.path.exists(yedek):
                video_file = yedek

    if not video_file or not os.path.exists(video_file):
        raise Exception(f"Sahne {sid}: Stok video temin edilemedi!")

    vf_filters = [
        "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080",
        "fps=30",
        "format=yuv420p"
    ]

    if headline:
        safe_hl = escape_ffmpeg_drawtext(headline)
        font_esc = find_system_font()
        font_arg = f"fontfile='{font_esc}':" if font_esc else ""
        vf_filters.append("drawbox=x=0:y=820:w=1920:h=260:color=black@0.70:t=fill")
        vf_filters.append(f"drawtext={font_arg}text='{safe_hl}':fontcolor=white:fontsize=72:x=120:y=900:bold=1")

    vf = ",".join(vf_filters)
    cmd = [
        "ffmpeg", "-y", "-stream_loop", "-1", "-i", video_file,
        "-vf", vf,
        "-c:v", "libx264", "-preset", "fast", "-crf", "18",
        "-t", f"{dur:.2f}",
        out_mp4
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    print(f"🎬 [ÜRETİLDİ - STOK_VIDEO] {sid}.mp4 ({dur:.2f}s)")
    return out_mp4


def render_arsiv_belgesi(scene, out_dir):
    sid = scene["id"]
    dur = scene["duration"]
    params = scene.get("params", {})
    img_file = require_param(params, "image_file", sid, "ARSIV_BELGESI")
    headline = params.get("headline", "")
    out_mp4 = os.path.join(out_dir, f"{sid}.mp4")

    fps = 30
    total_frames = int(dur * fps)
    safe_hl = escape_ffmpeg_drawtext(headline)
    font_esc = find_system_font()
    font_arg = f"fontfile='{font_esc}':" if font_esc else ""
    vf_parts = [
        "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=#F4F6F9",
        f"zoompan=z='min(zoom+0.0008,1.15)':d={total_frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1920x1080:fps={fps}",
    ]
    if headline:
        vf_parts.append("drawbox=x=0:y=840:w=1920:h=240:color=black@0.75:t=fill")
        vf_parts.append(f"drawtext={font_arg}text='{safe_hl}':fontcolor=white:fontsize=72:x=120:y=915:bold=1")
    vf = ",".join(vf_parts)

    cmd = [
        "ffmpeg", "-y", "-loop", "1", "-i", img_file,
        "-vf", vf,
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-t", f"{dur:.2f}",
        out_mp4
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    print(f"📜 [ÜRETİLDİ - ARSİV_BELGESİ] {sid}.mp4 ({dur:.2f}s)")
    return out_mp4


def render_canli_editor(scene, out_dir, beats):
    sid = scene["id"]
    dur = float(scene["duration"])
    params = scene.get("params", {})
    old_text = esc(require_param(params, "old_text", sid, "CANLI_EDITOR"))
    new_text = esc(require_param(params, "new_text", sid, "CANLI_EDITOR"))
    out_html = os.path.join(out_dir, f"{sid}.html")
    out_mp4 = os.path.join(out_dir, f"{sid}.mp4")

    b0 = beats[0] if len(beats) > 0 else 0.3
    b1 = beats[1] if len(beats) > 1 else 1.2

    html_content = f"""<!doctype html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1920, height=1080" />
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{
      width: 1920px; height: 1080px; overflow: hidden;
      background-color: #F4F6F9;
      background-image: linear-gradient(to right, rgba(15,23,42,0.045) 1px, transparent 1px),
                        linear-gradient(to bottom, rgba(15,23,42,0.045) 1px, transparent 1px);
      background-size: 36px 36px;
      font-family: "Segoe UI", -apple-system, sans-serif;
    }}
    #root {{
      width: 1920px; height: 1080px; display: flex; align-items: center; justify-content: center;
      padding: 90px 140px;
    }}
    .editor-canvas {{
      width: 1560px; display: flex; flex-direction: column; gap: 56px;
    }}
    .line-old {{
      color: #B91C1C; padding: 12px 0 12px 40px; border-left: 10px solid #DC2626;
      text-decoration: line-through; font-size: 68px; font-weight: 800; line-height: 1.22;
    }}
    .line-new {{
      color: #065F46; padding: 12px 0 12px 40px; border-left: 10px solid #10B981;
      font-size: 68px; font-weight: 800; line-height: 1.22; opacity: 0; transform: translateY(24px);
    }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-width="1920" data-height="1080" data-fps="30">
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
    with open(out_html, "w", encoding="utf-8") as f:
        f.write(html_content)

    run_hyperframes_render(out_dir, out_html, out_mp4, dur)
    print(f"💻 [ÜRETİLDİ - CANLI_EDITOR] {sid}.mp4 ({dur:.2f}s, kelime-kilitli adımlar: {beats})")
    return out_mp4


def render_finansal_grafik(scene, out_dir, beats):
    sid = scene["id"]
    dur = float(scene["duration"])
    params = scene.get("params", {})
    metric_title = esc(require_param(params, "title", sid, "FINANSAL_GRAFIK"))
    target_val = esc(require_param(params, "target_number", sid, "FINANSAL_GRAFIK"))
    fill_ratio = max(0.05, min(1.0, float(params.get("fill_ratio", 0.85))))
    out_html = os.path.join(out_dir, f"{sid}.html")
    out_mp4 = os.path.join(out_dir, f"{sid}.mp4")

    b0 = beats[0] if len(beats) > 0 else 0.25
    b1 = beats[1] if len(beats) > 1 else 0.95

    html_content = f"""<!doctype html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1920, height=1080" />
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{
      width: 1920px; height: 1080px; overflow: hidden;
      background-color: #F4F6F9;
      background-image: linear-gradient(to right, rgba(15,23,42,0.045) 1px, transparent 1px),
                        linear-gradient(to bottom, rgba(15,23,42,0.045) 1px, transparent 1px);
      background-size: 36px 36px;
      font-family: "Segoe UI", -apple-system, sans-serif; color: #0F172A;
    }}
    #root {{
      width: 1920px; height: 1080px; display: flex; align-items: center; justify-content: center;
      padding: 90px 140px;
    }}
    .chart-canvas {{
      width: 1560px; display: flex; flex-direction: column; gap: 44px;
      border-left: 10px solid #0F172A; padding-left: 52px;
    }}
    .title {{ font-size: 72px; font-weight: 800; color: #0F172A; line-height: 1.15; }}
    .card-value {{ font-size: 196px; font-weight: 900; color: #065F46; line-height: 1.0; }}
    .chart-bar-wrap {{
      width: 100%; height: 28px; background: rgba(15, 23, 42, 0.12); overflow: hidden;
    }}
    .chart-bar-fill {{
      width: 100%; height: 100%; background: #10B981;
      transform-origin: left center; transform: scaleX(0);
    }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-width="1920" data-height="1080" data-fps="30">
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
    with open(out_html, "w", encoding="utf-8") as f:
        f.write(html_content)

    run_hyperframes_render(out_dir, out_html, out_mp4, dur)
    print(f"📊 [ÜRETİLDİ - FINANSAL_GRAFIK] {sid}.mp4 ({dur:.2f}s, kelime-kilitli adımlar: {beats})")
    return out_mp4


ORTAK_KURUMSAL_HIBRIT_SVG = """
  <svg width="0" height="0" style="position:absolute">
    <defs>
      <filter id="torn-edge" x="-5%" y="-5%" width="110%" height="110%">
        <feTurbulence type="fractalNoise" baseFrequency="0.045" numOctaves="4" result="noise" />
        <feDisplacementMap in="SourceGraphic" in2="noise" scale="7" xChannelSelector="R" yChannelSelector="G" />
      </filter>
      <pattern id="hatch-blue" width="12" height="12" patternTransform="rotate(45 0 0)" patternUnits="userSpaceOnUse">
        <line x1="0" y1="0" x2="0" y2="12" stroke="#2563EB" stroke-width="4.5" />
      </pattern>
      <pattern id="hatch-red" width="12" height="12" patternTransform="rotate(45 0 0)" patternUnits="userSpaceOnUse">
        <line x1="0" y1="0" x2="0" y2="12" stroke="#EF4444" stroke-width="4.5" />
      </pattern>
      <pattern id="hatch-green" width="12" height="12" patternTransform="rotate(45 0 0)" patternUnits="userSpaceOnUse">
        <line x1="0" y1="0" x2="0" y2="12" stroke="#10B981" stroke-width="4.5" />
      </pattern>
    </defs>
  </svg>
"""


def render_yirtik_kagit_kart(scene, out_dir, beats):
    """
    Kurumsal Hibrit — Yırtık Kağıt Kupür Kartları (2 veya 3 yan yana kupür + üst başlık).
    """
    sid = scene["id"]
    dur = float(scene.get("duration", 5.0))
    params = scene.get("params", {})
    badge = esc(params.get("badge", "VERİ ANALİZİ"))
    title = esc(require_param(params, "title", sid, "YIRTIK_KAGIT_KART"))
    cards = require_param(params, "cards", sid, "YIRTIK_KAGIT_KART")

    out_html = os.path.join(out_dir, f"{sid}.html")
    out_mp4 = os.path.join(out_dir, f"{sid}.mp4")
    b0 = beats[0] if len(beats) > 0 else 0.20
    b1 = beats[1] if len(beats) > 1 else 0.85

    cards_html = []
    for idx, c in enumerate(cards[:3]):
        cards_html.append(f"""
        <div class="stat-card" id="card{idx}">
          <div class="stat-big">{esc(c.get('value', ''))}</div>
          <div class="stat-label">{esc(c.get('label', ''))}</div>
          <div class="stat-desc">{esc(c.get('note', ''))}</div>
        </div>""")

    html_content = f"""<!doctype html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1920, height=1080" />
  <link href="https://fonts.googleapis.com/css2?family=Anton&family=Caveat:wght@700&family=Inter:wght@600;800;900&display=swap" rel="stylesheet">
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{
      width: 1920px; height: 1080px; overflow: hidden;
      background-color: #F4F6F9;
      background-image: linear-gradient(to right, rgba(15,23,42,0.045) 1px, transparent 1px),
                        linear-gradient(to bottom, rgba(15,23,42,0.045) 1px, transparent 1px);
      background-size: 36px 36px;
      font-family: 'Inter', "Segoe UI", sans-serif; color: #0F172A;
    }}
    #root {{
      width: 1920px; height: 1080px; display: flex; flex-direction: column;
      align-items: center; justify-content: center; gap: 56px; padding: 80px 110px;
    }}
    .torn-header {{
      position: relative; padding: 24px 48px; color: #FFFFFF;
      box-shadow: 0 12px 24px rgba(15,23,42,0.12);
    }}
    .torn-header::before {{
      content: ""; position: absolute; inset: 0; background: #0F172A;
      filter: url(#torn-edge); z-index: 0;
    }}
    .torn-header > * {{ position: relative; z-index: 1; }}
    .badge {{ color: #FFDE43; font-size: 20px; font-weight: 800; letter-spacing: 1.5px; text-transform: uppercase; margin-bottom: 6px; }}
    .main-title {{ font-family: 'Anton', sans-serif; font-size: 56px; letter-spacing: 1px; text-transform: uppercase; }}
    .cards-row {{
      display: flex; gap: 44px; width: 100%; justify-content: center; align-items: stretch;
    }}
    .stat-card {{
      flex: 1; max-width: 520px; position: relative; padding: 48px 44px;
      box-shadow: 0 16px 32px rgba(15,23,42,0.08);
      display: flex; flex-direction: column; justify-content: center; gap: 16px;
    }}
    .stat-card::before {{
      content: ""; position: absolute; inset: 0; background: #FFFFFF;
      filter: url(#torn-edge); z-index: 0;
    }}
    .stat-card > * {{ position: relative; z-index: 1; }}
    .stat-big {{ font-family: 'Anton', sans-serif; font-size: 104px; color: #0F172A; line-height: 0.95; }}
    .stat-label {{ font-family: 'Anton', sans-serif; font-size: 36px; color: #2563EB; letter-spacing: 0.8px; }}
    .stat-desc {{
      font-family: 'Caveat', cursive; font-size: 36px; font-weight: 700;
      color: #0F172A; background: #FFDE43; padding: 4px 16px; width: fit-content;
    }}
  </style>
</head>
<body>
  {ORTAK_KURUMSAL_HIBRIT_SVG}
  <div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-width="1920" data-height="1080" data-fps="30">
    <div class="torn-header" id="hdr">
      <div class="badge">{badge}</div>
      <div class="main-title">{title}</div>
    </div>
    <div class="cards-row">
      {"".join(cards_html)}
    </div>
  </div>
  <script>
    window.__sceneBeats = {json.dumps(beats)};
    const tl = gsap.timeline({{ paused: true }});
    tl.from("#hdr", {{ y: -24, opacity: 0, duration: 0.45, ease: "power4.out" }}, {b0});
    tl.from(".stat-card", {{ y: 36, opacity: 0, stagger: 0.18, duration: 0.55, ease: "power4.out" }}, {b1});
    tl.to({{}}, {{ duration: 0.01 }}, {dur:.2f});
    window.__timelines = window.__timelines || {{}};
    window.__timelines["main"] = tl;
    tl.seek(0);
  </script>
</body>
</html>"""
    with open(out_html, "w", encoding="utf-8") as f:
        f.write(html_content)
    run_hyperframes_render(out_dir, out_html, out_mp4, dur)
    print(f"🗂️ [ÜRETİLDİ - YIRTIK_KAGIT_KART] {sid}.mp4 ({dur:.2f}s)")
    return out_mp4


def render_eskiz_sutun_grafik(scene, out_dir, beats):
    """
    Kurumsal Hibrit — 45° Diyagonal Tarama Dolgulu (Hatched) Sütun Grafiği + El Çizimi Kırmızı Çember + Yırtık Kağıt Kupür.
    """
    sid = scene["id"]
    dur = float(scene.get("duration", 6.0))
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
    b0 = beats[0] if len(beats) > 0 else 0.25
    b1 = beats[1] if len(beats) > 1 else 1.10

    bars_html = []
    for b in bars:
        fill_url = "url(#hatch-red)" if b.get("highlight") else "url(#hatch-blue)"
        val_color = "color:#EF4444;" if b.get("highlight") else ""
        bars_html.append(f"""
        <div class="bar-col">
          <div class="bar-val" style="{val_color}">{esc(b.get('val', ''))}</div>
          <svg class="bar-rect" height="{int(b.get('h', 100))}"><rect width="100%" height="100%" fill="{fill_url}"/></svg>
          <div class="bar-label">{esc(b.get('label', ''))}</div>
        </div>""")

    side_html = []
    for sc in side_cards[:2]:
        side_html.append(f"""
        <div class="stat-card">
          <div class="stat-big">{esc(sc.get('value', ''))}</div>
          <div class="stat-label">{esc(sc.get('label', ''))}</div>
          <div class="stat-desc">{esc(sc.get('note', ''))}</div>
        </div>""")
    side_block = f'<div class="side-cards">{"".join(side_html)}</div>' if side_html else ""
    avg_block = f'<div class="avg-line"><div class="avg-title">{avg_label}</div></div>' if avg_label else ""

    html_content = f"""<!doctype html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1920, height=1080" />
  <link href="https://fonts.googleapis.com/css2?family=Anton&family=Caveat:wght@700&family=Inter:wght@600;800;900&display=swap" rel="stylesheet">
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{
      width: 1920px; height: 1080px; overflow: hidden;
      background-color: #F4F6F9;
      background-image: linear-gradient(to right, rgba(15,23,42,0.045) 1px, transparent 1px),
                        linear-gradient(to bottom, rgba(15,23,42,0.045) 1px, transparent 1px);
      background-size: 36px 36px;
      font-family: 'Inter', "Segoe UI", sans-serif; color: #0F172A;
    }}
    #root {{
      width: 1920px; height: 1080px; padding: 72px 110px;
      display: flex; flex-direction: column; justify-content: center; gap: 48px;
    }}
    .top-bar {{ display: flex; align-items: center; justify-content: space-between; }}
    .torn-paper {{
      position: relative; padding: 22px 42px; color: #FFFFFF;
      box-shadow: 0 10px 22px rgba(15,23,42,0.10);
    }}
    .torn-paper::before {{
      content: ""; position: absolute; inset: 0; background: #0F172A;
      filter: url(#torn-edge); z-index: 0;
    }}
    .torn-paper > * {{ position: relative; z-index: 1; }}
    .badge-tag {{ font-size: 18px; font-weight: 800; letter-spacing: 1.5px; color: #FFDE43; text-transform: uppercase; margin-bottom: 4px; }}
    .main-title {{ font-family: 'Anton', sans-serif; font-size: 50px; letter-spacing: 1px; text-transform: uppercase; }}
    .mid-section {{
      display: flex; align-items: flex-end; justify-content: space-between; gap: 56px; height: 540px;
    }}
    .chart-area {{
      flex: 1.45; height: 500px; position: relative;
      display: flex; align-items: flex-end; justify-content: space-around;
      padding: 0 24px 52px 24px; border-bottom: 5px solid #0F172A;
    }}
    .bar-col {{ display: flex; flex-direction: column; align-items: center; position: relative; width: 110px; }}
    .bar-val {{ font-family: 'Anton', sans-serif; font-size: 32px; margin-bottom: 8px; }}
    .bar-rect {{ width: 92px; border: 4px solid #0F172A; border-bottom: none; }}
    .bar-label {{ position: absolute; bottom: -44px; font-family: 'Anton', sans-serif; font-size: 24px; white-space: nowrap; }}
    .avg-line {{ position: absolute; left: 56%; bottom: 0; height: 430px; border-left: 4px dashed #0F172A; }}
    .avg-title {{
      position: absolute; top: -42px; left: -110px; font-family: 'Anton', sans-serif;
      font-size: 28px; background: #FFDE43; color: #0F172A; padding: 4px 14px; white-space: nowrap;
    }}
    .hand-circle {{ position: absolute; left: 122px; bottom: -24px; width: 165px; height: 465px; pointer-events: none; }}
    .peak-callout {{ position: absolute; left: 295px; top: 70px; display: flex; flex-direction: column; }}
    .peak-tag {{ font-family: 'Anton', sans-serif; font-size: 44px; color: #EF4444; }}
    .peak-sub {{ font-family: 'Anton', sans-serif; font-size: 36px; }}
    .hand-note {{
      position: absolute; right: 24px; top: 185px;
      font-family: 'Caveat', cursive; font-size: 40px; font-weight: 700; color: #EF4444;
    }}
    .side-cards {{ flex: 0.75; display: flex; flex-direction: column; gap: 28px; }}
    .stat-card {{
      position: relative; padding: 32px 38px; box-shadow: 0 12px 24px rgba(15,23,42,0.08);
      display: flex; flex-direction: column; gap: 8px;
    }}
    .stat-card::before {{
      content: ""; position: absolute; inset: 0; background: #FFFFFF;
      filter: url(#torn-edge); z-index: 0;
    }}
    .stat-card > * {{ position: relative; z-index: 1; }}
    .stat-big {{ font-family: 'Anton', sans-serif; font-size: 76px; line-height: 0.95; }}
    .stat-label {{ font-family: 'Anton', sans-serif; font-size: 30px; color: #2563EB; }}
    .stat-desc {{
      font-family: 'Caveat', cursive; font-size: 34px; font-weight: 700;
      background: #FFDE43; color: #0F172A; padding: 2px 12px; width: fit-content;
    }}
  </style>
</head>
<body>
  {ORTAK_KURUMSAL_HIBRIT_SVG}
  <div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-width="1920" data-height="1080" data-fps="30">
    <div class="top-bar">
      <div class="torn-paper">
        <div class="badge-tag">{badge}</div>
        <div class="main-title">{title}</div>
      </div>
    </div>
    <div class="mid-section">
      <div class="chart-area">
        {"".join(bars_html)}
        {avg_block}
        <svg class="hand-circle" id="handCircle" viewBox="0 0 170 500" fill="none">
          <path d="M85 10 C135 12, 158 110, 155 255 C152 405, 128 488, 82 490 C35 492, 12 400, 15 250 C18 95, 42 15, 92 14"
                stroke="#EF4444" stroke-width="5" stroke-linecap="round" stroke-dasharray="6 2"/>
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
    with open(out_html, "w", encoding="utf-8") as f:
        f.write(html_content)
    run_hyperframes_render(out_dir, out_html, out_mp4, dur)
    print(f"📈 [ÜRETİLDİ - ESKIZ_SUTUN_GRAFIK] {sid}.mp4 ({dur:.2f}s)")
    return out_mp4


def render_ikon_insan_orani(scene, out_dir, beats):
    """
    Kurumsal Hibrit — İnsan Piktogram Dizilimi (Isotype Grid).
    """
    sid = scene["id"]
    dur = float(scene.get("duration", 5.0))
    params = scene.get("params", {})
    badge = esc(params.get("badge", "ORAN ANALİZİ"))
    title = esc(require_param(params, "title", sid, "IKON_INSAN_ORANI"))
    total_icons = int(params.get("total_icons", 20))
    highlight_icons = int(params.get("highlight_icons", 0))
    big_stat = esc(require_param(params, "big_stat", sid, "IKON_INSAN_ORANI"))
    sub_note = esc(params.get("sub_note", ""))

    out_html = os.path.join(out_dir, f"{sid}.html")
    out_mp4 = os.path.join(out_dir, f"{sid}.mp4")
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

    html_content = f"""<!doctype html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1920, height=1080" />
  <link href="https://fonts.googleapis.com/css2?family=Anton&family=Caveat:wght@700&family=Inter:wght@600;800;900&display=swap" rel="stylesheet">
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{
      width: 1920px; height: 1080px; overflow: hidden;
      background-color: #F4F6F9;
      background-image: linear-gradient(to right, rgba(15,23,42,0.045) 1px, transparent 1px),
                        linear-gradient(to bottom, rgba(15,23,42,0.045) 1px, transparent 1px);
      background-size: 36px 36px;
      font-family: 'Inter', "Segoe UI", sans-serif; color: #0F172A;
    }}
    #root {{
      width: 1920px; height: 1080px; padding: 80px 120px;
      display: flex; align-items: center; justify-content: center; gap: 64px;
    }}
    .left-panel {{
      flex: 1.25; position: relative; padding: 48px 54px;
      box-shadow: 0 18px 40px rgba(15,23,42,0.08);
    }}
    .left-panel::before {{
      content: ""; position: absolute; inset: 0; background: #FFFFFF;
      filter: url(#torn-edge); z-index: 0;
    }}
    .left-panel > * {{ position: relative; z-index: 1; }}
    .grid-icons {{
      display: grid; grid-template-columns: repeat(10, 1fr); gap: 22px 14px;
      margin-top: 28px;
    }}
    .person-svg {{ width: 54px; height: 78px; }}
    .right-panel {{
      flex: 0.85; position: relative; padding: 52px 48px; color: #FFFFFF;
      box-shadow: 0 18px 40px rgba(15,23,42,0.14);
      display: flex; flex-direction: column; gap: 18px;
    }}
    .right-panel::before {{
      content: ""; position: absolute; inset: 0; background: #0F172A;
      filter: url(#torn-edge); z-index: 0;
    }}
    .right-panel > * {{ position: relative; z-index: 1; }}
    .badge {{ color: #FFDE43; font-size: 20px; font-weight: 800; letter-spacing: 1.5px; text-transform: uppercase; }}
    .big-stat {{ font-family: 'Anton', sans-serif; font-size: 92px; color: #FFFFFF; line-height: 1; }}
    .sub-title {{ font-family: 'Anton', sans-serif; font-size: 40px; color: #FFDE43; line-height: 1.15; }}
    .hand-note {{
      font-family: 'Caveat', cursive; font-size: 42px; font-weight: 700;
      color: #0F172A; background: #FFDE43; padding: 6px 18px; width: fit-content; margin-top: 10px;
    }}
  </style>
</head>
<body>
  {ORTAK_KURUMSAL_HIBRIT_SVG}
  <div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-width="1920" data-height="1080" data-fps="30">
    <div class="left-panel">
      <div style="font-family:'Anton',sans-serif; font-size:42px; color:#0F172A;">{title}</div>
      <div class="grid-icons">
        {"".join(icons_html)}
      </div>
    </div>
    <div class="right-panel" id="rightCard">
      <div class="badge">{badge}</div>
      <div class="big-stat">{big_stat}</div>
      <div class="hand-note">{sub_note}</div>
    </div>
  </div>
  <script>
    window.__sceneBeats = {json.dumps(beats)};
    const tl = gsap.timeline({{ paused: true }});
    tl.from(".person-svg", {{ scale: 0.6, opacity: 0, stagger: 0.02, duration: 0.35, ease: "power4.out" }}, {b0});
    tl.from("#rightCard", {{ x: 40, opacity: 0, duration: 0.55, ease: "power4.out" }}, {b1});
    tl.to({{}}, {{ duration: 0.01 }}, {dur:.2f});
    window.__timelines = window.__timelines || {{}};
    window.__timelines["main"] = tl;
    tl.seek(0);
  </script>
</body>
</html>"""
    with open(out_html, "w", encoding="utf-8") as f:
        f.write(html_content)
    run_hyperframes_render(out_dir, out_html, out_mp4, dur)
    print(f"👥 [ÜRETİLDİ - IKON_INSAN_ORANI] {sid}.mp4 ({dur:.2f}s)")
    return out_mp4


def render_basamak_merdiven(scene, out_dir, beats):
    """
    Kurumsal Hibrit — Aşamalı Basamak / Baraj Merdiveni + Kırılma Noktası.
    """
    sid = scene["id"]
    dur = float(scene.get("duration", 5.5))
    params = scene.get("params", {})
    badge = esc(params.get("badge", "AŞAMALI SÜREÇ"))
    title = esc(require_param(params, "title", sid, "BASAMAK_MERDIVEN"))
    steps = require_param(params, "steps", sid, "BASAMAK_MERDIVEN")
    warning_text = esc(params.get("warning_text", ""))

    out_html = os.path.join(out_dir, f"{sid}.html")
    out_mp4 = os.path.join(out_dir, f"{sid}.mp4")
    b0 = beats[0] if len(beats) > 0 else 0.25
    b1 = beats[1] if len(beats) > 1 else 0.95

    steps_html = []
    for i, st in enumerate(steps):
        st_str = str(st)
        bottom_px = i * 58
        left_px = i * 195
        is_baraj = "BARAJ" in st_str.upper()
        bg_style = "background:#FFDE43; color:#0F172A; padding:4px 12px;" if is_baraj else ""
        steps_html.append(f"""
        <div class="stair-step" style="left:{left_px}px; bottom:{bottom_px}px;">
          <div class="step-label" style="{bg_style}">{esc(st_str)}</div>
          <div class="step-horiz"></div>
          <div class="step-vert"></div>
        </div>""")

    html_content = f"""<!doctype html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1920, height=1080" />
  <link href="https://fonts.googleapis.com/css2?family=Anton&family=Caveat:wght@700&family=Inter:wght@600;800;900&display=swap" rel="stylesheet">
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{
      width: 1920px; height: 1080px; overflow: hidden;
      background-color: #F4F6F9;
      background-image: linear-gradient(to right, rgba(15,23,42,0.045) 1px, transparent 1px),
                        linear-gradient(to bottom, rgba(15,23,42,0.045) 1px, transparent 1px);
      background-size: 36px 36px;
      font-family: 'Inter', "Segoe UI", sans-serif; color: #0F172A;
    }}
    #root {{
      width: 1920px; height: 1080px; padding: 80px 120px;
      display: flex; flex-direction: column; justify-content: center; gap: 48px;
    }}
    .torn-header {{
      position: relative; padding: 24px 46px; color: #FFFFFF; width: fit-content;
      box-shadow: 0 12px 24px rgba(15,23,42,0.12);
    }}
    .torn-header::before {{
      content: ""; position: absolute; inset: 0; background: #0F172A;
      filter: url(#torn-edge); z-index: 0;
    }}
    .torn-header > * {{ position: relative; z-index: 1; }}
    .badge {{ color: #FFDE43; font-size: 18px; font-weight: 800; letter-spacing: 1.5px; text-transform: uppercase; }}
    .main-title {{ font-family: 'Anton', sans-serif; font-size: 52px; letter-spacing: 1px; }}
    .stairs-box {{
      position: relative; width: 1520px; height: 480px; margin: 0 auto;
    }}
    .stair-step {{ position: absolute; width: 200px; height: 62px; }}
    .step-label {{
      font-family: 'Anton', sans-serif; font-size: 28px; margin-bottom: 8px; white-space: nowrap;
    }}
    .step-horiz {{ width: 200px; height: 6px; background: #0F172A; }}
    .step-vert {{ width: 6px; height: 62px; background: #0F172A; }}
    .warn-callout {{
      position: absolute; left: 740px; bottom: 130px;
      font-family: 'Caveat', cursive; font-size: 48px; font-weight: 700; color: #EF4444;
      background: #FFFFFF; padding: 14px 28px; box-shadow: 0 10px 24px rgba(15,23,42,0.08);
    }}
  </style>
</head>
<body>
  {ORTAK_KURUMSAL_HIBRIT_SVG}
  <div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-width="1920" data-height="1080" data-fps="30">
    <div class="torn-header">
      <div class="badge">{badge}</div>
      <div class="main-title">{title}</div>
    </div>
    <div class="stairs-box">
      {"".join(steps_html)}
      <div class="warn-callout" id="warnBox">{warning_text}</div>
    </div>
  </div>
  <script>
    window.__sceneBeats = {json.dumps(beats)};
    const tl = gsap.timeline({{ paused: true }});
    tl.from(".stair-step", {{ y: 25, opacity: 0, stagger: 0.08, duration: 0.4, ease: "power4.out" }}, {b0});
    tl.from("#warnBox", {{ scale: 0.85, opacity: 0, duration: 0.5, ease: "power4.out" }}, {b1});
    tl.to({{}}, {{ duration: 0.01 }}, {dur:.2f});
    window.__timelines = window.__timelines || {{}};
    window.__timelines["main"] = tl;
    tl.seek(0);
  </script>
</body>
</html>"""
    with open(out_html, "w", encoding="utf-8") as f:
        f.write(html_content)
    run_hyperframes_render(out_dir, out_html, out_mp4, dur)
    print(f"🪜 [ÜRETİLDİ - BASAMAK_MERDIVEN] {sid}.mp4 ({dur:.2f}s)")
    return out_mp4


def render_nedensellik_koprusu(scene, out_dir, beats):
    """
    Kurumsal Hibrit — İki Yırtık Kağıt Kupür Arası Kavisli El Çizimi Ok + Alt Zaman/Adım Doğrusu.
    """
    sid = scene["id"]
    dur = float(scene.get("duration", 5.0))
    params = scene.get("params", {})
    left_title = esc(require_param(params, "left_title", sid, "NEDENSELLIK_KOPRUSU"))
    left_sub = esc(params.get("left_sub", ""))
    right_title = esc(require_param(params, "right_title", sid, "NEDENSELLIK_KOPRUSU"))
    right_sub = esc(params.get("right_sub", ""))
    bridge_question = esc(params.get("bridge_question", "? NEDENSEL İLİŞKİ"))

    out_html = os.path.join(out_dir, f"{sid}.html")
    out_mp4 = os.path.join(out_dir, f"{sid}.mp4")
    b0 = beats[0] if len(beats) > 0 else 0.25
    b1 = beats[1] if len(beats) > 1 else 0.90

    nodes_html = []
    for i in range(1, 13):
        act = "active" if i in (3, 7, 10) else ""
        nodes_html.append(f"""
        <div class="step-node">
          <div class="node-circle {act}"></div>
          <div class="node-num">{i}. ADIM</div>
        </div>""")

    html_content = f"""<!doctype html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1920, height=1080" />
  <link href="https://fonts.googleapis.com/css2?family=Anton&family=Caveat:wght@700&family=Inter:wght@600;800;900&display=swap" rel="stylesheet">
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{
      width: 1920px; height: 1080px; overflow: hidden;
      background-color: #F4F6F9;
      background-image: linear-gradient(to right, rgba(15,23,42,0.045) 1px, transparent 1px),
                        linear-gradient(to bottom, rgba(15,23,42,0.045) 1px, transparent 1px);
      background-size: 36px 36px;
      font-family: 'Inter', "Segoe UI", sans-serif; color: #0F172A;
    }}
    #root {{
      width: 1920px; height: 1080px; padding: 90px 120px;
      display: flex; flex-direction: column; justify-content: center; gap: 90px;
    }}
    .bridge-row {{
      display: flex; align-items: center; justify-content: space-between; gap: 40px;
    }}
    .kupur-card {{
      flex: 1; position: relative; padding: 52px 48px;
      box-shadow: 0 16px 34px rgba(15,23,42,0.09);
      display: flex; flex-direction: column; gap: 14px;
    }}
    .kupur-card.dark {{ color: #FFFFFF; }}
    .kupur-card.dark::before {{
      content: ""; position: absolute; inset: 0; background: #0F172A;
      filter: url(#torn-edge); z-index: 0;
    }}
    .kupur-card.light::before {{
      content: ""; position: absolute; inset: 0; background: #FFFFFF;
      filter: url(#torn-edge); z-index: 0;
    }}
    .kupur-card > * {{ position: relative; z-index: 1; }}
    .k-title {{ font-family: 'Anton', sans-serif; font-size: 58px; line-height: 1.05; }}
    .k-sub {{
      font-family: 'Caveat', cursive; font-size: 38px; font-weight: 700;
      background: #FFDE43; color: #0F172A; padding: 4px 16px; width: fit-content;
    }}
    .arrow-center {{
      display: flex; flex-direction: column; align-items: center; gap: 12px; width: 360px;
    }}
    .q-badge {{
      font-family: 'Anton', sans-serif; font-size: 38px; color: #EF4444; letter-spacing: 1px;
    }}
    .step-track {{
      display: flex; align-items: center; width: 100%; position: relative; justify-content: space-between;
    }}
    .step-line {{
      position: absolute; left: 0; right: 0; top: 15px; height: 4px; background: #0F172A; z-index: 1;
    }}
    .step-node {{ position: relative; z-index: 2; display: flex; flex-direction: column; align-items: center; gap: 10px; }}
    .node-circle {{ width: 32px; height: 32px; border-radius: 50%; border: 4px solid #0F172A; background: #F4F6F9; }}
    .node-circle.active {{ background: #FFDE43; transform: scale(1.25); }}
    .node-num {{ font-family: 'Anton', sans-serif; font-size: 22px; }}
  </style>
</head>
<body>
  {ORTAK_KURUMSAL_HIBRIT_SVG}
  <div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-width="1920" data-height="1080" data-fps="30">
    <div class="bridge-row">
      <div class="kupur-card dark" id="leftK">
        <div class="k-title">{left_title}</div>
        <div class="k-sub">{left_sub}</div>
      </div>
      <div class="arrow-center" id="midArrow">
        <div class="q-badge">{bridge_question}</div>
        <svg width="340" height="80" viewBox="0 0 340 80" fill="none">
          <path d="M12 60 C110 10, 230 10, 325 55" stroke="#0F172A" stroke-width="5" stroke-linecap="round"/>
          <path d="M302 36 L328 56 L298 68" stroke="#0F172A" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
      </div>
      <div class="kupur-card light" id="rightK">
        <div class="k-title" style="color:#2563EB;">{right_title}</div>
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
    with open(out_html, "w", encoding="utf-8") as f:
        f.write(html_content)
    run_hyperframes_render(out_dir, out_html, out_mp4, dur)
    print(f"🔗 [ÜRETİLDİ - NEDENSELLIK_KOPRUSU] {sid}.mp4 ({dur:.2f}s)")
    return out_mp4


def render_g1_dev_yazi(scene, out_dir, beats):
    """
    Zero-Box Editoryal Dev Tipografi — Kutusuz açık mikro-grid tuval üzerinde dev başlık ve alt vurgu.
    """
    sid = scene["id"]
    dur = float(scene.get("duration", 5.0))
    params = scene.get("params", {})
    title = esc(require_param(params, "title", sid, "G1_DEV_YAZI"))
    subtitle = esc(params.get("subtitle", ""))
    kicker = esc(params.get("kicker", ""))

    out_html = os.path.join(out_dir, f"{sid}.html")
    out_mp4 = os.path.join(out_dir, f"{sid}.mp4")
    b0 = beats[0] if len(beats) > 0 else 0.20
    b1 = beats[1] if len(beats) > 1 else 0.90

    kicker_html = f'<div class="kicker" id="kickerEl">{kicker}</div>' if kicker else ""
    sub_html = f'<div class="sub-line" id="subEl">{subtitle}</div>' if subtitle else ""

    html_content = f"""<!doctype html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1920, height=1080" />
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{
      width: 1920px; height: 1080px; overflow: hidden;
      background-color: #F4F6F9;
      background-image: linear-gradient(to right, rgba(15,23,42,0.045) 1px, transparent 1px),
                        linear-gradient(to bottom, rgba(15,23,42,0.045) 1px, transparent 1px);
      background-size: 36px 36px;
      font-family: "Segoe UI", -apple-system, sans-serif; color: #0F172A;
    }}
    #root {{
      width: 1920px; height: 1080px; padding: 90px 150px;
      display: flex; align-items: center; justify-content: center;
    }}
    .type-stage {{
      width: 100%; border-left: 12px solid #D97706; padding-left: 56px;
      display: flex; flex-direction: column; gap: 28px;
    }}
    .kicker {{
      font-size: 26px; font-weight: 800; letter-spacing: 2px;
      text-transform: uppercase; color: #065F46;
    }}
    .main-head {{
      font-size: 92px; font-weight: 900; line-height: 1.08; color: #0F172A;
      letter-spacing: -0.02em;
    }}
    .sub-line {{
      font-size: 42px; font-weight: 700; color: #B45309; line-height: 1.3;
    }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-width="1920" data-height="1080" data-fps="30">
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
    with open(out_html, "w", encoding="utf-8") as f:
        f.write(html_content)
    run_hyperframes_render(out_dir, out_html, out_mp4, dur)
    print(f"✒️ [ÜRETİLDİ - G1_DEV_YAZI] {sid}.mp4 ({dur:.2f}s)")
    return out_mp4


def main():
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

    # Kelimeler.json varsa oku ve sahne adımlarını (beats/zamanlar) konuşma kelimelerine kilitle
    kelimeler_yol = os.path.join(out_dir, "kelimeler.json")
    kelimeler = []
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

    # Güncellenmiş زمان/beats verisini manifest'e geri yaz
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

        if arch in ["AVATAR_INTRO", "OUTRO"]:
            print(f"⏩ [{arch}] {sid} atlandı (Konuşmacı sahnesi).")
            continue
        elif arch == "STOK_VIDEO":
            render_stok_video(s, out_dir)
        elif arch == "ARSIV_BELGESI":
            render_arsiv_belgesi(s, out_dir)
        elif arch == "CANLI_EDITOR":
            render_canli_editor(s, out_dir, beats)
        elif arch == "FINANSAL_GRAFIK":
            render_finansal_grafik(s, out_dir, beats)
        elif arch == "YIRTIK_KAGIT_KART":
            render_yirtik_kagit_kart(s, out_dir, beats)
        elif arch == "ESKIZ_SUTUN_GRAFIK":
            render_eskiz_sutun_grafik(s, out_dir, beats)
        elif arch == "IKON_INSAN_ORANI":
            render_ikon_insan_orani(s, out_dir, beats)
        elif arch == "BASAMAK_MERDIVEN":
            render_basamak_merdiven(s, out_dir, beats)
        elif arch == "NEDENSELLIK_KOPRUSU":
            render_nedensellik_koprusu(s, out_dir, beats)
        elif arch == "G1_DEV_YAZI":
            render_g1_dev_yazi(s, out_dir, beats)
        else:
            print(f"⚠️ [{arch}] {sid}: Özel HTML/GSAP sahnesi denetleniyor...")

    # 2. Otomatik Kareye Kilitli SFX Üretimi (Hiçbir zaman unutulmaması için fabrikaya gömülü!)
    sfx_cikti = os.path.join(out_dir, "sfx_auto.wav")
    subprocess.run([sys.executable, SFX_URET, "--manifest", manifest_path, sfx_cikti], check=True)

    # 3. Son Render Çıktısı & Merkezleme Denetimi (Eksik MP4 dahil)
    son_denetim = subprocess.run([sys.executable, SAHNE_DENETLE, manifest_path, "--render-sonrasi"])
    if son_denetim.returncode != 0:
        sys.exit(1)

    print("🏁 [TÜM SAHNELER, OTOMATİK SFX VE SON DENETİM BAŞARIYLA TAMAMLANDI]")


if __name__ == "__main__":
    main()
