#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
kesim_denetim.py — Konuşma kesimi (jump-cut) sonrası ses kontrolü.

Ne arar:
  sifir   : sesin dijital sıfıra düştüğü >=15 ms'lik yerler; çevresi >-60 dBFS ise "delik" gibi duyulabilir.
  dusus   : konuşmadan sessizliğe geçen kenarda 10 ms içinde >=19 dB düşüş (200-4000 Hz veya 4-10 kHz): hece/kelime sonu kesilmiş olabilir.
  sicrama : sonraki 20 sn ile önceki 20 sn arasında >=2 dB konuşma seviyesi değişimi.
  bosluk  : >2 sn dijital sıfır (sözsüz pay; delik sayılmaz).
  degisen / cikan : --onceki verilmişse iki sürüm arası eklenen/değişen/çıkarılan ses aralıkları.

Kullanım:
  python araclar\\ses\\kesim_denetim.py <master.wav> [--onceki <eski.wav>] [--klip <klasor>] [--json <cikti.json>]
"""
import argparse
import json
import os
import subprocess
import sys
import numpy as np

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

SR = 48000
F = 240  # 5 ms


def oku(yol):
    r = subprocess.run(
        ["ffmpeg", "-v", "error", "-nostdin", "-i", yol, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
        capture_output=True, check=True,
    )
    return np.frombuffer(r.stdout, np.float32)


def zarf(x, f=F):
    n = len(x) // f
    if n == 0:
        return np.zeros(0, dtype=np.float64)
    p = (x[: n * f].astype(np.float64).reshape(n, f) ** 2).mean(1)
    return 10.0 * np.log10(p + 1e-14)


def sa(t):
    return f"{int(t // 60):02d}:{t % 60:06.3f}"


def sifirlar(x, env):
    if len(x) == 0 or len(env) == 0:
        return []
    z = np.abs(x) < 1e-7
    d = np.diff(np.r_[0, z.view(np.int8), 0])
    bas, bit = np.where(d == 1)[0], np.where(d == -1)[0]
    out = []
    for b, e in zip(bas, bit):
        sure = (e - b) / SR
        if sure < 0.015:
            continue
        if b == 0 or e >= len(x) - 1:
            continue
        fb, fe = b // F, e // F
        cevre = np.r_[env[max(0, fb - 40):fb], env[fe + 1:fe + 41]]
        cevre = cevre[cevre > -120.0]
        ton = float(np.median(cevre)) if len(cevre) else -120.0
        if sure > 2.0:
            out.append({"tur": "bosluk", "sn": round(b / SR, 3), "sure_ms": round(sure * 1000)})
            continue
        out.append({
            "tur": "sifir",
            "sn": round(b / SR, 3),
            "sure_ms": round(sure * 1000),
            "cevre_dBFS": round(ton, 1),
            "duyulabilir": bool(ton > -60.0),
        })
    return out


def bantlar(x):
    """10 ms pencere, 5 ms adım: 200-4000 Hz ve 4-10 kHz bant seviyesi + tam bant (dB)."""
    N = 2 * F
    n = (len(x) - N) // F
    if n <= 0:
        empty = np.zeros(0, dtype=np.float64)
        return empty, empty, empty
    f = np.fft.rfftfreq(N, 1.0 / SR)
    orta = (f >= 200) & (f < 4000)
    ince = (f >= 4000) & (f < 10000)
    pen = np.hanning(N)
    M, H, T = [], [], []
    for b in range(0, n, 20000):
        k = np.arange(b, min(n, b + 20000))
        W = x[np.arange(N)[None, :] + F * k[:, None]].astype(np.float64) * pen
        S = np.abs(np.fft.rfft(W, axis=1)) ** 2
        M.append(10.0 * np.log10(S[:, orta].mean(1) + 1e-14))
        H.append(10.0 * np.log10(S[:, ince].mean(1) + 1e-14))
        T.append(10.0 * np.log10((W ** 2).mean(1) + 1e-14))
    return np.concatenate(M), np.concatenate(H), np.concatenate(T)


def dususler(x, esik=19.0):
    M, H, T = bantlar(x)
    n = len(T)
    if n < 20:
        return []
    taban = np.repeat(
        [np.percentile(T[max(0, i - 400):i + 400], 5) for i in range(0, n, 50)],
        50,
    )[:n]
    sus = T < taban + 10.0
    out, i = [], 2
    while i < n - 12:
        if sus[i] and not sus[i - 1] and sus[i:i + 12].all():
            dm, dh = M[i - 2] - M[i], H[i - 2] - H[i]
            if max(dm, dh) >= esik:
                out.append({
                    "tur": "dusus",
                    "sn": round(i * F / SR, 3),
                    "orta_bant_dB": round(float(dm), 1),
                    "ince_bant_dB": round(float(dh), 1),
                })
            i += 12
        i += 1
    return out


def sicramalar(x, L=20, esik=2.0):
    G = 2400  # 50 ms
    n = len(x) // G
    if n < 20 * (2 * L + 1):
        return []
    e = 10.0 * np.log10((x[: n * G].astype(np.float64).reshape(n, G) ** 2).mean(1) + 1e-14)
    s = []
    for k in range(n // 20):
        a = e[k * 20:(k + 1) * 20]
        a = a[a > -40.0]
        s.append(float(np.median(a)) if len(a) >= 5 else np.nan)
    s = np.array(s)
    if len(s) <= 2 * L:
        return []
    d = np.full(len(s), np.nan)
    for t in range(L, len(s) - L):
        if np.isfinite(s[t:t + L]).any() and np.isfinite(s[t - L:t]).any():
            d[t] = np.nanmedian(s[t:t + L]) - np.nanmedian(s[t - L:t])
    out, son = [], -10 ** 9
    for t in range(L, len(s) - L):
        if (
            np.isfinite(d[t])
            and abs(d[t]) >= esik
            and abs(d[t]) == np.nanmax(np.abs(d[max(L, t - L):t + L]))
            and t - son > L
        ):
            out.append({"tur": "sicrama", "sn": float(t), "fark_dB": round(float(d[t]), 1)})
            son = t
    return out


def iz(x):
    G = 2400
    n = len(x) // G
    if n == 0:
        return np.zeros(0, dtype=np.float64)
    e = np.maximum(10.0 * np.log10((x[: n * G].astype(np.float64).reshape(n, G) ** 2).mean(1) + 1e-14), -80.0)
    kon = e[e > -45.0]
    med = float(np.median(kon)) if len(kon) else -30.0
    return e - med


def degisenler(x, eski, P=20, ADIM=10):
    A, B = iz(eski), iz(x)
    if len(A) < P or len(B) < P:
        return []
    W = np.lib.stride_tricks.sliding_window_view(B, P)
    kapsandi = np.zeros(len(B), bool)
    farkli = np.zeros(len(B), bool)
    cikan = []
    beklenen = 0
    sira = list(range(0, len(A) - P + 1, ADIM))
    if sira and sira[-1] != len(A) - P:
        sira.append(len(A) - P)
    for i in sira:
        c = A[i:i + P]
        en_iyi = None
        for yaricap in (200, 1200):
            lo, hi = max(0, beklenen - yaricap), min(len(W), beklenen + yaricap)
            if hi <= lo:
                continue
            mad = np.abs(W[lo:hi] - c).mean(1)
            j = int(np.argmin(mad + 1e-4 * np.abs(np.arange(lo, hi) - beklenen)))
            if mad[j] < 3.0:
                en_iyi = lo + j
                break
        if en_iyi is None:
            cikan.append(min(beklenen, len(B) - 1))
            beklenen += ADIM
            continue
        kapsandi[en_iyi:en_iyi + P] = True
        farkli[en_iyi:en_iyi + P] |= np.abs(B[en_iyi:en_iyi + P] - c) > 12.0
        beklenen = en_iyi + ADIM
    deg = (~kapsandi) | farkli
    out = []
    d = np.diff(np.r_[0, deg.astype(np.int8), 0])
    ar = [[s * 0.05, e * 0.05] for s, e in zip(np.where(d == 1)[0], np.where(d == -1)[0])]
    birlesik = []
    for s, e in ar:
        if birlesik and s - birlesik[-1][1] < 0.5:
            birlesik[-1][1] = e
        else:
            birlesik.append([s, e])
    for s, e in birlesik:
        out.append({"tur": "degisen", "sn": round(s, 2), "sure_ms": round((e - s) * 1000)})
    son = -10.0
    for k in cikan:
        t = round(k * 0.05, 2)
        if t - son > 1.5:
            out.append({"tur": "cikan", "sn": t})
        son = t
    return out


def kesim_denetle(dosya, onceki=None, klip_klasoru=None):
    """Verilen ses dosyasında kesim kusurlarını (sıfır deliği, ani düşüş, seviye sıçraması) tarar."""
    x = oku(dosya)
    env = zarf(x)
    bul = sifirlar(x, env) + dususler(x) + sicramalar(x)
    if onceki:
        bul += degisenler(x, oku(onceki))
    bul.sort(key=lambda r: r["sn"])
    say = {t: sum(r["tur"] == t for r in bul) for t in ("sifir", "dusus", "sicrama", "degisen", "cikan", "bosluk")}
    if klip_klasoru:
        os.makedirs(klip_klasoru, exist_ok=True)
        for r in bul:
            if r["tur"] == "bosluk" or (r["tur"] == "sifir" and not r["duyulabilir"]):
                continue
            bas = max(0.0, r["sn"] - 1.5)
            sure = 3.0 + (r.get("sure_ms", 0) / 1000.0 if r["tur"] == "degisen" else 0.0)
            ad = os.path.join(klip_klasoru, f"{r['tur']}-{sa(r['sn']).replace(':', '.')}.mp3")
            subprocess.run(
                [
                    "ffmpeg", "-v", "error", "-nostdin", "-y",
                    "-ss", f"{bas:.3f}", "-t", f"{sure:.3f}", "-i", dosya,
                    "-c:a", "libmp3lame", "-q:a", "4", ad,
                ],
                check=True,
            )
    return {
        "master": os.path.abspath(dosya),
        "sure_sn": round(len(x) / SR, 3),
        "sayilar": say,
        "sifir_duyulabilir": sum(1 for r in bul if r["tur"] == "sifir" and r.get("duyulabilir")),
        "adaylar": bul,
    }


def main():
    p = argparse.ArgumentParser(description="Konuşma kesimi (jump-cut) denetim aracı.")
    p.add_argument("master", help="Denetlenecek WAV/MP3 ses dosyası")
    p.add_argument("--onceki", help="Karşılaştırılacak önceki sürüm ses dosyası")
    p.add_argument("--klip", help="Şüpheli anlar için 3 sn'lik MP3 kliplerin yazılacağı klasör")
    p.add_argument("--json", help="JSON rapor çıktı yolu")
    a = p.parse_args()

    res = kesim_denetle(a.master, onceki=a.onceki, klip_klasoru=a.klip)
    say = res["sayilar"]
    print(f"{a.master}: {res['sure_sn']:.3f} sn · " + " · ".join(f"{t} {n}" for t, n in say.items()))
    sd = [r for r in res["adaylar"] if r["tur"] == "sifir"]
    if sd:
        print(
            f"  dijital sıfır: {res['sifir_duyulabilir']} tanesi duyulabilir (çevre > -60 dBFS), "
            f"toplam {sum(r['sure_ms'] for r in sd) / 1000:.1f} sn"
        )
    for r in res["adaylar"]:
        ek = {k: v for k, v in r.items() if k not in ("tur", "sn")}
        print(f"  {sa(r['sn'])}  {r['tur']:<8} " + " ".join(f"{k}={v}" for k, v in ek.items()))
    if a.klip:
        print(f"  klipler: {a.klip}")
    if a.json:
        os.makedirs(os.path.dirname(os.path.abspath(a.json)), exist_ok=True)
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
