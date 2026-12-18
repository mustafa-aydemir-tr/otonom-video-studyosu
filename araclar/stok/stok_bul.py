#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
stok_bul.py - Otonom Video Stüdyosu Kanıt & Stok Medya Motoru
===============================================================
Düşünce liderliği ve eğitim videoları için 'Kanıt Medyası' (Evidential Media)
arar, en yüksek kalitede indirir ve Swiss 12-kolonlu ızgaraya uygun
HyperFrames HTML/CSS/GSAP kodunu üretir.

Kaynaklar:
1. Coverr.co (VİDEO):
   - 1080p Full HD yatay (16:9) ve dikey (9:16) telifsiz stok videolar.
   - HİÇBİR API ANAHTARI GEREKTİRMEZ (%100 Açık & Otomatik).
2. Wikimedia Commons / Wikipedia (GÖRSEL / ARŞİV):
   - Tarihi şahsiyetler, filozoflar, bilim insanları, kitap kapakları,
     arşiv belgeleri ve grafikler.
   - HİÇBİR API ANAHTARI GEREKTİRMEZ (%100 Açık & Ücretsiz).
3. Pixabay API (VİDEO & GÖRSEL - Opsiyonel):
   - PIXABAY_API_KEY ile milyonlarca video ve fotoğraf.
4. Pexels API (VİDEO & GÖRSEL - Opsiyonel):
   - PEXELS_API_KEY ile Pexels arşivi.

Kullanım:
  python araclar/stok/stok_bul.py "keyboard" --tur video --yon yatay
  python araclar/stok/stok_bul.py "Daniel Kahneman" --tur gorsel
  python araclar/stok/stok_bul.py "server room" --tur video --yon dikey
  python araclar/stok/stok_bul.py --set-key PIXABAY_API_KEY <key>
"""

import os
import sys
import json
import re
import argparse
from pathlib import Path
import urllib.parse
import requests

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

# Çalışma alanı kök dizini
WORKSPACE_ROOT = Path(__file__).resolve().parents[2]
MEDYA_STOK_DIR = WORKSPACE_ROOT / "medya" / "stok"
ENV_PATH = WORKSPACE_ROOT / ".env"

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"


def load_env():
    """Workspace kökündeki .env dosyasını okur."""
    env_vars = {}
    if ENV_PATH.exists():
        with open(ENV_PATH, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, val = line.split("=", 1)
                    env_vars[key.strip()] = val.strip().strip('"').strip("'")
    return env_vars


def save_env_key(key_name, key_value):
    """API anahtarını .env dosyasına kalıcı olarak yazar."""
    env_vars = load_env()
    env_vars[key_name] = key_value
    with open(ENV_PATH, "w", encoding="utf-8") as f:
        for k, v in env_vars.items():
            f.write(f"{k}={v}\n")
    print(f"✓ {key_name} başarıyla '{ENV_PATH}' dosyasına kaydedildi.")


def get_api_key(name):
    """Önce çevre değişkenlerine, sonra .env dosyasına bakar."""
    val = os.environ.get(name)
    if val:
        return val
    env_vars = load_env()
    return env_vars.get(name)


def slugify(text):
    """Dosya adları için temiz metin slug üretir."""
    text = text.lower()
    text = re.sub(r"[ğ]", "g", text)
    text = re.sub(r"[ü]", "u", text)
    text = re.sub(r"[ş]", "s", text)
    text = re.sub(r"[ı]", "i", text)
    text = re.sub(r"[ö]", "o", text)
    text = re.sub(r"[ç]", "c", text)
    text = re.sub(r"[^a-z0-9]+", "_", text)
    return text.strip("_")[:40]


def download_file(url, target_path):
    """URL'deki dosyayı hedef yola indirir."""
    target_path.parent.mkdir(parents=True, exist_ok=True)
    headers = {"User-Agent": USER_AGENT}
    resp = requests.get(url, headers=headers, stream=True, timeout=30, allow_redirects=True)
    resp.raise_for_status()
    total_size = int(resp.headers.get("content-length", 0))
    
    with open(target_path, "wb") as f:
        dl = 0
        for chunk in resp.iter_content(chunk_size=65536):
            if chunk:
                f.write(chunk)
                dl += len(chunk)
                
    mb = total_size / (1024 * 1024) if total_size else dl / (1024 * 1024)
    print(f"✓ İndirildi: {target_path.name} ({mb:.2f} MB)")
    return target_path


