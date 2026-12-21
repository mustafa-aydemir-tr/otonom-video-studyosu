---
trigger: always_on
description: "Video, sahne veya animasyon kompozisyonu (HTML/CSS/GSAP, HyperFrames, FFmpeg kareleri) oluşturulurken ya da değiştirilirken her zaman uygula; görsel stil, sahne tasarımı, yol haritası ekranı ve denetim kuralları."
---

# Video Stil Koruyucusu (Her Videoda Özgün Görsel Dünya Yasası)

1. Yeni bir video için sahne veya storyboard görseli kodlamadan önce mutlaka `video-style-director` skill'ini tam oku ve çalıştır. Önceki videonun stilini veya sabit bir kanal şablonunu varsayılan olarak kullanma. **İstisna (Ana Videodan Üretilen Shorts/Reels):** Bir ana YouTube videosundan tek başına anlamlı parçalar kesilerek/uyarlanarak üretilen Shorts/Reels serisi yeni stil üretmez; doğrudan bağlı olduğu ana videonun `style-brief.json` görsel dünyasını miras alır (yalnızca bağımsız tekil Shorts'larda `video-style-director` çalışır).
2. Senaryodan türetilmiş ve `style_ledger.py check` mesafe kontrolünden (`>= 0.55`) geçmiş bir `style-brief.json` olmadan sahne kodu yazma. Son videoyla aynı zemin polaritesi (`ground_polarity`) üst üste tekrar edilmez ve `references/material-recipes.md` Tek Malzeme Disiplini (video başına tek yüzey/doku dili) uygulanır.
3. Bir ekranda aynı boyutta 3 veya daha fazla yuvarlak köşeli ya da dolgulu kutu (`CARD_REPEAT`) ve ekranın `%45`'inden fazlasını kaplayan kutu yığını (`CARD_COVER`) kesinlikle kabul edilmez. Üç adımlı listeyi veya yol haritasını eşit üç kartla çizme.
4. Bir bölümde tek görsel gramer kullan. Videonun tamamında konunun kendi nesnesinden doğan tek bir imza hareketi (`signature_move`) olsun; duygusal hikâye/metafor anlarında (`story` grameri) sinematik çizgi/illüstrasyon sahneleri kutusuz tipografiyle kullanılabilir.
5. Tüm videoyu kodlamadan önce yalnızca **2 anahtar kare** (açılış + en zor bölüm) üret, `video-style-critic` (`frame_lint.py`) ile denetle ve kullanıcı onayı al. `FAIL` çıkan ekranı düzeltmeden teslim etme.
6. Kullanıcı bir stili beğendiğinde veya eleştirdiğinde bunu bitmiş şablon olarak değil, sevilen/sevilmeyen malzeme ve kısıt olarak `.agents/video-style/taste.md` içine kaydet.
7. Türkçe metin: `<html lang="tr">`, `ı İ ğ Ğ ş Ş ç Ç ö Ö ü Ü` glifleri doğrulanmış font zorunludur.
8. **Eşit Ağırlık (Simetri) Kuralı:** Stil yönleri, görsel arketipler veya kapak seçenekleri tanımlanırken/sunulurken veriyle kanıtlanmış bir üstünlük yoksa her seçeneğe eşit uzunluk ve detay ver; tek bir seçeneği daha uzun anlatmak örtük model önyargısı ve tekdüzelik üretir.
