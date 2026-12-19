#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
Otonom Video Stüdyosu — Kareye Kilitli Prosedürel SFX Motoru & Çakışma Önleyici (v2)
Dosya: araclar\sfx\sfx_uret.py

YENİLİKLER (v2 Entegrasyonu):
1. 16 Prosedürel Ses Motoru (NumPy + FFT + Harmonik Sentez, sıfır harici bağımlılık):
   - Temel: tik, vurus, whoosh (gecis), sayac, zil, pop
   - Yeni (v2): para, kasa, karalama (keçeli kalem), yukselis (grafik çıkış),
     dusus (grafik iniş), gum (dramatik şok vuruşu), cizgi (alt/üst çizme),
     pirilti (harmonik ışıltı), yagmur (çoklu çan/para), kut (damga/kart inişi), fis (yumuşak giriş)
2. Öncelik Bazlı Çakışma Önleyici (Anti-Collision Priority Filter):
   - 'en_az_aralik_sn' (varsayılan 0.22 sn) içinde üst üste binen seslerden düşük öncelikli olanı eler;
     böylece sahne geçişi ile kart adımı aynı anda tetiklendiğinde ses çorbası oluşmaz.
   - Farklı frekans bandındaki alt katman sesler ('katman': true, örn. vurus, pirilti) ayıklamaya girmez.
3. Manifestten Otomatik SFX Üretimi (--manifest visual_manifest.json):
   - Sahnelerdeki arketip ve 'zamanlar' (beats) adımlarından otomatik olaylar.json ve sfx.wav üretir.

Kullanım:
  python sfx_uret.py <olaylar.json> <cikis.wav> [--sr 48000]
  python sfx_uret.py --manifest <visual_manifest.json> <cikis.wav>
"""
import argparse
import json
import math
import os
import sys
import wave
from pathlib import Path
import numpy as np

if sys.stdout.encoding != "utf-8":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

SAMPLE_RATE = 48000
RNG = np.random.default_rng(7)

# Her efektin varsayılan önceliği (1: düşük, 2: orta, 3: yüksek) ve katman durumu
EFEKT_META = {
    "whoosh":   {"oncelik": 3, "katman": False, "varsayilan_guc": 0.55},
    "gecis":    {"oncelik": 3, "katman": False, "varsayilan_guc": 0.55},
    "gum":      {"oncelik": 3, "katman": False, "varsayilan_guc": 0.75},
    "vurus":    {"oncelik": 3, "katman": True,  "varsayilan_guc": 0.70},
    "kasa":     {"oncelik": 2, "katman": False, "varsayilan_guc": 0.65},
    "kut":      {"oncelik": 2, "katman": False, "varsayilan_guc": 0.65},
    "zil":      {"oncelik": 2, "katman": False, "varsayilan_guc": 0.60},
    "yukselis": {"oncelik": 2, "katman": False, "varsayilan_guc": 0.55},
    "dusus":    {"oncelik": 2, "katman": False, "varsayilan_guc": 0.55},
    "para":     {"oncelik": 2, "katman": False, "varsayilan_guc": 0.55},
    "karalama": {"oncelik": 2, "katman": False, "varsayilan_guc": 0.50},
    "cizgi":    {"oncelik": 1, "katman": False, "varsayilan_guc": 0.50},
    "pop":      {"oncelik": 1, "katman": False, "varsayilan_guc": 0.50},
    "fis":      {"oncelik": 1, "katman": False, "varsayilan_guc": 0.45},
    "tik":      {"oncelik": 1, "katman": False, "varsayilan_guc": 0.55},
    "sayac":    {"oncelik": 1, "katman": False, "varsayilan_guc": 0.40},
    "pirilti":  {"oncelik": 1, "katman": True,  "varsayilan_guc": 0.45},
    "parilti":  {"oncelik": 1, "katman": True,  "varsayilan_guc": 0.45},
    "yagmur":   {"oncelik": 1, "katman": True,  "varsayilan_guc": 0.50},
}


# ---------------------------------------------------------------- Yardımcı DSP Araçları

def _t(sr, sure):
    return np.arange(int(sr * sure)) / sr


def _zarf(sr, n, atak=0.004, tau=0.15):
    t = np.arange(n) / sr
    a = np.clip(t / atak, 0, 1)
    return a * np.exp(-np.maximum(t - atak, 0) / tau)


def _bant(sr, x, alt, ust):
    """FFT ile keskin olmayan bant geçiren filtre."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / sr)
    X[(f < alt) | (f > ust)] = 0
    return np.fft.irfft(X, len(x))