# ==========================================
# 1. COVERR.CO MOTORU (VİDEO - API KEY GEREKTİRMEZ)
# ==========================================
def search_coverr(query, orientation="landscape", max_results=3):
    """
    Coverr.co üzerinden 1080p HD stok video arar.
    HİÇBİR API ANAHTARI GEREKTİRMEZ.
    """
    is_vertical = orientation in ["dikey", "portrait", "9:16"]
    yon_str = "Dikey (9:16)" if is_vertical else "Yatay (16:9)"
    print(f"🎬 [Coverr Video - Açık/Ücretsiz] Aranıyor: '{query}' ({yon_str})...")
    
    headers = {"User-Agent": USER_AGENT}
    url = "https://coverr.co/api/videos"
    params = {"query": query, "page": 1}
    if is_vertical:
        params["is_vertical"] = "true"

    results = []
    try:
        r = requests.get(url, params=params, headers=headers, timeout=10)
        data = r.json()
        hits = data.get("hits", [])
        for h in hits:
            base = h.get("base_filename")
            if not base:
                continue
            mp4_url = f"https://cdn.coverr.co/videos/{base}/1080p.mp4?download=true"
            title = h.get("title") or base
            dur = 10.0
            try:
                dur = round(float(h.get("duration", 10)), 1)
            except Exception:
                pass
            results.append({
                "id": h.get("id"),
                "title": title,
                "url": mp4_url,
                "width": 1080 if is_vertical else 1920,
                "height": 1920 if is_vertical else 1080,
                "duration": dur,
                "caption": f"Arşiv Çekimi - {title}",
                "source": "Coverr (Ücretsiz — coverr.co/license)",
                "license": "Coverr License (coverr.co/license)",
                "type": "video"
            })
            if len(results) >= max_results:
                break
    except Exception as e:
        print(f"Coverr arama hatası: {e}")

    return results


# ==========================================
# 2. WIKIMEDIA COMMONS & WIKIPEDIA MOTORU (GÖRSEL - API KEY GEREKTİRMEZ)
# ==========================================
def search_wikimedia(query, max_results=3):
    """
    Wikimedia Commons ve Wikipedia üzerinden arşiv görselleri, portreler ve belgeler arar.
    HİÇBİR API ANAHTARI GEREKTİRMEZ.
    """
    print(f"🔍 [Wikimedia Arşiv - Açık/Ücretsiz] Aranıyor: '{query}'...")
    results = []
    
    # Adım 1: Doğrudan Wikipedia sayfa görseli dene (Kişi, kitap, kurum için en isabetlisi)
    try:
        wiki_url = "https://en.wikipedia.org/w/api.php"
        params = {
            "action": "query",
            "titles": query,
            "prop": "pageimages|pageterms",
            "format": "json",
            "pithumbsize": 1600,
            "redirects": 1
        }
        r = requests.get(wiki_url, params=params, headers={"User-Agent": USER_AGENT}, timeout=10)
        data = r.json()
        pages = data.get("query", {}).get("pages", {})
        for _, page in pages.items():
            if "thumbnail" in page:
                title = page.get("title", query)
                desc = page.get("terms", {}).get("description", ["Arşiv Görseli"])[0]
                results.append({
                    "title": title,
                    "url": page["thumbnail"]["source"],
                    "caption": f"{title} - {desc}",
                    "source": "Wikipedia Commons",
                    "type": "image"
                })
    except Exception:
        pass

    # Adım 2: Commons Genel Arama
    try:
        commons_url = "https://commons.wikimedia.org/w/api.php"
        params = {
            "action": "query",
            "generator": "search",
            "gsrsearch": query,
            "gsrnamespace": 6,  # Dosya (File) alanı
            "gsrlimit": max_results,
            "prop": "imageinfo",
            "iiprop": "url|size|extmetadata",
            "iiurlwidth": 1600,
            "format": "json"
        }
        r = requests.get(commons_url, params=params, headers={"User-Agent": USER_AGENT}, timeout=10)
        data = r.json()
        pages = data.get("query", {}).get("pages", {})
        for _, page in pages.items():
            ii = page.get("imageinfo", [{}])[0]
            url = ii.get("thumburl") or ii.get("url")
            if url and any(url.lower().endswith(ext) or ext in url.lower() for ext in [".jpg", ".png", ".jpeg"]):
                clean_title = page.get("title", "").replace("File:", "")
                extmeta = ii.get("extmetadata", {}) or {}
                lic_raw = extmeta.get("LicenseShortName", {}).get("value", "Wikimedia Commons")
                art_raw = extmeta.get("Artist", {}).get("value", "")
                art_clean = re.sub(r"<[^>]+>", "", str(art_raw)).strip()
                results.append({
                    "title": clean_title,
                    "url": url,
                    "caption": clean_title,
                    "source": "Wikimedia Commons",
                    "license": re.sub(r"<[^>]+>", "", str(lic_raw)).strip(),
                    "artist": art_clean,
                    "type": "image"
                })
    except Exception as e:
        print(f"Commons arama hatası: {e}")

    return results[:max_results]


