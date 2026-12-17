#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
telaffuz_duzelt.py - Otonom Video Stüdyosu TTS Fonetik Okunuş Motoru
======================================================================
Metindeki yabancı marka, yazılım, platform ve teknoloji kısaltmalarını
(YouTube, AI, API, ElevenLabs, Claude, ChatGPT vb.) Türkçe TTS motorlarının
(ElevenLabs, Edge, Azure) doğru ve doğal telaffuz edebileceği fonetik
karşılıklarına dönüştürür.

ÖNEMLİ KURAL:
Bu dönüştürme YALNIZCA seslendirme (TTS) metnine uygulanır.
Ekrandaki grafikler, kartlar ve altyazılar ÖZGÜN YAZILIŞIYLA (YouTube, AI, API...) kalır.

Kullanım:
  python araclar/denetim/telaffuz_duzelt.py "YouTube ve ElevenLabs ile AI videoları üretiyoruz."
  python araclar/denetim/telaffuz_duzelt.py senaryo.txt --cikti ses_metin.txt
  python araclar/denetim/telaffuz_duzelt.py senaryo.txt --rapor
"""

import os
import sys
import json
import re
import argparse
from pathlib import Path

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

SCRIPT_DIR = Path(__file__).resolve().parent
SOZLUK_PATH = SCRIPT_DIR / "telaffuz_sozlugu.json"


def sozluk_yukle(sozluk_dosyasi=None):
    """telaffuz_sozlugu.json dosyasını yükler ve kuralları hazırlar."""
    p = Path(sozluk_dosyasi) if sozluk_dosyasi else SOZLUK_PATH
    if not p.exists():
        raise FileNotFoundError(f"Sözlük dosyası bulunamadı: {p}")
        
    with open(p, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    unlu_onu = data.get("_unluOnu", {})
    buyuk_harf_ozel = set(data.get("_buyukHarf", []))
    
    girisler = []
    for grup_adi, grup in data.items():
        if grup_adi.startswith("_") or not isinstance(grup, dict):
            continue
        for k, v in grup.items():
            if k and v and isinstance(v, str):
                girisler.append({
                    "yazilis": k,
                    "okunus": v,
                    "grup": grup_adi,
                    "kisaltma": k.isupper() and len(k) <= 6
                })
                
    # Uzun ifadeleri önce eşleştirmek için uzunluğa göre azalan sırala
    girisler.sort(key=lambda x: len(x["yazilis"]), reverse=True)
    return {
        "girisler": girisler,
        "unlu_onu": unlu_onu,
        "buyuk_harf_ozel": buyuk_harf_ozel
    }


def buyuk_ilk(s):
    """Türkçe kurallarına uygun ilk harfi büyütür."""
    if not s:
        return s
    ilk = s[0]
    if ilk == "i":
        ilk = "İ"
    elif ilk == "ı":
        ilk = "I"
    else:
        ilk = ilk.upper()
    return ilk + s[1:]


def telaffuz_hazirla(metin, sozluk_verisi=None):
    """
    Verilen metindeki tüm teknik ve yabancı terimleri Türkçe fonetik okunuşuna çevirir.
    Kesmeli ekleri ('e, 'a, 'de, 'nin vb.) ve ünlü uyumunu korur.
    """
    if not sozluk_verisi:
        sozluk_verisi = sozluk_yukle()
        
    girisler = sozluk_verisi["girisler"]
    unlu_onu = sozluk_verisi["unlu_onu"]
    buyuk_harf_ozel = sozluk_verisi["buyuk_harf_ozel"]

    sonuc = metin
    degisiklikler = []

    for item in girisler:
        k = item["yazilis"]
        v = item["okunus"]
        kisaltma = item["kisaltma"]
        
        # Kesmeli ek kontrolü: Örn: YouTube'u, YouTube'a, API'ye, ElevenLabs'in
        # Regex: \b(K)(?:(')([a-zA-ZçğıöşüÇĞİÖŞÜ]+))?\b
        flags = 0 if kisaltma or (k in buyuk_harf_ozel) else re.IGNORECASE
        desen = r'(?<![\w])' + re.escape(k) + r'(?:(\')([a-zA-ZçğıöşüÇĞİÖŞÜ]+))?(?![\w])'
        
        def degistir(match):
            orijinal_kelime = match.group(0)
            kesme = match.group(1)
            ek = match.group(2)
            
            # Ünlüyle başlayan ek kontrolü (Örn: YouTube'u -> Yutub'u)
            hedef_okunus = v
            if ek and ek[0].lower() in "aeıioöuü" and k in unlu_onu:
                hedef_okunus = unlu_onu[k]
                
            # Cümle başı veya büyük harf kontrolü
            if orijinal_kelime[0].isupper():
                hedef_okunus = buyuk_ilk(hedef_okunus)
                
            if kesme and ek:
                tam_yeni = f"{hedef_okunus}{kesme}{ek}"
            else:
                tam_yeni = hedef_okunus
                
            degisiklikler.append({
                "eski": orijinal_kelime,
                "yeni": tam_yeni,
                "terim": k
            })
            return tam_yeni

        sonuc = re.sub(desen, degistir, sonuc, flags=flags)

    return sonuc, degisiklikler


def main():
    parser = argparse.ArgumentParser(description="Otonom Video Stüdyosu TTS Fonetik Okunuş Motoru")
    parser.add_argument("girdi", help="İşlenecek metin veya dosya yolu (.txt)")
    parser.add_argument("--cikti", "-o", help="Sonucun yazılacağı dosya yolu (verilmezse ekrana basılır)")
    parser.add_argument("--rapor", "-r", action="store_true", help="Yapılan fonetik değişiklikleri tablo halinde listeler")
    parser.add_argument("--yalniz-metin", action="store_true", default=True, help="Sadece dönüştürülmüş metni döner")

    args = parser.parse_args()
    
    # Girdi dosya mı yoksa doğrudan metin mi?
    girdi_yolu = Path(args.girdi)
    if girdi_yolu.exists() and girdi_yolu.is_file():
        with open(girdi_yolu, "r", encoding="utf-8") as f:
            ham_metin = f.read()
    else:
        ham_metin = args.girdi

    yeni_metin, degisiklikler = telaffuz_hazirla(ham_metin)

    if args.rapor:
        print("\n" + "=" * 65)
        print("🔍 TÜRKÇE TTS FONETİK DEĞİŞİKLİK RAPORU:")
        print("=" * 65)
        if not degisiklikler:
            print("✓ Dönüştürülecek yabancı marka veya kısaltma bulunmadı.")
        else:
            print(f"Toplam {len(degisiklikler)} fonetik düzeltme yapıldı:\n")
            for i, d in enumerate(degisiklikler, 1):
                print(f"  [{i}] {d['eski']}  ➔  {d['yeni']}  (Kök: {d['terim']})")
        print("=" * 65 + "\n")

    if args.cikti:
        cikti_yolu = Path(args.cikti)
        cikti_yolu.parent.mkdir(parents=True, exist_ok=True)
        with open(cikti_yolu, "w", encoding="utf-8") as f:
            f.write(yeni_metin)
        print(f"✓ TTS için fonetik metin kaydedildi: {cikti_yolu}")
    else:
        if not args.rapor:
            print(yeni_metin)


if __name__ == "__main__":
    main()
