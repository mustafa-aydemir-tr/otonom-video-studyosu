# Bölüm tipine göre görsel yapı

Bir bölümde tek gramer. Seçtikten sonra o bölümde başka grameri karıştırma.

## Üç Görev Kapısı (`Navigate` / `Clarify` / `Brand`) & Tekrar Testi

Her grafik veya sahne öğesi ekrana gelmeden önce şu üç görevden **en az birine** atanmalıdır:
- **Navigate:** İzleyiciye nerede olduğunu ve sıradaki adımı söyler (bölüm açılışı, adım göstergesi, ilerleme şeridi). Kanal genelinde sade ve tutarlı kalabilir.
- **Clarify:** Sesin tek başına kötü taşıdığı bilgiyi taşır (karşılaştırma, oran, akış, mekânsal ilişki, mekanizma). **Her videoda senaryonun kendi görsel dünyasından (`style-brief.json`) doğar.**
- **Brand:** Kimlik ve imza (rozet, açılış imzası, kapanış). Küçük ve tutarlıdır.

Bu üç görevden birini yapmayan öğe **süslemedir (dekorasyon)**; silinir.

**4 saniyelik tekrar testi:** Sesi kapatıp yalnızca grafiği izle; sonra gözünü kapatıp aynı 10 saniyeyi dinle. İki kanal aynı bilgiyi veriyorsa grafiği sil (harici `.srt` altyazılar erişilebilirlik katmanıdır, bu testin dışındadır).

## Bölüm Gramerleri

| Bölüm tipi | İşe yarayan yapılar | Kaçınılacak |
|---|---|---|
| hook | tek büyük tipografik hareket, tek nesne, büyük soru; ekran metni en fazla 6 kelime | paragraf, kartlar |
| sequence | gerçekten sıralıysa: yol, merdiven, hat, yırtılır sayfalar, sayaç; aktif adım büyür, diğerleri geri çekilir | eşit boyutlu üç kutu |
| comparison | yatayda aynı ölçekte iki yüzey (bölünmüş ekran); **9:16 dikey Reels/Shorts'ta üst-alt `Stacked Vertical Split-Screen`** (üst 180px / alt 280px / sağ 140px güvenli alan korunur) | iki aynı kart |
| mechanism | eklemeli diyagram: önce yapı, sonra veri, sonra tek açıklama; her cümlede tek durum değişikliği | tek karede hepsi |
| number | sıfırdan başlayan ölçek, etiketli birim, rakamdan sonra en az 0,5 sn bekleme | bağlamsız rakam |
| story | özel sinematik çizgi/illüstrasyon sahneleri (`*_cizim.png` + kutusuz tipografi), arşiv nesneleri ve yumuşak kamera derinliği (görseller **dünya filtresinden** geçirilir) | jenerik stok insan klibi, madde listesi |
| warning | kısa, sert, yüksek kontrast; tek renk değişimi (`invert-snap`) | uzun metin |
| recap | ilk görsel dilin sadeleşmiş hali | yeni stil eklemek |

## Arşiv / Portre Fotoğrafları İçin "Dünya Filtresi"

Gerçek düşünür portresi, arşiv belgesi veya ekran görüntüsü tuvale **ham haliyle yapıştırılmaz**. Aktif `style-brief.json` malzemesine göre tek bir deterministik CSS/SVG filtresinden geçirilir:
- `blueprint-deep` / `cyanotype`: `feColorMatrix` ile cyanotype / Prusya mavisi duotone.
- `risograph-overprint`: iki zıt mürekkep duotone + `mix-blend-mode: multiply`.
- `light-warm` / `paper-grain`: hafif sıcak kontrast + sabit-seed `feTurbulence` kâğıt/film greni.
- `dark-ink` / `kara-tahta`: düşük doygunluk + yüksek kontrastlı tek renk tonlama.

## Zamanlama, Nefes ve Erişilebilirlik

- **Süreler:** Giriş 0,3–0,4 sn, çıkış ~0,18 sn, kamera hareketi 0,6–1,5 sn, kısa etiket 1,5–2 sn, istatistik 2,5–3,5 sn, okunacak grafik 4–6 sn. Yazı en az karenin `%4`'ü; güvenli kenar payı `%5`.
- **Anlatıcı nefes boşluğu:** İzleyicinin gerçekten okuyacağı karmaşık grafik/diyagramlarda (`4–6 sn`) konuşmacı üzerine yoğun yeni cümle bindirmez; gözün grafiği okuması için kısa nefes bırakılır.
- **Yalnızca renkle kodlama yasağı:** Kırmızı/yeşil vb. renk ayrımı tek başına anlam taşımaz; 45° tarama deseni, kesikli/düz çizgi ayrımı veya doğrudan metin etiketi eşlik eder.
- **YouTube sıkıştırma ve UI bölgesi koruması:** `1px` saç kılı SVG çizgiler sıkıştırmada silikleşir (`>= 2px` kullan). Alt oynatıcı çubuğu (alt `%10` yatay / alt `%15` dikey) ve son `5–20 sn` bitiş ekranı alanı temiz bırakılır.

## Tekrar Yasağı
Aynı giriş hareketi art arda 2 kereden fazla kullanılmaz. Aynı dolgulu kutu bir ekranda 3 kereden fazla kullanılmaz.
