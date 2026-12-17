#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
kare_denetle.py — Render sonrası video kare QA aracı.
Donuk kare (donuk), bölgesel kare kaybı/sıçrama (kayip), aykırı yabancı kare (aykiri)
ve sahne birleşim noktası sızıntılarını (birlesim) tespit eder.

Kullanım:
  python araclar\\denetim\\kare_denetle.py <video.mp4> [--mod hepsi|donuk|kayip|aykiri|birlesim] [--fps 30] [--birlesim 10.5 24.0] [--cikti-dir .] [--json rapor.json]
"""
import argparse
from collections import deque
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


def video_fps_bul(video, varsayilan=30.0):
    try:
        r = subprocess.run(
            [
                "ffprobe", "-v", "error", "-select_streams", "v:0",
                "-show_entries", "stream=r_frame_rate",
                "-of", "default=nw=1:nk=1", video,
            ],
            capture_output=True, text=True, encoding="utf-8", errors="replace", check=True,
        )
        txt = r.stdout.strip().splitlines()[0]
        if "/" in txt:
            num, den = txt.split("/", 1)
            return float(num) / max(1.0, float(den))
        return float(txt)
    except Exception:
        return varsayilan


def donuk_kare_tara(video, esik=0.02, fps=None):
    """Hareket akışı ortasında 1+ kare tamamen donmuş anları yakalar."""
    fps = fps or video_fps_bul(video, 30.0)
    komut = [
        "ffmpeg", "-nostdin", "-v", "error", "-i", video, "-vf",
        "scale=320:-1,tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-",
        "-an", "-f", "null", "-",
    ]
    cikti = subprocess.run(
        komut, capture_output=True, text=True, encoding="utf-8", errors="replace",
    ).stdout or ""
    v = [float(s.split("=")[1]) for s in cikti.splitlines() if "YAVG" in s]
    donuk = [
        i for i in range(4, len(v) - 4)
        if v[i] < esik and max(v[i - 4:i]) > 0.15 and max(v[i + 1:i + 5]) > 0.15
    ]
    gruplar = []
    for i in donuk:
        if gruplar and i - gruplar[-1][-1]["kare"] <= 6:
            gruplar[-1].append({"kare": i + 1, "sn": round((i + 1) / fps, 3)})
        else:
            gruplar.append([{"kare": i + 1, "sn": round((i + 1) / fps, 3)}])
    ozet_gruplar = [
        {
            "bas_kare": g[0]["kare"],
            "bit_kare": g[-1]["kare"],
            "bas_sn": g[0]["sn"],
            "bit_sn": g[-1]["sn"],
            "adet": len(g),
        }
        for g in gruplar
    ]
    return {
        "toplam_kare": len(v) + 1 if v else 0,
        "donuk_kare_sayisi": len(donuk),
        "gruplar": ozet_gruplar,
    }


def kare_kaybi_tara(video, bas=0.0, sure=0.0, fps=None):
    """12x8 ızgarada bölgesel yinelenen kare ve sıçrama tespiti."""
    fps = fps or video_fps_bul(video, 30.0)
    G, Y, SX, SY = 480, 270, 12, 8
    DUR, HAR, SIC = 0.06, 0.9, 3.2
    hy, hx = Y // SY, G // SX

    k = ["ffmpeg", "-nostdin", "-v", "error"]
    if bas:
        k += ["-ss", str(bas)]
    k += ["-i", video]
    if sure:
        k += ["-t", str(sure)]
    k += ["-vf", f"scale={G}:{Y},format=gray", "-f", "rawvideo", "-"]

    p = subprocess.Popen(k, stdout=subprocess.PIPE)
    n = G * Y
    D = []
    onceki = None
    try:
        while True:
            b = p.stdout.read(n)
            if len(b) < n:
                break
            f = np.frombuffer(b, np.uint8).reshape(Y, G).astype(np.int16)
            if onceki is not None:
                d = np.abs(f - onceki)[:hy * SY, :hx * SX].reshape(SY, hy, SX, hx).mean(axis=(1, 3))
                D.append(d)
            onceki = f
    finally:
        if p.stdout:
            p.stdout.close()
        p.wait()

    if len(D) < 3:
        return {"toplam_kare": len(D) + 1 if D else 0, "yinelenen": 0, "sicrama": 0, "araliklar": [], "olaylar": []}

    D = np.array(D)
    T = len(D)
    yin = np.zeros((T, SY, SX), bool)
    sic = np.zeros((T, SY, SX), bool)
    yin[1:-1] = (D[1:-1] < DUR) & (D[:-2] > HAR) & (D[2:] > HAR)
    komsu = np.maximum(D[:-2], D[2:])
    sic[1:-1] = (D[1:-1] > SIC * komsu) & (D[:-2] > HAR) & (D[2:] > HAR)

    olay = []
    for t in range(T):
        ny, ns = int(yin[t].sum()), int(sic[t].sum())
        if ny >= 2 or ns >= 3:
            ys, xs = np.where(yin[t] if ny >= 2 else sic[t])
            olay.append({
                "sn": round(bas + (t + 1) / fps, 3),
                "kare": t + 1,
                "tur": "yinelenen" if ny >= 2 else "sicrama",
                "hucre": int(max(ny, ns)),
                "kutu": [int(xs.min() * hx * 4), int(ys.min() * hy * 4), int((xs.max() + 1) * hx * 4), int((ys.max() + 1) * hy * 4)],
            })

    ozet = {}
    for e in olay:
        s = int(e["sn"])
        ozet.setdefault(s, {"yinelenen": 0, "sicrama": 0})[e["tur"]] += 1
    ar = []
    for s in sorted(ozet):
        if ar and s - ar[-1][1] <= 1:
            ar[-1][1] = s
            ar[-1][2] += ozet[s]["yinelenen"]
            ar[-1][3] += ozet[s]["sicrama"]
        else:
            ar.append([s, s, ozet[s]["yinelenen"], ozet[s]["sicrama"]])

    yn = sum(1 for e in olay if e["tur"] == "yinelenen")
    sn = len(olay) - yn
    return {
        "toplam_kare": T + 1,
        "yinelenen": yn,
        "sicrama": sn,
        "araliklar": ar,
        "olaylar": olay[:100],
    }


def aykiri_kare_tara(video, fps=None):
    """Komşularıyla tutarsız 1-5 karelik yabancı/boş kare sızıntılarını akışta yakalar."""
    fps = fps or video_fps_bul(video, 30.0)
    G, Y = 240, 135
    n_bytes = G * Y
    p = subprocess.Popen(
        ["ffmpeg", "-nostdin", "-v", "error", "-i", video, "-vf", f"scale={G}:{Y},format=gray", "-f", "rawvideo", "-"],
        stdout=subprocess.PIPE,
    )
    tampon, taban, toplam, bitti = deque(), 0, 0, False

    def al(i):
        nonlocal bitti, toplam
        while not bitti and i >= taban + len(tampon):
            b = p.stdout.read(n_bytes)
            if len(b) < n_bytes:
                bitti = True
                break
            tampon.append(np.frombuffer(b, np.uint8).astype(np.int16))
            toplam += 1
        j = i - taban
        return tampon[j] if 0 <= j < len(tampon) else None

    def birak(i):
        nonlocal taban
        while taban < i and tampon:
            tampon.popleft()
            taban += 1

    bul = []
    try:
        t = 1
        while al(t + 1) is not None:
            birak(t - 1)
            f_prev = al(t - 1)
            f_cur = al(t)
            giris = float(np.abs(f_prev - f_cur).mean())
            if giris > 4.0:
                for k in range(1, 6):
                    f_next = al(t + k)
                    if f_next is None:
                        break
                    f_end = al(t + k - 1)
                    cikis = float(np.abs(f_end - f_next).mean())
                    atla = float(np.abs(f_prev - f_next).mean())
                    if cikis > 4.0 and atla < 0.35 * min(giris, cikis):
                        bul.append({
                            "bas_kare": t,
                            "kare_sayisi": k,
                            "sn": round(t / fps, 3),
                            "giris_fark": round(giris, 1),
                            "cikis_fark": round(cikis, 1),
                            "atlayarak_fark": round(atla, 1),
                        })
                        t += k
                        break
            t += 1
    finally:
        if p.stdout:
            p.stdout.close()
        p.wait()

    return {"toplam_kare": toplam, "aykiri_sayisi": len(bul), "olaylar": bul}


def birlesim_denetle(video, zamanlar, cikti_dizini=".", fps=None):
    """Belirtilen birleşim saniyelerinde +-6 kare şerit ve sızıntı/ses kontrolü yapar."""
    fps = fps or video_fps_bul(video, 30.0)
    os.makedirs(cikti_dizini, exist_ok=True)
    try:
        import cv2
    except ImportError:
        cv2 = None

    def kareler(n0, n, w, h, gri):
        b = subprocess.run(
            [
                "ffmpeg", "-nostdin", "-v", "error", "-threads", "4",
                "-ss", f"{max(n0 - 0.5, 0) / fps:.6f}", "-i", video,
                "-frames:v", str(n), "-fps_mode", "passthrough",
                "-vf", f"scale={w}:{h}:flags=area",
                "-pix_fmt", "gray" if gri else "bgr24",
                "-f", "rawvideo", "-",
            ],
            capture_output=True, check=True,
        ).stdout
        c = 1 if gri else 3
        x = np.frombuffer(b, np.uint8)
        m = len(x) // (w * h * c)
        return x[: m * w * h * c].reshape((m, h, w) if gri else (m, h, w, c))

    sonuclar = []
    hata_sayisi = 0
    for J in zamanlar:
        nj = int(round(J * fps))
        n0 = max(0, nj - 6)
        g = kareler(n0, 14, 320, 180, True).astype(np.float32)
        if len(g) < 2:
            continue
        d = [0.0] + [float(np.abs(g[i] - g[i - 1]).mean()) for i in range(1, len(g))]
        med = float(np.median(d[1:])) + 1e-6
        kes = [n0 + i for i in range(1, len(d)) if d[i] > max(8.0 * med, 12.0)]
        sizinti = len(kes) > 1 and (kes[1] - kes[0]) <= 6
        if sizinti:
            hata_sayisi += 1

        serit_yol = None
        if cv2 is not None:
            im = kareler(n0, 13, 320, 180, False)
            satir = []
            for i, k in enumerate(im):
                k = k.copy()
                cv2.putText(k, f"{n0 + i} d={d[i]:.0f}", (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1, cv2.LINE_AA)
                satir.append(k)
            if satir:
                while len(satir) % 7:
                    satir.append(np.zeros_like(satir[0]))
                serit_yol = os.path.abspath(os.path.join(cikti_dizini, f"birlesim-{J:.3f}.jpg"))
                cv2.imwrite(
                    serit_yol,
                    np.vstack([np.hstack(satir[i:i + 7]) for i in range(0, len(satir), 7)]),
                    [cv2.IMWRITE_JPEG_QUALITY, 85],
                )

        ses_r = subprocess.run(
            [
                "ffmpeg", "-nostdin", "-v", "error", "-ss", f"{max(0.0, J - 0.4):.6f}", "-t", "0.8",
                "-i", video, "-vn", "-ac", "1", "-ar", "48000", "-f", "f32le", "-",
            ],
            capture_output=True,
        )
        ses_uyari = False
        orta_max = None
        if ses_r.returncode == 0 and len(ses_r.stdout) >= 480 * 4:
            x = np.frombuffer(ses_r.stdout, "<f4")
            e = 10.0 * np.log10((x[: len(x) // 480 * 480].reshape(-1, 480).astype(np.float64) ** 2).mean(1) + 1e-12)
            orta = e[38:42] if len(e) >= 42 else e
            if len(orta):
                orta_max = round(float(orta.max()), 1)
                ses_uyari = bool(orta_max > -50.0)

        sonuclar.append({
            "sn": J,
            "kare": nj,
            "kesmeler": kes,
            "sizinti_hatasi": sizinti,
            "ses_orta_max_dB": orta_max,
            "ses_kesim_uyarisi": ses_uyari,
            "serit_jpg": serit_yol,
        })

    return {"hata_sayisi": hata_sayisi, "birlesimler": sonuclar}


def kareleri_denetle(video, mod="hepsi", fps=None, birlesim=None, cikti_dir="."):
    fps = fps or video_fps_bul(video, 30.0)
    rapor = {"video": os.path.abspath(video), "fps": round(fps, 3)}
    if mod in ("hepsi", "donuk"):
        rapor["donuk"] = donuk_kare_tara(video, fps=fps)
    if mod in ("hepsi", "kayip"):
        rapor["kayip"] = kare_kaybi_tara(video, fps=fps)
    if mod in ("hepsi", "aykiri"):
        rapor["aykiri"] = aykiri_kare_tara(video, fps=fps)
    if mod in ("hepsi", "birlesim") and birlesim:
        rapor["birlesim"] = birlesim_denetle(video, birlesim, cikti_dizini=cikti_dir, fps=fps)

    kritik = 0
    if "donuk" in rapor and rapor["donuk"]["donuk_kare_sayisi"] > 0:
        kritik += 1
    if "aykiri" in rapor and rapor["aykiri"]["aykiri_sayisi"] > 0:
        kritik += 1
    if "birlesim" in rapor and rapor["birlesim"]["hata_sayisi"] > 0:
        kritik += 1
    rapor["kritik_hata"] = kritik > 0
    return rapor


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("video", help="Denetlenecek MP4 video")
    ap.add_argument("--mod", choices=["hepsi", "donuk", "kayip", "aykiri", "birlesim"], default="hepsi")
    ap.add_argument("--fps", type=float, help="FPS (verilmezse ffprobe ile otomatik algılanır)")
    ap.add_argument("--birlesim", type=float, nargs="+", help="Kontrol edilecek birleşim saniyeleri")
    ap.add_argument("--cikti-dir", default=".", help="Birleşim şerit JPG çıktı klasörü")
    ap.add_argument("--json", help="JSON rapor çıktı yolu")
    a = ap.parse_args()

    rapor = kareleri_denetle(a.video, mod=a.mod, fps=a.fps, birlesim=a.birlesim, cikti_dir=a.cikti_dir)
    print(f"Video: {a.video} ({rapor['fps']} fps)")
    if "donuk" in rapor:
        d = rapor["donuk"]
        print(f"  donuk_kare: {d['donuk_kare_sayisi']} / {d['toplam_kare']} kare ({len(d['gruplar'])} grup)")
        for g in d["gruplar"][:5]:
            print(f"    -> kare {g['bas_kare']}-{g['bit_kare']} ({g['bas_sn']}s-{g['bit_sn']}s)")
    if "kayip" in rapor:
        k = rapor["kayip"]
        print(f"  kare_kaybi: yinelenen {k['yinelenen']}, sicrama {k['sicrama']} ({len(k['araliklar'])} aralik)")
    if "aykiri" in rapor:
        ak = rapor["aykiri"]
        print(f"  aykiri_kare: {ak['aykiri_sayisi']} dizi")
        for o in ak["olaylar"][:5]:
            print(f"    -> kare {o['bas_kare']} ({o['sn']}s, {o['kare_sayisi']} kare)")
    if "birlesim" in rapor:
        b = rapor["birlesim"]
        print(f"  birlesim: {len(b['birlesimler'])} nokta, {b['hata_sayisi']} sizinti hatasi")

    if a.json:
        os.makedirs(os.path.dirname(os.path.abspath(a.json)), exist_ok=True)
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(rapor, f, ensure_ascii=False, indent=1)
    return 1 if rapor["kritik_hata"] else 0


if __name__ == "__main__":
    sys.exit(main())