# ==========================================
# 3. PIXABAY API MOTORU (VİDEO VE FOTOĞRAF - OPSİYONEL)
# ==========================================
def search_pixabay(query, media_type="video", orientation="landscape", max_results=3, api_key=None):
    """Pixabay API üzerinden video veya fotoğraf arar."""
    if not api_key:
        api_key = get_api_key("PIXABAY_API_KEY")
    if not api_key:
        return []

    is_vertical = orientation in ["dikey", "portrait", "9:16"]
    results = []

    if media_type == "video":
        url = "https://pixabay.com/api/videos/"
        params = {"key": api_key, "q": query, "per_page": max_results}
        try:
            r = requests.get(url, params=params, timeout=10)
            data = r.json()
            for v in data.get("hits", []):
                vids = v.get("videos", {})
                best = vids.get("large") or vids.get("medium") or vids.get("small")
                if best and best.get("url"):
                    first_tag = (v.get("tags") or query).split(",")[0].strip().title()
                    results.append({
                        "id": v.get("id"),
                        "title": f"Pixabay Video {v.get('id')} ({first_tag})",
                        "url": best.get("url"),
                        "width": best.get("width"),
                        "height": best.get("height"),
                        "duration": v.get("duration"),
                        "caption": f"Arşiv Belgesi - {first_tag}",
                        "source": "Pixabay",
                        "type": "video"
                    })
        except Exception as e:
            print(f"Pixabay video hatası: {e}")
    else:
        url = "https://pixabay.com/api/"
        params = {"key": api_key, "q": query, "per_page": max_results, "orientation": "vertical" if is_vertical else "horizontal"}
        try:
            r = requests.get(url, params=params, timeout=10)
            data = r.json()
            for p in data.get("hits", []):
                first_tag = (p.get("tags") or query).split(",")[0].strip().title()
                results.append({
                    "id": p.get("id"),
                    "title": f"Pixabay Görsel {p.get('id')} ({first_tag})",
                    "url": p.get("largeImageURL"),
                    "caption": f"Referans Görsel - {first_tag}",
                    "source": "Pixabay",
                    "type": "image"
                })
        except Exception as e:
            print(f"Pixabay fotoğraf hatası: {e}")

    return results


# ==========================================
# 4. PEXELS API MOTORU (OPSİYONEL)
# ==========================================
def search_pexels(query, media_type="video", orientation="landscape", max_results=3, api_key=None):
    """Pexels API üzerinden stok video veya fotoğraf arar (varsa)."""
    if not api_key:
        api_key = get_api_key("PEXELS_API_KEY")
    if not api_key:
        return []

    headers = {"Authorization": api_key, "User-Agent": USER_AGENT}
    results = []
    p_orientation = "portrait" if orientation in ["dikey", "portrait", "9:16"] else "landscape"

    if media_type == "video":
        url = "https://api.pexels.com/videos/search"
        params = {"query": query, "orientation": p_orientation, "per_page": max_results}
        try:
            r = requests.get(url, params=params, headers=headers, timeout=12)
            if r.status_code == 200:
                data = r.json()
                for v in data.get("videos", []):
                    files = v.get("video_files", [])
                    hd_file = next((f for f in files if f.get("width") == 1920 or f.get("height") == 1920), None)
                    if not hd_file and files:
                        hd_file = sorted(files, key=lambda x: x.get("width", 0), reverse=True)[0]
                    if hd_file:
                        results.append({
                            "id": v.get("id"),
                            "title": f"Pexels Video {v.get('id')}",
                            "url": hd_file.get("link"),
                            "width": hd_file.get("width"),
                            "height": hd_file.get("height"),
                            "duration": v.get("duration"),
                            "caption": f"Pexels - {query}",
                            "source": "Pexels",
                            "type": "video"
                        })
        except Exception:
            pass

    return results


