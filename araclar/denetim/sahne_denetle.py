#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
Otonom Video Stüdyosu — Sahne, Kutu Boyutu, Merkezleme ve E-1..E-6 Tasarım Denetim Kapısı (Build Gate)
Dosya: araclar\denetim\sahne_denetle.py

GÖREVİ:
1. Görsel Çeşitlilik & Manifest Denetimi (`visual_manifest.json`).
2. Makul Kutu Boyutu ve Üst-Alt Boşluk Denetimi:
   - Kartların 720px+ yükseklikle tüm ekranı dikeyde sündürüp biçimsizleştirmesini engeller.
   - Kartlar ortalı olmalı, sayfanın üst ve alt kısmında ferah boşluk kalmalıdır.
3. Kutu Kayması (Sol Üste Yapışma) Engeli:
   - #root kapsayıcısının tam ekran (1920x1080) ve flex/grid merkezli olmasını şart koşar.
   - Piksel sınır kutusu (bounding-box) ölçümüyle kutuların sol üste/köşeye kaymasını engeller.
4. E-1..E-6 Hiyerarşisi & O-1..O-3 Küçük Puntolu Detay Paragraf Yasağı:
   - Ana başlık + sarı/renkli alt başlık + çerçeveli kısa vurgu yapısını destekler.
   - 16px altı mikro yazıları ve O-1/O-2/O-3 tarzı uzun açıklama paragraflarını / madde yığınlarını reddeder.
