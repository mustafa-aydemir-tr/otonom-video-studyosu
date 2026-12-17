#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
Otonom Video Stüdyosu — Sahne Duyarlı Prosedürel Arkaplan Müziği Sentezleyici
Dosya: araclar\ses\muzik_uret.py

GÖREVİ:
Harici MP3 kullanılmak istenmeyen özel projelerde veya telifsiz özgün atmosfer gerektiğinde
(dram, haber, ambient, lofi, chip tarzlarında) sıfırdan NumPy + FFT ile sahne geçişlerine
ve vurgu anlarına duyarlı müzik sentezler, 0.8-3kHz konuşma bandını oyar (konusma_oyugu).

Kullanım:
  python araclar\ses\muzik_uret.py <hedef_klasor_veya_manifest.json> --tarz dram --sure 60
"""
import argparse
import json
import os
import subprocess
import sys
import wave
import numpy as np

if sys.stdout.encoding != "utf-8":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

SR = 48000
FPS = 30
rng = np.random.default_rng(11)


def mtof(m):
    return 440.0 * (2 ** ((m - 69) / 12.0))


def zaman(sure):
    return np.arange(int(sure * SR)) / SR


def zarf(t, a=0.005, tau=1.0, dur=1.0, r=0.2):
    e = np.minimum(t / a, 1.0) * np.exp(-t / tau)
    return e * np.clip(1 - (t - dur) / r, 0, 1)


def fft_filtre(x, alt=None, ust=None, egim=2):
    X = np.fft.rfft(x, axis=0)
    f = np.fft.rfftfreq(x.shape[0], 1 / SR)
    g = np.ones_like(f)
    if ust:
        g *= 1 / np.sqrt(1 + (f / ust) ** (2 * egim))
    if alt:
        g *= 1 / np.sqrt(1 + (alt / np.maximum(f, 1e-3)) ** (2 * egim))
    X *= g[:, None] if x.ndim == 2 else g
    return np.fft.irfft(X, x.shape[0], axis=0)


def reverb(x, sure=2.2, yogunluk=1.0):
    n = int(sure * SR)
    t = np.arange(n) / SR
    ir = np.stack([rng.normal(0, 1, n), rng.normal(0, 1, n)], 1) * np.exp(-t * 6.9 / sure)[:, None]
    ir[: int(0.012 * SR)] = 0
    ir = fft_filtre(ir, alt=200, ust=6000)
    ir /= np.sqrt((ir ** 2).sum(0))
    blok = 1 << 16
    nfft = 1 << int(np.ceil(np.log2(blok + n)))
    H = np.fft.rfft(ir, nfft, axis=0)
    out = np.zeros((x.shape[0] + n, 2))
    mono = x.mean(1) if x.ndim == 2 else x
    for i in range(0, len(mono), blok):
        p = mono[i:i + blok]
        Y = np.fft.irfft(np.fft.rfft(p, nfft)[:, None] * H, nfft, axis=0)
        m = min(len(p) + n, out.shape[0] - i)
        out[i:i + m] += Y[:m]
    return out[: x.shape[0]] * yogunluk


class Kanal:
    def __init__(self, sure):
        self.b = np.zeros((int((sure + 4) * SR), 2), np.float32)

    def ekle(self, sig, t, pan=0.0, kazanc=1.0):
        i = int(t * SR)
        if i >= len(self.b) or i < 0:
            return
        sig = sig[: len(self.b) - i] * kazanc
        a = (pan + 1) * np.pi / 4
        self.b[i:i + len(sig), 0] += sig * np.cos(a)
        self.b[i:i + len(sig), 1] += sig * np.sin(a)


def katmanli(f, t, harm, genlik):
    s = np.zeros_like(t)
    for k in harm:
        if f * k > 14000:
            break
        s += genlik(k) * np.sin(2 * np.pi * f * k * t + k * 0.7)
    return s


def pad(f, dur):
    t = zaman(dur + 1.4)
    s = sum(katmanli(f * (2 ** (c / 1200)), t, range(1, 14), lambda k: 1 / k) for c in (-8, 0, 8)) / 3
    e = np.minimum(t / 0.7, 1) * np.clip(1 - (t - dur) / 1.3, 0, 1)
    return s * e * 0.5


def sin_bas(f, dur):
    t = zaman(dur + 0.1)
    s = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)
    return np.tanh(1.6 * s) * zarf(t, 0.008, 0.9, dur, 0.08) * 0.8


def can(f, dur=2.5):
    t = zaman(dur)
    I = 1.3 * np.exp(-t * 1.6)
    s = np.sin(2 * np.pi * f * t + I * np.sin(2 * np.pi * 3.5 * f * t))
    return s * zarf(t, 0.003, 1.6, dur, 0.5)


def pluck(f, dur):
    t = zaman(dur + 0.3)
    s = sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (4 + 1.4 * k)) / k for k in range(1, 11) if f * k < 14000)
    return s * zarf(t, 0.002, 2.0, dur, 0.1)


def kick(guc=1.0):
    t = zaman(0.5)
    fr = 44 + 80 * np.exp(-t * 30)
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 7)
    s += rng.normal(0, 1, len(t)) * np.exp(-t * 400) * 0.25
    return s * guc


def rim(guc=1.0):
    t = zaman(0.12)
    return (np.sin(2 * np.pi * 1650 * t) * np.exp(-t * 70) + fft_filtre(rng.normal(0, 1, len(t)), alt=2000) * np.exp(-t * 90) * 0.4) * guc


def hat(guc=1.0, acik=False):
    t = zaman(0.3 if acik else 0.08)
    return fft_filtre(rng.normal(0, 1, len(t)), alt=7000) * np.exp(-t * (12 if acik else 60)) * guc


def piyano(f, dur, vel=0.5, kayma=0.0):
    L = min(dur + 1.4, 7.0)
    t = zaman(L)
    f = f * (2 ** (kayma / 1200))
    B = 0.00035 * ((f / 261.6) ** 0.5)
    tau0 = 2.6 * ((261.6 / f) ** 0.45)
    s = np.zeros_like(t)
    for k in range(1, 17):
        fk = f * k * np.sqrt(1 + B * k * k)
        if fk > 9000:
            break
        a = (vel ** (0.4 + 0.09 * k)) / (k ** 1.15)
        tau = tau0 / (1 + 0.32 * (k - 1))
        e = 0.65 * np.exp(-t / (tau * 0.22)) + 0.35 * np.exp(-t / tau)
        teller = (-1.6, 1.9) if k <= 6 else (0.0,)
        for c in teller:
            s += a / len(teller) * e * np.sin(2 * np.pi * fk * (2 ** (c / 1200)) * t + k * 1.3)
    n = int(0.012 * SR)
    s[:n] += fft_filtre(rng.normal(0, 1, n), alt=1200, ust=5000) * np.exp(-np.arange(n) / SR / 0.003) * 0.25 * vel
    damper = np.where(t < dur, 1.0, np.exp(-(t - dur) / 0.18))
    return s * damper * np.minimum(t / 0.002, 1) * 0.6


def yayli(f, dur, guc=1.0):
    t = zaman(dur + 1.2)
    vib = 1 + 0.0035 * np.sin(2 * np.pi * 5.2 * t + rng.uniform(0, 6))
    s = np.zeros_like(t)
    for c in (-9, -3, 4, 10):
        fc = f * (2 ** (c / 1200))
        faz = 2 * np.pi * np.cumsum(fc * vib) / SR
        for k in range(1, 12):
            if fc * k > 7000:
                break
            s += np.sin(k * faz + c) / k
    e = (np.minimum(t / 0.55, 1) ** 1.5) * np.clip(1 - (t - dur) / 1.1, 0, 1)
    return s * e * 0.12 * guc


def konusma_oyugu(x, db=-5.5):
    X = np.fft.rfft(x, axis=0)
    f = np.maximum(np.fft.rfftfreq(x.shape[0], 1 / SR), 1)
    g = 1 - (1 - (10 ** (db / 20))) * np.exp(-((np.log(f / 1600) ** 2) / (2 * (0.5 ** 2))))
    return np.fft.irfft(X * g[:, None], x.shape[0], axis=0)


A_MAJ = [(41, [57, 60, 64, 67]), (40, [55, 59, 62, 64]), (38, [53, 57, 60, 64]), (36, [55, 59, 62, 64])]
DRAM_A = [(36, [60, 63, 67, 74]), (32, [56, 60, 63, 67]), (31, [58, 63, 67, 70]), (29, [56, 60, 63, 65])]


def uret_muzik(tarz, sure):
    bpm = {"dram": 70, "haber": 100, "ambient": 64}.get(tarz, 80)
    beat = 60.0 / bpm
    bar = beat * 4
    on6 = beat / 4
    n_bar = int(np.ceil(sure / bar)) + 1
    davul, bas, tus, ust = (Kanal(sure) for _ in range(4))

    for b in range(n_bar):
        t0 = b * bar
        son = b >= n_bar - 2
        if tarz == "dram":
            kok, v = DRAM_A[b % 4]
            for m in (kok + 12, kok + 19):
                tus.ekle(piyano(mtof(m), bar, 0.45, 3), t0, pan=-0.25)
            for i, m in enumerate(v):
                tus.ekle(piyano(mtof(m), bar - i * (beat / 2), 0.36, 3), t0 + i * (beat / 2), pan=-0.2 + 0.12 * i)
            if b >= 1:
                for m, pan in ((kok + 12, -0.35), (v[1] + 12, 0.25), (v[3] + 12, 0.4)):
                    ust.ekle(yayli(mtof(m), bar * 1.05, 0.8), t0, pan=pan)
            if b >= 2 and not son:
                davul.ekle(kick(0.65), t0)
                bas.ekle(sin_bas(mtof(kok), beat * 2.4), t0)
        elif tarz == "ambient":
            kok, sesler = A_MAJ[(b // 2) % 4]
            if b % 2 == 0:
                for m in [kok + 12] + sesler:
                    tus.ekle(pad(mtof(m), bar * 1.95), t0, pan=rng.uniform(-0.4, 0.4))
                bas.ekle(sin_bas(mtof(kok), bar * 1.9) * 0.55, t0)
            if not son and rng.random() < 0.65:
                ust.ekle(can(mtof(int(rng.choice([72, 74, 76, 79, 81])))), t0 + beat, pan=rng.uniform(-0.5, 0.5))
        else:  # haber / editoryal
            kok, sesler = A_MAJ[b % 4]
            kalip = [0, 2, 3, 2, 1, 2, 3, 2]
            if not son:
                for i in range(0, 16, 2):
                    m = sesler[kalip[(i // 2) % 8]] + 12
                    ust.ekle(pluck(mtof(m), on6 * 1.6), t0 + i * on6, pan=0.25 if (i // 2) % 2 else -0.25, kazanc=0.6)
            for m in sesler[:3]:
                tus.ekle(pad(mtof(m), bar * 0.98), t0, pan=0)
            bas.ekle(sin_bas(mtof(kok), beat * 1.8), t0)
            if b >= 1 and not son:
                davul.ekle(kick(0.55), t0)
                davul.ekle(rim(0.28), t0 + 2 * beat)
                for i in range(0, 16, 2):
                    davul.ekle(hat(0.14), t0 + i * on6, pan=0.3)

    karisim = davul.b * 0.3 + bas.b * 0.3 + tus.b * 0.5 + ust.b * 0.35
    karisim = fft_filtre(karisim, alt=45, ust=9500)
    karisim += reverb(tus.b * 0.4 + ust.b * 0.3, sure=2.2) * 0.25
    karisim = konusma_oyugu(karisim, db=-5.5)

    n = int(sure * SR)
    karisim = karisim[:n]
    t = np.arange(n) / SR
    g = np.clip(t / 1.2, 0, 1) * np.clip((sure - t) / 2.2, 0, 1)
    karisim *= g[:, None]
    return np.tanh(karisim * 1.2) / 1.2


def main():
    ap = argparse.ArgumentParser(description="Prosedürel telifsiz arka plan müziği sentezleyici.")
    ap.add_argument("cikis", help="Çıktı WAV dosya yolu")
    ap.add_argument("--tarz", choices=["dram", "haber", "ambient"], default="dram")
    ap.add_argument("--sure", type=float, default=60.0, help="Süre (sn)")
    args = ap.parse_args()

    x = uret_muzik(args.tarz, args.sure)
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.9
    os.makedirs(os.path.dirname(os.path.abspath(args.cikis)), exist_ok=True)
    with wave.open(args.cikis, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())
    print(f"🎼 [PROSEDÜREL MÜZİK ÜRETİLDİ]: {args.cikis} ({args.tarz}, {args.sure:.1f}s, FFT konuşma oyuklu)")


if __name__ == "__main__":
    main()
