#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
video_denetle.py — Otonom Video Stüdyosu Post-Render Kalite Kontrol Kapısı.
Bitmiş bir MP4 üzerinde ses sağlığı (EBU R128/clipping), kare bütünlüğü (donuk/kayıp/aykırı),
opsiyonel SFX profili ve zaman-eksenli görsel pano (goz.py) kontrollerini tek adımda çalıştırır.

Kullanım:
  python araclar\\denetim\\video_denetle.py <final.mp4> [--cikti-dir <proje>/qa] [--sfx sfx.wav --konusma ses.wav] [--birlesim 12.4 31.2] [--pano-sure 10] [--hedef-lufs -16.0] [--pano-atla]
"""
import argparse
import json
import os
import subprocess
import sys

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

BU_DIZIN = os.path.dirname(os.path.abspath(__file__))
ARACLAR_DIZIN = os.path.dirname(BU_DIZIN)
SES_DIZIN = os.path.join(ARACLAR_DIZIN, "ses")
for p in (BU_DIZIN, SES_DIZIN):
    if p not in sys.path:
        sys.path.insert(0, p)

import goz
import kare_denetle
import ses_olc
import efekt_profil


def video_bilgi_al(video):
    try:
        r = subprocess.run(
            [
                "ffprobe", "-v", "error", "-show_entries",
                "format=duration:stream=width,height,r_frame_rate,codec_type",
                "-of", "json", video,
            ],
            capture_output=True, text=True, encoding="utf-8", errors="replace", check=True,
        )
    except FileNotFoundError:
        raise RuntimeError(
            "ffprobe bulunamadı! Lütfen PowerShell'de 'winget install Gyan.FFmpeg' komutuyla FFmpeg kurun."
        )
    d = json.loads(r.stdout)
    sure = float(d.get("format", {}).get("duration", 0.0))
    v_stream = next((s for s in d.get("streams", []) if s.get("codec_type") == "video"), {})
    a_stream = next((s for s in d.get("streams", []) if s.get("codec_type") == "audio"), None)
    fps = 30.0
    rfps = v_stream.get("r_frame_rate", "30/1")
    if "/" in rfps:
        n, m = rfps.split("/", 1)
        fps = float(n) / max(1.0, float(m))
    return {
        "sure_sn": round(sure, 3),
        "genislik": v_stream.get("width"),
        "yukseklik": v_stream.get("height"),
        "fps": round(fps, 3),
        "ses_izi_var": a_stream is not None,
    }


def video_denetle(
    video,
    cikti_dir=None,
    sfx=None,
    konusma=None,
    sfx_db=-6.0,
    birlesim=None,
    pano_sure=10.0,
    hedef_lufs=-16.0,
    pano_atla=False,
):
    video_abs = os.path.abspath(video)
    if not os.path.exists(video_abs):
        raise FileNotFoundError(f"Video bulunamadı: {video_abs}")

    if cikti_dir is None:
        cikti_dir = os.path.join(os.path.dirname(video_abs), "qa")
    os.makedirs(cikti_dir, exist_ok=True)

    bilgi = video_bilgi_al(video_abs)
    rapor = {"video": video_abs, "meta": bilgi, "panolar": []}
    kritik_hatalar = []
    uyarilar = []

    # 1. Ses ölçümü
    if bilgi["ses_izi_var"]:
        ses_res = ses_olc.ses_olc(video_abs, hedef_lufs=hedef_lufs, max_tp=-1.5)
        rapor["ses"] = ses_res
        if ses_res.get("kirpik_ornek_ge_-0.1dBFS", 0) > 0 or ses_res.get("duz_tepe_dizisi_ge3", 0) > 0:
            kritik_hatalar.append(f"Ses clipping tespit edildi ({ses_res['kirpik_ornek_ge_-0.1dBFS']} örnek).")
        lufs = ses_res.get("LUFS_I")
        if lufs is not None and abs(lufs - hedef_lufs) > 2.5:
            kritik_hatalar.append(f"LUFS hedef dışı: {lufs} LUFS (hedef {hedef_lufs}).")
        tp = ses_res.get("gercek_tepe_dBTP")
        if tp is not None and tp > -1.0:
            kritik_hatalar.append(f"True Peak tavan aşımı: {tp} dBTP (> -1.0 dBTP; hedef <= -1.5 dBTP).")
        elif tp is not None and tp > -1.5:
            uyarilar.append(f"True Peak hedef üstü: {tp} dBTP (hedef <= -1.5 dBTP).")
        uyarilar.extend(ses_res.get("uyarilar", []))
    else:
        rapor["ses"] = None
        uyarilar.append("Videoda ses izi yok (sessiz render).")

    # 2. Kare bütünlüğü
    kare_res = kare_denetle.kareleri_denetle(
        video_abs,
        mod="hepsi",
        fps=bilgi["fps"],
        birlesim=birlesim,
        cikti_dir=cikti_dir,
    )
    rapor["kare"] = kare_res
    if kare_res.get("aykiri", {}).get("aykiri_sayisi", 0) > 0:
        kritik_hatalar.append(f"Aykırı/sızıntı kare dizisi: {kare_res['aykiri']['aykiri_sayisi']} adet.")
    if kare_res.get("birlesim", {}).get("hata_sayisi", 0) > 0:
        kritik_hatalar.append(f"Birleşim sızıntısı: {kare_res['birlesim']['hata_sayisi']} nokta.")
    if kare_res.get("donuk", {}).get("donuk_kare_sayisi", 0) > 0:
        kritik_hatalar.append(f"Hareket içinde donuk kare: {kare_res['donuk']['donuk_kare_sayisi']} kare.")
    if kare_res.get("kayip", {}).get("yinelenen", 0) > 0:
        uyarilar.append(f"Bölgesel yinelenen kare olayı: {kare_res['kayip']['yinelenen']}.")

    # 3. Opsiyonel SFX profili
    if sfx or konusma:
        if sfx and konusma and os.path.exists(sfx) and os.path.exists(konusma):
            rapor["efekt_profil"] = efekt_profil.efekt_profili(sfx, konusma, kazanc=sfx_db)
        else:
            eksikler = []
            if not sfx or not os.path.exists(sfx):
                eksikler.append(f"sfx={sfx}")
            if not konusma or not os.path.exists(konusma):
                eksikler.append(f"konusma={konusma}")
            uyarilar.append(f"SFX profili atlandı — eksik veya bulunamayan dosya: {', '.join(eksikler)}")

    # 4. Göz panoları
    if not pano_atla and bilgi["sure_sn"] > 0.2:
        ilk_sure = min(pano_sure, bilgi["sure_sn"])
        acilis_jpg = os.path.join(cikti_dir, "goz_acilis.jpg")
        goz.pano_uret(video_abs, 0.0, ilk_sure, acilis_jpg, ad="acilis")
        rapor["panolar"].append(acilis_jpg)

        kritik_snler = []
        for o in kare_res.get("aykiri", {}).get("olaylar", []):
            kritik_snler.append(o["sn"])
        for g in kare_res.get("donuk", {}).get("gruplar", []):
            kritik_snler.append(g["bas_sn"])
        for idx, t_k in enumerate(kritik_snler[:2], 1):
            b0 = max(0.0, t_k - 2.0)
            s0 = min(4.0, max(0.5, bilgi["sure_sn"] - b0))
            uyari_jpg = os.path.join(cikti_dir, f"goz_uyari_{idx}.jpg")
            goz.pano_uret(video_abs, b0, s0, uyari_jpg, ad=f"uyari-{idx}")
            rapor["panolar"].append(uyari_jpg)

    durum = "KALDI" if kritik_hatalar else ("UYARI" if uyarilar else "GEÇTİ")
    rapor["durum"] = durum
    rapor["kritik_hatalar"] = kritik_hatalar
    rapor["uyarilar"] = uyarilar

    rapor_yol = os.path.join(cikti_dir, "qa_rapor.json")
    with open(rapor_yol, "w", encoding="utf-8") as f:
        json.dump(rapor, f, ensure_ascii=False, indent=1)
    rapor["rapor_json"] = rapor_yol
    return rapor


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("video", help="Denetlenecek final MP4")
    ap.add_argument("--cikti-dir", help="QA rapor ve pano çıktı klasörü (varsayılan: <video_dir>/qa)")
    ap.add_argument("--sfx", help="Opsiyonel SFX WAV yolu")
    ap.add_argument("--konusma", help="Opsiyonel konuşma WAV yolu")
    ap.add_argument("--sfx-db", type=float, default=-6.0)
    ap.add_argument("--birlesim", type=float, nargs="+", help="Birleşim saniyeleri")
    ap.add_argument("--pano-sure", type=float, default=10.0, help="Açılış panosu süresi (varsayılan: 10 sn)")
    ap.add_argument("--hedef-lufs", type=float, default=-16.0)
    ap.add_argument("--pano-atla", action="store_true")
    a = ap.parse_args()

    rapor = video_denetle(
        a.video,
        cikti_dir=a.cikti_dir,
        sfx=a.sfx,
        konusma=a.konusma,
        sfx_db=a.sfx_db,
        birlesim=a.birlesim,
        pano_sure=a.pano_sure,
        hedef_lufs=a.hedef_lufs,
        pano_atla=a.pano_atla,
    )

    m = rapor["meta"]
    print(f"=== POST-RENDER QA [{rapor['durum']}] === {os.path.basename(rapor['video'])} "
          f"({m['genislik']}x{m['yukseklik']} @ {m['fps']}fps, {m['sure_sn']} sn)")
    if rapor.get("ses"):
        s = rapor["ses"]
        print(f"  Ses: LUFS={s['LUFS_I']} | TP={s['gercek_tepe_dBTP']} dBTP | LRA={s['LRA_LU']} | "
              f"SNR={s['snr_kaba_dB']} dB | Kirp={s['kirpik_ornek_ge_-0.1dBFS']}")
    k = rapor["kare"]
    print(f"  Kare: donuk={k['donuk']['donuk_kare_sayisi']} | yinelenen={k['kayip']['yinelenen']} | "
          f"sicrama={k['kayip']['sicrama']} | aykiri={k['aykiri']['aykiri_sayisi']}")
    for h in rapor["kritik_hatalar"]:
        print(f"  [KRİTİK]: {h}")
    for u in rapor["uyarilar"]:
        print(f"  [UYARI]: {u}")
    if rapor["panolar"]:
        print("  Panolar: " + ", ".join(rapor["panolar"]))
    print(f"  Rapor: {rapor['rapor_json']}")
    return 1 if rapor["durum"] == "KALDI" else 0


if __name__ == "__main__":
    sys.exit(main())