def _tini(sr, f, sure, tau, kismi=((1, 1.0), (2.76, 0.5), (5.4, 0.25))):
    t = _t(sr, sure)
    return sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t / (tau / (m ** 0.5))) for m, a in kismi)


def _sweep(sr, f0, f1, sure, tau=None):
    t = _t(sr, sure)
    f = f0 * (f1 / f0) ** (t / sure)
    ph = 2 * np.pi * np.cumsum(f) / sr
    env = np.clip(t / 0.02, 0, 1) * (np.exp(-t / tau) if tau else np.clip((sure - t) / 0.06, 0, 1))
    return np.sin(ph) * env


def _normalize_tepe(x, sr, tepe=0.7):
    x = x / (np.max(np.abs(x)) + 1e-9) * tepe
    k = min(len(x), int(0.01 * sr))
    if k > 0:
        x[-k:] *= np.linspace(1, 0, k)
    return x


# ---------------------------------------------------------------- 16 Prosedürel Ses Sentezleyici

def ses_uret_tik(sr, guc=0.6):
    """Modern editoryal arayüz tıklaması (crisp click)."""
    sure = 0.035
    t = np.linspace(0, sure, int(sr * sure), endpoint=False)
    sinus = np.sin(2 * np.pi * 1400 * t) * np.exp(-t * 220)
    gurultu = (RNG.random(len(t)) * 2 - 1) * np.exp(-t * 400) * 0.3
    return (sinus + gurultu) * guc


def ses_uret_vurus(sr, guc=0.8):
    """Derin bas vuruşu (sub-bass punch - büyük başlık/kart ekrana indiğinde)."""
    t = _t(sr, 0.45)
    f = 70 * np.exp(-t / 0.08) + 48
    x = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t / 0.13)
    x += _bant(sr, RNG.normal(0, 1, len(t)), 300, 3000) * np.exp(-t / 0.03) * 0.25
    return _normalize_tepe(x, sr, guc)


def ses_uret_whoosh(sr, guc=0.6):
    """Kart kayması veya sahne geçişi için yumuşak rüzgar/swoosh."""
    sure = 0.35
    t = np.linspace(0, sure, int(sr * sure), endpoint=False)
    zarf = np.sin(np.pi * t / sure) ** 2
    gurultu = _bant(sr, RNG.normal(0, 1, len(t)), 250, 3200)
    return _normalize_tepe(gurultu * zarf, sr, guc * 0.8)


def ses_uret_fis(sr, guc=0.45):
    """Yumuşak kart/öğe girişi için kısa hava sesi (soft whoosh)."""
    sure = 0.20
    t = np.linspace(0, sure, int(sr * sure), endpoint=False)
    zarf = np.sin(np.pi * t / sure) ** 1.8
    gurultu = _bant(sr, RNG.normal(0, 1, len(t)), 600, 4500)
    return _normalize_tepe(gurultu * zarf, sr, guc * 0.65)


def ses_uret_sayac(sr, guc=0.4):
    """Sayaç dönerken veya rakamlar akarken mikro mekanik tık."""
    sure = 0.018
    t = np.linspace(0, sure, int(sr * sure), endpoint=False)
    return np.sin(2 * np.pi * 2600 * t) * np.exp(-t * 350) * guc


