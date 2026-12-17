#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
efekt_profil.py — Konuşmasız SFX katmanının konuşmaya göre akustik profilini ölçer.
Ölçülenler: dakikada efekt bölgesi sayısı, tepe - konuşma medyanı (dB), spektral ağırlık merkezi (Hz),
telefon bandı (500 Hz - 8 kHz) farkı ve 1-4 kHz konuşma bandındaki pay.

Kullanım:
  python araclar\\ses\\efekt_profil.py --efekt <sfx.wav> --konusma <ses.wav> [--kazanc -6.0] [--bas SN --son SN] [--json cikti.json]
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


def oku(yol, bas=0.0, sure=0.0, sr=24000):
    k = ["ffmpeg", "-nostdin", "-v", "error"]
    if bas:
        k += ["-ss", str(bas)]
    if sure:
        k += ["-t", str(sure)]
    k += ["-i", yol, "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"]
    return np.frombuffer(subprocess.run(k, capture_output=True, check=True).stdout, np.float32).copy()


def stft(x, sr, n=1024, h=240):
    nfr = (len(x) - n) // h
    if nfr <= 0:
        return np.zeros((0, n // 2 + 1), dtype=np.float32), np.fft.rfftfreq(n, 1.0 / sr)
    w = np.hanning(n).astype(np.float32)
    out = np.empty((nfr, n // 2 + 1), dtype=np.float32)
    for s in range(0, nfr, 20000):
        i = np.arange(s, min(nfr, s + 20000))[:, None] * h + np.arange(n)[None, :]
        out[s:s + len(i)] = np.abs(np.fft.rfft(x[i] * w, axis=1)) ** 2
    return out, np.fft.rfftfreq(n, 1.0 / sr)


def bant(S, f, lo, hi):
    return 10.0 * np.log10(S[:, (f >= lo) & (f < hi)].sum(1) + 1e-12)


def efekt_profili(efekt_yol, konusma_yol, kazanc=0.0, bas=0.0, son=0.0):
    """SFX ve konuşma seslerini karşılaştırarak efekt profili sözlüğü döndürür."""
    sure = (son - bas) if son else 0.0
    ef = oku(efekt_yol, bas, sure) * (10.0 ** (kazanc / 20.0))
    kon = oku(konusma_yol, bas, sure)
    n = min(len(ef), len(kon))
    sr = 24000
    S, f = stft(ef[:n], sr)
    K, _ = stft(kon[:n], sr)
    n_fr = min(len(S), len(K))
    if n_fr == 0:
        return {"sure_sn": 0.0, "efekt_bolgesi": 0}
    S = S[:n_fr]
    K = K[:n_fr]
    e = bant(S, f, 20, 12000)
    k = bant(K, f, 20, 12000)
    T = n_fr * 0.01
    aktif = k[k > np.percentile(k, 50)]
    kmed = float(np.median(aktif)) if len(aktif) else float(np.median(k))
    idx = np.where(e > kmed - 45.0)[0]
    ev = []
    if len(idx):
        s = p = idx[0]
        for i in idx[1:]:
            if i - p > 25:
                ev.append((s, p))
                s = i
            p = i
        ev.append((s, p))
    ev = [(x, y) for x, y in ev if y - x >= 3]
    r = {"sure_sn": round(T, 1), "efekt_bolgesi": len(ev)}
    if ev:
        pk = np.array([e[x:y + 1].max() for x, y in ev]) - kmed
        cen = np.array([(S[x:y + 1].sum(0) * f).sum() / max(1e-12, S[x:y + 1].sum()) for x, y in ev])
        st = np.array([x * 0.01 for x, y in ev])
        ep = bant(S, f, 500, 8000)
        kp = bant(K, f, 500, 8000)
        kp_aktif = kp[k > np.percentile(k, 50)]
        kpmed = float(np.median(kp_aktif)) if len(kp_aktif) else float(np.median(kp))
        pkp = np.array([ep[x:y + 1].max() - kpmed for x, y in ev])
        B = [(20, 150), (150, 400), (400, 1000), (1000, 2500), (2500, 6000), (6000, 12000)]
        bask = []
        for x, y in ev:
            P = S[x:y + 1].sum(0)
            bask.append(int(np.argmax([P[(f >= lo) & (f < hi)].sum() for lo, hi in B])))
        bask = np.bincount(bask, minlength=6)
        gaps = np.diff(np.r_[0.0, st, T])
        r.update(
            dakikada=round(len(ev) / max(0.1, T) * 60.0, 1),
            tepe_konusmaya_medyan_db=round(float(np.median(pk)), 1),
            tepe_p10_db=round(float(np.percentile(pk, 10)), 1),
            tepe_p90_db=round(float(np.percentile(pk, 90)), 1),
            yayilim_p90_p10_db=round(float(np.percentile(pk, 90) - np.percentile(pk, 10)), 1),
            agirlik_merkezi_medyan_hz=int(np.median(cen)),
            baskin_bant_yuzde={
                "<150": int(round(100 * bask[0] / len(ev))),
                "150-400": int(round(100 * bask[1] / len(ev))),
                "400-1k": int(round(100 * bask[2] / len(ev))),
                "1k-2k5": int(round(100 * bask[3] / len(ev))),
                "2k5-6k": int(round(100 * bask[4] / len(ev))),
                ">6k": int(round(100 * bask[5] / len(ev))),
            },
            telefon_tepe_konusmaya_medyan_db=round(float(np.median(pkp)), 1),
            telefon_m25_alti=int(np.sum(pkp < -25)),
            en_uzun_bosluk_sn=round(float(gaps.max()), 1),
            bosluk_15sn_ustu=int(np.sum(gaps > 15)),
        )
        kb = bant(K, f, 1000, 4000)
        eb = bant(S, f, 1000, 4000)
        w = 10
        m = len(kb) // w
        if m > 0:
            kb2 = 10.0 * np.log10((10.0 ** (kb[:m * w] / 10.0)).reshape(m, w).mean(1))
            eb2 = 10.0 * np.log10((10.0 ** (eb[:m * w] / 10.0)).reshape(m, w).mean(1))
            ka = kb2 > np.median(kb2) - 10.0
            if np.any(ka):
                r["konusma_bandi_pay_p10_db"] = round(float(np.percentile(kb2[ka] - eb2[ka], 10)), 1)
        r["olaylar"] = [
            [round(bas + x * 0.01, 2), round((y - x) * 0.01, 2), round(float(p), 1), int(c)]
            for (x, y), p, c in zip(ev, pk, cen)
        ]
    return r


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("--efekt", required=True, help="SFX ses dosyası")
    a.add_argument("--konusma", required=True, help="Konuşma ses dosyası")
    a.add_argument("--kazanc", type=float, default=0.0, help="Efekt katmanı dB kazanç (ör. -6.0)")
    a.add_argument("--bas", type=float, default=0.0, help="Başlangıç saniyesi")
    a.add_argument("--son", type=float, default=0.0, help="Bitiş saniyesi")
    a.add_argument("--json", help="JSON çıktı yolu")
    A = a.parse_args()

    r = efekt_profili(A.efekt, A.konusma, kazanc=A.kazanc, bas=A.bas, son=A.son)
    if A.json:
        os.makedirs(os.path.dirname(os.path.abspath(A.json)), exist_ok=True)
        with open(A.json, "w", encoding="utf-8") as f:
            json.dump(r, f, ensure_ascii=False, indent=1)
    print(json.dumps({x: r[x] for x in r if x != "olaylar"}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
