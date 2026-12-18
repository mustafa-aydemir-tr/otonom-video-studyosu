#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Otonom Video Stüdyosu v2.1 — Kurulum ve Ortam Doğrulama Aracı (doctor.py).

Kullanım:
  python araclar/kurulum_kontrol.py
"""

import importlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT_DIR = Path(__file__).resolve().parents[1]

PYTHON_PACKAGES = [
    ("numpy", "numpy"),
    ("Pillow", "PIL"),
    ("opencv-python", "cv2"),
    ("requests", "requests"),
    ("faster-whisper", "faster_whisper"),
    ("playwright", "playwright"),
]

SYSTEM_TOOLS = [
    ("node", ["node", "-v"]),
    ("npx", ["npx", "-v"]),
    ("ffmpeg", ["ffmpeg", "-version"]),
    ("ffprobe", ["ffprobe", "-version"]),
]


def main():
    print("=" * 64)
    print("OTONOM VİDEO STÜDYOSU v2.1 — KURULUM KONTROLÜ")
    print("=" * 64)
    failures = []

    # 1. Python sürümü
    py_ver = sys.version_info
    py_str = f"{py_ver.major}.{py_ver.minor}.{py_ver.micro}"
    if (py_ver.major, py_ver.minor) >= (3, 10):
        print(f"[OK]   Python {py_str}")
    else:
        print(f"[HATA] Python >= 3.10 gerekli (mevcut: {py_str})")
        failures.append("Python >= 3.10 kurun")

    # 2. Python paketleri
    missing_pkgs = []
    for pkg_name, mod_name in PYTHON_PACKAGES:
        try:
            importlib.import_module(mod_name)
            print(f"[OK]   Python paketi: {pkg_name}")
        except ImportError:
            print(f"[EKSIK] Python paketi: {pkg_name}")
            missing_pkgs.append(pkg_name)
    if missing_pkgs:
        failures.append("pip install -r requirements.txt")

    # 3. Sistem araçları (Node.js, npx, FFmpeg, ffprobe)
    for name, cmd in SYSTEM_TOOLS:
        exe = shutil.which(cmd[0])
        if not exe:
            print(f"[EKSIK] Sistem aracı: {name}")
            failures.append(f"{name} kurun (Node.js veya winget install Gyan.FFmpeg)")
            continue
        try:
            res = subprocess.run([exe, *cmd[1:]], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=10)
            first_line = (res.stdout or res.stderr or "").strip().splitlines()[0] if (res.stdout or res.stderr) else "hazır"
            print(f"[OK]   {name}: {first_line[:70]}")
        except Exception as e:
            print(f"[HATA] {name} çalıştırılamadı: {e}")
            failures.append(f"{name} kurulumunu doğrulayın")

    # 4. Yazılabilir çalışma klasörleri
    for sub in ("uretimler", "nihai-ciktilar"):
        p = ROOT_DIR / sub
        try:
            p.mkdir(parents=True, exist_ok=True)
            probe = p / ".write_test.tmp"
            probe.write_text("ok", encoding="utf-8")
            probe.unlink()
            print(f"[OK]   Yazılabilir klasör: {sub}/")
        except Exception as e:
            print(f"[HATA] Klasör yazılabilir değil ({sub}/): {e}")
            failures.append(f"{sub}/ klasör izinlerini kontrol edin")

    # 5. İsteğe bağlı .env ve telemetri bilgisi
    env_path = ROOT_DIR / ".env"
    if env_path.exists():
        print("[OK]   .env dosyası mevcut")
    else:
        print("[BİLGİ] .env bulunamadı (isteğe bağlı: .env.ornek dosyasını .env yapabilirsiniz; DO_NOT_TRACK=1 önerilir)")

    print("-" * 64)
    if failures:
        print("SONUÇ: Eksik veya hatalı bileşenler bulundu:")
        for item in dict.fromkeys(failures):
            print(f"  -> {item}")
        sys.exit(1)

    print("SONUÇ: Tüm zorunlu bağımlılıklar hazır!")
    sys.exit(0)


if __name__ == "__main__":
    main()
