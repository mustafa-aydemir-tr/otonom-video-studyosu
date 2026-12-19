#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
video_denetle.py — Otonom Video Stüdyosu Post-Render Kalite Kontrol Kapısı.
Bitmiş bir MP4 üzerinde ses sağlığı (EBU R128/clipping), kare bütünlüğü (donuk/kayıp/aykırı),
opsiyonel SFX profili ve zaman-eksenli görsel pano (goz.py) kontrollerini tek adımda çalıştırır.

Kullanım:
  python araclar\\denetim\\video_denetle.py <final.mp4> [--cikti-dir <proje>/qa] [--sfx sfx.wav --konusma ses.wav] [--birlesim 12.4 31.2] [--pano-sure 10] [--max-uyari-pano 6] [--hedef-lufs -16.0] [--pano-atla]
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from typing import Any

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

try:
    from . import goz, kare_denetle
    from ..ses import efekt_profil, ses_olc
except ImportError:
    BU_DIZIN = os.path.dirname(os.path.abspath(__file__))
    ARACLAR_DIZIN = os.path.dirname(BU_DIZIN)
    SES_DIZIN = os.path.join(ARACLAR_DIZIN, "ses")
    for _p in (BU_DIZIN, SES_DIZIN):
        if _p not in sys.path:
            sys.path.insert(0, _p)
    import goz  # type: ignore[no-redef]
    import kare_denetle  # type: ignore[no-redef]
    import efekt_profil  # type: ignore[no-redef]
    import ses_olc  # type: ignore[no-redef]


def _parse_stream_duration(stream: dict[str, Any] | None) -> float | None:
    if not stream:
        return None
    raw = stream.get("duration")
    if raw in (None, "", "N/A"):
        return None
    try:
        val = float(raw)
        return round(val, 3) if val >= 0 else None
    except (TypeError, ValueError):
        return None


def video_bilgi_al(video: str, timeout: int = 30) -> dict[str, Any]:
    """ffprobe ile video ve ses akışı üstverisini okur (timeout ve A/V drift dahil)."""
    try:
        r = subprocess.run(
            [
                "ffprobe", "-v", "error", "-show_entries",
                "format=duration:stream=width,height,r_frame_rate,codec_type,duration",
                "-of", "json", video,
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=True,
            timeout=timeout,
        )
    except FileNotFoundError:
        raise RuntimeError(
            "ffprobe bulunamadı! Lütfen PowerShell'de 'winget install Gyan.FFmpeg' komutuyla FFmpeg kurun."
        )
    except subprocess.TimeoutExpired:
        raise RuntimeError(
            f"ffprobe zaman aşımına uğradı ({timeout} sn): {video}"
        )

    d = json.loads(r.stdout or "{}")
    sure = float(d.get("format", {}).get("duration", 0.0) or 0.0)
    streams = d.get("streams", []) or []
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), {})
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)

    fps = 30.0
    fps_varsayilan_kullanildi = False
    rfps = v_stream.get("r_frame_rate")
    if isinstance(rfps, str) and "/" in rfps:
        try:
            n_s, m_s = rfps.split("/", 1)
            n_f, m_f = float(n_s), float(m_s)
            if n_f > 0 and m_f > 0:
                fps = n_f / m_f
            else:
                fps_varsayilan_kullanildi = True
        except ValueError:
            fps_varsayilan_kullanildi = True
    elif rfps not in (None, "", "N/A"):
        try:
            val = float(rfps)
            if val > 0:
                fps = val
            else:
                fps_varsayilan_kullanildi = True
        except (TypeError, ValueError):
            fps_varsayilan_kullanildi = True
    else:
        fps_varsayilan_kullanildi = True

    video_sure_sn = _parse_stream_duration(v_stream)
    ses_sure_sn = _parse_stream_duration(a_stream)
    av_drift_sn = (
        round(abs(video_sure_sn - ses_sure_sn), 3)
        if video_sure_sn is not None and ses_sure_sn is not None
        else None
    )

    return {
        "sure_sn": round(sure, 3),
        "genislik": v_stream.get("width"),
        "yukseklik": v_stream.get("height"),
        "fps": round(fps, 3),
        "fps_varsayilan_kullanildi": fps_varsayilan_kullanildi,
        "ses_izi_var": a_stream is not None,
        "video_sure_sn": video_sure_sn,
        "ses_sure_sn": ses_sure_sn,
        "av_drift_sn": av_drift_sn,
    }