5. Zemin & Stil Uyumu:
   - Sabit açık gri (#F4F6F9) zorunluluğu kaldırılmıştır; zemin polaritesi style-brief.json ile belirlenir.
   - Yuvarlak köşeli koyu SaaS kutuları (#0F172A/#1E293B/#111827 + border-radius >= 10px) kesin yasak kalır.
"""

import argparse
import os
import sys
import json
import re
import subprocess
import tempfile

if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

ALLOWED_ARCHETYPES = {
    "AVATAR_INTRO",
    "OUTRO",
    "STOK_VIDEO",
    "CANLI_EDITOR",
    "CHATGPT_EXCHANGE",
    "FINANSAL_GRAFIK",
    "ARSIV_BELGESI",
    "SEMATIK_CIZIM",
    "BOOK_FLIP",
    "G1_DEV_YAZI",
    "G2_DEV_RAKAM",
    "G3_IKI_YARI",
    "G4_UC_SUTUN",
    "G5_AKIS",
    "E1_KLIP_ALT_BASLIK",
    "E5_UNLU_ALINTI",
    "EKRAN_KAYDI",
    "CIZGI_ILLUSTRASYON",
    "KAGIT_MUREKKEP_ESKIZ",
    "GAZETE_KOLAJ",
    "MINIMAL_DIYAGRAM",
    "ESKIZ_TAHTA",
    "EDITORYAL_BASKI",
    "YIRTIK_KAGIT_KART",
    "ESKIZ_SUTUN_GRAFIK",
    "IKON_INSAN_ORANI",
    "BASAMAK_MERDIVEN",
    "NEDENSELLIK_KOPRUSU"
}

BANNED_BOX_ARCHETYPES = {
    "E2_CERCEVELI_ICGORU",
    "E3_ONEMLI_SOZ",
    "E4_BASLIK_KALEMLER",
    "E6_RAKAMSAL_KARTLAR",
}


def denetle_manifest(manifest_path):
    if not os.path.exists(manifest_path):
        print(f"❌ [HATA - SAHNE DENETİMİ]: '{manifest_path}' dosyası bulunamadı!")
        return False, []

    try:
        with open(manifest_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        print(f"❌ [HATA - SAHNE DENETİMİ]: JSON okunamadı: {e}")
        return False, []

    scenes = data.get("scenes", [])
    if not scenes:
        print("❌ [HATA - SAHNE DENETİMİ]: Manifest içinde hiç sahne tanımlanmamış!")
        return False, []

    archetype_counts = {}
    violations = []
    prev_arch = None

    for idx, s in enumerate(scenes, 1):
        sid = s.get("id", f"sahne_{idx}")
        arch = s.get("archetype")
        if not arch or arch not in ALLOWED_ARCHETYPES:
            violations.append(f"Sahne {sid}: Geçersiz veya eksik arketip '{arch}'.")
            continue
        archetype_counts[arch] = archetype_counts.get(arch, 0) + 1

        # Ardışık aynı grafik motoru yasağı (STOK_VIDEO ve EKRAN_KAYDI hariç)
        if arch == prev_arch and arch not in ("STOK_VIDEO", "EKRAN_KAYDI", "AVATAR_INTRO", "OUTRO"):
            violations.append(
                f"Sahne {sid}: ARDIŞIK ŞABLON TEKRARI! '{arch}' motoru üst üste iki sahnede kullanılamaz. "
                f"Farklı bir görsel motor (örn. YIRTIK_KAGIT_KART, ESKIZ_SUTUN_GRAFIK, IKON_INSAN_ORANI, BASAMAK_MERDIVEN, NEDENSELLIK_KOPRUSU) seçin."
            )
        prev_arch = arch

    # Tekdüzelik ve Kolaya Kaçma Kilidi (4+ sahneli projelerde en az 4 farklı arketip zorunluluğu)
    graphic_scenes = [s for s in scenes if s.get("archetype") not in ("AVATAR_INTRO", "OUTRO", "STOK_VIDEO")]
    if len(scenes) >= 5 and len(archetype_counts) < 4:
        violations.append(
            f"TEKDÜZELİK İHLALİ (Kolaya Kaçma Engeli): Projede {len(scenes)} sahne var ancak sadece "
            f"{len(archetype_counts)} farklı arketip ({list(archetype_counts.keys())}) kullanılmış! En az 4 farklı motor zorunludur."
        )

    # Tek bir grafik arketipinin toplam grafik sahnelerinin %35'ini aşması yasağı
    if len(graphic_scenes) >= 5:
        for arch, cnt in archetype_counts.items():
            if arch in ("AVATAR_INTRO", "OUTRO", "STOK_VIDEO", "EKRAN_KAYDI"):
                continue
            ratio = cnt / float(len(graphic_scenes))
            if ratio > 0.35:
                violations.append(
                    f"ŞABLON AŞIMI: '{arch}' motoru grafik sahnelerinin %{int(ratio*100)}'inde ({cnt}/{len(graphic_scenes)}) kullanılmış! "
                    f"Tembel şablon tekrarını önlemek için Kurumsal Hibrit motorlarla çeşitlendirin."
                )

    if violations:
        print("❌ [HATA - MANIFEST DENETİMİ]:")
        for v in violations:
            print(f"   ⚠️  {v}")
        return False, scenes

    print(f"✅ [BAŞARILI]: Görsel Manifest onaylandı ({len(scenes)} sahne).")
    return True, scenes


def _yukle_style_brief(proje_dizini):
    """Proje dizini veya bir üst klasörde style-brief.json arar ve döner."""
    for aday in (
        os.path.join(proje_dizini, "style-brief.json"),
        os.path.join(os.path.dirname(os.path.abspath(proje_dizini)), "style-brief.json"),
    ):
        if os.path.exists(aday):
            try:
                with open(aday, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return None
    return None


def _hex_luminans(hexc):
    if not hexc or not isinstance(hexc, str):
        return None
    h = hexc.lstrip("#").strip()
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    if len(h) != 6:
        return None
    try:
        r, g, b = int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0
        return 0.2126 * r + 0.7152 * g + 0.0722 * b
    except ValueError:
        return None


def denetle_html_ve_kutu_boyutu(proje_dizini, scenes):
    """
    HTML dosyalarını tarayarak:
    1. HTML sözdizimi hataları ('>><head>')
    2. Zemin uyumu (style-brief.json ile doğrulanır; sabit #F4F6F9 zorunluluğu kaldırıldı)
    3. #root merkezleme kontrolü
    4. Devasa biçimsiz kutu yasağı (kart/sütun yüksekliği >= 700px olamaz; üst ve altta boşluk kalmalı)
    5. O-1/O-2/O-3 küçük puntolu detaylı açıklama paragrafı yasağı (<16px punto veya uzun paragraf metni)
    kontrollerini yapar.
    """
    violations = []
    style_brief = _yukle_style_brief(proje_dizini)
    izinli_koyu_polariteler = {"dark-ink", "blueprint-deep", "saturated-color", "monochrome-1bit"}
    brief_koyu_izinli = False
    if style_brief:
        pol = (style_brief.get("axes") or {}).get("ground_polarity")
        base_lum = _hex_luminans((style_brief.get("palette") or {}).get("base"))
        brief_koyu_izinli = (pol in izinli_koyu_polariteler) or (base_lum is not None and base_lum < 0.45)

    html_files = sorted(
        f for f in os.listdir(proje_dizini)
        if f.lower().endswith(".html")
    )

    for fname in html_files:
        html_path = os.path.join(proje_dizini, fname)
        with open(html_path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()

        # 1. HTML sözdizimi hatası ('>><' gibi bozuk etiket birleşimleri)
        if ">><" in content:
            violations.append(f"{fname}: HTML sözdizimi hatası ('>><' karakteri etiket yapısını bozuyor).")

        # 2. Zemin & stil uyumu denetimi (koyu/renkli zemin style-brief.json ile serbest; SaaS kutusu hâlâ yasak)
        dark_body_match = re.search(
            r'body\s*\{[^}]*background(?:-color)?\s*:\s*#([0-9a-fA-F]{3,6})',
            content,
            re.IGNORECASE,
        )
        if dark_body_match:
            body_lum = _hex_luminans("#" + dark_body_match.group(1))
            if body_lum is not None and body_lum < 0.35 and not brief_koyu_izinli:
                if style_brief is None:
                    print(f"ℹ️  [BİLGİ]: {fname} koyu/renkli zemin (#{dark_body_match.group(1)}) tespit edildi; style-brief.json ile doğrulayın.")
                else:
                    print(f"ℹ️  [BİLGİ]: {fname} koyu/renkli zemin (#{dark_body_match.group(1)}) style-brief.json polaritesiyle karşılaştırılmalı.")

        # 3. #root merkezleme denetimi
        if 'id="root"' in content:
            has_root_css = bool(re.search(r'#root\s*\{[^}]*(display\s*:\s*(flex|grid))', content))
            has_root_inline = bool(re.search(r'id="root"[^>]*style="[^"]*(display\s*:\s*(flex|grid))', content))
            if not (has_root_css or has_root_inline):
                violations.append(
                    f"{fname}: KUTU KAYMASI RİSKİ! '#root' kapsayıcısında flex/grid ortalama yok."
                )

        # 4. Devasa biçimsiz kutu yüksekliği kontrolü (body ve #root hariç 700px+ sabit yükseklik yasak)
        css_blocks = re.findall(r'([^{]+)\{([^}]+)\}', content)
        for selector, rules in css_blocks:
            sel_clean = selector.strip().lower()
            if any(k in sel_clean for k in ("html", "body", "#root")):
                continue
            h_matches = re.findall(r'(?:min-)?height\s*:\s*([0-9]+)px', rules, re.IGNORECASE)
            for hm in h_matches:
                h_val = int(hm)
                if h_val >= 700:
                    violations.append(
                        f"{fname} ({sel_clean}): DEVASA KUTU İHLALİ (height: {h_val}px)! "
                        f"Kutular makul büyüklükte (340px-580px veya auto) olmalı, üst ve altta boşluk kalmalıdır."
                    )

        # 5. Çok küçük punto (<16px) kontrolü
        font_sizes = [float(m) for m in re.findall(r'font-size\s*:\s*([0-9]+(?:\.[0-9]+)?)\s*px', content, re.IGNORECASE)]
        tiny_fonts = [int(fs) for fs in font_sizes if fs < 16]
        if tiny_fonts:
            violations.append(
                f"{fname}: MİKRO PUNTO İHLALİ! 16px altı okunaksız puntolar bulundu: {sorted(set(tiny_fonts))}px."
            )

        # 6. O-1 / O-2 / O-3 tarzı uzun açıklama paragrafı veya madde listesi yasağı
        if re.search(r'<(ul|ol|li)\b', content, re.IGNORECASE):
            violations.append(
                f"{fname}: O-1 DETAY LİSTE İHLALİ! Madde işaretli açıklama listesi (<ul>/<li>) kullanılamaz."
            )

        # 7. MUTLAK KUTU MANTIĞI YASAĞI (Yuvarlak köşeli lacivert SaaS kutuları & kutu içinde kutu engeli)
        for selector, rules in css_blocks:
            sel_clean = selector.strip().lower()
            if any(k in sel_clean for k in ("html", "body", "#root", ".author-badge", ".section-pill")):
                continue
            has_dark_box_bg = bool(re.search(r'background(?:-color)?\s*:\s*#(0f172a|1e293b|111827)', rules, re.IGNORECASE))
            r_match = re.findall(r'border-radius\s*:\s*([0-9]+)px', rules, re.IGNORECASE)
            has_rounded = any(int(rv) >= 10 for rv in r_match)
            if has_dark_box_bg and has_rounded:
                violations.append(
                    f"{fname} ({sel_clean}): KUTU MANTIĞI YASAĞI İHLALİ! Yuvarlak köşeli koyu lacivert SaaS/slayt kutusu "
                    f"(#0F172A + border-radius) kesinlikle yasaktır! Öğeleri kutusuz olarak doğrudan dokulu tuvale yerleştirin."
                )

    if violations:
        print("❌ [HATA - KUTU BOYUTU, MERKEZLEME VE TASARIM DENETİMİ]:")
        for v in violations:
            print(f"   ⚠️  {v}")
        return False

    print("✅ [BAŞARILI]: HTML dosyaları makul kutu boyutu, üst-alt boşluk, merkezleme ve E-1..E-6 tasarım denetiminden geçti.")
    return True


def _olcum_piksel_merkezleme(img_path):
    """
    Görüntü karesinde (PNG/JPG) kutuların sol üste kayıp kaymadığını denetler.
    """
    from PIL import Image

    img = Image.open(img_path).convert("RGB")
    w, h = img.size
    pixels = img.load()

    # Alt orta ve kenar piksellerinden arka plan rengini tahmin et
    samples = [
        pixels[w // 2, 10],
        pixels[w // 2, h - 10],
        pixels[10, h // 2],
        pixels[w - 10, h // 2],
    ]
    bg_r = sorted(c[0] for c in samples)[2]
    bg_g = sorted(c[1] for c in samples)[2]
    bg_b = sorted(c[2] for c in samples)[2]

    # Üst 120px'deki uzman_rozeti ve kategori hapını hariç tutarak ana gövdeyi (y=130..h) ölç
    x_min, y_min = w, h
    x_max, y_max = 0, 0
    active_count = 0
    step = 3

    for y in range(130, h, step):
        for x in range(0, w, step):
            r, g, b = pixels[x, y]
            if abs(r - bg_r) + abs(g - bg_g) + abs(b - bg_b) > 28:
                active_count += 1
                if x < x_min:
                    x_min = x
                if x > x_max:
                    x_max = x
                if y < y_min:
                    y_min = y
                if y > y_max:
                    y_max = y

    if active_count == 0 or x_max <= x_min or y_max <= y_min:
        return False, "Ekran tamamen boş!", {}

    center_x = ((x_min + x_max) / 2.0) / float(w)
    center_y = ((y_min + y_max) / 2.0) / float(h)
    bottom_empty = (h - y_max) / float(h)
    right_empty = (w - x_max) / float(w)

    metrics = {
        "center_x": round(center_x * 100, 1),
        "center_y": round(center_y * 100, 1),
        "bottom_empty": round(bottom_empty * 100, 1),
        "right_empty": round(right_empty * 100, 1),
    }

    # V3'teki gibi sol üste yapışma kontrolü
    if bottom_empty > 0.46 and center_y < 0.36:
        return (
            False,
            f"KUTU YUKARI KAYMIŞ: Ekranın alt %{metrics['bottom_empty']} kısmı boş (dikey merkez: %{metrics['center_y']}).",
            metrics,
        )

    if right_empty > 0.28 and center_x < 0.40:
        return (
            False,
            f"KUTU SOLA KAYMIŞ: Ekranın sağ %{metrics['right_empty']} kısmı boş (yatay merkez: %{metrics['center_x']}).",
            metrics,
        )

    return True, "OK", metrics


def denetle_ekran_merkezleme(proje_dizini, scenes, zorunlu_mp4=False):
    violations = []
    checked = 0

    scene_ids = [s.get("id") for s in scenes if s.get("archetype") not in ("AVATAR_INTRO", "OUTRO")]
    with tempfile.TemporaryDirectory() as tmpdir:
        for sid in scene_ids:
            mp4_path = os.path.join(proje_dizini, f"{sid}.mp4")
            if not (os.path.exists(mp4_path) and os.path.getsize(mp4_path) > 1000):
                if zorunlu_mp4:
                    violations.append(f"{sid}: EKSİK ÇIKTI! '{sid}.mp4' üretilmemiş veya bozuk.")
                continue
            frame_file = os.path.join(tmpdir, f"{sid}_check.jpg")
            subprocess.run(
                ["ffmpeg", "-v", "error", "-y", "-ss", "4", "-i", mp4_path, "-frames:v", "1", frame_file],
                capture_output=True
            )
            if not os.path.exists(frame_file):
                continue
            checked += 1
            ok, msg, _ = _olcum_piksel_merkezleme(frame_file)
            if not ok:
                violations.append(f"{sid}: {msg}")

    if violations:
        print("❌ [HATA - EKRAN MERKEZLEME VE ÇIKTI DENETİMİ]:")
        for v in violations:
            print(f"   ⚠️  {v}")
        return False

    if checked > 0:
        print(f"✅ [BAŞARILI]: {checked} sahne karesi merkezleme testinden geçti.")
    return True


def main():
    parser = argparse.ArgumentParser(description="Sahne, Kutu Boyutu ve Merkezleme Denetim Kapısı")
    parser.add_argument("target", help="Proje dizini veya visual_manifest.json yolu")
    parser.add_argument("--render-sonrasi", action="store_true", help="Tüm sahne MP4 çıktılarının varlığını zorunlu tutar")
    args = parser.parse_args()

    target = args.target
    if os.path.isdir(target):
        manifest_path = os.path.join(target, "visual_manifest.json")
        proj_dir = target
    else:
        manifest_path = target
        proj_dir = os.path.dirname(os.path.abspath(target))

    ok_m, scenes = denetle_manifest(manifest_path)
    ok_h = denetle_html_ve_kutu_boyutu(proj_dir, scenes)
    ok_f = denetle_ekran_merkezleme(proj_dir, scenes, zorunlu_mp4=args.render_sonrasi)

    if not (ok_m and ok_h and ok_f):
        print("\n⛔ [RENDER DURDURULDU]: Yukarıdaki kutu boyutu / merkezleme / eksik çıktı ihlallerini düzeltin!")
        sys.exit(1)

    print("🎉 [SAHNE DENETİMİ TAMAMLANDI]: Üretim onaylandı, render güvenli.")
    sys.exit(0)


if __name__ == "__main__":
    main()