def ses_uret_zil(sr, guc=0.6):
    """Başarı, onay veya kilit çıkarım anında zarif harmonik çan."""
    sure = 0.8
    t = np.linspace(0, sure, int(sr * sure), endpoint=False)
    h1 = np.sin(2 * np.pi * 659.25 * t) * np.exp(-t * 5)
    h2 = np.sin(2 * np.pi * 987.77 * t) * np.exp(-t * 7) * 0.6
    h3 = np.sin(2 * np.pi * 1318.51 * t) * np.exp(-t * 10) * 0.4
    return (h1 + h2 + h3) * 0.45 * guc


def ses_uret_pop(sr, guc=0.5):
    """Rozet veya buton belirme pop efekti."""
    sure = 0.06
    t = np.linspace(0, sure, int(sr * sure), endpoint=False)
    freq = np.linspace(350, 850, len(t))
    phase = 2 * np.pi * np.cumsum(freq) / sr
    return np.sin(phase) * np.exp(-t * 50) * guc


def ses_uret_kut(sr, guc=0.65):
    """Damga veya vurgu kutusu ekrana vurduğunda tok ahşap/masa vuruşu."""
    t = _t(sr, 0.22)
    f = 180 * np.exp(-t / 0.03) + 65
    x = np.sin(2 * np.pi * np.cumsum(f) / sr) * _zarf(sr, len(t), 0.002, 0.045)
    x += _bant(sr, RNG.normal(0, 1, len(t)), 400, 2800) * _zarf(sr, len(t), 0.001, 0.015) * 0.4
    return _normalize_tepe(x, sr, guc)


def ses_uret_para(sr, guc=0.55):
    """İki madeni para şıngırtısı."""
    x = np.zeros(int(sr * 0.6))
    for gecik, f in ((0.0, 2950), (0.075, 3420)):
        s = _tini(sr, f, 0.5, 0.11, ((1, 1), (1.47, 0.6), (2.09, 0.35), (2.95, 0.2)))
        s[: int(0.002 * sr)] += RNG.normal(0, 0.6, int(0.002 * sr))
        i = int(gecik * sr)
        x[i:i + len(s)] += s[: len(x) - i]
    return _normalize_tepe(x, sr, guc)


def ses_uret_kasa(sr, guc=0.65):
    """Yazar kasa / finansal kazanç: mekanik 'ka' + zil 'çing'."""
    n = int(sr * 0.9)
    x = np.zeros(n)
    ka = _bant(sr, RNG.normal(0, 1, int(0.05 * sr)), 900, 4000) * _zarf(sr, int(0.05 * sr), 0.001, 0.012)
    x[: len(ka)] += ka * 0.8
    zil = _tini(sr, 2093, 0.8, 0.28, ((1, 1), (2.0, 0.45), (3.01, 0.3), (4.2, 0.12)))
    zil += _tini(sr, 2637, 0.8, 0.24, ((1, 0.6), (2.0, 0.25)))
    i = int(0.07 * sr)
    x[i:i + len(zil)] += zil[: n - i] * 0.7
    return _normalize_tepe(x, sr, guc)


def ses_uret_karalama(sr, guc=0.5):
    """Tahtaya veya editöre keçeli kalemle yazma / fosforlu çizim (0.55 sn)."""
    n = int(sr * 0.55)
    g = _bant(sr, RNG.normal(0, 1, n), 1800, 7000)
    t = np.arange(n) / sr
    mod = 0.55 + 0.45 * np.sin(2 * np.pi * 11 * t + 3 * np.sin(2 * np.pi * 2.3 * t))
    env = np.clip(t / 0.03, 0, 1) * np.clip((0.55 - t) / 0.08, 0, 1)
    return _normalize_tepe(g * mod * env, sr, guc)


def ses_uret_cizgi(sr, guc=0.5):
    """Kısa kalem çizgisi (altı çizme / üstünü kırmızıyla çizme)."""
    n = int(sr * 0.28)
    t = np.arange(n) / sr
    g = _bant(sr, RNG.normal(0, 1, n), 2500, 8000)
    return _normalize_tepe(g * (np.sin(np.pi * t / 0.28) ** 1.5), sr, guc)


