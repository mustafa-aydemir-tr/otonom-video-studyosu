#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ses_olc.py — Ses veya videodaki ses izini ölçer:
kırpılma (clipping), düz tepeler, gürültü tabanı, 50/100 Hz şebeke uğultusu,
spektral ton dengesi, kaba SNR ve EBU R128 (LUFS / LRA / True Peak).

Kullanım:
  python araclar\\ses\\ses_olc.py <ses_veya_video> [--bas SN --bit SN] [--iz 0] [--hedef-lufs -16.0] [--max-tp -1.0] [--json cikti.json]
"""
import argparse
import json
import os
import re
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


def ses_olc(dosya, bas=None, bit=None, iz=0, hedef_lufs=None, max_tp=None):
    """Ses/video dosyasındaki ses izini akış hâlinde ölçer ve sözlük döndürür."""
    zam = (["-ss", str(bas)] if bas is not None else []) + (
        ["-t", str(bit - (bas or 0))] if bit is not None else []
    )
    cmd = [
        "ffmpeg", "-nostdin", "-v", "error", *zam,
        "-i", dosya, "-map", f"0:a:{iz}",
        "-ac", "1", "-ar", str(SR), "-f", "f32le", "-",
    ]
    N = 8192
    h = np.hanning(N)
    P = np.zeros(N // 2 + 1)
    nsp = 0
    tepe = 0.0
    kirpik = 0
    duz_dizi = 0
    en_uzun_duz = 0
    kirpik_sn = {}
    r50 = []
    toplam = 0
    kalan = np.zeros(0, np.float32)

    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    try:
        while True:
            b = p.stdout.read(SR * 4 * 5)
            if not b:
                break
            x = np.frombuffer(b, "<f4")
            t0 = toplam / SR + (bas or 0.0)
            toplam += len(x)
            ax = np.abs(x)
            if len(x):
                tepe = max(tepe, float(ax.max()))
            k = ax >= 0.9886
            kirpik += int(k.sum())
            if np.any(k):
                sn, adet = np.unique((np.nonzero(k)[0] / SR + t0).astype(int), return_counts=True)
                for s_, c_ in zip(sn, adet):
                    kirpik_sn[int(s_)] = kirpik_sn.get(int(s_), 0) + int(c_)
            yuk = ax > 0.89
            es = np.r_[False, (np.diff(x) == 0)] & yuk
            if len(es):
                d = np.diff(np.r_[0, es.astype(np.int8), 0])
                bas_i = np.nonzero(d == 1)[0]
                bit_i = np.nonzero(d == -1)[0]
                uz = bit_i - bas_i + 1
                duz_dizi += int(np.sum(uz >= 3))
                if len(uz):
                    en_uzun_duz = max(en_uzun_duz, int(uz.max()))
            w = int(0.05 * SR)
            n = len(x) // w
            if n:
                r50.append(10.0 * np.log10((x[: n * w].reshape(n, w).astype(np.float64) ** 2).mean(1) + 1e-20))
            y = np.concatenate([kalan, x])
            i = 0
            while i + N <= len(y):
                P += np.abs(np.fft.rfft(y[i:i + N] * h)) ** 2
                nsp += 1
                i += N // 2
            kalan = y[i:]
    finally:
        if p.stdout:
            p.stdout.close()
        p.wait()

    if toplam == 0:
        raise RuntimeError(f"Ses okunamadı (izi kontrol et: --iz {iz}): {dosya}")

    r = np.concatenate(r50) if r50 else np.array([-120.0])
    act = r[r > -75.0]
    f = np.fft.rfftfreq(N, 1.0 / SR)
    db = lambda v: 10.0 * np.log10(v + 1e-20)
    band = lambda lo, hi: db(np.sum(P[(f >= lo) & (f < hi)]))
    ref = band(500, 2000)

    def cizgi(f0):
        i = int(np.argmin(np.abs(f - f0)))
        lo = max(0, i - 12)
        hi = min(len(P), i + 13)
        nb = np.r_[P[lo:max(lo, i - 4)], P[min(hi, i + 5):hi]]
        if len(nb) == 0:
            return 0.0
        return float(db(P[max(0, i - 1):min(len(P), i + 2)].max()) - db(np.median(nb)))

    e_proc = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-nostats", *zam, "-i", dosya,
            "-map", f"0:a:{iz}", "-af", "ebur128=peak=true", "-f", "null", "-",
        ],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    e_err = e_proc.stderr or ""
    idx_sum = e_err.rfind("Summary:")
    oz = e_err[idx_sum:] if idx_sum != -1 else e_err

    def g(k):
        m = re.search(k + r":\s+(-?[\d.]+|-inf)", oz)
        if not m or m.group(1) == "-inf":
            return None
        return float(m.group(1))

    O = {
        "dosya": os.path.abspath(dosya),
        "sure_sn": round(toplam / SR, 2),
        "tepe_dBFS": round(20.0 * np.log10(tepe + 1e-12), 2),
        "kirpik_ornek_ge_-0.1dBFS": kirpik,
        "duz_tepe_dizisi_ge3": duz_dizi,
        "en_uzun_duz_tepe_ornek": en_uzun_duz,
        "en_cok_kirpik_saniyeler": sorted(kirpik_sn.items(), key=lambda kv: -kv[1])[:8],
        "gurultu_tabani_dBFS_p10_50ms": round(float(np.percentile(act, 10)), 1) if len(act) else None,
        "konusma_dBFS_p90_50ms": round(float(np.percentile(r, 90)), 1),
    }
    O["snr_kaba_dB"] = (
        round(O["konusma_dBFS_p90_50ms"] - O["gurultu_tabani_dBFS_p10_50ms"], 1)
        if O["gurultu_tabani_dBFS_p10_50ms"] is not None
        else None
    )
    for lo, hi, ad in [
        (20, 60, "20-60Hz_gumbur"),
        (60, 150, "60-150Hz"),
        (150, 350, "150-350Hz_bogukluk"),
        (2000, 5000, "2-5kHz_sertlik"),
        (5000, 9000, "5-9kHz_islik"),
        (9000, 16000, "9-16kHz_hava"),
    ]:
        O[ad + "_rel_dB"] = round(float(band(lo, hi) - ref), 1)
    O["50Hz_cizgi_dB"] = round(cizgi(50), 1)
    O["100Hz_cizgi_dB"] = round(cizgi(100), 1)
    O["LUFS_I"] = g("I")
    O["LRA_LU"] = g("LRA")
    O["gercek_tepe_dBTP"] = g("Peak")

    U = []
    if duz_dizi or kirpik:
        U.append(
            f"KAYIT KIRPILMIŞ: {kirpik} örnek >= -0.1 dBFS, {duz_dizi} düz tepe dizisi "
            f"(en uzun {en_uzun_duz} örnek = {en_uzun_duz / 48:.1f} ms)."
        )
    if max(O["50Hz_cizgi_dB"], O["100Hz_cizgi_dB"]) >= 10.0:
        U.append(
            f"Şebeke uğultusu: 50 Hz {O['50Hz_cizgi_dB']} dB / 100 Hz {O['100Hz_cizgi_dB']} dB komşu bantların üstünde."
        )
    if O["snr_kaba_dB"] is not None and O["snr_kaba_dB"] < 25.0:
        U.append(f"Gürültülü: kaba SNR {O['snr_kaba_dB']} dB (< 25 dB).")
    if hedef_lufs is not None and O["LUFS_I"] is not None:
        fark = abs(O["LUFS_I"] - hedef_lufs)
        if fark > 1.5:
            U.append(f"LUFS sapması: ölçülen {O['LUFS_I']} LUFS, hedef {hedef_lufs} LUFS (fark {fark:.1f} LU).")
    if max_tp is not None and O["gercek_tepe_dBTP"] is not None and O["gercek_tepe_dBTP"] > max_tp:
        U.append(f"True Peak yüksek: {O['gercek_tepe_dBTP']} dBTP (> {max_tp} dBTP).")
    O["uyarilar"] = U
    return O


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("dosya", help="Ses veya video dosyası")
    ap.add_argument("--bas", type=float, help="Başlangıç saniyesi")
    ap.add_argument("--bit", type=float, help="Bitiş saniyesi")
    ap.add_argument("--iz", type=int, default=0, help="Ses izi indeksi (varsayılan: 0)")
    ap.add_argument("--hedef-lufs", type=float, help="Opsiyonel hedef LUFS kontrolü (ör. -16.0)")
    ap.add_argument("--max-tp", type=float, help="Opsiyonel maksimum True Peak (ör. -1.0)")
    ap.add_argument("--json", help="Ölçüm JSON çıktı yolu")
    a = ap.parse_args()

    try:
        O = ses_olc(
            a.dosya, bas=a.bas, bit=a.bit, iz=a.iz,
            hedef_lufs=a.hedef_lufs, max_tp=a.max_tp,
        )
    except RuntimeError as e:
        print(f"HATA: {e}", file=sys.stderr)
        return 1

    for k, v in O.items():
        if k != "uyarilar":
            print(f"{k}: {v}")
    print("\n".join("UYARI: " + u for u in O["uyarilar"]) if O["uyarilar"] else "uyarı yok")
    if a.json:
        os.makedirs(os.path.dirname(os.path.abspath(a.json)), exist_ok=True)
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(O, f, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
