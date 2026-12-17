#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
Otonom Video Stüdyosu — Akıllı Ses Ön-İşleme, Jump-Cut ve Faster-Whisper Kelime Mühürleme Motoru
Dosya: araclar\ses\ses_analiz.py

GÖREVİ:
1. Akıllı Sessizlik Kesimi (Jump-Cut - sessizlik_kes):
   - Ham ses kaydındaki uzun duraksamaları (varsayılan >= 0.25 sn, -28 dB eşiği) tespit eder.
   - Konuşma başı (0.08 sn) ve sonu (0.12 sn) doğal nefes payını korur, kesim noktalarında 8 ms çapraz
     geçiş (crossfade) uygulayarak 'tık/çıt' sesini tamamen önler.
   - Uzun YouTube videolarında doğal nefes payını korumak için '--kesme' veya '--en-az-sn 0.65' ile esnetilebilir.
2. Kare Başına Ses Zarfı (zarf_hesapla -> zarf.json):
   - 30 FPS kare hızında ses şiddeti eğrisini (0.0 - 1.0) çıkarır. Arka plan müziğinin dinamik kısılması (ducking)
     ve görsel vurgu anları bu zarfa kilitlenir.
3. Faster-Whisper Kelime Zamanlama & Harici .SRT Üretimi (yaziya_dok -> kelimeler.json, transkript.txt, altyazi.srt):
   - Sesi kelime kelime milisaniyelik zaman damgalarına döker, Türkçe ekleri ('u, 'den) kelimesiyle birleştirir.
   - stüdyo anayasası gereği gömülü (burned-in) altyazı yerine yayına hazır harici '.srt' üretir.
4. Sahne Zaman Çizelgesi Eşleme (plan_esle):
   - Ses kesimi değiştiğinde visual_manifest.json içindeki 'zamanlar' (beats) dizisini otomatik günceller.

Kullanım:
  python araclar\ses\ses_analiz.py <ses_dosyasi.mp3|wav> [--hedef <proje_klasoru>] [--kesme]
  python araclar\ses\ses_analiz.py --goster <proje_klasoru/kelimeler.json>
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import wave
import numpy as np

BU_DIZIN = os.path.dirname(os.path.abspath(__file__))
if BU_DIZIN not in sys.path:
    sys.path.insert(0, BU_DIZIN)

import ses_olc
import kesim_denetim
import kelime_duzelt

if sys.stdout.encoding != "utf-8":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

FPS = 30
VARSAYILAN_SOZLUK = (
    "dijital pazarlama, dönüşüm oranı, B2B, SaaS, copywriting, "
    "satış sayfası, kanca, değer önerisi, müşteri edinme maliyeti, LTV, CAC, "
    "yapay zeka, LLM, API, YouTube, Reels, Shorts, strateji, konumlandırma"
)


def calistir(cmd):
    subprocess.run(cmd, check=True)


def ses_suresi(yol):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", yol],
        capture_output=True, text=True, check=True
    )
    return float(out.stdout.strip())


def wav_oku(yol):
    with wave.open(yol, "rb") as w:
        n_ch = w.getnchannels()
        sr = w.getframerate()
        raw = np.frombuffer(w.readframes(w.getnframes()), np.int16)
        return raw.reshape(-1, n_ch).astype(np.float32) / 32768.0, sr


def wav_yaz(yol, x, sr):
    os.makedirs(os.path.dirname(os.path.abspath(yol)), exist_ok=True)
    with wave.open(yol, "wb") as w:
        w.setnchannels(x.shape[1] if x.ndim == 2 else 1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.clip(x, -1.0, 1.0) * 32767.0).astype(np.int16).tobytes())


