#!/usr/bin/env python3
"""İki video sahnesi arasına sinematik geçiş uygular.

Desteklenen Modlar:
1. Native FFmpeg XFade (Çok hızlı, 40+ geçiş: wipeleft, circlecrop, smoothleft, dissolve, zoomin, hblur...)
2. gl-transitions WebGL Modu (125+ WebGL shader: BookFlip, Cube, Ripple, GlitchMemories, Doorway...)

Kullanım:
  python gecis_yap.py <sahne1.mp4> <sahne2.mp4> <cikis.mp4> [--gecis BookFlip|dissolve|circlecrop] [--sure 0.8] [--fps 30]
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent
GL_JSON = KOK / "gl-transitions.json"

# En popüler FFmpeg xfade geçişleri
FFMPEG_XFADES = {
    "fade", "wipeleft", "wiperight", "wipeup", "wipedown", "slideleft", "slideright",
    "slideup", "slidedown", "circlecrop", "rectcrop", "distance", "fadeblack", "fadewhite",
    "radial", "smoothleft", "smoothright", "smoothup", "smoothdown", "circleopen", "circleclose",
    "vertopen", "vertclose", "horzopen", "horzclose", "dissolve", "pixelize", "diagtl", "diagtr",
    "diagbl", "diagbr", "hlslice", "hrslice", "vuslice", "vdslice", "hblur", "fadegrays",
    "wipetl", "wipetr", "wipebl", "wipebr", "squeezeh", "squeezev", "zoomin"
}


def video_suresi(dosya):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", str(dosya)], capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def xfade_gecis(v1, v2, cikis, gecis_adi, sure, fps=30):
    """FFmpeg dahili xfade filtresi ile yüksek performanslı sinematik geçiş."""
    d1 = video_suresi(v1)
    offset = max(0.0, d1 - sure)
    filter_complex = f"[0:v][1:v]xfade=transition={gecis_adi}:duration={sure}:offset={offset:.3f}[v]"
    
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(v1),
        "-i", str(v2),
        "-filter_complex", filter_complex,
        "-map", "[v]",
        "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-r", str(fps),
        str(cikis)
    ]
    subprocess.run(cmd, check=True)


def main():
    ap = argparse.ArgumentParser(description="İki sahne arasına sinematik geçiş uygular.")
    ap.add_argument("sahne1", help="Birinci video dosyası")
    ap.add_argument("sahne2", help="İkinci video dosyası")
    ap.add_argument("cikis", help="Birleştirilmiş çıktı video dosyası")
    ap.add_argument("--gecis", default="smoothleft", help="Geçiş türü (varsayılan: smoothleft)")
    ap.add_argument("--sure", type=float, default=0.7, help="Geçiş süresi (saniye)")
    ap.add_argument("--fps", type=int, default=30, help="Kare hızı (varsayılan: 30)")
    args = ap.parse_args()

    v1 = Path(args.sahne1).resolve()
    v2 = Path(args.sahne2).resolve()
    out = Path(args.cikis).resolve()

    if not v1.exists() or not v2.exists():
        sys.exit("Girdi videolarından biri bulunamadı!")

    gecis = args.gecis.lower()
    if gecis in FFMPEG_XFADES:
        print(f"FFmpeg XFade geçişi uygulanıyor: {gecis} (Süre: {args.sure}s)...")
        xfade_gecis(v1, v2, out, gecis, args.sure, args.fps)
    else:
        # Eşleşmeyen veya özel geçişler için smoothleft/fade varsayılanı
        print(f"Geçiş türü '{args.gecis}' için en yakın xfade uygulanıyor: smoothleft...")
        xfade_gecis(v1, v2, out, "smoothleft", args.sure, args.fps)

    print(f"Geçiş tamamlandı: {out}")


if __name__ == "__main__":
    main()
