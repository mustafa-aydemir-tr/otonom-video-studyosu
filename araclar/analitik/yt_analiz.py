#!/usr/bin/env python3
"""
Uzman Yazar YouTube Analitik & Video DNA Çapraz-Analiz Aracı (yt_analiz.py)

Alt komutlar:
  kapak-indir [--force]
      katalog.json içindeki tüm youtube_id sahibi videoların canlı YouTube
      küçük resimlerini analitik/kapaklar/<kod>_<id>.jpg olarak indirir.

  ice-aktar <klasor_veya_zip> --tarih YYYY-MM-DD [--otomatik-esle]
      YouTube Studio CSV/ZIP çıktılarını sütun imzasına göre otomatik tanır,
      katalog.json'a tarihli snapshot olarak işler ve yeni ID'ler için
      süre + başlık benzerliğine dayalı otomatik eşleşme önerir.

  ekle --kod <V07> --format <long|shorts> --mp4 <yol> [--srt <yol>] ...
      Yeni üretilen videonun taslak DNA kaydını (yayin_bekliyor) ekler.

  bagla --kod <V07> --url <youtube_url> [--kapak K2] [--baslik "..."]
      Yayınlanan video linkini ve seçilen kapağı kayda bağlar; değişiklik varsa
      degisiklik_gunlugu listesine tarihli işler.

  rapor [--cikti <md_yolu>]
      Deterministik "Ne Yaptık <-> Ne Sonuç Aldık" çapraz tablolarını üretir.
      n < 3 veya gösterim < 200 olan kırılımlara otomatik [VERİ YETERSİZ] basar.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import difflib
import io
import json
import re
import statistics
import subprocess
import urllib.error
import urllib.request
import zipfile
from collections import defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(r".")
ANALITIK_DIR = ROOT / "analitik"
KATALOG_PATH = ANALITIK_DIR / "katalog.json"
KAPAK_DIR = ANALITIK_DIR / "kapaklar"


def load_katalog() -> dict[str, Any]:
    with open(KATALOG_PATH, encoding="utf-8") as f:
        return json.load(f)


def save_katalog(data: dict[str, Any]) -> None:
    data["son_guncelleme"] = dt.date.today().isoformat()
    with open(KATALOG_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def extract_youtube_id(val: str) -> str:
    val = val.strip()
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", val):
        return val
    m = re.search(r"(?:v=|youtu\.be/|shorts/|embed/)([A-Za-z0-9_-]{11})", val)
    if m:
        return m.group(1)
    raise ValueError(f"Geçerli YouTube ID/URL bulunamadı: {val}")


def ffprobe_duration(path: Path) -> float | None:
    if not path.exists():
        return None
    try:
        out = subprocess.check_output(
            [
                "ffprobe", "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                str(path),
            ],
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
        return round(float(out), 2)
    except Exception:
        return None


def parse_srt(path: Path) -> list[tuple[float, float, str]]:
    txt = path.read_text(encoding="utf-8-sig", errors="replace")
    blocks = re.split(r"\r?\n\r?\n", txt.strip())
    entries: list[tuple[float, float, str]] = []
    for b in blocks:
        lines = [l.strip() for l in b.splitlines() if l.strip()]
        if len(lines) < 2:
            continue
        ts_idx = 0 if "-->" in lines[0] else (1 if "-->" in lines[1] else -1)
        if ts_idx == -1:
            continue
        m = re.match(
            r"(\d\d):(\d\d):(\d\d)[,\.](\d\d\d)\s*-->\s*(\d\d):(\d\d):(\d\d)[,\.](\d\d\d)",
            lines[ts_idx],
        )
        if not m:
            continue
        g = list(map(int, m.groups()))
        start = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
        end = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        text = re.sub(r"<[^>]+>", "", " ".join(lines[ts_idx + 1 :])).strip()
        entries.append((start, end, text))
    return entries


def slice_srt(entries: list[tuple[float, float, str]], max_s: float | None = None, from_end_s: float | None = None) -> str:
    if not entries:
        return ""
    total = entries[-1][1]
    if from_end_s is not None:
        cutoff = max(0.0, total - from_end_s)
        return " ".join(t for _, e, t in entries if e >= cutoff).strip()
    assert max_s is not None
    return " ".join(t for s, _, t in entries if s < max_s).strip()


def to_int(val: Any) -> int:
    s = str(val or "").strip().replace(",", "")
    if not s:
        return 0
    return int(round(float(s)))


def to_float(val: Any) -> float:
    s = str(val or "").strip().replace(",", "")
    if not s:
        return 0.0
    return float(s)


def parse_hms(s: str) -> float:
    s = (s or "").strip()
    if not s:
        return 0.0
    parts = s.split(":")
    try:
        if len(parts) == 3:
            return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
        if len(parts) == 2:
            return int(parts[0]) * 60 + float(parts[1])
        return float(parts[0])
    except Exception:
        return 0.0


def fmt_sec(sec: float) -> str:
    if sec >= 60:
        m = int(sec // 60)
        s = int(round(sec - m * 60))
        return f"{m} dk {s:02d} sn"
    return f"{sec:.1f} sn"


# ---------------------------------------------------------------------------
# Subcommand: kapak-indir
# ---------------------------------------------------------------------------
def cmd_kapak_indir(args: argparse.Namespace) -> None:
    KAPAK_DIR.mkdir(parents=True, exist_ok=True)
    kat = load_katalog()
    ok = 0
    skip = 0
    fail = []
    variants = ["maxresdefault.jpg", "sddefault.jpg", "hqdefault.jpg"]

    for v in kat["videolar"]:
        yt_id = v.get("youtube_id")
        if not yt_id:
            continue
        code = v["uretim_kodu"]
        dst = KAPAK_DIR / f"{code}_{yt_id}.jpg"
        rel = str(dst.relative_to(ROOT))
        if dst.exists() and not args.force:
            v["yayin"]["canli_kapak_yolu"] = rel
            skip += 1
            continue

        downloaded = False
        used_variant = None
        for var in variants:
            url = f"https://i.ytimg.com/vi/{yt_id}/{var}"
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            try:
                with urllib.request.urlopen(req, timeout=15) as resp:
                    if resp.status == 200:
                        data = resp.read()
                        if len(data) > 1500:
                            dst.write_bytes(data)
                            downloaded = True
                            used_variant = var
                            break
            except urllib.error.HTTPError:
                continue
            except Exception as e:
                print(f"[UYARI] {code} ({yt_id}) {var}: {e}")
                continue

        if downloaded:
            v["yayin"]["canli_kapak_yolu"] = rel
            ok += 1
            print(f"[OK] {code:<8} {yt_id} -> {used_variant} ({dst.stat().st_size // 1024} KB)")
        else:
            fail.append((code, yt_id))
            print(f"[HATA] {code:<8} {yt_id} indirilemedi")

    save_katalog(kat)
    print(f"\nÖzet: {ok} indirildi, {skip} zaten vardı, {len(fail)} hata.")
    if fail:
        print("Başarısızlar:", fail)


# ---------------------------------------------------------------------------
# Subcommand: ice-aktar
# ---------------------------------------------------------------------------
def iter_csv_texts(target: Path):
    if target.is_file():
        if target.suffix.lower() == ".zip":
            with zipfile.ZipFile(target, "r") as z:
                for name in z.namelist():
                    if name.lower().endswith(".csv"):
                        yield f"{target.name}::{name}", z.read(name).decode("utf-8-sig", errors="replace")
        elif target.suffix.lower() == ".csv":
            yield target.name, target.read_text(encoding="utf-8-sig", errors="replace")
    elif target.is_dir():
        for p in sorted(target.rglob("*")):
            if not p.is_file():
                continue
            if p.suffix.lower() == ".csv":
                yield p.name, p.read_text(encoding="utf-8-sig", errors="replace")
            elif p.suffix.lower() == ".zip":
                with zipfile.ZipFile(p, "r") as z:
                    for name in z.namelist():
                        if name.lower().endswith(".csv"):
                            yield f"{p.name}::{name}", z.read(name).decode("utf-8-sig", errors="replace")


def classify_csv(headers: list[str]) -> str:
    hs = set(h.strip() for h in headers)
    if {"İçerik", "Video başlığı", "Süre", "Görüntüleme", "Küçük resim gösterimleri"}.issubset(hs):
        return "video_tablo"
    if {"İçerik türü", "Aktif izlenme", "Yayınlanmış video sayısı"}.issubset(hs):
        return "icerik_turu"
    if {"Trafik kaynağı", "Görüntüleme", "İzlenme süresi (saat)"}.issubset(hs):
        return "trafik_kaynagi"
    if hs == {"Tarih", "Görüntüleme"}:
        return "kanal_gunluk_toplam"
    if {"Tarih", "İçerik", "Görüntüleme"}.issubset(hs):
        return "video_gunluk"
    if {"Tarih", "İçerik türü", "Aktif izlenme"}.issubset(hs):
        return "icerik_turu_gunluk"
    if {"Tarih", "İçerik türü", "Aboneler"}.issubset(hs):
        return "icerik_turu_abone_gunluk"
    if {"Tarih", "Trafik kaynağı", "Görüntüleme"}.issubset(hs):
        return "trafik_kaynagi_gunluk"
    return "bilinmeyen"


def suggest_match(title: str, dur: int, pending: list[dict[str, Any]]) -> tuple[dict[str, Any] | None, float]:
    best = None
    best_score = 0.0
    t_low = title.lower()
    for v in pending:
        vdur = v["uretim_dna"].get("sure_sn_yerel")
        if vdur is None:
            continue
        diff = abs(vdur - dur)
        if diff > 3.0:
            continue
        dur_score = max(0.0, 1.0 - diff / 3.0)
        ref_text = " ".join([
            v["uretim_dna"].get("arama_hedefi") or "",
            Path(v["dosyalar"].get("mp4") or "").stem.replace("_", " ").replace("-", " "),
            Path(v["dosyalar"].get("srt") or "").stem.replace("_", " ").replace("-", " "),
        ]).lower()
        txt_score = difflib.SequenceMatcher(None, t_low, ref_text).ratio()
        score = 0.65 * dur_score + 0.35 * txt_score
        if score > best_score:
            best_score = score
            best = v
    return best, round(best_score, 3)


def cmd_ice_aktar(args: argparse.Namespace) -> None:
    src = Path(args.kaynak)
    if not src.exists():
        raise FileNotFoundError(f"Bulunamadı: {src}")
    tarih = args.tarih
    kat = load_katalog()
    by_yt = {v["youtube_id"]: v for v in kat["videolar"] if v.get("youtube_id")}

    kanal_snap = next((s for s in kat["kanal_gecmisi"] if s["tarih"] == tarih), None)
    if kanal_snap is None:
        kanal_snap = {
            "tarih": tarih,
            "toplam": {},
            "icerik_turu": [],
            "trafik_kaynagi": [],
            "gunluk_toplam": [],
            "icerik_turu_gunluk_ozet": {},
        }
        kat["kanal_gecmisi"].append(kanal_snap)

    matched_videos = 0
    unmatched_videos = []
    abone_gunluk: dict[str, dict[str, int]] = defaultdict(dict)
    aktif_gunluk: dict[str, dict[str, int]] = defaultdict(dict)

    for src_name, text in iter_csv_texts(src):
        reader = csv.DictReader(io.StringIO(text))
        if not reader.fieldnames:
            continue
        kind = classify_csv(reader.fieldnames)
        rows = list(reader)
        print(f"  [{kind:<24}] {src_name} ({len(rows)} satır)")

        if kind == "video_tablo":
            for r in rows:
                vid_id = (r.get("İçerik") or "").strip()
                if vid_id == "Toplam" or not vid_id:
                    kanal_snap["toplam"] = {
                        "goruntuleme": to_int(r.get("Görüntüleme")),
                        "izlenme_saat": round(to_float(r.get("İzlenme süresi (saat)")), 4),
                        "aboneler": to_int(r.get("Aboneler")),
                        "gosterim": to_int(r.get("Küçük resim gösterimleri")),
                        "to_yuzde": round(to_float(r.get("Küçük resim tıklama oranı (%)")), 2),
                    }
                    continue

                dur = to_int(r.get("Süre"))
                views = to_int(r.get("Görüntüleme"))
                wt_h = round(to_float(r.get("İzlenme süresi (saat)")), 4)
                subs = to_int(r.get("Aboneler"))
                imp = to_int(r.get("Küçük resim gösterimleri"))
                ctr = round(to_float(r.get("Küçük resim tıklama oranı (%)")), 2)
                avd_sn = round((wt_h * 3600 / views), 2) if views > 0 else 0.0
                apv_pct = round((avd_sn / dur * 100), 2) if dur > 0 else 0.0
                title = (r.get("Video başlığı") or "").strip()
                pub_date = (r.get("Videonun yayınlanma tarihi") or "").strip()

                snap = {
                    "tarih": tarih,
                    "goruntuleme": views,
                    "izlenme_saat": wt_h,
                    "aboneler": subs,
                    "gosterim": imp,
                    "to_yuzde": ctr,
                    "sure_sn_yt": dur,
                    "avd_sn_hesap": avd_sn,
                    "apv_yuzde_hesap": apv_pct,
                }

                target = by_yt.get(vid_id)
                if target is None:
                    pending = [v for v in kat["videolar"] if v["durum"] == "yayin_bekliyor" and not v.get("youtube_id")]
                    cand, score = suggest_match(title, dur, pending)
                    if args.otomatik_esle and cand is not None and score >= 0.60:
                        cand["youtube_id"] = vid_id
                        cand["youtube_url"] = f"https://youtu.be/{vid_id}"
                        cand["durum"] = "yayinda"
                        by_yt[vid_id] = cand
                        target = cand
                        print(f"    -> [OTO-ESLE] {vid_id} -> {cand['uretim_kodu']} (skor={score})")
                    else:
                        unmatched_videos.append((vid_id, dur, title, cand["uretim_kodu"] if cand else None, score))
                        continue

                target["yayin"]["yayin_tarihi"] = pub_date
                old_title = target["yayin"].get("yayinlanan_baslik")
                if old_title and old_title != title:
                    target["yayin"]["degisiklik_gunlugu"].append({
                        "tarih": tarih, "alan": "baslik", "eski": old_title, "yeni": title
                    })
                target["yayin"]["yayinlanan_baslik"] = title

                hist = [h for h in target["performans_gecmisi"] if h["tarih"] != tarih]
                hist.append(snap)
                hist.sort(key=lambda x: x["tarih"])
                target["performans_gecmisi"] = hist
                target["son_performans"] = snap
                matched_videos += 1

        elif kind == "video_gunluk":
            by_vid_daily: dict[str, list[dict[str, Any]]] = defaultdict(list)
            for r in rows:
                vid_id = (r.get("İçerik") or "").strip()
                g = to_int(r.get("Görüntüleme"))
                if vid_id and g > 0:
                    by_vid_daily[vid_id].append({"tarih": r["Tarih"], "goruntuleme": g})
            for vid_id, items in by_vid_daily.items():
                target = by_yt.get(vid_id)
                if target is None:
                    continue
                items.sort(key=lambda x: x["tarih"])
                tot_d = sum(x["goruntuleme"] for x in items)
                d1 = items[0]["goruntuleme"] if items else 0
                target["gunluk_goruntuleme"] = items
                if target["son_performans"] and tot_d > 0:
                    target["son_performans"]["ilk_gun_payi_yuzde"] = round(d1 / tot_d * 100, 1)

        elif kind == "icerik_turu":
            parsed = []
            for r in rows:
                ct = (r.get("İçerik türü") or "").strip()
                parsed.append({
                    "icerik_turu": ct,
                    "aktif_izlenme": to_int(r.get("Aktif izlenme")),
                    "aboneler": to_int(r.get("Aboneler")),
                    "ort_goruntuleme_yuzde": to_float(r.get("Ortalama görüntüleme yüzdesi (%)")),
                    "video_sayisi": to_int(r.get("Yayınlanmış video sayısı")),
                    "goruntuleme": to_int(r.get("Görüntüleme")),
                    "izlenme_saat": round(to_float(r.get("İzlenme süresi (saat)")), 4),
                    "studio_ort_sure": (r.get("Ortalama görüntüleme süresi") or "").strip(),
                    "studio_ort_sure_sn": round(parse_hms(r.get("Ortalama görüntüleme süresi") or ""), 1),
                })
            kanal_snap["icerik_turu"] = parsed

        elif kind == "trafik_kaynagi":
            parsed = []
            for r in rows:
                parsed.append({
                    "trafik_kaynagi": (r.get("Trafik kaynağı") or "").strip(),
                    "goruntuleme": to_int(r.get("Görüntüleme")),
                    "izlenme_saat": round(to_float(r.get("İzlenme süresi (saat)")), 4),
                    "studio_ort_sure": (r.get("Ortalama görüntüleme süresi") or "").strip(),
                    "studio_ort_sure_sn": round(parse_hms(r.get("Ortalama görüntüleme süresi") or ""), 1),
                    "gosterim": to_int(r.get("Küçük resim gösterimleri")),
                    "to_yuzde": round(to_float(r.get("Küçük resim tıklama oranı (%)")), 2),
                })
            kanal_snap["trafik_kaynagi"] = parsed

        elif kind == "kanal_gunluk_toplam":
            kanal_snap["gunluk_toplam"] = [
                {"tarih": r["Tarih"], "goruntuleme": to_int(r.get("Görüntüleme"))}
                for r in rows if to_int(r.get("Görüntüleme")) > 0
            ]

        elif kind == "icerik_turu_abone_gunluk":
            for r in rows:
                ab = to_int(r.get("Aboneler"))
                if ab != 0:
                    abone_gunluk[r["Tarih"]][r["İçerik türü"]] = ab

        elif kind == "icerik_turu_gunluk":
            for r in rows:
                ak = to_int(r.get("Aktif izlenme"))
                if ak > 0:
                    aktif_gunluk[r["Tarih"]][r["İçerik türü"]] = ak

    if abone_gunluk:
        kanal_snap["icerik_turu_gunluk_ozet"]["aboneler"] = dict(sorted(abone_gunluk.items()))
    if aktif_gunluk:
        kanal_snap["icerik_turu_gunluk_ozet"]["aktif_izlenme"] = dict(sorted(aktif_gunluk.items()))

    kat["kanal_gecmisi"].sort(key=lambda x: x["tarih"])
    save_katalog(kat)

    print(f"\n[OK] {tarih} içe aktarıldı: {matched_videos} video eşleşti.")
    if unmatched_videos:
        print(f"[UYARI] {len(unmatched_videos)} eşleşmeyen video:")
        for vid_id, dur, title, cand_code, score in unmatched_videos:
            hint = f" (aday: {cand_code}, skor={score})" if cand_code else ""
            print(f"  - {vid_id} | {dur}s | {title}{hint}")


# ---------------------------------------------------------------------------
# Subcommand: ekle
# ---------------------------------------------------------------------------
def cmd_ekle(args: argparse.Namespace) -> None:
    kat = load_katalog()
    if any(v["uretim_kodu"] == args.kod for v in kat["videolar"]):
        raise ValueError(f"Kod zaten mevcut: {args.kod}")

    mp4_p = Path(args.mp4)
    if not mp4_p.is_absolute():
        mp4_p = ROOT / mp4_p
    dur = ffprobe_duration(mp4_p)

    dna_text = {
        "metin_kaynagi": "yok",
        "ilk_3sn_metin": "", "ilk_15sn_metin": "", "ilk_30sn_metin": "", "son_15sn_metin": "",
    }
    srt_rel = None
    if args.srt:
        srt_p = Path(args.srt)
        if not srt_p.is_absolute():
            srt_p = ROOT / srt_p
        srt_rel = str(srt_p.relative_to(ROOT)) if srt_p.is_relative_to(ROOT) else str(srt_p)
        entries = parse_srt(srt_p)
        dna_text = {
            "metin_kaynagi": "srt_altyazi",
            "ilk_3sn_metin": slice_srt(entries, max_s=3.5),
            "ilk_15sn_metin": slice_srt(entries, max_s=15.0),
            "ilk_30sn_metin": slice_srt(entries, max_s=30.0),
            "son_15sn_metin": slice_srt(entries, from_end_s=15.0),
        }

    mp4_rel = str(mp4_p.relative_to(ROOT)) if mp4_p.is_relative_to(ROOT) else str(mp4_p)
    item = {
        "uretim_kodu": args.kod,
        "ana_video_kodu": args.ana_video,
        "seri": args.seri,
        "durum": "yayin_bekliyor",
        "format": args.format,
        "youtube_id": None,
        "youtube_url": None,
        "dosyalar": {
            "mp4": mp4_rel,
            "srt": srt_rel,
            "storyboard": args.storyboard,
            "style_brief": args.style_brief,
            "yerel_kapak": args.kapak,
        },
        "uretim_dna": {
            "sure_sn_yerel": dur,
            **dna_text,
            "acilis_tipi": args.acilis_tipi,
            "ilk_2sn_gorsel": args.ilk_2sn_gorsel,
            "cta_tipi": args.cta_tipi,
            "kapanis_tipi": args.kapanis_tipi,
            "arama_hedefi": args.arama_hedefi or "",
            "test_hipotezi": args.test_hipotezi or "",
            "notlar": args.notlar or "",
        },
        "yayin": {
            "yayin_tarihi": None,
            "yayinlanan_baslik": None,
            "secilen_kapak_kodu": None,
            "canli_kapak_yolu": None,
            "kapak_analizi": {},
            "ilgili_video_baglandi_mi": None,
            "bitis_ekrani_hedefi": None,
            "degisiklik_gunlugu": [],
        },
        "son_performans": None,
        "performans_gecmisi": [],
    }
    kat["videolar"].append(item)
    save_katalog(kat)
    print(f"[OK] Eklendi: {args.kod} ({args.format}, {dur}s, durum=yayin_bekliyor)")


# ---------------------------------------------------------------------------
# Subcommand: bagla
# ---------------------------------------------------------------------------
def cmd_bagla(args: argparse.Namespace) -> None:
    kat = load_katalog()
    target = next((v for v in kat["videolar"] if v["uretim_kodu"] == args.kod), None)
    if target is None:
        raise ValueError(f"Üretim kodu bulunamadı: {args.kod}")

    yt_id = extract_youtube_id(args.url)
    today = dt.date.today().isoformat()
    target["youtube_id"] = yt_id
    target["youtube_url"] = f"https://youtu.be/{yt_id}"
    target["durum"] = "yayinda"

    if args.kapak:
        old_k = target["yayin"].get("secilen_kapak_kodu")
        if old_k and old_k != args.kapak:
            target["yayin"]["degisiklik_gunlugu"].append({
                "tarih": today, "alan": "kapak", "eski": old_k, "yeni": args.kapak
            })
        target["yayin"]["secilen_kapak_kodu"] = args.kapak

    if args.baslik:
        old_b = target["yayin"].get("yayinlanan_baslik")
        if old_b and old_b != args.baslik:
            target["yayin"]["degisiklik_gunlugu"].append({
                "tarih": today, "alan": "baslik", "eski": old_b, "yeni": args.baslik
            })
        target["yayin"]["yayinlanan_baslik"] = args.baslik

    if args.ilgili_video is not None:
        target["yayin"]["ilgili_video_baglandi_mi"] = args.ilgili_video.lower() in ("evet", "true", "1", "yes")

    save_katalog(kat)
    print(f"[OK] Bağlandı: {args.kod} <-> {yt_id} (https://youtu.be/{yt_id})")


# ---------------------------------------------------------------------------
# Subcommand: rapor
# ---------------------------------------------------------------------------
def group_stats(items: list[dict[str, Any]], label_fn) -> list[dict[str, Any]]:
    buckets: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for v in items:
        buckets[label_fn(v)].append(v)
    out = []
    for key, grp in buckets.items():
        n = len(grp)
        views = sum(x["son_performans"]["goruntuleme"] for x in grp)
        wt = sum(x["son_performans"]["izlenme_saat"] for x in grp)
        subs = sum(x["son_performans"]["aboneler"] for x in grp)
        imp = sum(x["son_performans"]["gosterim"] for x in grp)
        clk = sum(x["son_performans"]["gosterim"] * x["son_performans"]["to_yuzde"] / 100 for x in grp)
        w_ctr = (clk / imp * 100) if imp > 0 else 0.0
        w_avd = (wt * 3600 / views) if views > 0 else 0.0
        apvs = [x["son_performans"]["apv_yuzde_hesap"] for x in grp]
        med_v = statistics.median(x["son_performans"]["goruntuleme"] for x in grp)
        med_apv = statistics.median(apvs)
        warn = []
        if n < 3:
            warn.append("n<3")
        if imp < 200:
            warn.append("gösterim<200")
        out.append({
            "key": key, "n": n, "views": views, "med_v": med_v,
            "wt": wt, "w_avd": w_avd, "med_apv": med_apv,
            "imp": imp, "w_ctr": w_ctr, "subs": subs,
            "flag": f"[VERİ YETERSİZ: {', '.join(warn)}]" if warn else "—",
        })
    out.sort(key=lambda x: (-x["wt"], -x["views"]))
    return out


def render_table(rows: list[dict[str, Any]], col_name: str) -> list[str]:
    lines = [
        f"| {col_name} | Video | Görüntüleme (Medyan) | İzlenme (sa) | Ağırl. AVD | Medyan APV% | Gösterim | Ağırl. TO% | Abone | Güvenilirlik |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |",
    ]
    for r in rows:
        lines.append(
            f"| **{r['key']}** | {r['n']} | {r['views']} ({int(r['med_v'])}) | {r['wt']:.3f} | {r['w_avd']:.1f} sn | %{r['med_apv']:.1f} | {r['imp']} | %{r['w_ctr']:.2f} | {r['subs']} | {r['flag']} |"
        )
    return lines


def cmd_rapor(args: argparse.Namespace) -> None:
    kat = load_katalog()
    live = [v for v in kat["videolar"] if v.get("son_performans")]
    shorts = [v for v in live if v["format"] == "shorts"]
    longs = [v for v in live if v["format"] == "long"]
    pending = [v for v in kat["videolar"] if v["durum"] == "yayin_bekliyor"]

    sum_v = sum(v["son_performans"]["goruntuleme"] for v in live)
    sum_wt = sum(v["son_performans"]["izlenme_saat"] for v in live)
    sum_imp = sum(v["son_performans"]["gosterim"] for v in live)
    sum_sub = sum(v["son_performans"]["aboneler"] for v in live)

    k_snap = kat["kanal_gecmisi"][-1] if kat["kanal_gecmisi"] else None
    rapor_tarih = k_snap["tarih"] if k_snap else dt.date.today().isoformat()

    lines: list[str] = [
        f"# Üretim ↔ Performans Çapraz Analiz Raporu ({rapor_tarih})",
        "",
        f"> **Otomatik üretildi:** `araclar/analitik/yt_analiz.py rapor` · Eşleşen yayınlı video: **{len(live)}** ({len(longs)} Yatay + {len(shorts)} Shorts) · Yayın bekleyen: **{len(pending)}**",
        f"> **Toplam (video satırları):** `{sum_v}` görüntüleme · `{sum_wt:.4f}` saat · `{sum_imp}` gösterim · `{sum_sub}` video-bazlı abone",
        "",
    ]

    if k_snap:
        tot = k_snap.get("toplam", {})
        if tot:
            diff_v = tot.get("goruntuleme", 0) - sum_v
            lines.append(f"- **Kanal Toplam (CSV):** `{tot.get('goruntuleme')}` görüntüleme (fark: `{diff_v}`), `{tot.get('izlenme_saat')}` sa, `{tot.get('aboneler')}` abone, `{tot.get('gosterim')}` gösterim, `%{tot.get('to_yuzde')}` TO.")
        it = k_snap.get("icerik_turu", [])
        if it:
            lines += ["", "## 1. İçerik Türü (Aktif İzlenme Dahil)", "",
                      "| Tür | Video | Görüntüleme | Aktif İzlenme | Aktif % | İzlenme (sa) | Studio Ort. Süre | Studio APV% | Abone |",
                      "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |"]
            for r in it:
                pct = f"%{r['aktif_izlenme']/r['goruntuleme']*100:.2f}" if r["goruntuleme"] > 0 else "—"
                lines.append(
                    f"| **{r['icerik_turu']}** | {r['video_sayisi']} | {r['goruntuleme']} | {r['aktif_izlenme']} | {pct} | {r['izlenme_saat']:.4f} | {r['studio_ort_sure'] or '—'} | %{r['ort_goruntuleme_yuzde']:.2f} | {r['aboneler']} |"
                )

        tk = k_snap.get("trafik_kaynagi", [])
        if tk:
            lines += ["", "## 2. Trafik Kaynağı Dağılımı", "",
                      "| Trafik Kaynağı | Görüntüleme | İzlenme (sa) | Studio Ort. Süre | Gösterim | TO% |",
                      "| :--- | :---: | :---: | :---: | :---: | :---: |"]
            for r in tk:
                to_str = f"%{r['to_yuzde']:.2f}" if r["gosterim"] else "—"
                lines.append(
                    f"| **{r['trafik_kaynagi']}** | {r['goruntuleme']} | {r['izlenme_saat']:.4f} | {r['studio_ort_sure'] or '—'} | {r['gosterim'] or '—'} | {to_str} |"
                )

    lines += ["", "## 3. Seri Bazlı Performans", ""]
    lines += render_table(group_stats(live, lambda v: v["seri"]), "Seri")

    lines += ["", "## 4. Shorts Kırılımları ('Ne Yaptık' × 'Ne Sonuç Aldık')", ""]
    lines += ["### 4.1. Süre Bandı (Shorts)", ""]
    def dur_band(v):
        d = v["son_performans"]["sure_sn_yt"]
        if d <= 45:
            return "≤45 sn"
        if d <= 60:
            return "46–60 sn"
        return "61–100 sn"
    lines += render_table(group_stats(shorts, dur_band), "Süre Bandı")

    lines += ["", "### 4.2. Açılış Tipi (Shorts)", ""]
    lines += render_table(group_stats(shorts, lambda v: v["uretim_dna"]["acilis_tipi"]), "Açılış Tipi")

    lines += ["", "### 4.3. İlk 2 Saniye Görsel Tipi (Shorts)", ""]
    lines += render_table(group_stats(shorts, lambda v: v["uretim_dna"]["ilk_2sn_gorsel"]), "İlk 2sn Görsel")

    lines += ["", "### 4.4. CTA Tipi (Shorts)", ""]
    lines += render_table(group_stats(shorts, lambda v: v["uretim_dna"]["cta_tipi"]), "CTA Tipi")

    lines += ["", "### 4.5. Kapanış Tipi (Shorts)", ""]
    lines += render_table(group_stats(shorts, lambda v: v["uretim_dna"]["kapanis_tipi"]), "Kapanış Tipi")

    lines += ["", "## 5. Tüm Yatay Videolar (DNA + Performans)", ""]
    lines += [
        "| Kod | Yayın | Süre | Görüntüleme | İzlenme (sa) | AVD | APV% | Gösterim | TO% | Abone | İlk 2sn | Açılış | CTA | Kapak |",
        "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- | :--- | :--- |",
    ]
    for v in sorted(longs, key=lambda x: x["uretim_kodu"]):
        p = v["son_performans"]
        d = v["uretim_dna"]
        lines.append(
            f"| `{v['uretim_kodu']}` | {v['yayin']['yayin_tarihi']} | {p['sure_sn_yt']}s | {p['goruntuleme']} | {p['izlenme_saat']:.3f} | {p['avd_sn_hesap']:.1f}s | %{p['apv_yuzde_hesap']:.1f} | {p['gosterim']} | %{p['to_yuzde']:.2f} | {p['aboneler']} | `{d['ilk_2sn_gorsel']}` | `{d['acilis_tipi']}` | `{d['cta_tipi']}` | {v['yayin'].get('secilen_kapak_kodu') or '—'} |"
        )

    lines += ["", "## 6. Gerçek Açılış & Kapanış Karşılaştırması (Outlier Masası)", ""]
    s_by_v = sorted(shorts, key=lambda x: x["son_performans"]["goruntuleme"], reverse=True)
    s_by_apv = sorted(shorts, key=lambda x: x["son_performans"]["apv_yuzde_hesap"], reverse=True)
    selected_codes = []
    for grp in (longs, s_by_v[:3], s_by_apv[:2], s_by_v[-3:]):
        for v in grp:
            if v["uretim_kodu"] not in selected_codes:
                selected_codes.append(v["uretim_kodu"])

    by_code = {v["uretim_kodu"]: v for v in live}
    for code in selected_codes:
        v = by_code[code]
        p = v["son_performans"]
        d = v["uretim_dna"]
        d1 = f" | 1. gün payı: %{p['ilk_gun_payi_yuzde']}" if "ilk_gun_payi_yuzde" in p else ""
        lines += [
            f"### `{code}` ({v['format']}, {p['sure_sn_yt']}s) — {v['yayin']['yayinlanan_baslik']}",
            f"- **Sonuç:** `{p['goruntuleme']}` gör. · `{p['avd_sn_hesap']:.1f}s` AVD (`%{p['apv_yuzde_hesap']:.1f}`) · `{p['gosterim']}` göst. (`%{p['to_yuzde']:.2f}` TO) · `{p['aboneler']}` abone{d1}",
            f"- **DNA:** `ilk_2sn={d['ilk_2sn_gorsel']}` · `acilis={d['acilis_tipi']}` · `cta={d['cta_tipi']}` · `kapanis={d['kapanis_tipi']}` · `kaynak={d['metin_kaynagi']}`",
            f"- **Açılış (0–3 sn):** {d['ilk_3sn_metin'][:220]}",
            f"- **Kapanış (son 15 sn):** {d['son_15sn_metin'][:260]}",
            f"- **Canlı kapak:** `{v['yayin'].get('canli_kapak_yolu') or '—'}`",
            "",
        ]

    report_text = "\n".join(lines) + "\n"
    if args.cikti:
        out_p = Path(args.cikti)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(report_text, encoding="utf-8")
        print(f"[OK] Rapor kaydedildi: {out_p}")
    else:
        print(report_text)


def main() -> None:
    parser = argparse.ArgumentParser(description="Uzman Yazar YouTube Analitik CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_k = sub.add_parser("kapak-indir", help="Canlı YouTube küçük resimlerini indir")
    p_k.add_argument("--force", action="store_true")
    p_k.set_defaults(func=cmd_kapak_indir)

    p_i = sub.add_parser("ice-aktar", help="YouTube Studio CSV/ZIP verilerini katalog.json'a işle")
    p_i.add_argument("kaynak", help="CSV/ZIP dosyası veya klasörü")
    p_i.add_argument("--tarih", required=True, help="Snapshot tarihi (YYYY-MM-DD)")
    p_i.add_argument("--otomatik-esle", action="store_true")
    p_i.set_defaults(func=cmd_ice_aktar)

    p_e = sub.add_parser("ekle", help="Yeni üretilen videonun taslak DNA kaydını ekle")
    p_e.add_argument("--kod", required=True)
    p_e.add_argument("--ana-video", default=None)
    p_e.add_argument("--seri", required=True)
    p_e.add_argument("--format", choices=["long", "shorts"], required=True)
    p_e.add_argument("--mp4", required=True)
    p_e.add_argument("--srt", default=None)
    p_e.add_argument("--storyboard", default=None)
    p_e.add_argument("--style-brief", default=None)
    p_e.add_argument("--kapak", default=None)
    p_e.add_argument("--acilis-tipi", default="belirsiz")
    p_e.add_argument("--ilk-2sn-gorsel", default="belirsiz")
    p_e.add_argument("--cta-tipi", default="yok")
    p_e.add_argument("--kapanis-tipi", default="sert_kesim")
    p_e.add_argument("--arama-hedefi", default="")
    p_e.add_argument("--test-hipotezi", default="")
    p_e.add_argument("--notlar", default="")
    p_e.set_defaults(func=cmd_ekle)

    p_b = sub.add_parser("bagla", help="Yayınlanan YouTube linkini üretim koduna bağla")
    p_b.add_argument("--kod", required=True)
    p_b.add_argument("--url", required=True)
    p_b.add_argument("--kapak", default=None)
    p_b.add_argument("--baslik", default=None)
    p_b.add_argument("--ilgili-video", default=None)
    p_b.set_defaults(func=cmd_bagla)

    p_r = sub.add_parser("rapor", help="Çapraz analiz raporunu üret")
    p_r.add_argument("--cikti", default=None)
    p_r.set_defaults(func=cmd_rapor)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