# ==========================================
# 5. SWISS EDITORIAL KOD ÜRETİCİ
# ==========================================
def generate_hyperframes_snippet(rel_file_path, media_type, etiket="KANIT BELGESİ", caption="Referans İnceleme"):
    """
    Kurumsal Tasarım Kimliği'ne (Swiss 12-kolon ızgara, açık tema)
    tam uyumlu HTML/CSS/GSAP şablon kodunu üretir.
    """
    web_path = str(rel_file_path).replace("\\", "/")
    
    if media_type == "video":
        media_html = f'<video src="{web_path}" autoplay muted loop playsinline class="card-media"></video>'
    else:
        media_html = f'<img src="{web_path}" alt="{caption}" class="card-media ken-burns" />'

    snippet = f"""
<!-- ============================================================== -->
<!-- SWISS EDITORIAL KANIT KARTI (Evidential Media) -->
<!-- ============================================================== -->

<!-- 1. HTML YAPISI (12 Kolonlu Grid Modülü): -->
<div class="evidential-container col-span-8">
  <div class="evidential-card">
    <div class="card-badge">
      <span class="badge-dot"></span>
      <span class="badge-text">{etiket.upper()}</span>
    </div>
    <div class="media-viewport">
      {media_html}
      <div class="viewport-overlay"></div>
    </div>
    <div class="card-caption">
      <span class="caption-icon">↗</span>
      <span class="caption-text">{caption}</span>
    </div>
  </div>
</div>

<!-- 2. CSS STİLİ (Açık Tema #F4F6F9 + Koyu Lacivert #0F172A): -->
<style>
.evidential-container {{
  position: relative;
  display: flex;
  justify-content: center;
  align-items: center;
  width: 100%;
}}
.evidential-card {{
  position: relative;
  width: 100%;
  max-width: 960px;
  background: #FFFFFF;
  border: 1px solid rgba(15, 23, 42, 0.08);
  border-radius: 20px;
  padding: 16px;
  box-shadow: 0 20px 40px -15px rgba(15, 23, 42, 0.07);
  overflow: hidden;
}}
.card-badge {{
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 6px 14px;
  background: #F1F5F9;
  border-radius: 999px;
  margin-bottom: 12px;
}}
.badge-dot {{
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #2563EB; /* Sinyal Mavisi */
}}
.badge-text {{
  font-family: 'Inter', sans-serif;
  font-size: 13px;
  font-weight: 700;
  letter-spacing: 0.08em;
  color: #0F172A;
}}
.media-viewport {{
  position: relative;
  width: 100%;
  aspect-ratio: 16 / 9;
  border-radius: 14px;
  overflow: hidden;
  background: #0F172A;
}}
.card-media {{
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}}
.ken-burns {{
  transform: scale(1.0);
  will-change: transform;
}}
.viewport-overlay {{
  position: absolute;
  inset: 0;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 14px;
  pointer-events: none;
}}
.card-caption {{
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: 14px;
  padding: 0 4px;
}}
.caption-icon {{
  font-size: 16px;
  color: #2563EB;
  font-weight: 800;
}}
.caption-text {{
  font-family: 'Inter', sans-serif;
  font-size: 15px;
  font-weight: 500;
  color: #475569;
}}
</style>

<!-- 3. GSAP ZAMANLAMASI (Asil Hareket Fiziği): -->
<script>
// Sahne timeline'ına ekleyin:
tl.from(".evidential-card", {{
  y: 40,
  opacity: 0,
  duration: 0.9,
  ease: "power4.out"
}}, "+=0.2");

// Görsel ise zarif Ken Burns zumu:
tl.to(".ken-burns", {{
  scale: 1.06,
  duration: 6.0,
  ease: "none"
}}, "-=0.9");
</script>
"""
    return snippet


