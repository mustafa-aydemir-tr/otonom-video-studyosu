#!/usr/bin/env python3
"""Yapay Zeka Klişe ve Boş Dolgu Denetçisi (Editoryal Yayın Standardı).

Senaryo metinlerinde, storyboard'larda veya sahne içi yazılarda yapay zeka kokan
çiğ ezberleri, abartılı satış ifadelerini ve sahte retorik soruları tespit eder.

Kullanım:
  python kelime_denetle.py <metin_dosyasi.md veya senaryo.json> [--duzelt]
"""
import argparse
import os
import re
import sys
from pathlib import Path

# Tespit edilecek kalıplar ve kategorileri
KLISELER = [
    # Çiğ yapay zeka kalıpları (staged run-ups & clichés)
    (r"\b(hayal edin|düşünsene|bir düşünün)\b", "Yapay Başlangıç ('hayal edin')"),
    (r"\b(gelin birlikte|işte tam da|işte o an)\b", "Boş Dolgu ('gelin birlikte / işte tam da')"),
    (r"\b(asıl soru|asıl mesele|özünde|aslında mesele)\b", "Derin Görünen Boş Söz ('asıl mesele')"),
    (r"\b(peki ya|hiç düşündünüz mü|hiç merak ettiniz mi)\b", "Bayat Retorik Soru"),
    (r"\b(kilidini aç|derinlerine dal|yolculu[kğ]|serüven)\b", "Yapay Zeka Klişesi ('kilidini aç / derinlerine dal')"),
    (r"\b(dokusu\b|kanıtıdır\b|aynasıdır\b)", "Şiirsel Şişirme ('tapestry/dokusu')"),
    (r"\b(kesin olan bir şey var|bir şey kesin)\b", "Boş Geçiş Sözü"),
    (r"\b(zamansız|zamanın ötesinde|unutulmaz)\b", "Klişe Sıfat"),
    (r"\b(ve sonra her şey değişti|sonra her şey değişti)\b", "Ucuz Dramatikleştirme"),
    (r"\b(her an değerli|tüm zorluklara rağmen)\b", "Duygusal Klişe"),
    (r"\b(hiçbir şey eskisi gibi)\b", "Dramatik Klişe"),
    
    # Abartılı ve şişirilmiş sıfatlar (inflated words)
    (r"\b(adeta|büyüleyici|eşsiz|benzersiz|nefes kesici|muhteşem|mükemmel|ilham verici)\b", "Aşırı Şişirilmiş Sıfat ('adeta / büyüleyici / eşsiz')"),
    (r"\b(fısıldar|fısıldıyor|dans ediyor|senfoni|zamana meydan|sınırları zorla)\b", "Yersiz Lirik Anlatım ('fısıldıyor / senfoni')"),
    (r"\b(devrim niteliğinde|çığır açan|oyunun kurallarını değiştiren|ezber bozan)\b", "Boş Hype / Reklam Sözü ('ezber bozan / devrim niteliğinde')"),
    (r"\b(sırrı\b|mucizevi|büyülü\b|sihirli\b)", "Ucuz Merak Tuzağı ('sırrı / mucizevi')"),
    
    # Ucuz satış jargonu (sales slop)
    (r"\b(kaçırma|hemen keşfet|şimdi harekete geç|fırsatı yakala)\b", "Agresif Satış Dili ('hemen keşfet / kaçırma')"),
    (r"\b(seviye atla|çözüm sunuyoruz|fark yarat)\b", "Boş Kurumsal Jargon ('seviye atla / fark yarat')"),
    
    # Sözde zıtlık kalıbı (Not X, but Y)
    (r"\bsadece\b.{1,35}\bdeğil\b|\bdeğil\b[,;]?\s+(aksine|bilakis)\b", "Yapay Zıtlık Kalıbı ('sadece X değil, aynı zamanda Y')")
]


def metin_denetle(metin):
    bulgular = []
    satirlar = metin.splitlines()
    for no, satir in enumerate(satirlar, 1):
        satir_temiz = satir.strip()
        if not satir_temiz or satir_temiz.startswith("#"):
            continue
        
        # Uzun tire (em-dash) kontrolü
        if "—" in satir or "--" in satir:
            bulgular.append((no, satir_temiz, "Gereksiz Uzun Tire (—) yerine virgül veya nokta kullanılmalıdır"))
            
        # Çoklu ünlem kontrolü
        if "!!" in satir:
            bulgular.append((no, satir_temiz, "Aşırı Ünlem İşareti (!!) kullanımı"))

        # Klişe kelime kontrolleri
        for desen, etiket in KLISELER:
            eslesme = re.search(desen, satir_temiz, re.IGNORECASE)
            if eslesme:
                bulgular.append((no, satir_temiz, f"{etiket} -> '{eslesme.group(0)}'"))

    return bulgular


def _tr_lower(s):
    return s.replace("İ", "i").replace("I", "ı").lower()


