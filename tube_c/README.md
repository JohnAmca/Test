# tube\_c kullanma kılavuzu

tube\_c, Siemens NX’te Tube komutuyla çizilmiş borunun koordinat tablosunu ve teknik resim görünümünü oluşturur. Bu kılavuz v1.64 içindir.

## Hangi sekme ne zaman

| Sekme | Ne zaman | Ne oluşturur |
| --- | --- | --- |
| Sheet and Views | Resmi baştan oluştururken | Görünüm, P numaraları, tablo, not ve merkez çizgileri; hepsi tek Apply ile |
| Coordinate Table | Tek boruda, mevcut görünümün yanına veya noktaları elle seçerek çalışırken | Seçtiğin çıktılar: tablo, P numaraları, Excel |

Kaynaklı ve dallı takımların tablosu yalnız **Sheet and Views** sekmesinde oluşur.

## Kurulum ve güncelleme

`tube_c.py` ve `tube_c.dlx` aynı klasörde durmalı. Dosya adları değiştirilmez.

1. İlk kurulumda NX’te kullandığın sekmeye **New Item** ile bir düğme ekle ve düğmeye `tube_c.py` dosyasını göster. Bunu bir kez yapman yeterli.
2. Güncelleme için GitHub Desktop’ta **Pull origin** yap. Düğme aynı dosyayı gösterdiği için yeniden eklemen gerekmez.
3. NX’te parçayı aç. Kaynaklı takımda bütün borular ve fittingler aynı montajda olmalı.
4. Sekmedeki düğmeye basıp programı çalıştır.
5. Dialog’daki sürüm numarasının beklediğin sürüm olduğunu kontrol et.

Sürümlerde neyin değiştiği [tube_c_revisions.md](tube_c_revisions.md) dosyasında yazar.

## Otomatik resim (Sheet and Views)

Tek borulu bir parçada seçim yapmadan **Apply** yeterlidir; program boruyu ve uçlarındaki fittingleri kendisi bulur.

1. Drafting’de sheet’i oluştur ve ölçeğini ayarla. Görünüm bu ölçekte eklenir.
2. Programı çalıştır, **Sheet and Views** sekmesine geç.
3. **Sheet**, **Sheet Size** ve **Sheet Scale** satırlarını kontrol et.
4. Koordinat düzlemini kendin seçmek istersen **Next CSYS**’e bas. Basmazsan program seçer.
5. **Apply**’a bas. İşlem sürerken NX’in mesaj satırında hangi adımda olduğu yazar.
6. Listing penceresinde `WARNING` satırı var mı bak.

Beğenmezsen dialog’u kapatıp **Ctrl+Z** ile bütün çıktıyı tek seferde geri alabilirsin.

- **Tolerans ve R ayarları:** Coordinate Table sekmesindeki alanlar otomatik resimde de geçerlidir.
- **Birden çok sheet:** Hiçbiri açık değilse program boş olan tek sheet’i kullanır. Kararsız kalırsa istediğin sheet’i Drafting’de açmanı ister.
- **Read Tables:** Çizimdeki antet ve datum tablolarını okuyup Listing’e yazar, bir şey değiştirmez.

## Koordinat düzlemini seçme (Next CSYS)

Orijin her zaman P1’dedir ve X borunun içine doğru, boruya paralel bakar. **Next CSYS** hangi ucun P1 olacağını ve Y ile Z’nin yönünü seçtirir.

![Her serbest uçta iki seçenek var, seçili olan 1](kilavuz/next_csys.png)

Seçenek 3 veya 4 seçilirse P1 sağ uca geçer ve numaralar ters taraftan başlar.

1. **Next CSYS**’e bas. Olası düzlemler modelde numaralı, geçici oklarla görünür.
2. Her basışta sıradaki seçenek renklenir. **CSYS** satırında `Option 2 of 4` gibi yazar. İlk gelen genellikle programın kendi seçimidir ve yanında `(program's choice)` yazar.
3. İstediğin seçenek renkliyken **Apply**’a bas.

Düğmeye basmazsan P1, ilk düz kısmı uzun olan uçtur. Dallı hatta ise ortak borunun serbest ucudur.

