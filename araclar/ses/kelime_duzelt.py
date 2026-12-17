#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
kelime_duzelt.py — Faster-Whisper kelime zamanlarını sesin 5 ms / 20 ms RMS enerji eğrisiyle hizalar.

Desteklenen girdi şemaları:
  1. Stüdyo standardı (ses_analiz.py): [{"k": "merhaba", "bas": 0.12, "son": 0.45}, ...]
  2. Edit-motoru biçimi: {"kelimeler": [{"kelime": "...", "bas": ..., "bit": ...}]}
  3. OpenAI verbose_json: {"words": [...]} veya {"segments": [{"words": [...]}]}

Girdi bizim stüdyo şemasındaysa çıktı da birebir [{"k", "bas", "son"}] şemasında korunur.

Kullanım:
  python araclar\\ses\\kelime_duzelt.py <kelimeler.json> <ses.wav> [cikti.json] [--ust-db 10] [--yuzdelik 10] [--esik-db -41] [--en-cok-kayma 0.30] [--rapor rapor.md]
"""
import argparse
import json
import os
import shutil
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

SR, HOP, WIN = 48000, 240, 4  # 5 ms adım, 20 ms pencere


def _girdi_coz(data):
    """Farklı kelime JSON biçimlerini normalize iç listeye ve şema etiketine dönüştürür."""
    if isinstance(data, list):
        sema = "studyo"
        W = [
            {
                "kelime": w.get("k", w.get("kelime", w.get("word", ""))).strip(),
                "s": float(w["bas"]),
                "e": float(w.get("son", w.get("bit", w.get("end")))),
            }
            for w in data
        ]
    elif isinstance(data, dict) and "kelimeler" in data:
        sema = "edit_motoru"
        W = [
            {
                "kelime": w.get("kelime", w.get("k", "")).strip(),
                "s": float(w["bas"]),
                "e": float(w.get("bit", w.get("son"))),
            }
            for w in data["kelimeler"]
        ]
    elif isinstance(data, dict):
        sema = "whisper"
        ham = data.get("words") or [w for s in data.get("segments", []) for w in s.get("words", [])]
        W = [
            {
                "kelime": w["word"].strip(),
                "s": float(w["start"]),
                "e": float(w["end"]),
            }
            for w in ham
        ]
    else:
        raise ValueError("Desteklenmeyen kelimeler.json biçimi.")
    return W, sema


def _enerji_maskesi(ses_yolu, ust_db=10.0, yuzdelik=10.0, esik_db=None):
    p = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-nostdin", "-i", ses_yolu, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
        stdout=subprocess.PIPE,
    )
    guc, kalan = [], np.zeros(0, np.float32)
    try:
        while True:
            b = p.stdout.read(SR * 4 * 10)
            if not b:
                break
            x = np.concatenate([kalan, np.frombuffer(b, "<f4")])
            n = len(x) // HOP
            if n:
                guc.append((x[: n * HOP].reshape(n, HOP).astype(np.float64) ** 2).mean(1))
            kalan = x[n * HOP:]
    finally:
        if p.stdout:
            p.stdout.close()
        p.wait()

    if not guc:
        return None, None, -90.0, -80.0
    g = np.concatenate(guc)
    g = np.convolve(g, np.ones(WIN) / WIN, mode="same")
    e = 10.0 * np.log10(g + 1e-12)
    t = (np.arange(len(e)) + 0.5) * HOP / SR
    gercek = e[e > -90.0]
    taban = float(np.percentile(gercek, yuzdelik)) if len(gercek) else -90.0
    esik = esik_db if esik_db is not None else taban + ust_db
    m = e > esik

    def calistir(maske, deger, uzun):
        i, n_m = 0, len(maske)
        while i < n_m:
            if maske[i] == deger:
                j = i
                while j < n_m and maske[j] == deger:
                    j += 1
                if j - i < uzun and i > 0 and j < n_m:
                    maske[i:j] = not deger
                i = j
            else:
                i += 1

    calistir(m, False, 8)  # <= 40 ms boşlukları köprüle
    calistir(m, True, 6)   # < 30 ms adacıkları at
    return m, t, taban, esik


def kelimeleri_duzelt(
    kelimeler_girdisi,
    ses_yolu,
    ust_db=10.0,
    yuzdelik=10.0,
    esik_db=None,
    en_cok_kayma=0.30,
):
    """
    Kelime listesini (studyo/edit_motoru/whisper biçiminde) ses enerjisine hizalar.
    Döner: (cikti_listesi_studyo_semasinda, detay_ve_istatistik_dict)
    """
    W, sema = _girdi_coz(kelimeler_girdisi)
    if not W:
        raise ValueError("Kelime listesi boş.")

    m, t, taban, esik = _enerji_maskesi(ses_yolu, ust_db=ust_db, yuzdelik=yuzdelik, esik_db=esik_db)
    if m is None:
        studyo_out = [{"k": w["kelime"], "bas": round(w["s"], 2), "son": round(w["e"], 2)} for w in W]
        return studyo_out, {
            "sema": sema,
            "toplam_kelime": len(W),
            "degisen_kelime": 0,
            "ort_sapma_ms": 0.0,
            "taban_dBFS": round(taban, 1),
            "esik_dBFS": round(esik, 1),
            "detay": [],
        }

    idx = lambda tt: int(min(max(round(tt * SR / HOP - 0.5), 0), len(m) - 1))

    def ada_bas(i):
        while i > 0 and m[i - 1]:
            i -= 1
        return float(t[i] - HOP / SR / 2)

    def ada_son(i):
        while i < len(m) - 1 and m[i + 1]:
            i += 1
        return float(t[i] + HOP / SR / 2)

    detay = []
    studyo_out = []
    for k, w in enumerate(W):
        s, en = w["s"], w["e"]
        bas, bit = s, en
        kb, ks = "whisper", "whisper"

        i = idx(s)
        if not m[i]:
            j = i
            while j < len(m) and not m[j] and t[j] < min(en, s + en_cok_kayma):
                j += 1
            if j < len(m) and m[j] and t[j] < en:
                bas, kb = float(t[j] - HOP / SR / 2), "enerji: sessizlikten sonraki ada başı"
        else:
            ob = ada_bas(i)
            onceki_e = W[k - 1]["e"] if k else -1.0
            if s - ob <= 0.15 and onceki_e <= ob + 0.01:
                bas, kb = ob, "enerji: ada başı"

        i = idx(en)
        if not m[i]:
            j = i
            while j > 0 and not m[j] and t[j] > max(bas, en - en_cok_kayma):
                j -= 1
            if m[j] and t[j] > bas:
                bit, ks = float(t[j] + HOP / SR / 2), "enerji: sessizlikten önceki ada sonu"
        else:
            oe = ada_son(i)
            sonraki_s = W[k + 1]["s"] if k + 1 < len(W) else 1e9
            if oe - en <= 0.15 and sonraki_s >= oe - 0.01:
                bit, ks = oe, "enerji: ada sonu"

        if bit - bas < 0.02:
            bas, bit = s, en
            kb, ks = "whisper (düzeltme reddedildi: süre < 20 ms)", "whisper"

        sapma_ms = round(max(abs(bas - s), abs(bit - en)) * 1000.0)
        detay.append({
            "kelime": w["kelime"],
            "bas": round(bas, 3),
            "bit": round(bit, 3),
            "bas_whisper": round(s, 3),
            "bit_whisper": round(en, 3),
            "sapma_ms": sapma_ms,
            "kaynak_bas": kb,
            "kaynak_bit": ks,
        })
        studyo_out.append({
            "k": w["kelime"],
            "bas": round(bas, 3),
            "son": round(bit, 3),
        })

    degisen = [d for d in detay if d["sapma_ms"] > 0]
    ort_ms = round(sum(d["sapma_ms"] for d in degisen) / len(degisen), 1) if degisen else 0.0
    stat = {
        "sema": sema,
        "toplam_kelime": len(W),
        "degisen_kelime": len(degisen),
        "ort_sapma_ms": ort_ms,
        "taban_dBFS": round(taban, 1),
        "esik_dBFS": round(esik, 1),
        "detay": detay,
    }
    return studyo_out, stat


def main():
    ap = argparse.ArgumentParser(description="Whisper kelime zamanlarını ses enerji eğrisine hizalar.")
    ap.add_argument("whisper", help="kelimeler.json (stüdyo veya whisper biçimi)")
    ap.add_argument("ses", help="Ses dosyası (.wav/.mp3)")
    ap.add_argument("cikti", nargs="?", help="Çıktı JSON yolu (boş bırakılırsa yerinde güncellenir)")
    ap.add_argument("--ust-db", type=float, default=10.0)
    ap.add_argument("--yuzdelik", type=float, default=10.0)
    ap.add_argument("--esik-db", type=float)
    ap.add_argument("--en-cok-kayma", type=float, default=0.30)
    ap.add_argument("--detay-json", help="Sapma ve kaynak bilgilerini içeren ayrıntılı JSON yolu")
    ap.add_argument("--rapor", help="En büyük kaymaları özetleyen Markdown raporu")
    a = ap.parse_args()

    with open(a.whisper, "r", encoding="utf-8") as f:
        ham = json.load(f)

    studyo_out, stat = kelimeleri_duzelt(
        ham, a.ses,
        ust_db=a.ust_db, yuzdelik=a.yuzdelik,
        esik_db=a.esik_db, en_cok_kayma=a.en_cok_kayma,
    )

    hedef = a.cikti or a.whisper
    if not a.cikti:
        yedek = os.path.join(os.path.dirname(os.path.abspath(a.whisper)), "kelimeler_ham.json")
        if not os.path.exists(yedek):
            shutil.copyfile(a.whisper, yedek)

    os.makedirs(os.path.dirname(os.path.abspath(hedef)), exist_ok=True)
    with open(hedef, "w", encoding="utf-8") as f:
        if stat["sema"] == "edit_motoru" and a.cikti:
            json.dump(
                {
                    "ses": os.path.abspath(a.ses),
                    "taban_dBFS": stat["taban_dBFS"],
                    "esik_dBFS": stat["esik_dBFS"],
                    "kelimeler": stat["detay"],
                },
                f, ensure_ascii=False, indent=2,
            )
        else:
            json.dump(studyo_out, f, ensure_ascii=False, indent=2)

    if a.detay_json:
        os.makedirs(os.path.dirname(os.path.abspath(a.detay_json)), exist_ok=True)
        with open(a.detay_json, "w", encoding="utf-8") as f:
            json.dump(stat, f, ensure_ascii=False, indent=2)

    if a.rapor:
        os.makedirs(os.path.dirname(os.path.abspath(a.rapor)), exist_ok=True)
        sirali = sorted(stat["detay"], key=lambda r: -r["sapma_ms"])
        satirlar = [
            f"# Kelime Enerji Düzeltme Raporu",
            f"- Toplam kelime: {stat['toplam_kelime']}",
            f"- Düzeltilen: {stat['degisen_kelime']} (ort. {stat['ort_sapma_ms']} ms)",
            f"- Taban: {stat['taban_dBFS']} dBFS | Eşik: {stat['esik_dBFS']} dBFS\n",
            "| Kelime | Whisper | Enerji | Sapma (ms) | Kaynak |",
            "|---|---|---|---|---|",
        ]
        for r in sirali[:30]:
            satirlar.append(
                f"| {r['kelime']} | {r['bas_whisper']:.3f}–{r['bit_whisper']:.3f} | "
                f"{r['bas']:.3f}–{r['bit']:.3f} | {r['sapma_ms']} | {r['kaynak_bas']} / {r['kaynak_bit']} |"
            )
        with open(a.rapor, "w", encoding="utf-8") as f:
            f.write("\n".join(satirlar) + "\n")

    print(
        f"🎯 [KELİME DÜZELT]: {stat['degisen_kelime']}/{stat['toplam_kelime']} kelime hizalandı "
        f"(ort. {stat['ort_sapma_ms']} ms, taban {stat['taban_dBFS']} dBFS, eşik {stat['esik_dBFS']} dBFS) -> {hedef}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
