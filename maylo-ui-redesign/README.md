# Maylo Watch – menü arayüzleri yeniden tasarımı

Kaynak paket: `Maylo-UI-Redesign-Kit-2026-11-28`. Kapsam yalnız menüler, araç ekranları ve ayar arayüzleridir.
Robot yüzleri ve yüz ifadesi / avatar animasyonları **tasarlanmadı ve değiştirilmedi**.

## Açmak için

`index.html` dosyasını tarayıcıda aç. Kurulum, derleme, sunucu veya internet gerekmez (`file://` ile çalışır).

- `index.html` – tüm ekranların ad ve kimlikle açıldığı canlı galeri
- `watch/screens/<screen_id>.html` – 47 saat görünümü (468×468, daire)
- `phone/screens/<screen_id>.html` – 15 telefon/web sayfası; aynı HTML geniş ekranda masaüstü düzenine geçer (900 px)
- `shared/styles.css`, `shared/ui.js` – ortak stil ve prototip davranışı
- `shared/data.js` – araç kartları, klavye düzenleri ve ikonlar (kaydırma önizlemesi ve yerinde düzen değişimi için)
- `shared/i18n.en.js`, `shared/i18n.tr.json` – isteğe bağlı İngilizce sözlük ve Türkçe anahtar listesi
- `assets/icons/*.svg` – 49 çizgi ikon (ekranlarda satır içi SVG olarak da gömülü)
- `manifest-return.json` – her ekranın kimliği, durumu, kontrolleri, dinamik alanları, animasyonları, notları
- `animations.json` – 38 animasyonun tetikleyici, süre, easing, başlangıç/bitiş, tekrar ve iptal davranışı
- `tools/` – statik dosyaları üreten Python betiği (isteğe bağlı; çıktı zaten depoda). `python3 tools/build.py`

## Kimlikler

- Her dosyanın kökünde `data-screen-id` vardır. Paketteki 62 ekranın tamamı korunmuştur; silinen veya birleştirilen ekran yoktur (`migration_map` boş).
- Paketteki 443 `action_id` (saat 314, telefon/web 129) ilgili kontrolde `data-action-id` olarak aynen durur. Web DOM `id` değerleri de korunmuştur.
- Tıklanan her kontrol `window` üzerinde `maylo:action` olayı üretir: `detail = {screenId, actionId, value}`. Parola alanlarında `value` her zaman `null`'dur.
- Gerçek API, OAuth, Bluetooth veya ev cihazı çağrısı yoktur; başarı mesajı uydurulmaz. Durumlar sağdaki **Örnek durumlar** seçicisiyle (veya `?state=<id>`) gösterilir.
- Yeni kimlikler (22 adet) `manifest-return.json` içinde `new_actions` ve `global_controls` altında açıklamalarıyla listelidir:
  - `watch.10.meeting.ara-ver`, `watch.10.meeting.bitir` – cihazda zaten var olan, pakette yalnız anlık görüntüde bulunmayan kayıt düğmeleri
  - `web.performance.session-0/1` – oturum listesi satırları
  - `web.nav.*`, `web.bottomnav.*` – panelde zaten var olan gezinme düğmeleri

## Tasarım kararları (saat)

- **Renkler fiziksel tuşları yansıtır:** sarı = birincil eylem, mavi = seçili / ileri. Sunumda Önceki karosu sarı, Sonraki karosu mavidir.
- **Alt yay düğmesi:** Geri / Kapat / Tamam, dairenin alt kenarını izleyen 358×80 px'lik tek hedef. Klavyede üst yay Vazgeç'tir.
- **Değer halkası:** ses, parlaklık ve uyku zamanlayıcısı kenar halkasında gösterilir; değerler dinamiktir.
- Ana hedefler 56 px ve üzeri (çoğu 60–100 px). Kritik metin ve düğmeler r ≤ 210 içinde; kabukta "Güvenli alan" düğmesi sınırı çizer.
- **Bilinçli istisna – klavye:** 37–40 tuşlu tam düzen 468 px daireye 56 px hedefle sığmaz. Tuşlar 31×35'ten en az 34,6×40'a büyütüldü ve basınca 60 px büyüteç balonu çıkar.
- Pil yalnız ayar sayfalarında. Mikrofonun kapalı olması nötr gösterilir; sürekli "MIC OFF" yazısı yoktur.
- Kaydırma: ekran parmakla birlikte hareket eder; bırakınca 120–220 ms'de yerine oturur (`WatchSwipe.h` ile aynı formül). Eşik aşılmazsa hiçbir şey tetiklenmez.
- Evet/Hayır çarkı: sonuç okun son açısından hesaplanır, bitişte tüm zemin sonucun tonuna döner. Şişe 12 noktadan birini tam gösterir; zarın son yüzü bildirilen değerle aynıdır.

## Doğrulama

Başsız Chromium ile her ekranın her durumu (216 durum) açıldı: konsol hatası yok; saat ekranlarında görünür her kontrolün köşeleri ve her metin kutusu r ≤ 212 içinde, hedefler ≥ 56 px (klavye tuşları hariç), yazı ≥ 16 px; telefon 390 px'te ve masaüstü 1440 px'te yatay taşma yok. 29 etkileşim testi (çark/şişe/zar tutarlılığı, kaydırma, klavye, olay alanları, parola gizliliği, İngilizce sözlük) geçti.

## Açık sorular

`manifest-return.json` → `open_questions`:

1. `watch.23.truth-dare.spin-bottle` kaynakta ayrı bir dokunma işleyicisine sahip görünmüyor; prototip olayı üretir ve son seçilen türle çevirir.
2. Araç ekranlarında (17, 19, 21–29) geri dönüş yalnız kaydırmayla; mevcut model korunup ekrana Geri düğmesi eklenmedi, kenar okları ipucu olarak çizildi.
3. Night Club / Disko ve "Animasyonu dene" yüz/ışık moduna geçtiği için prototipte yer tutucu gösterilir.