- Boru, fitting, nokta veya CSYS seçimini değiştirmek ve başarılı bir Apply seçenekleri sıfırlar.
- **Next CSYS**, elle seçtiğin CSYS’nin yerine geçer. CSYS’yi yeniden seçersen o kullanılır.
- Program fittingin yüzeyine göre değil, borunun bükümüne göre yön verir. Fittingin yüzeyine göre yön gerekiyorsa CSYS’yi elle seç.

## Kaynaklı ve dallı takımlar

Birden fazla borulu takım **Sheet and Views** sekmesinde, çoğu durumda seçim yapmadan oluşur. Bütün borular tek tabloda, kesintisiz numaralanır.

| Durum | Ne yaparsın | Numara sırası |
| --- | --- | --- |
| Borular uç uca, tek hat | Doğrudan Apply | P1’den hattın sonuna |
| Y veya T, kollar farklı boyda | Doğrudan Apply | Ortak boru, uzun kol, kısa kol |
| Y veya T, kollar eşit boyda | Boruları sırayla seç, sonra Apply | Seçim sırası |
| Birden fazla dallanma | Boruları sırayla seç, sonra Apply | Seçim sırası |

### Boruları sırayla seçme

1. **Tube Body** alanında önce P1’in olacağı boruyu seç. Bu borunun bir ucu serbest olmalı.
2. Bir kolun borularını, sonra diğer kolun borularını seç.
3. **Sheet and Views** sekmesinde **Apply**’a bas.

Her yeni boru, daha önce seçilen borulardan birine bağlı olmalı. **Tube Body** çoklu seçim yapar; yanlış seçtiğin boruyu Shift ile tıklayıp çıkarabilirsin.

- **Kaynak uçları:** Her borunun ara fittinge girdiği nokta tabloda referans olarak, parantez içinde yazılır.
- **T ağzı:** Ara fittingin boru bağlı olmayan ağzı da tabloya ayrı nokta olarak girer.
- **En kısa mesafe:** Dallı hatta tablo altı not, P1’den her dalın son noktasına olan mesafeyi ayrı yazar.

## Elle çalışma (Coordinate Table)

Bu sekme tek boru içindir ve yalnız işaretlediğin çıktıları oluşturur. Noktalar üç yoldan gelir:

| Yol | Seçim alanı | Ne zaman |
| --- | --- | --- |
| Phase 3 | **Tube Body** ve **Fitting Bodies** | Boru Tube komutuyla çizildiyse; en kolayı budur |
| Phase 2 | **Tube Path Curves** | Boru gövdesi yok, eksen çizgisi varsa |
| Phase 1 | **Select Points** | Noktalar modelde hazırsa; R değerini elle yazarsın |

1. Boruyu ve fittingleri seç. Noktalar **Selected Points** listesine gelir.
2. Listeyi kontrol et. Bir satıra tıklarsan nokta ekranda işaretlenir.
3. Gerekirse satıra sağ tıkla: sırayı değiştir, noktayı listeden çıkar, P1’i seç veya Z yönünü çevir.
4. **Create Coordinate Table** ve **Add Point Numbers** kutularından istediğini işaretle.
5. İstersen **Table Position** ile tablonun sol üst köşesini seç, sonra **Apply**’a bas.

**Open in Excel**, resme bir şey eklemeden listeyi Excel’de açar. Dosya geçici klasördedir; saklamak için **Farklı Kaydet** kullan.

### Tolerans ve R alanları

| Alan | Örnek | Sonuç |
| --- | --- | --- |
| Tolerance ± | `1,5` | Başka ayarı olmayan bütün noktalara uygulanır |
| Reference Points | `2, 10` | Değerler parantez içinde yazılır |
| Points Without Tolerance | `1` | Toleranssız yazılır |
| Custom Tolerance | `11=0,5; 12-14=0,3` | Bu noktalara özel tolerans |
| Radius | `4-9=50,8±1,5; 12=38` | R sütununa yazılır |

Aynı nokta birden fazla alandaysa sıra şöyledir: Reference, Without Tolerance, Custom Tolerance, genel tolerans.

### Nokta numarası yerine kod