def video_denetle(
    video: str,
    cikti_dir: str | None = None,
    sfx: str | None = None,
    konusma: str | None = None,
    sfx_db: float = -6.0,
    birlesim: list[float] | None = None,
    pano_sure: float = 10.0,
    max_uyari_pano: int = 6,
    hedef_lufs: float = -16.0,
    pano_atla: bool = False,
    ffprobe_timeout: int = 30,
) -> dict[str, Any]:
    video_abs = os.path.abspath(video)
    if not os.path.exists(video_abs):
        raise FileNotFoundError(f"Video bulunamadı: {video_abs}")

    if cikti_dir is None:
        cikti_dir = os.path.join(os.path.dirname(video_abs), "qa")
    os.makedirs(cikti_dir, exist_ok=True)

    bilgi = video_bilgi_al(video_abs, timeout=ffprobe_timeout)
    rapor: dict[str, Any] = {"video": video_abs, "meta": bilgi, "panolar": []}
    kritik_hatalar: list[str] = []
    uyarilar: list[str] = []

    # 0. Video akış boyut, FPS ve A/V süre kayması doğrulaması
    gw = bilgi.get("genislik")
    gh = bilgi.get("yukseklik")
    if not gw or not gh or int(gw) <= 0 or int(gh) <= 0:
        kritik_hatalar.append(f"Geçersiz veya eksik video çözünürlüğü: {gw}x{gh}.")
    if bilgi.get("fps_varsayilan_kullanildi"):
        uyarilar.append("Video akışında geçerli FPS bulunamadı; varsayılan 30.0 fps kullanıldı.")
    drift = bilgi.get("av_drift_sn")
    if drift is not None:
        if drift > 1.0:
            kritik_hatalar.append(
                f"Ses-görüntü süre kayması (A/V drift) kritik: {drift} sn "
                f"(video={bilgi.get('video_sure_sn')} sn, ses={bilgi.get('ses_sure_sn')} sn)."
            )
        elif drift > 0.25:
            uyarilar.append(
                f"Ses-görüntü süre kayması (A/V drift): {drift} sn "
                f"(video={bilgi.get('video_sure_sn')} sn, ses={bilgi.get('ses_sure_sn')} sn)."
            )

    # 1. Ses ölçümü
    if bilgi.get("ses_izi_var"):
        ses_res = ses_olc.ses_olc(video_abs, hedef_lufs=hedef_lufs, max_tp=-1.5)
        rapor["ses"] = ses_res
        kirpik = ses_res.get("kirpik_ornek_ge_-0.1dBFS", 0)
        if kirpik > 0 or ses_res.get("duz_tepe_dizisi_ge3", 0) > 0:
            kritik_hatalar.append(f"Ses clipping tespit edildi ({kirpik} örnek).")
        lufs = ses_res.get("LUFS_I")
        if lufs is not None and abs(lufs - hedef_lufs) > 2.5:
            kritik_hatalar.append(f"LUFS hedef dışı: {lufs} LUFS (hedef {hedef_lufs}).")
        tp = ses_res.get("gercek_tepe_dBTP")
        tp_zaten_raporlandi = False
        if tp is not None and tp > -1.0:
            kritik_hatalar.append(f"True Peak tavan aşımı: {tp} dBTP (> -1.0 dBTP; hedef <= -1.5 dBTP).")
            tp_zaten_raporlandi = True
        elif tp is not None and tp > -1.5:
            uyarilar.append(f"True Peak hedef üstü: {tp} dBTP (hedef <= -1.5 dBTP).")
            tp_zaten_raporlandi = True
        for su in ses_res.get("uyarilar", []):
            if tp_zaten_raporlandi and str(su).startswith("True Peak yüksek:"):
                continue
            uyarilar.append(su)
    else:
        rapor["ses"] = None
        uyarilar.append("Videoda ses izi yok (sessiz render).")

    # 2. Kare bütünlüğü
    kare_res = kare_denetle.kareleri_denetle(
        video_abs,
        mod="hepsi",
        fps=bilgi.get("fps", 30.0),
        birlesim=birlesim,
        cikti_dir=cikti_dir,
    )
    rapor["kare"] = kare_res
    aykiri_n = kare_res.get("aykiri", {}).get("aykiri_sayisi", 0)
    if aykiri_n > 0:
        kritik_hatalar.append(f"Aykırı/sızıntı kare dizisi: {aykiri_n} adet.")
    birlesim_hata = kare_res.get("birlesim", {}).get("hata_sayisi", 0)
    if birlesim_hata > 0:
        kritik_hatalar.append(f"Birleşim sızıntısı: {birlesim_hata} nokta.")
    donuk_n = kare_res.get("donuk", {}).get("donuk_kare_sayisi", 0)
    if donuk_n > 0:
        kritik_hatalar.append(f"Hareket içinde donuk kare: {donuk_n} kare.")
    yine_n = kare_res.get("kayip", {}).get("yinelenen", 0)
    if yine_n > 0:
        uyarilar.append(f"Bölgesel yinelenen kare olayı: {yine_n}.")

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
    if not pano_atla and float(bilgi.get("sure_sn", 0.0)) > 0.2:
        sure_sn = float(bilgi["sure_sn"])
        ilk_sure = min(pano_sure, sure_sn)
        acilis_jpg = os.path.join(cikti_dir, "goz_acilis.jpg")
        goz.pano_uret(video_abs, 0.0, ilk_sure, acilis_jpg, ad="acilis")
        rapor["panolar"].append(acilis_jpg)

        kritik_snler: list[float] = []
        for o in kare_res.get("aykiri", {}).get("olaylar", []):
            kritik_snler.append(float(o["sn"]))
        for g in kare_res.get("donuk", {}).get("gruplar", []):
            kritik_snler.append(float(g["bas_sn"]))
        limit = max(0, int(max_uyari_pano))
        for idx, t_k in enumerate(kritik_snler[:limit], 1):
            b0 = max(0.0, t_k - 2.0)
            s0 = min(4.0, max(0.5, sure_sn - b0))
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


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("video", help="Denetlenecek final MP4")
    ap.add_argument("--cikti-dir", help="QA rapor ve pano çıktı klasörü (varsayılan: <video_dir>/qa)")
    ap.add_argument("--sfx", help="Opsiyonel SFX WAV yolu")
    ap.add_argument("--konusma", help="Opsiyonel konuşma WAV yolu")
    ap.add_argument("--sfx-db", type=float, default=-6.0)
    ap.add_argument("--birlesim", type=float, nargs="+", help="Birleşim saniyeleri")
    ap.add_argument("--pano-sure", type=float, default=10.0, help="Açılış panosu süresi (varsayılan: 10 sn)")
    ap.add_argument("--max-uyari-pano", type=int, default=6, help="Üretilecek en fazla uyarı panosu sayısı (varsayılan: 6)")
    ap.add_argument("--hedef-lufs", type=float, default=-16.0)
    ap.add_argument("--ffprobe-timeout", type=int, default=30, help="ffprobe zaman aşımı saniye (varsayılan: 30)")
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
        max_uyari_pano=a.max_uyari_pano,
        hedef_lufs=a.hedef_lufs,
        pano_atla=a.pano_atla,
        ffprobe_timeout=a.ffprobe_timeout,
    )

    m = rapor.get("meta", {})
    print(
        f"=== POST-RENDER QA [{rapor.get('durum', '?')}] === {os.path.basename(rapor.get('video', ''))} "
        f"({m.get('genislik')}x{m.get('yukseklik')} @ {m.get('fps')}fps, {m.get('sure_sn')} sn)"
    )
    if rapor.get("ses"):
        s = rapor["ses"]
        print(
            f"  Ses: LUFS={s.get('LUFS_I')} | TP={s.get('gercek_tepe_dBTP')} dBTP | LRA={s.get('LRA_LU')} | "
            f"SNR={s.get('snr_kaba_dB')} dB | Kirp={s.get('kirpik_ornek_ge_-0.1dBFS')}"
        )
    k = rapor.get("kare", {})
    print(
        f"  Kare: donuk={k.get('donuk', {}).get('donuk_kare_sayisi', 0)} | "
        f"yinelenen={k.get('kayip', {}).get('yinelenen', 0)} | "
        f"sicrama={k.get('kayip', {}).get('sicrama', 0)} | "
        f"aykiri={k.get('aykiri', {}).get('aykiri_sayisi', 0)}"
    )
    for h in rapor.get("kritik_hatalar", []):
        print(f"  [KRİTİK]: {h}")
    for u in rapor.get("uyarilar", []):
        print(f"  [UYARI]: {u}")
    if rapor.get("panolar"):
        print("  Panolar: " + ", ".join(rapor["panolar"]))
    print(f"  Rapor: {rapor.get('rapor_json', '')}")
    return 1 if rapor.get("durum") == "KALDI" else 0


if __name__ == "__main__":
    sys.exit(main())
