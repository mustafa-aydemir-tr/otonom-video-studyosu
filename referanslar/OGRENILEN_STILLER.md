# Stüdyo Video & Görsel DNA'sı v2 (Kutusuz ve İçerikten Doğan Stil Kılavuzu)

Bu dosya, `referanslar/` havuzuna eklenen görsel ve videolardan öğrenilen kuralların, dokuların ve hareket standartlarının kalıcı hafızasıdır.

> [!IMPORTANT]
> **v2 Temel İlkesi:** Her video sabit bir kart şablonunu tekrar etmek yerine `.agents/skills/video-style-director/SKILL.md` ile **kendi konusunun nesnelerinden (`vernacular_world`) sıfırdan bir görsel dünya (`style-brief.json`) türetir** ve `.agents/skills/video-style-critic/scripts/frame_lint.py` kapısından geçer.

---

## 1. Mutlak Kutu Yasağı (Zero-Box / Containerless Canvas)
* Yuvarlak köşeli (`border-radius`) koyu lacivert/siyah (`#0F172A`, `#1E293B`) SaaS kutuları, kutu içinde çerçeveli kutular ve 3'lü eşit kart dizileri (`CARD_REPEAT`) kesinlikle yasaktır.
* Metinler, rakamlar, oklar ve diyagramlar doğrudan dokulu açık tuvalin (`paper-grain`, `flat-clean`, teknik çizim zemini vb.) üzerine özgürce çizilir; kutulara hapsedilmez.

---

## 2. Tipografi ve Metin Standartları
* **Gömülü Altyazı Yasağı:** Video görüntüsü üzerine kaba gömülü altyazı basılmaz; görüntü saf ve nefes alan editoryal kompozisyondur. Yanında senkron harici `.srt` altyazı dosyası üretilir.
* **Vektörel Türkçe Tipografi:** Görsel içi tüm metin ve şemalar %100 HyperFrames (HTML5/CSS/GSAP) ile doğrudan vektörel Türkçe tipografi (`lang="tr"`, `ı İ ğ Ğ ş Ş ç Ç ö Ö ü Ü` doğrulanmış) olarak render edilir; harflerde erime yaşanmaz.
* **Uzman Rozeti:** Kamera önü (A-Roll) hariç sahnelerde `varliklar/uzman_rozeti.png` (veya HTML/CSS uzman imzası) yer alır.

---

## 3. Soyut Düşünce Modelleri & Hikâye İllüstrasyonları
* Fikir ve strateji kavramları şantiye, inşaat, vinç, tahta köprü veya dünya haritası klişeleriyle resmedilmez.
* Jenerik ofis stok insan klipleri kullanılmaz; hikâye ve metafor anlarında (`story` grameri) konuya özel sinematik çizgi/illüstrasyon sahneleri (`CIZGI_ILLUSTRASYON`) ve kutusuz tipografi tercih edilir.

---

## 4. Dinamik Motion Graphics & Sonsuz Tuval Standartları
1. **Sonsuz Tuvalde Kamera Gezintisi:** Mikro-grid veya dokulu tuval üzerinde anlatılan kavrama doğru yumuşak `dolly-in` veya bölümler arası akıcı `smooth pan`.
2. **Akan Işık ve Veri Hatları:** Aşamaları birbirine bağlayan vektörel SVG hatlar ve konuşma temposuyla süzülen vurgu noktaları.
3. **Dinamik Öğe Vurgulama:** Seslendirme ilgili kavrama değindiğinde (`kelimeler.json` + `kelime_duzelt.py` 5 ms RMS senkronu) yalnızca o unsurun odak alması.
4. **Kinetik Sayaçlar ve Tarama Barları:** İstatistik ve oranların 0'dan hedefe dönen sayaç ve 45° diyagonal tarama animasyonuyla çizilmesi.

---

## 5. Kutusuz Veri Hikayeleştirme Motorları (`araclar/motor/sahne_ureticisi.py`)
Veri, araştırma, istatistik, oran, aşama ve nedensellik anlatımlarında düz kutu tekrarını kırmak için hazır mekanik bileşenler:
- `YIRTIK_KAGIT_KART` (Çoklu yırtık kağıt istatistik kupürleri — `#torn-edge` SVG filtresi)
- `ESKIZ_SUTUN_GRAFIK` (45° tarama dolgulu bar grafiği + ortalama çizgisi + kırmızı kalem çemberi)
- `IKON_INSAN_ORANI` (*"10 kişiden 4'ü"* tarzı tarama dolgulu insan piktogram matrisi)
- `BASAMAK_MERDIVEN` (Yükselen merdiven basamakları + sarı baraj/eşik vurgusu + kırılma noktası)
- `NEDENSELLIK_KOPRUSU` (İki yırtık kupür arası kavisli el çizimi ok + altta 1..12 düğümlü adım ekseni)
- `CANLI_EDITOR` (Yanlış metnin/kodun üstünü çizip doğru metni yeşille yazan canlı editör)