def ses_uret_yukselis(sr, guc=0.55):
    """Grafik veya metrik yükselirken kısa, parlak yükselen ton + hava."""
    t = _t(sr, 0.7)
    hava = _bant(sr, RNG.normal(0, 1, len(t)), 2500, 9000) * ((t / 0.7) ** 2) * 0.35
    ton = _sweep(sr, 420, 1250, 0.7) * 0.6 + _sweep(sr, 630, 1875, 0.7) * 0.25
    return _normalize_tepe((ton + hava) * np.clip((0.7 - t) / 0.08, 0, 1), sr, guc)


def ses_uret_dusus(sr, guc=0.55):
    """Grafik veya metrik düşerken alçalan ton."""
    t = _t(sr, 0.75)
    x = (_sweep(sr, 900, 230, 0.75) * 0.7 + _sweep(sr, 1350, 345, 0.75) * 0.2) * np.exp(-t / 0.5)
    return _normalize_tepe(x, sr, guc)


def ses_uret_gum(sr, guc=0.75):
    """Şaşkınlık / dramatik yüzleşme anı: yumuşak, derin sinematik vuruş."""
    t = _t(sr, 1.1)
    f = 95 * np.exp(-t / 0.25) + 42
    ph = 2 * np.pi * np.cumsum(f) / sr
    x = np.sin(ph) * _zarf(sr, len(t), 0.003, 0.35)
    x += _bant(sr, RNG.normal(0, 1, len(t)), 60, 500) * _zarf(sr, len(t), 0.002, 0.06) * 0.5
    return _normalize_tepe(x, sr, guc)


def ses_uret_pirilti(sr, guc=0.45):
    """Işık/parlama efekti: yükselen ince çan tınıları (kısa, kibar)."""
    x = np.zeros(int(sr * 0.9))
    for i, f in enumerate((1568, 2093, 2637, 3136)):
        s = _tini(sr, f, 0.7, 0.22, ((1, 1), (2.0, 0.3)))
        j = int(i * 0.055 * sr)
        x[j:j + len(s)] += s[: len(x) - j] * (0.9 - 0.15 * i)
    return _normalize_tepe(x, sr, guc)


def ses_uret_yagmur(sr, guc=0.50):
    """Çoklu veri/kazanç akışı: art arda düşen hafif metalik tınılar."""
    x = np.zeros(int(sr * 1.4))
    for i in range(9):
        s = _tini(sr, RNG.uniform(2600, 3800), 0.35, 0.07, ((1, 1), (1.47, 0.5), (2.09, 0.3)))
        j = int((0.05 + i * 0.12 + RNG.uniform(0, 0.05)) * sr)
        x[j:j + len(s)] += s[: len(x) - j] * RNG.uniform(0.4, 1.0) * (1 - i / 12)
    return _normalize_tepe(x, sr, guc)


SES_MOTORLARI = {
    "tik": ses_uret_tik,
    "vurus": ses_uret_vurus,
    "whoosh": ses_uret_whoosh,
    "gecis": ses_uret_whoosh,
    "fis": ses_uret_fis,
    "sayac": ses_uret_sayac,
    "zil": ses_uret_zil,
    "pop": ses_uret_pop,
    "kut": ses_uret_kut,
    "para": ses_uret_para,
    "kasa": ses_uret_kasa,
    "karalama": ses_uret_karalama,
    "cizgi": ses_uret_cizgi,
    "yukselis": ses_uret_yukselis,
    "dusus": ses_uret_dusus,
    "gum": ses_uret_gum,
    "pirilti": ses_uret_pirilti,
    "parilti": ses_uret_pirilti,
    "yagmur": ses_uret_yagmur,
}


# ---------------------------------------------------------------- Çakışma Önleyici & Manifest Köprüsü