def sessizlik_kes(yol, en_az_sn=0.25, birak_once_sn=0.08, birak_sonra_sn=0.12, esik_db=-28):
    """
    Konuşma aralarındaki boşlukları kısaltır (jump cut).
    Kesim yerlerinde 8 ms çapraz geçiş (crossfade) yapar.
    Döner: korunan [[baş, son], ...] aralıkları (sn).
    """
    x, sr = wav_oku(yol)
    mono = x.mean(axis=1)
    hop = int(sr * 0.01)
    n = len(mono) // hop
    if n == 0:
        return [[0.0, round(len(mono) / sr, 3)]]

    rms = np.sqrt(np.mean(mono[: n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)
    db = 20 * np.log10(rms)
    esik = max(np.percentile(db, 95) + esik_db, -55)
    konusma = db > esik

    # Çok kısa (<50ms) tık veya nefes çarpmalarını konuşma sayma
    i = 0
    while i < n:
        if konusma[i]:
            j = i
            while j < n and konusma[j]:
                j += 1
            if j - i < 5:
                konusma[i:j] = False
            i = j
        else:
            i += 1

    once = int(birak_once_sn / 0.01)
    sonra = int(birak_sonra_sn / 0.01)
    en_az = int(en_az_sn / 0.01)

    tut = np.ones(n, dtype=bool)
    i = 0
    while i < n:
        if not konusma[i]:
            j = i
            while j < n and not konusma[j]:
                j += 1
            bas_pay = 0 if i == 0 else sonra
            son_pay = 0 if j == n else once
            if (j - i >= en_az or i == 0 or j == n) and j - i > bas_pay + son_pay:
                tut[i + bas_pay:j - son_pay] = False
            i = j
        else:
            i += 1

    araliklar, i = [], 0
    while i < n:
        if tut[i]:
            j = i
            while j < n and tut[j]:
                j += 1
            araliklar.append((i * hop, min(len(mono), j * hop)))
            i = j
        else:
            i += 1

    if not araliklar:
        return [[0.0, round(len(mono) / sr, 3)]]

    xf = int(sr * 0.008)  # 8 ms crossfade
    parcalar = []
    for a, b in araliklar:
        p = x[a:b].copy()
        if len(p) > 2 * xf:
            rampa = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
            p[:xf] *= rampa
            p[-xf:] *= rampa[::-1]
        parcalar.append(p)

    wav_yaz(yol, np.concatenate(parcalar), sr)
    return [[round(a / sr, 3), round(b / sr, 3)] for a, b in araliklar]


def zaman_esle(t, kesimler):
    """Kesilmemiş kayıttaki t anını, kesilmiş kayıttaki karşılığına çevirir."""
    if not kesimler:
        return round(float(t), 2)
    toplam = 0.0
    for a, b in kesimler:
        if t < a:
            return round(toplam, 2)
        if t <= b:
            return round(toplam + t - a, 2)
        toplam += b - a
    return round(toplam, 2)


def geri_esle(t, kesimler):
    """Kesilmiş kayıttaki t anının, ham kayıttaki karşılığı."""
    if not kesimler:
        return float(t)
    toplam = 0.0
    for a, b in kesimler:
        if t <= toplam + (b - a):
            return a + (t - toplam)
        toplam += b - a
    return kesimler[-1][1]


def plan_esle(manifest_veri, kesimler, eski_kesimler=None):
    """visual_manifest.json içindeki tüm sahne ve adım zamanlarını yeni ses kesimine taşır."""
    e = lambda t: zaman_esle(geri_esle(t, eski_kesimler) if eski_kesimler else t, kesimler)
    for s in manifest_veri.get("scenes", []):
        if "start_time" in s:
            s["start_time"] = e(s["start_time"])
        if "zamanlar" in s and isinstance(s["zamanlar"], list):
            s["zamanlar"] = [e(z) for z in s["zamanlar"]]
        for x in s.get("sesler", []):
            if "t" in x:
                x["t"] = e(x["t"])
    return manifest_veri


def zarf_hesapla(mono_16k, sr=16000):
    """30 FPS kare başına normalize ses şiddeti zarfı (0.0 - 1.0)."""
    hop = sr // FPS
    n = int(np.ceil(len(mono_16k) / hop))
    if n == 0:
        return [0.0]
    rms = np.array([np.sqrt(np.mean(mono_16k[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(n)])
    db = 20 * np.log10(rms + 1e-9)
    ust = np.percentile(db, 95)
    alt = ust - 30
    v = np.clip((db - alt) / max(1e-6, (ust - alt)), 0, 1) ** 1.6
    out = np.zeros_like(v)
    for i, val in enumerate(v):
        prev = out[i - 1] if i else 0.0
        out[i] = val if val > prev else prev * 0.55 + val * 0.45
    return [round(float(val), 3) for val in out]


def yaziya_dok(mono_16k, model_adi="large-v3-turbo", sozluk=VARSAYILAN_SOZLUK):
    """Faster-Whisper ile kelime kelime zaman damgaları ve cümle dökümü çıkarır."""
    from faster_whisper import WhisperModel

    try:
        model = WhisperModel(model_adi, device="cpu", compute_type="int8")
    except Exception as e:
        print(f"⚠️ [{model_adi}] yüklenemedi ({e}); 'small' modeline düşülüyor...")
        model = WhisperModel("small", device="cpu", compute_type="int8")

    segs, _ = model.transcribe(
        mono_16k,
        language="tr",
        word_timestamps=True,
        initial_prompt=sozluk or None,
        vad_filter=True,
        beam_size=5,
    )
    kelimeler, satirlar = [], []
    for s in segs:
        satirlar.append(f"[{s.start:6.2f} - {s.end:6.2f}] {s.text.strip()}")
        for w in (s.words or []):
            k = w.word.strip()
            if not k:
                continue
            # Boşlukla başlamayan Türkçe ek parçalarını ("'u", "'den") önceki kelimeyle birleştir
            if kelimeler and (not w.word.startswith(" ") or k[0] in "'’"):
                kelimeler[-1]["k"] += k
                kelimeler[-1]["son"] = round(w.end, 2)
            else:
                kelimeler.append({"k": k, "bas": round(w.start, 2), "son": round(w.end, 2)})
    return kelimeler, satirlar


def _srt_zaman(sn):
    ms = int(round((sn - int(sn)) * 1000))
    toplam_sn = int(sn)
    sa = toplam_sn // 3600
    dk = (toplam_sn % 3600) // 60
    s = toplam_sn % 60
    return f"{sa:02d}:{dk:02d}:{s:02d},{ms:03d}"


def srt_uret(kelimeler, sure, en_cok_kelime=6, en_cok_harf=42):
    """Kelime zaman damgalarından yayına hazır harici .srt altyazı içeriği üretir."""
    parcalar, cur = [], []

    def bitir():
        if not cur:
            return
        metin = " ".join(w["k"] for w in cur).strip()
        parcalar.append({"metin": metin, "bas": cur[0]["bas"], "son": cur[-1]["son"]})
        cur.clear()

    for i, w in enumerate(kelimeler):
        sonraki = kelimeler[i + 1] if i + 1 < len(kelimeler) else None
        aday = " ".join(x["k"] for x in cur + [w])
        if cur and len(aday) > en_cok_harf:
            bitir()
        cur.append(w)
        bosluk = (sonraki["bas"] - w["son"]) if sonraki else 9.0
        if w["k"].endswith((".", "!", "?", "…", ",", ";", ":")) or bosluk > 0.40 or len(cur) >= en_cok_kelime:
            bitir()
    bitir()

    srt_satirlar = []
    for idx, p in enumerate(parcalar, 1):
        sonraki_bas = parcalar[idx]["bas"] if idx < len(parcalar) else sure
        son_sn = round(min(sonraki_bas, p["son"] + 0.45), 2)
        bas_sn = round(max(0.0, p["bas"] - 0.04), 2)
        srt_satirlar.append(f"{idx}\n{_srt_zaman(bas_sn)} --> {_srt_zaman(son_sn)}\n{p['metin']}\n")
    return "\n".join(srt_satirlar)


def kelimeler_goster(kelimeler_json_yolu):
    """Kelime zamanlarını cümle cümle okunur biçimde (kelime@1.24) basar."""
    with open(kelimeler_json_yolu, "r", encoding="utf-8") as f:
        ks = json.load(f)
    satir = []
    for w in ks:
        satir.append(f"{w['k']}@{w['bas']:.2f}")
        if w["k"].endswith((".", "?", "!")) or len(satir) >= 12:
            print("  ".join(satir))
            satir = []
    if satir:
        print("  ".join(satir))


def analiz_et(kaynak_ses, hedef_klasor, kes=True, en_az_sn=0.25, esik_db=-28, model_adi="large-v3-turbo", whisper_atla=False, enerji_duzelt=True):
    os.makedirs(hedef_klasor, exist_ok=True)
    hedef_wav = os.path.join(hedef_klasor, "ses.wav")

    ham_ses_olcum = None
    try:
        ham_ses_olcum = ses_olc.ses_olc(kaynak_ses)
        if ham_ses_olcum.get("uyarilar"):
            for u in ham_ses_olcum["uyarilar"]:
                print(f"⚠️ [SES SAĞLIĞI]: {u}")
        else:
            print(f"🎙️ [SES SAĞLIĞI]: Temiz ({ham_ses_olcum['LUFS_I']} LUFS | SNR {ham_ses_olcum['snr_kaba_dB']} dB | Kırpılma: 0)")
    except Exception as e:
        print(f"⚠️ [SES SAĞLIĞI]: Ölçüm atlandı ({e})")

    # 1. EBU R128 -16.0 LUFS (Stüdyo Anayasa Standardı) ile 48kHz WAV'a çevir
    calistir([
        "ffmpeg", "-v", "error", "-y", "-i", kaynak_ses, "-vn",
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
        "-ar", "48000", "-ac", "2", hedef_wav
    ])

    kesimler = None
    kesim_raporu = None
    if kes:
        ham_wav = os.path.join(hedef_klasor, "ses_ham.wav")
        shutil.copyfile(hedef_wav, ham_wav)
        ham_sure = ses_suresi(ham_wav)
        kesimler = sessizlik_kes(hedef_wav, en_az_sn=en_az_sn, esik_db=esik_db)
        yeni_sure = sum(b - a for a, b in kesimler)
        print(f"✂️ [JUMP-CUT]: {len(kesimler) - 1} boşluk kesildi ({ham_sure:.1f}s -> {yeni_sure:.1f}s, 8ms crossfade).")
        try:
            kesim_raporu = kesim_denetim.kesim_denetle(hedef_wav)
            say = kesim_raporu["sayilar"]
            print(
                f"🔍 [KESİM DENETİMİ]: duyulabilir sıfır={kesim_raporu['sifir_duyulabilir']}, "
                f"ani düşüş={say['dusus']}, seviye sıçrama={say['sicrama']}"
            )
        except Exception as e:
            print(f"⚠️ [KESİM DENETİMİ]: Atlandı ({e})")

    # 2. 16kHz mono kopya üzerinden 30 FPS zarf ve Whisper kelime zamanlama
    mono_yol = os.path.join(hedef_klasor, "_mono16k.wav")
    calistir(["ffmpeg", "-v", "error", "-y", "-i", hedef_wav, "-ac", "1", "-ar", "16000", mono_yol])
    with wave.open(mono_yol, "rb") as w:
        mono_16k = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768.0
    os.remove(mono_yol)

    sure = round(len(mono_16k) / 16000.0, 3)
    zarf = zarf_hesapla(mono_16k, 16000)
    zarf_yol = os.path.join(hedef_klasor, "zarf.json")
    with open(zarf_yol, "w", encoding="utf-8") as f:
        json.dump(zarf, f)
    print(f"📈 [SES ZARFI]: {zarf_yol} üretildi ({len(zarf)} kare @ 30 FPS).")

    kelimeler = []
    enerji_stat = None
    if not whisper_atla:
        print(f"🎙️ [WHISPER]: Kelime zaman damgaları çıkarılıyor ({model_adi})...")
        kelimeler, satirlar = yaziya_dok(mono_16k, model_adi=model_adi)
        if enerji_duzelt and kelimeler:
            with open(os.path.join(hedef_klasor, "kelimeler_ham.json"), "w", encoding="utf-8") as f:
                json.dump(kelimeler, f, ensure_ascii=False, indent=2)
            try:
                kelimeler, enerji_stat = kelime_duzelt.kelimeleri_duzelt(kelimeler, hedef_wav)
                print(
                    f"🎯 [ENERJİ HİZALAMA]: {enerji_stat['degisen_kelime']}/{enerji_stat['toplam_kelime']} kelime "
                    f"ses enerjisine kilitlendi (ort. {enerji_stat['ort_sapma_ms']} ms düzeltme)"
                )
            except Exception as e:
                print(f"⚠️ [ENERJİ HİZALAMA]: Atlandı ({e})")
        with open(os.path.join(hedef_klasor, "kelimeler.json"), "w", encoding="utf-8") as f:
            json.dump(kelimeler, f, ensure_ascii=False, indent=2)
        with open(os.path.join(hedef_klasor, "transkript.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(satirlar) + "\n")
        srt_icerik = srt_uret(kelimeler, sure)
        with open(os.path.join(hedef_klasor, "altyazi.srt"), "w", encoding="utf-8") as f:
            f.write(srt_icerik)
        print(f"📝 [KELİME MÜHÜRLEME]: {len(kelimeler)} kelime zamanlandı -> kelimeler.json, transkript.txt, altyazi.srt")

    bilgi_yol = os.path.join(hedef_klasor, "ses_bilgi.json")
    bilgi_veri = {
        "kaynak": os.path.abspath(kaynak_ses),
        "sure": sure,
        "fps": FPS,
        "kelime_sayisi": len(kelimeler),
        "kesimler": kesimler,
    }
    if ham_ses_olcum is not None:
        bilgi_veri["ham_ses_olcum"] = ham_ses_olcum
    if kesim_raporu is not None:
        bilgi_veri["kesim_denetim"] = kesim_raporu.get("sayilar")
    if enerji_stat is not None:
        bilgi_veri["enerji_hizalama"] = {
            k: enerji_stat[k] for k in ("toplam_kelime", "degisen_kelime", "ort_sapma_ms", "taban_dBFS", "esik_dBFS")
        }
    with open(bilgi_yol, "w", encoding="utf-8") as f:
        json.dump(bilgi_veri, f, ensure_ascii=False, indent=2)

    return sure, kelimeler


def main():
    ap = argparse.ArgumentParser(description="Akıllı Jump-Cut, Ses Zarfı ve Faster-Whisper Kelime Zamanlama Motoru.")
    ap.add_argument("girdi", help="Ses dosyası (.wav/.mp3/.m4a) veya --goster ile kelimeler.json")
    ap.add_argument("--hedef", help="Çıktıların yazılacağı proje klasörü (varsayılan: ses dosyasının klasörü)")
    ap.add_argument("--kesme", action="store_true", help="Sessizlik kesimini (jump-cut) devre dışı bırak")
    ap.add_argument("--en-az-sn", type=float, default=0.25, help="Kesilecek en kısa sessizlik süresi (varsayılan: 0.25s)")
    ap.add_argument("--esik-db", type=float, default=-28.0, help="Sessizlik dB eşiği (varsayılan: -28)")
    ap.add_argument("--model", default="large-v3-turbo", help="Faster-Whisper modeli (large-v3-turbo veya small)")
    ap.add_argument("--whisper-atla", action="store_true", help="Sadece ses normalize, jump-cut ve zarf.json üret")
    ap.add_argument("--enerji-duzeltme-yok", action="store_true", help="Whisper kelime zamanlarını enerji eğrisiyle düzeltmeyi kapat")
    ap.add_argument("--goster", action="store_true", help="kelimeler.json dosyasını kelime@saniye biçiminde ekrana bas")
    args = ap.parse_args()

    if args.goster:
        kelimeler_goster(args.girdi)
        return

    hedef = args.hedef or os.path.dirname(os.path.abspath(args.girdi))
    analiz_et(
        args.girdi,
        hedef,
        kes=not args.kesme,
        en_az_sn=args.en_az_sn,
        esik_db=args.esik_db,
        model_adi=args.model,
        whisper_atla=args.whisper_atla,
        enerji_duzelt=not args.enerji_duzeltme_yok,
    )


if __name__ == "__main__":
    main()
