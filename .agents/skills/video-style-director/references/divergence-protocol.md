# Çeşitlilik protokolü: 6 yön

Neden: hizalanmış dil modelleri yaratıcı görevlerde en tipik cevaba çökme eğilimi gösterir. Verbalized Sampling makalesi, olasılık etiketli çoklu aday üretiminin yaratıcı yazımda çeşitliliği doğrudan istemeye göre 1,6-2,1 kat artırdığını bildiriyor. Bu protokol o fikrin tasarıma uyarlamasıdır; kanıt yazı görevlerine dayanır, tasarım için ölçülmedi.

## Adımlar
1. İçerik profili ve `suggest` çıktısı elinde olsun.
2. Şu biçimde 6 aday üret:
```json
{"directions":[
 {"name":"","probability":0.0,"world_family":"","metaphor":"bir cümle","anchor_phrase":"senaryodan alıntı","axes":{},"signature_move":"","risk":"bu yönün neden başarısız olabileceği"}
]}
```
   - Olasılık, "bu soruya tipik bir tasarımcının ya da modelin vereceği yanıt" tahmini. Toplam 1'i geçmesin.
   - En az 2 aday 0,10 altında olsun (kuyruk).
   - En az 2 aday forced constraint eksenlerini içersin.
   - Adaylar arası en az 4 eksen farklı olsun.
3. Üç bakış açısıyla ikinci tur: sanat yönetmeni (dünya ve hiyerarşi), hareket tasarımcısı (zaman ve kamera), editör (okunurluk ve tekrar). Her persona yalnızca zayıflıkları yazar, en fazla 3 madde.
4. SKILL.md 4. adımdaki eleme testlerini uygula.
5. Hayatta kalanlar arasından tek seçim yap. Kararsızsan kuyruk adayını seç.

## Yapma
- "Daha yaratıcı ol" gibi genel talimat kullanma; ekseni ve kısıtı adlandır.
- Önceki videonun brief'ini kopyalayıp birkaç değeri değiştirme; ledger mesafesi bunu yakalar.
- Bir referans adı ("Vox gibi") yalnızca malzeme olarak kullanılır; gramerini birebir kopyalama.