def cakisma_onle(olaylar, fps=30, en_az_aralik_sn=0.22):
    """
    Aynı anda veya çok yakın (< 0.22 sn) tetiklenen ses efektlerini öncelik (oncelik)
    puanına göre ayıklar; yüksek öncelikli olanı korur. 'katman' (sub-bass / ambient)
    sesleri ayıklamaya girmez.
    """
    ana_liste = []
    katman_liste = []

    for o in olaylar:
        tur = o.get("tur", "tik").lower()
        meta = EFEKT_META.get(tur, {"oncelik": 1, "katman": False, "varsayilan_guc": 0.5})
        if "saniye" in o and "kare" not in o:
            kare = int(round(float(o["saniye"]) * fps))
        else:
            kare = int(o.get("kare", 0))
        sn = kare / float(fps)
        kopya = dict(o)
        kopya["kare"] = max(0, kare)
        kopya["saniye"] = round(max(0.0, sn), 3)
        kopya["tur"] = tur
        kopya["oncelik"] = int(o.get("oncelik", meta["oncelik"]))
        kopya["guc"] = float(o.get("guc", meta["varsayilan_guc"]))

        if o.get("katman", meta["katman"]):
            katman_liste.append(kopya)
        else:
            ana_liste.append(kopya)

    ana_liste.sort(key=lambda x: (x["saniye"], -x["oncelik"]))
    secilenler = []
    for e in ana_liste:
        if secilenler:
            son = secilenler[-1]
            if e["saniye"] - son["saniye"] < en_az_aralik_sn:
                if e["oncelik"] > son["oncelik"]:
                    secilenler[-1] = e
                continue
        secilenler.append(e)

    birlesik = sorted(secilenler + katman_liste, key=lambda x: x["kare"])
    return birlesik