| Kod | Hangi noktalar |
| --- | --- |
| `ALL` | Hepsi |
| `FIRST`, `LAST` | İlk nokta, son nokta |
| `FIT` | Fitting noktaları |
| `END` | Boru uçları |
| `CORNER` | Büküm köşeleri |
| `!` | Hariç tut; `ALL !1`, P1 dışında hepsi demektir |

Örneğin `LAST=0,5`, son noktaya ± 0,50 verir. `FIT`, `END` ve `CORNER` Phase 1’de çalışmaz.

## Çıktılar ve layer’lar

| Çıktı | Layer | Not |
| --- | --- | --- |
| P noktaları (`TABLE_P1`, `TABLE_P2`...) | 61 | Görünür; P numaraları bu noktalara bağlıdır |
| Datum plane ve axis | 71 | Eklenen görünümde gizli |
| Koordinat düzlemi (`TABLE_CSYS`) | 81 | Görünür; X, Y, Z okları |
| Görünüm, tablo, not, numaralar, merkez çizgileri | O anki work layer | Apply’dan önce work layer’ı kontrol et |

Otomatik resimde ayrıca:

- **Görünüm:** XY düzlemi bize bakar, X sağa, Y yukarıdır. Smooth Edges açıktır.
- **Merkez çizgileri:** Düz kısımlara ve bükümlere atılır, uçlarda P noktasını 10 mm geçer.
- **Tablo ve not:** Görünümün hemen sağına yerleşir. Notta en kısa mesafe ve koordinat düzlemi tanımları yazar.

Listing’de nokta listesi, uyarılar, özet ve her adımın süresi bulunur.

Otomatik resimde `View check` satırları ana görünüşte gözükmeyen, üst üste gelen veya kısalmış görünen noktaları yazar. Böyle nokta varsa ana görünüşün altına ek görünüş konur; altta yer yoksa soluna, o da olmazsa üstüne. Ek görünüş ana görünüşten üretilir ve ona bağlıdır. Çifte gösterim olmaması için her noktanın asıl numarası tek görünüştedir: ana görünüşte gözükmeyen nokta orada referans olarak `(P8)`, ek görünüşte `P8` yazılır.

## Sık çıkan mesajlar

Program emin olamadığında tahmin etmez, durur ve sebebini yazar. Hata çıkarsa o Apply’ın bütün çıktısını geri alır.

| Mesaj | Anlamı | Ne yapmalı |
| --- | --- | --- |
| `DLX file not found` | Dialog dosyası bulunamadı | `tube_c.dlx`’i `tube_c.py`’nin yanına koy |
| `This part has no drawing sheet` | Parçada sheet yok | Drafting’de sheet oluştur |
| `No body with a Tube feature was found` | Tube komutuyla çizilmiş boru yok | **Tube Body**’yi elle seç; olmazsa eksen çizgilerini seç (Phase 2) |
| `The selected CSYS is the absolute CSYS or the WCS...` | P1, seçili CSYS’nin orijininde değil | Otomatik düzlem için **No**, seçili CSYS için **Yes** |
| `...the branches have the same length` | Kollar eşit boyda | Boruları sırayla seç |
| `The line branches at more than one place` | Birden fazla dallanma var | Boruları sırayla seç |
| `...they are not all connected` | Bazı borular hatta bağlı değil | Mesajdaki boruları kontrol et veya tek boru seç |
| `More than one part touches the tube end` | Boru ucuna birden fazla parça değiyor | **Fitting Bodies**’de doğru fittingi seç |
| `Several tubes are selected in 'Tube Body'` | İlk sekmede birden fazla boru seçili | **Sheet and Views**’a geç veya tek boru bırak |
| `The tube changed after 'Next CSYS'` | Seçenekler gösterildikten sonra model değişti | **Next CSYS**’e yeniden bas |
| `These points do not exist` | Alanlarda önceki borudan değer kalmış | Tolerans ve R alanlarını kontrol et |

Listing’deki `WARNING: No fitting was found at the tube end` satırı işlemi durdurmaz: o uçta borunun kendi ucu kullanılmıştır. Fitting varsa **Fitting Bodies**’de seçip yeniden oluştur.

### Desteklenmeyenler

- Kapalı halka oluşturan hatlar.
- Mevcut bir tabloyu güncelleme; önce eskisini silmen veya geri alman gerekir.