# Soğuk sayısal veri / oran tespiti (ör. %68, yüzde altmış, 2,5 milyar, 200 milisaniye)
METRIK_DESEN = re.compile(
    r"(%\s*\d+|\byüzde\s+[a-zçğıöşü0-9]+|\b\d+(?:[.,]\d+)?\s*(?:milyar|milyon|trilyon|kat|saniye|milisaniye)\b)",
    re.IGNORECASE,
)

# Geçişi yumuşatan nedensellik / bağlam köprüleri
KOPRU_ACILISLARI = (
    "bunun nedeni", "çünkü", "bu yüzden", "bu nedenle", "dolayısıyla", "böylece",
    "sonucunda", "o halde", "peki", "ancak", "fakat", "ama", "üstelik",
    "örneğin", "mesela", "yani", "buna karşılık", "tam tersi", "bu hamle",
    "bu durum", "rakamlar", "veriler", "burada", "şimdi", "birinci",
    "ikinci", "üçüncü", "dördüncü", "beşinci", "altıncı", "yedinci",
    "artık", "kısacası", "özetle", "öte yandan", "ayrıca",
    "hız tarafında", "araştırması da", "geleneksel", "google'da", "gugıl'da",
)

ONCEKI_KOPRU_IPUCLARI = (
    "bunun nedeni", "çünkü", "bu yüzden", "bu nedenle", "sebebi",
    "nedeniyle", "tam tersini söylüyor", "rakamlar oyunu",
    "güncel ağırlık", "araştırması",
)

_KOPRU_BAS_RE = re.compile(
    r"(?:^|[^\wçğıöşü])(?:" + "|".join(re.escape(k) for k in KOPRU_ACILISLARI) + r")(?=$|[^\wçğıöşü])"
)
_ONCEKI_KOPRU_RE = re.compile(
    r"(?:^|[^\wçğıöşü])(?:" + "|".join(re.escape(k) for k in ONCEKI_KOPRU_IPUCLARI) + r")(?=$|[^\wçğıöşü])"
)


def kopru_denetle(metin):
    """Ardışık cümle çiftlerinde nedensellik köprüsü olmadan soğuk veri/kavrama atlanmasını tespit eder."""
    uyarilar = []
    for no, satir in enumerate(metin.splitlines(), 1):
        satir_temiz = satir.strip()
        if not satir_temiz or satir_temiz[0] in ("#", "[", "|", ">"):
            continue
        cumleler = [c.strip() for c in re.split(r"(?<=[.!?])\s+", satir_temiz) if c.strip()]
        for i in range(len(cumleler) - 1):
            onceki = cumleler[i]
            sonraki = cumleler[i + 1]
            if not METRIK_DESEN.search(sonraki):
                continue
            onceki_low = _tr_lower(onceki)
            sonraki_bas = _tr_lower(sonraki[:65])
            onceki_koprulu = bool(_ONCEKI_KOPRU_RE.search(onceki_low))
            sonraki_koprulu = bool(_KOPRU_BAS_RE.search(sonraki_bas))
            if not (onceki_koprulu or sonraki_koprulu):
                uyarilar.append((no, onceki, sonraki))
    return uyarilar


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Metinlerde yapay zeka klişelerini ve çiğ dolguları denetler.")
    ap.add_argument("dosya", help="Denetlenecek Markdown veya metin dosyası")
    args = ap.parse_args()

    yol = Path(args.dosya).resolve()
    if not yol.exists():
        sys.exit(f"Dosya bulunamadı: {yol}")

    icerik = yol.read_text(encoding="utf-8")
    bulgular = metin_denetle(icerik)
    kopru_uyarilari = kopru_denetle(icerik)

    print(f"\n--- Kelime & Klişe Denetim Raporu: {yol.name} ---")
    if not bulgular:
        print("Kusursuz! Metin son derece temiz, editoryal ve yapay zeka klişelerinden arındırılmış.")
    else:
        print(f"Toplam {len(bulgular)} adet yapay/zayıf ifade tespit edildi:\n")
        for satir_no, satir, aciklama in bulgular:
            print(f"  [Satır {satir_no}] {aciklama}")
            print(f"    Örnek: \"{satir[:80]}...\"\n")
        print("Öneri: Bu ifadeler yerine doğrudan gerçeği, veriyi ve sakin düşünce liderliği tonunu kullanın.")

    print(f"\n--- Nedensellik Köprüsü Tarama Raporu: {yol.name} ---")
    if not kopru_uyarilari:
        print("Köprü akışı temiz: ani veri/kavram atlaması tespit edilmedi.")
    else:
        print(f"Danışma notu ({len(kopru_uyarilari)} geçişte kısa nedensellik köprüsü kontrolü önerilir):\n")
        for satir_no, onceki, sonraki in kopru_uyarilari:
            print(f"  [Satır {satir_no}] Ani veri/kavram geçişi adayı:")
            print(f"    Önceki : \"{onceki}\"")
            print(f"    Sonraki: \"{sonraki}\"")
            print("    Kontrol: Arada 'Bunun nedeni / Çünkü / Bu yüzden' köprüsü gerekiyor mu?\n")

    return 1 if bulgular else 0


if __name__ == "__main__":
    sys.exit(main())
