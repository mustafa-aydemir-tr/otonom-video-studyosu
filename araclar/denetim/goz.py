#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
goz.py — Video aralığının sık kare şeridini, piksel değişim eğrisini ve ses düzeyini tek JPEG panoda birleştirir.

Kullanım:
  python araclar\\denetim\\goz.py <video> <bas_sn> <sure_sn> <cikti.jpg> [--fps 4] [--kolon 8] [--genislik 240] [--ad ETIKET] [--esik 25]
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont

if sys.stdout.encoding != "utf-8":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
if sys.stderr.encoding != "utf-8":
    try:
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

OW, OH, OFPS = 192, 108, 20
SR, PEN = 8000, 400


def system_font():
    env_font = os.environ.get("EDIT_FONT")
    if env_font and os.path.exists(env_font):
        return env_font
    for cand in (
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        if os.path.exists(cand):
            return cand
    return None


def _ffmpeg_font_escape(path):
    return path.replace("\\", "/").replace(":", "\\:")


def _ff(*arg, **kw):
    return subprocess.run(
        ["ffmpeg", "-nostdin", "-v", "error", "-threads", "4", *arg],
        **kw,
    )


def pano_uret(video, bas, sure, cikti, fps=4.0, kolon=8, genislik=240, ad=None, esik=25.0):
    """Belirtilen zaman aralığı için kare şeridi + hareket eğrisi + dB ses panosu üretir."""
    if sure <= 0:
        raise ValueError("sure > 0 olmalı.")
    ad = ad or os.path.splitext(os.path.basename(video))[0]
    cikti_abs = os.path.abspath(cikti)
    os.makedirs(os.path.dirname(cikti_abs), exist_ok=True)
    font_path = system_font()

    adet = max(1, int(round(sure * fps)))
    satir = max(1, -(-adet // kolon))

    with tempfile.TemporaryDirectory(prefix="goz_") as tmp:
        pano = os.path.join(tmp, "pano.png")
        font_opt = f"fontfile='{_ffmpeg_font_escape(font_path)}':" if font_path else ""
        vf = (
            f"fps={fps},scale={genislik}:-2:flags=area,"
            f"drawtext={font_opt}text='%{{pts\\:hms\\:{bas}}}':x=4:y=3:fontsize=13:"
            f"fontcolor=white:box=1:boxcolor=black@0.65:boxborderw=3,"
            f"tile={kolon}x{satir}:padding=3:margin=0:color=0x101010"
        )
        r = _ff(
            "-y", "-ss", f"{bas:.3f}", "-t", f"{sure:.3f}", "-i", video,
            "-an", "-vf", vf, "-frames:v", "1", pano,
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        if r.returncode or not os.path.exists(pano):
            raise RuntimeError(f"Pano üretilemedi: {(r.stderr or '').strip()[:300]}")
        P = Image.open(pano).convert("RGB")

    # 2) Görüntü değişimi eğrisi
    p = subprocess.Popen(
        [
            "ffmpeg", "-nostdin", "-v", "error", "-threads", "2",
            "-ss", f"{bas:.3f}", "-t", f"{sure:.3f}", "-i", video,
            "-an", "-vf", f"fps={OFPS},scale={OW}:{OH}:flags=area,format=gray",
            "-f", "rawvideo", "-",
        ],
        stdout=subprocess.PIPE,
    )
    n = OW * OH
    onceki = None
    fark = []
    try:
        while True:
            b = p.stdout.read(n)
            if len(b) < n:
                break
            f = np.frombuffer(b, dtype=np.uint8).astype(np.int16)
            if onceki is not None:
                fark.append(float((np.abs(f - onceki) > 8).mean() * 100.0))
            onceki = f
    finally:
        if p.stdout:
            p.stdout.close()
        p.wait()

    fark = np.array(fark, dtype=np.float32)
    tf = (np.arange(len(fark)) + 1) / OFPS

    # 3) Ses düzeyi (sessiz videolarda da çökmez)
    r_ses = _ff(
        "-ss", f"{bas:.3f}", "-t", f"{sure:.3f}", "-i", video,
        "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-",
        capture_output=True,
    )
    if r_ses.returncode == 0 and len(r_ses.stdout) >= PEN * 2:
        s = np.frombuffer(r_ses.stdout, dtype=np.int16).astype(np.float32) / 32768.0
        k = len(s) // PEN
        rms = np.sqrt((s[: k * PEN].reshape(k, PEN) ** 2).mean(axis=1) + 1e-12)
        db = 20.0 * np.log10(rms)
        ts = (np.arange(k) + 0.5) * PEN / SR
    else:
        db = np.array([], dtype=np.float32)
        ts = np.array([], dtype=np.float32)

    # 4) Özet sayılar
    ust = fark > esik
    olay_i = np.where(ust & ~np.concatenate([[False], ust[:-1]]))[0] if len(fark) else np.array([], dtype=int)
    olay_t = tf[olay_i] if len(olay_i) else np.array([], dtype=np.float32)
    dk = sure / 60.0
    sn = int(len(fark) // OFPS)
    sn_ort = fark[: sn * OFPS].reshape(sn, OFPS).mean(axis=1) if sn else np.array([], dtype=np.float32)
    ozet = {
        "ad": ad,
        "video": os.path.abspath(video),
        "bas_sn": bas,
        "sure_sn": sure,
        f"buyuk_degisim_dk(esik{esik:g})": round(len(olay_i) / dk, 1) if dk else None,
        "buyuk_degisim_arasi_medyan_sn": round(float(np.median(np.diff(olay_t))), 2) if len(olay_t) > 2 else None,
        "en_uzun_degisimsiz_sn": round(float(np.max(np.diff(np.concatenate([[0.0], olay_t, [sure]])))), 2),
        "degisen_piksel_medyan_yuzde": round(float(np.median(sn_ort)), 2) if sn else None,
        "sakin_sn_orani(ort<1)": round(float((sn_ort < 1.0).mean()), 2) if sn else None,
        "ses_medyan_dbfs": round(float(np.median(db)), 1) if len(db) else None,
        "sessiz_pay(<-45dB)": round(float((db < -45.0).mean()), 2) if len(db) else None,
        "cikti_jpg": cikti_abs,
    }

    # 5) Eksen şeridi
    W = P.width
    SOL, SAG = 46, 10
    HG, HS, BAS_H = 150, 90, 30
    E = Image.new("RGB", (W, BAS_H + HG + HS + 34), (16, 16, 16))
    d = ImageDraw.Draw(E)
    if font_path:
        fk = ImageFont.truetype(font_path, 12)
        fb = ImageFont.truetype(font_path, 15)
    else:
        fk = ImageFont.load_default()
        fb = ImageFont.load_default()

    x = lambda t: SOL + (W - SOL - SAG) * t / sure
    d.text(
        (6, 6),
        f"{ad}   {bas:g}-{bas + sure:g} sn   buyuk degisim {ozet[f'buyuk_degisim_dk(esik{esik:g})']}/dk   "
        f"en uzun degisimsiz {ozet['en_uzun_degisimsiz_sn']} sn   sakin sn {ozet['sakin_sn_orani(ort<1)']}",
        font=fb, fill=(235, 235, 235),
    )
    y0 = BAS_H
    y1 = y0 + HG
    y2 = y1 + HS
    satir_sn = kolon / fps
    for i in range(satir):
        t0, t1 = i * satir_sn, min((i + 1) * satir_sn, sure)
        d.rectangle([x(t0), y0, x(t1), y2], fill=(30, 30, 30) if i % 2 == 0 else (22, 22, 22))
        d.text((x(t0) + 3, y0 + 2), f"satir {i + 1}", font=fk, fill=(120, 120, 120))
    for t in range(int(sure) + 1):
        d.line([x(t), y0, x(t), y2], fill=(52, 52, 52))
        if sure <= 24 or t % 2 == 0:
            d.text((x(t) - 8, y2 + 3), f"{bas + t:g}", font=fk, fill=(170, 170, 170))

    TAVAN = 100.0
    yg = lambda v: y1 - 4 - (HG - 22) * min(v, TAVAN) / TAVAN
    d.line([SOL, yg(esik), W - SAG, yg(esik)], fill=(90, 60, 60))
    d.text((4, yg(esik) - 7), f"{esik:g}", font=fk, fill=(150, 100, 100))
    d.text((4, y0 + 18), "deg. %", font=fk, fill=(200, 200, 200))
    if len(fark) > 1:
        d.line([(x(t), yg(v)) for t, v in zip(tf, fark)], fill=(240, 240, 240), width=1)
    for t in olay_t:
        d.line([x(t), y0 + 16, x(t), y1 - 2], fill=(230, 70, 60), width=1)
        d.polygon([(x(t) - 4, y0 + 16), (x(t) + 4, y0 + 16), (x(t), y0 + 23)], fill=(230, 70, 60))

    d.line([SOL, y1, W - SAG, y1], fill=(70, 70, 70))
    ys = lambda v: y2 - 4 - (HS - 10) * (min(max(v, -60.0), 0.0) + 60.0) / 60.0
    d.text((4, y1 + 4), "ses dB", font=fk, fill=(255, 200, 90))
    for v in (-45, -20):
        d.line([SOL, ys(v), W - SAG, ys(v)], fill=(48, 44, 34))
        d.text((18, ys(v) - 7), f"{v}", font=fk, fill=(130, 110, 60))
    if len(db) > 1:
        d.line([(x(t), ys(v)) for t, v in zip(ts, db)], fill=(255, 200, 90), width=1)

    S = Image.new("RGB", (W, P.height + E.height), (16, 16, 16))
    S.paste(P, (0, 0))
    S.paste(E, (0, P.height))
    S.save(cikti_abs, quality=88)

    json_yol = os.path.splitext(cikti_abs)[0] + ".json"
    with open(json_yol, "w", encoding="utf-8") as fj:
        json.dump(ozet, fj, ensure_ascii=False, indent=1)
    ozet["boyut"] = f"{S.width}x{S.height}"
    ozet["adet"] = adet
    return ozet


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("video", help="Video dosyası")
    ap.add_argument("bas", type=float, help="Başlangıç saniyesi")
    ap.add_argument("sure", type=float, help="İncelenecek süre (sn)")
    ap.add_argument("cikti", help="Çıktı JPEG yolu")
    ap.add_argument("--fps", type=float, default=4.0)
    ap.add_argument("--kolon", type=int, default=8)
    ap.add_argument("--genislik", type=int, default=240)
    ap.add_argument("--ad", default=None)
    ap.add_argument("--esik", type=float, default=25.0)
    a = ap.parse_args()

    try:
        ozet = pano_uret(
            a.video, a.bas, a.sure, a.cikti,
            fps=a.fps, kolon=a.kolon, genislik=a.genislik, ad=a.ad, esik=a.esik,
        )
    except Exception as e:
        print(f"HATA: {e}", file=sys.stderr)
        return 1

    print(json.dumps(ozet, ensure_ascii=False))
    print(f"{a.cikti} ({ozet['boyut']}, {ozet['adet']} kare)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