def manifestten_olaylar_uret(manifest_path, fps=30):
    """
    visual_manifest.json içindeki sahnelerin arketipine ve 'zamanlar' (beats)
    dizisine bakarak otomatik kareye kilitli SFX olayları üretir.
    """
    with open(manifest_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    scenes = data.get("scenes", [])
    olaylar = []
    cur_t = 0.0

    for idx, s in enumerate(scenes):
        dur = float(s.get("duration", 5.0))
        arch = s.get("archetype", "G1_DEV_YAZI")
        bas_t = float(s.get("start_time", cur_t))

        if arch not in ("AVATAR_INTRO", "OUTRO"):
            # Sahne geçiş sesi
            if idx > 0:
                olaylar.append({"saniye": max(0.0, bas_t - 0.15), "tur": "whoosh", "oncelik": 3})

            # Arketipe özel ana giriş ve adım sesleri (açık zaman şeması öncelikli)
            if s.get("zamanlar_mutlak"):
                mutlak_zamanlar = [float(z) for z in s["zamanlar_mutlak"]]
            elif s.get("beats_goreceli"):
                mutlak_zamanlar = [bas_t + float(b) for b in s["beats_goreceli"]]
            elif s.get("beats"):
                mutlak_zamanlar = [bas_t + float(b) for b in s["beats"]]
            elif s.get("zamanlar"):
                # Geriye uyumlu legacy 'zamanlar' alanı
                mutlak_zamanlar = [float(z) if float(z) >= bas_t else bas_t + float(z) for z in s["zamanlar"]]
            else:
                mutlak_zamanlar = []
            if not mutlak_zamanlar:
                mutlak_zamanlar = [bas_t + 0.35, bas_t + min(dur * 0.55, 2.2)]

            if arch == "CANLI_EDITOR":
                olaylar.append({"saniye": mutlak_zamanlar[0], "tur": "cizgi", "oncelik": 2})
                for z in mutlak_zamanlar[1:]:
                    olaylar.append({"saniye": z, "tur": "karalama", "oncelik": 2})
            elif arch == "FINANSAL_GRAFIK":
                olaylar.append({"saniye": mutlak_zamanlar[0], "tur": "vurus", "katman": True})
                olaylar.append({"saniye": mutlak_zamanlar[-1], "tur": "yukselis", "oncelik": 2})
            elif arch == "G2_DEV_RAKAM":
                olaylar.append({"saniye": mutlak_zamanlar[0], "tur": "gum", "oncelik": 3})
                olaylar.append({"saniye": mutlak_zamanlar[0] + 0.15, "tur": "pirilti", "katman": True})
            elif arch in ("G3_IKI_YARI", "G4_UC_SUTUN", "SEMATIK_CIZIM"):
                olaylar.append({"saniye": mutlak_zamanlar[0], "tur": "fis", "oncelik": 1})
                for z in mutlak_zamanlar[1:]:
                    olaylar.append({"saniye": z, "tur": "kut", "oncelik": 2})
            elif arch == "CHATGPT_EXCHANGE":
                for z in mutlak_zamanlar:
                    olaylar.append({"saniye": z, "tur": "pop", "oncelik": 1})
            elif arch == "BOOK_FLIP":
                olaylar.append({"saniye": mutlak_zamanlar[0], "tur": "whoosh", "oncelik": 2})
                olaylar.append({"saniye": mutlak_zamanlar[-1], "tur": "zil", "oncelik": 2})
            elif arch == "YIRTIK_KAGIT_KART":
                olaylar.append({"saniye": mutlak_zamanlar[0], "tur": "fis", "oncelik": 2})
                for z in mutlak_zamanlar[1:]:
                    olaylar.append({"saniye": z, "tur": "kut", "oncelik": 2})
            elif arch == "ESKIZ_SUTUN_GRAFIK":
                olaylar.append({"saniye": mutlak_zamanlar[0], "tur": "yukselis", "oncelik": 2})
                if len(mutlak_zamanlar) > 1:
                    olaylar.append({"saniye": mutlak_zamanlar[1], "tur": "karalama", "oncelik": 2})
                for z in mutlak_zamanlar[2:]:
                    olaylar.append({"saniye": z, "tur": "kut", "oncelik": 2})
            elif arch == "IKON_INSAN_ORANI":
                olaylar.append({"saniye": mutlak_zamanlar[0], "tur": "pop", "oncelik": 2})
                for z in mutlak_zamanlar[1:]:
                    olaylar.append({"saniye": z, "tur": "karalama", "oncelik": 2})
            elif arch in ("BASAMAK_MERDIVEN", "NEDENSELLIK_KOPRUSU"):
                olaylar.append({"saniye": mutlak_zamanlar[0], "tur": "cizgi", "oncelik": 2})
                for z in mutlak_zamanlar[1:]:
                    olaylar.append({"saniye": z, "tur": "kut", "oncelik": 2})
            else:
                olaylar.append({"saniye": mutlak_zamanlar[0], "tur": "vurus", "katman": True})
                for z in mutlak_zamanlar[1:]:
                    olaylar.append({"saniye": z, "tur": "tik", "oncelik": 1})

            # Sahnede özel tanımlanmış sesler varsa (en yüksek öncelik: 9)
            for ozel in s.get("sesler", []):
                ozel_t = float(ozel.get("t", bas_t + 0.5))
                if ozel_t < bas_t and bas_t > 0:
                    ozel_t += bas_t
                olaylar.append({
                    "saniye": ozel_t,
                    "tur": ozel.get("ad") or ozel.get("tur", "tik"),
                    "guc": ozel.get("guc", 0.65),
                    "oncelik": 9
                })

        cur_t = bas_t + dur

    toplam_kare = int(math.ceil(cur_t * fps)) + fps
    temiz_olaylar = cakisma_onle(olaylar, fps=fps)
    return {
        "fps": fps,
        "toplam_kare": toplam_kare,
        "en_az_aralik_sn": 0.22,
        "olaylar": temiz_olaylar
    }


def render_sfx(olaylar_veri, cikis_dosyasi, sr=48000):
    fps = olaylar_veri.get("fps", 30)
    toplam_kare = olaylar_veri.get("toplam_kare", 0)
    en_az_aralik = float(olaylar_veri.get("en_az_aralik_sn", 0.22))
    ham_olaylar = olaylar_veri.get("olaylar", [])

    olaylar = cakisma_onle(ham_olaylar, fps=fps, en_az_aralik_sn=en_az_aralik)

    if not toplam_kare and olaylar:
        toplam_kare = max(o.get("kare", 0) for o in olaylar) + fps

    toplam_sure = max(1.0, (toplam_kare / fps) + 0.5)
    toplam_ornek = int(sr * toplam_sure)

    sol_kanal = np.zeros(toplam_ornek, dtype=np.float32)
    sag_kanal = np.zeros(toplam_ornek, dtype=np.float32)

    for o in olaylar:
        kare = o.get("kare", 0)
        tur = o.get("tur", "tik").lower()
        guc = float(o.get("guc", 0.6))
        pan = float(o.get("pan", 0.0))  # -1.0 sol, +1.0 sağ

        if tur not in SES_MOTORLARI:
            tur = "tik"

        ornek_baslangic = int((kare / fps) * sr)
        if ornek_baslangic >= toplam_ornek:
            continue

        dalga = SES_MOTORLARI[tur](sr, guc)
        ornek_uzunluk = len(dalga)
        ornek_bitis = min(toplam_ornek, ornek_baslangic + ornek_uzunluk)
        eklenecek_uzunluk = ornek_bitis - ornek_baslangic

        sol_kazanc = math.cos((pan + 1) * math.pi / 4)
        sag_kazanc = math.sin((pan + 1) * math.pi / 4)

        sol_kanal[ornek_baslangic:ornek_bitis] += dalga[:eklenecek_uzunluk] * sol_kazanc
        sag_kanal[ornek_baslangic:ornek_bitis] += dalga[:eklenecek_uzunluk] * sag_kazanc

    # Limiter / Normalizasyon (asla kırpılma yapmaz)
    maks_deger = max(np.max(np.abs(sol_kanal)), np.max(np.abs(sag_kanal)), 0.0001)
    if maks_deger > 0.95:
        sol_kanal = (sol_kanal / maks_deger) * 0.95
        sag_kanal = (sag_kanal / maks_deger) * 0.95

    sol_int16 = (sol_kanal * 32767).astype(np.int16)
    sag_int16 = (sag_kanal * 32767).astype(np.int16)

    stereo = np.empty((toplam_ornek * 2,), dtype=np.int16)
    stereo[0::2] = sol_int16
    stereo[1::2] = sag_int16

    os.makedirs(os.path.dirname(os.path.abspath(str(cikis_dosyasi))), exist_ok=True)
    with wave.open(str(cikis_dosyasi), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(stereo.tobytes())

    elenecek = max(0, len(ham_olaylar) - len(olaylar))
    print(f"🔊 [SFX ÜRETİLDİ]: {cikis_dosyasi} ({toplam_sure:.2f} sn, {len(olaylar)} net olay, {elenecek} çakışan ses elendi)")


def main():
    ap = argparse.ArgumentParser(description="Kareye kilitli prosedürel SFX motoru (v2 - 16 ses + çakışma önleyici).")
    ap.add_argument("girdi", help="olaylar.json dosyası VEYA --manifest ile visual_manifest.json")
    ap.add_argument("cikis", help="Çıktı wav dosyası")
    ap.add_argument("--manifest", action="store_true", help="Girdiyi visual_manifest.json olarak oku ve otomatik SFX planla")
    ap.add_argument("--sr", type=int, default=48000, help="Örnekleme hızı (varsayılan: 48000)")
    args = ap.parse_args()

    girdi_yol = Path(args.girdi).resolve()
    cikis_yol = Path(args.cikis).resolve()

    if not girdi_yol.exists():
        sys.exit(f"Dosya bulunamadı: {girdi_yol}")

    if args.manifest or girdi_yol.name == "visual_manifest.json":
        veri = manifestten_olaylar_uret(str(girdi_yol))
        olaylar_json_yol = cikis_yol.parent / "olaylar_auto.json"
        olaylar_json_yol.write_text(json.dumps(veri, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"📋 [OTOMATİK SFX PLANI]: {olaylar_json_yol} oluşturuldu.")
    else:
        veri = json.loads(girdi_yol.read_text(encoding="utf-8"))

    render_sfx(veri, cikis_yol, args.sr)


if __name__ == "__main__":
    main()