def main():
    parser = argparse.ArgumentParser(description="Otonom Video Stüdyosu Kanıt & Stok Medya Motoru")
    parser.add_argument("sorgu", nargs="?", default=None, help="Aranacak anahtar kelime veya kişi adı")
    parser.add_argument("--tur", choices=["video", "gorsel", "otomatik"], default="otomatik", help="Medya türü")
    parser.add_argument("--yon", choices=["yatay", "dikey", "kare"], default="yatay", help="Görsel yönü")
    parser.add_argument("--kaynak", choices=["otomatik", "coverr", "wiki", "pixabay", "pexels"], default="otomatik", help="Arama kaynağı")
    parser.add_argument("--etiket", default="KANIT BELGESİ", help="Kart üzerindeki mikro üst başlık")
    parser.add_argument("--set-key", nargs=2, metavar=("KEY_NAME", "KEY_VALUE"), help="API anahtarını .env içine kaydeder (Örn: --set-key PIXABAY_API_KEY xyz)")
    parser.add_argument("--indir-secim", type=int, default=1, help="Bulunan sonuçlardan kaçıncısının indirileceği (1 tabanlı)")

    args = parser.parse_args()

    # API Key kaydetme modu
    if args.set_key:
        save_env_key(args.set_key[0], args.set_key[1])
        return

    if not args.sorgu:
        parser.print_help()
        print("\nÖrnekler (API Anahtarsız %100 Çalışır):")
        print("  python araclar/stok/stok_bul.py \"keyboard\" --tur video --yon yatay")
        print("  python araclar/stok/stok_bul.py \"Daniel Kahneman\" --tur gorsel")
        print("  python araclar/stok/stok_bul.py \"server room\" --tur video --yon dikey")
        return

    sorgu = args.sorgu.strip()
    tur = args.tur
    kaynak = args.kaynak
    yon = args.yon

    sonuclar = []

    # 1. VİDEO İSTENDİYSE
    if tur == "video":
        if kaynak in ["otomatik", "coverr"]:
            sonuclar = search_coverr(sorgu, orientation=yon)
        if not sonuclar and (kaynak in ["otomatik", "pixabay"]):
            sonuclar = search_pixabay(sorgu, media_type="video", orientation=yon)
        if not sonuclar and (kaynak in ["otomatik", "pexels"]):
            sonuclar = search_pexels(sorgu, media_type="video", orientation=yon)

    # 2. GÖRSEL İSTENDİYSE
    elif tur == "gorsel":
        if kaynak in ["otomatik", "wiki"]:
            sonuclar = search_wikimedia(sorgu)
        if not sonuclar and (kaynak in ["otomatik", "pixabay"]):
            sonuclar = search_pixabay(sorgu, media_type="image", orientation=yon)

    # 3. OTOMATİK TÜR
    else:
        # Önce Coverr videosu dene
        sonuclar = search_coverr(sorgu, orientation=yon)
        # Bulamazsa Wikimedia arşiv görseli dene
        if not sonuclar:
            sonuclar = search_wikimedia(sorgu)

    if not sonuclar:
        print(f"❌ '{sorgu}' için uygun medya bulunamadı.")
        return

    print(f"\n🎯 Bulunan Medyalar ({len(sonuclar)} adet):")
    for i, res in enumerate(sonuclar, 1):
        extra = f"[{res.get('width', '')}x{res.get('height', '')} | {res.get('duration', '')}s]" if res["type"] == "video" else ""
        print(f"  [{i}] ({res['source']}) {res['title']} {extra}")
        print(f"      URL: {res['url'][:85]}...")

    # Seçilen dosyayı indir
    secim_idx = max(0, min(args.indir_secim - 1, len(sonuclar) - 1))
    secilen = sonuclar[secim_idx]

    ext = ".mp4" if secilen["type"] == "video" else ".jpg"
    dosya_adi = f"{slugify(sorgu)}_{secim_idx + 1}{ext}"
    hedef_yol = MEDYA_STOK_DIR / dosya_adi

    print(f"\n⬇️  Seçilen medya indiriliyor: {secilen['title']}")
    download_file(secilen["url"], hedef_yol)

    # HyperFrames kodunu üret
    rel_path = hedef_yol.relative_to(WORKSPACE_ROOT)
    caption = secilen.get("caption") or sorgu
    code_snippet = generate_hyperframes_snippet(rel_path, secilen["type"], etiket=args.etiket, caption=caption)

    print("\n" + "=" * 70)
    print("📋 HYPERFRAMES İÇİN HAZIR SWISS KANIT KARTI KODU:")
    print("=" * 70)
    print(code_snippet)
    print("=" * 70)
    print(f"✓ Medya başarıyla hazırlandı: {hedef_yol}")


if __name__ == "__main__":
    main()
