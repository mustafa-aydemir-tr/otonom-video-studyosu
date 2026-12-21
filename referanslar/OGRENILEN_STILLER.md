# Stüdyo Video & Görsel DNA'sı v2.3 (Marka Sabitleri ve Değişken Görsel Dünyalar)

Bu dosya, Otonom Video Stüdyosu'nun **kalıcı marka sabitlerini** (`Brand` & `Navigate`), **değişken içerik dünyası** kurallarını (`Clarify`) ve geçmiş referanslardan damıtılan opsiyonel teknik ilkeleri tanımlar.

> [!IMPORTANT]
> **v2.3 Temel İlkesi:** Her video sabit bir açık/koyu zemin veya kart şablonunu tekrar etmek yerine `.agents/skills/video-style-director/SKILL.md` ile **kendi konusunun nesnelerinden (`vernacular_world`) sıfırdan bir görsel dünya (`style-brief.json`) türetir**; `ground_polarity` ardışık tekrar kilidinden, `style_mirror.py` yan yana aynasından ve `frame_lint.py` kapısından geçer.

---

## 1. Kalıcı Marka Sabitleri (`Brand` & `Navigate` Katmanı)

* **Mutlak Kutu Yasağı (Zero-Box / Containerless Canvas):** Yuvarlak köşeli (`border-radius`) koyu lacivert/siyah (`#0F172A`, `#1E293B`, `#111827`) SaaS kutuları, cam kartlar (`glassmorphism` / Frosted Glass / Aurora SaaS), kutu içinde çerçeveli kutular ve 3'lü eşit kart dizileri (`CARD_REPEAT`) kesinlikle yasaktır.
* **Elenen Görünümler:** Çiğ TikTok neon, Vaporwave, 8-bit, Y2K chrome ve şişkin 3D kil editöryal düşünce liderliği ağırlığına uymadığı için kullanılmaz.
* **Görev Disiplini (`Navigate` / `Clarify` / `Brand`):** Ekranda yalnızca bu üç görevden birini yapan grafik kalır; sesin tekrarı olan dekoratif metin kartları silinir.
* **Gömülü Altyazı Yasağı:** Video görüntüsü üzerine kaba gömülü altyazı basılmaz; yanında senkron harici `.srt` altyazı dosyası üretilir.
* **Vektörel Türkçe Tipografi:** Görsel içi tüm metin ve şemalar %100 HyperFrames (HTML5/CSS/GSAP) ile doğrudan vektörel Türkçe tipografi (`lang="tr"`, `ı İ ğ Ğ ş Ş ç Ç ö Ö ü Ü` doğrulanmış) olarak render edilir.
* **Uzman Rozeti:** Kamera önü (A-Roll) hariç sahnelerde `varliklar/uzman_rozeti.png` (veya HTML/CSS uzman imzası) yer alır.

---

## 2. Değişken İçerik Dünyası (`Clarify` Katmanı — Sabit Palet Yasağı)

* Sabit açık gri (`#F4F6F9`) veya koyu grafit (`#0F1115`) zemin zorunluluğu **yoktur**. Her yeni video `ground_polarity` (`light-warm`, `light-cool`, `dark-ink`, `saturated-color`, `blueprint-deep`, `monochrome-1bit`) ekseninde önceki videodan ayrışır.
* Kodlanabilir yüzey ve hareket mekanikleri `.agents/skills/video-style-director/references/material-recipes.md` dosyasından **Tek Malzeme Disiplini** (video başına tek yüzey/doku dili) ile seçilir.
* Ana yatay videodan türetilen Shorts/Reels serisi yeni dünya kurmaz; doğrudan bağlı olduğu ana videonun `style-brief.json` görsel dünyasını miras alır.

---

## 3. Soyut Düşünce Modelleri & Hikâye İllüstrasyonları
* Fikir ve strateji kavramları şantiye, inşaat, vinç, tahta köprü veya dünya haritası klişeleriyle resmedilmez.
* Jenerik ofis stok insan klipleri kullanılmaz; hikâye ve metafor anlarında (`story` grameri) konuya özel sinematik çizgi/illüstrasyon sahneleri (`CIZGI_ILLUSTRASYON`) ve kutusuz tipografi tercih edilir.
* Gerçek portre ve arşiv belgeleri ham haliyle yapıştırılmaz; aktif `style-brief.json` malzemesine göre **Dünya Filtresinden** (`cyanotype`, `duotone`, `film-grain` vb.) geçirilir.

---

## 4. Dinamik Motion Graphics & Sonsuz Tuval Standartları
1. **Sonsuz Tuvalde Kamera Gezintisi:** Dokulu tuval üzerinde anlatılan kavrama doğru yumuşak `dolly-in` veya bölümler arası akıcı `smooth pan`.
2. **Akan Işık ve Veri Hatları:** Aşamaları birbirine bağlayan vektörel SVG hatlar ve konuşma temposuyla süzülen vurgu noktaları.
3. **Dinamik Öğe Vurgulama:** Seslendirme ilgili kavrama değindiğinde (`kelimeler.json` + `kelime_duzelt.py` 5 ms RMS senkronu) yalnızca o unsurun odak alması.
4. **Kinetik Sayaçlar ve Tarama Barları:** İstatistik ve oranların 0'dan hedefe dönen sayaç ve 45° diyagonal tarama animasyonuyla çizilmesi (renk-körlüğü erişilebilirliği için desen/etiketle desteklenir).

---

## 5. Opsiyonel Kutusuz Veri Hikayeleştirme Motorları (`araclar/motor/sahne_ureticisi.py`)
Yalnızca seçilen görsel dünyaya uyduğunda kullanılabilen mekanik bileşenler (zorunlu varsayılan şablon değildir):
- `YIRTIK_KAGIT_KART` (Çoklu yırtık kağıt istatistik kupürleri — `#torn-edge` SVG filtresi)
- `ESKIZ_SUTUN_GRAFIK` (45° tarama dolgulu bar grafiği + ortalama çizgisi + kırmızı kalem çemberi)
- `IKON_INSAN_ORANI` (*"10 kişiden 4'ü"* tarzı tarama dolgulu insan piktogram matrisi)
- `BASAMAK_MERDIVEN` (Yükselen merdiven basamakları + sarı baraj/eşik vurgusu + kırılma noktası)
- `NEDENSELLIK_KOPRUSU` (İki yırtık kupür arası kavisli el çizimi ok + altta 1..12 düğümlü adım ekseni)
- `CANLI_EDITOR` (Yanlış metnin/kodun üstünü çizip doğru metni yeşille yazan canlı editör)
