# =====================================================================
# tube_c.py - NX Open tube point koordinat tablosu
# ---------------------------------------------------------------------
# REVİZYON GEÇMİŞİ
# Rev  Tarih        Açıklama
# v1.0 2026-12-14   Görsellerden aktarılan orijinal kod (563 satır).
#                   DLX yolu yer tutucu ile değiştirildi.
# v1.1 2026-12-22   point_note: not konumu düzeltildi.
#                   - Nota CSYS'ye dönüştürülmüş değil, mutlak koordinat gidiyor.
#                   - Yeni get_drafting_view(): açık sheet'teki view'u bulur.
#                   - Yeni model_to_drawing(): 3D model noktasını sheet'e çevirir
#                     (ufs.View.MapModelToDrawing).
#                   - Sabit leader noktaları (100,100,100)/(10,0,0) kaldırıldı.
#                   - print_transformed_points_table: point_note çağrısı güncellendi.
#                   NX'te test edildi, düzgün çalışıyor.
# v1.2 2026-12-22   Kullanılmayan point_note2 fonksiyonu silindi.
#                   (İçindeki kullanılmayan yorum/string bloğu da gitti.)
# v1.3 2026-12-22   DLX dosya yolu artık elle yazılmıyor: .py dosyasının
#                   bulunduğu klasörde DLX_NAME adlı dosyayı kendisi bulur.
#                   Dosya adı sabit: Deep_test_short.py (sürüm adı yok).
# v1.4 2026-12-22   Dialog geliştirmeleri (yeni DLX blokları gerekir, yoksa
#                   kod eski davranışla çalışır):
#                   - pointList (Tree List): seçilen noktaların önizlemesi
#                   - autoSortToggle: ilk noktadan başlayıp en yakına göre sıralama
#                   - noteToggle: numaralar tablodan ayrı açılıp kapanır
#                   - tablePoint: tablo konumu seçilebilir (sabit -300,-20 yerine)
#                   - tolerance / noteOffset: tolerans ve numara ofseti dialog'dan
#                   - Nokta olmayan seçimler otomatik atlanır
#                   - string0 sürüm etiketi koddan doluyor (VERSION)
#                   - update_cb'deki "block == block ==" hatası giderildi
# v1.4.1 2026-12-22 pointList hatası düzeltildi: "Second parameter is invalid,
#                   found NoneType". InsertNode'a None yerine Node.Null veriliyor.
#                   Liste hata verirse kapanıyor, ana iş durmuyor.
#                   pointList artık List Box bloğu da olabilir (aynı API adı).
# v1.4.2 2026-12-22 "operation ... during construction or destruction of the tree"
#                   hatası düzeltildi: Tree List sütunları initialize_cb yerine
#                   dialogShown_cb'de ekleniyor. Satır ekleme iki yolla deneniyor.
# v1.5 2026-12-22   Sağlamlık:
#                   - Tablo hücreleri artık "ENTITY 218 ..." numarası tahminiyle
#                     değil, oluşturulan tablonun satır/sütun numarasıyla bulunuyor
#                     (ufs.Tabnot). Çizimde başka tablolar olsa da doğru hücre.
#                   - Tüm işlem tek undo noktasına bağlı; hata olursa numaralar
#                     ve tablo otomatik geri alınıyor, tek hata mesajı çıkıyor.
#                   - point_note hatayı yutmuyor, üste iletiyor.
# v1.6 2026-12-23   Dosya adları: tube_c.py / tube_c.dlx (eski: Deep_test_short).
#                   Nokta bazında hücre biçimi (3 yeni String bloğu):
#                   - refPoints  : referans noktalar  → (160,03)
#                   - plainPoints: toleranssız noktalar → 160,03
#                   - tolOverrides: özel tolerans → "11=0,5" → 160,03 ± 0,50
#                   - Diğer tüm noktalar genel toleransla → 160,03 ± 1,50
#                   Listeye "Tip" sütunu eklendi.
#                   noteView (String): numaraların konacağı view adı (boş = ilk
#                   view). Listing penceresi kullanılan view'u ve ölçeğini,
#                   sheet'teki tüm view adlarını yazar.
# v1.6.1 2026-12-23 Teşhis: listing penceresine her noktanın mutlak koordinatı
#                   ve sheet'te hesaplanan yeri yazılıyor (numara birikme sorunu).
# v1.6.2 2026-12-23 Numara birikme sorunu çözüldü: MapModelToDrawing sonucu
#                   inç olarak dönüyordu (160 mm → 6,30). Birim otomatik
#                   ölçülüp gerekirse x25,4 ile mm'ye çevriliyor.
# v1.7 2026-12-23   Nokta notları "P1, P2..." yazıyor, yazı yüksekliği 10 → 5 mm
#                   (NOTE_TEXT_SIZE). Tablonun başlık satırı tüm sütunlar boyunca
#                   birleştiriliyor (merge). Teşhis satırları kaldırıldı.
# v1.8 2026-12-23   R sütunu elle giriliyor (yeni String bloğu: radiusValues):
#                   "4-9=50,8±1,5; 12=38; 14=(25)". Listelenmeyen noktalar "-".
#                   Tolerans yazılmazsa genel tolerans, ±0 → toleranssız,
#                   parantez → referans. Listede ve listing'de R görünüyor.
#                   (Otomatik radius hesabı kullanılmıyor.)
# v1.9 2026-12-23   Tablo hücrelerine Fit Methods uygulanıyor (journal'dan):
#                   AutoSizeRow + AutoSizeText → yazı alt satıra kaymadan
#                   hücreye sığar. TABLE_FIT_METHODS ile değiştirilebilir.
# v1.9.1 2026-12-23 Fit Methods ayrıca tablo yazıldıktan sonra her hücreye
#                   journal'daki yöntemle (CreateTableEditSettingsBuilder)
#                   uygulanıyor; ayar kesin oturuyor.
# v1.9.2 2026-12-23 Dialog'daki sürüm etiketi bir önceki sürümü gösteriyordu
#                   (NX "Retain Value" eski değeri geri yüklüyordu). Etiket artık
#                   dialogShown_cb'de de yazılıyor; DLX'te string0 için
#                   Retain Value kapatıldı.
# v1.9.3 2026-12-23 Tablo başlığı: "KOORDINAT TABLOSU / Coordinate Table"
#                   (eski: "... TEMEL ÖLÇÜ / ... Basic Dimensions"). TABLE_TITLE.
# v1.9.4 2026-12-23 Nokta notlarının leader ucu ok yerine dolu nokta (dot).
#                   NOTE_ARROWHEAD ile değiştirilebilir.
# v1.10 2026-12-23  Yeni kullanıcı için bilgilendirme:
#                   - DLX: tüm alanlara açıklama (tooltip), seçim bloğuna ve
#                     dialog'a durum satırı mesajı (cue), "Toleranssız Noktalar"
#                     varsayılanı 1.
#                   - Listing penceresinin sonunda ÖZET bölümü (nokta sayısı,
#                     sıralama, numaralar, tablo, tolerans/referans/radius).
# v1.10.1 2026-12-23 Tablodaki X, Y, Z sütun başlıklarından tolerans kaldırıldı
#                   (eski: "X ±1,50" → yeni: "X"). Tolerans hücrelerde yazmaya devam ediyor.
# v1.11 2026-12-23  Nokta listesi:
#                   - Satıra tıklayınca nokta ekranda vurgulanır (çoklu seçim de).
#                   - Sağ tık menüsü: Yukarı taşı, Aşağı taşı, Buradan başlat,
#                     Listeden çıkar, Sırayı sıfırla. Elle yapılan sıra tablo ve
#                     numaralarda da kullanılır.
#                   Numara çakışması: her numara için noktanın çevresinde 8 yön
#                   denenir, başka numaralara ve noktalara binmeyen yer seçilir.
#                   Leader, yazının noktaya bakan tarafından çıkar.
# v1.11.1 2026-12-23 Teşhis: liste olaylarının (tıklama, sağ tık) bağlanıp
#                   bağlanmadığı ve çağrılıp çağrılmadığı listing penceresine
#                   yazılıyor (v1.11'de vurgulama/menü çalışmadı, hata da yoktu).
# v1.11.2 2026-12-23 GetUnloadOption eklendi (Immediately): NX eski kodu hafızada
#                   tutup yeni dosya yerine onu çalıştırıyordu. Artık her
#                   çalıştırmada dosyanın güncel hali kullanılır.
# v1.11.3 2026-12-23 Sağ tık menüsü gösterilmeden kapanıyordu (menu.Dispose
#                   kaldırıldı). Yedek yol: DLX'e eklenirse btnUp, btnDown,
#                   btnStart, btnRemove, btnReset düğmeleri listede seçili
#                   satıra aynı işlemleri uygular.
# v1.11.4 2026-12-23 Sağ tık menüsü ve Yukarı/Aşağı taşıma NX'te test edildi,
#                   çalışıyor. Liste sütun başlıklarına tıklayınca yapılan
#                   sıralama kapatıldı (liste hep P1, P2... sırasında kalır).
# v1.12 2026-12-23  Listeden tıklanan nokta, nokta seçme adımı açıkken de ayırt
#                   edilir: diğer noktaların ekran vurgusu kaldırılır (seçim
#                   listesine dokunulmaz). [liste] teşhis satırları kaldırıldı
#                   (sadece hata mesajları kaldı). DLX: liste başlığı
#                   "Seçilen Noktalar (sağ tık: sırayı düzenle)".
#                   NX'te test edildi, düzgün çalışıyor.
# v1.13 2026-12-23  Kod düzeni (Faz 2 ve Faz 3 hazırlığı). Davranış aynı.
#                   Kod üç katmana ayrıldı: KAYNAK → NOKTA LİSTESİ → ÇIKTI.
#                   - build_rows_from_points: seçilen pointlerden nokta listesi
#                   - create_outputs: listing, numaralar, tablo, özet
#                   - write_point_listing / place_point_notes /
#                     create_coordinate_table: her çıktı ayrı fonksiyon
#                   - İki kez tekrarlanan döngüler ve kullanılmayan eski
#                     hesaplar kaldırıldı; önizleme listesi de aynı nokta
#                     listesini kullanıyor.
#                   - R sütunu otomatik değeri de destekliyor (Faz 2 için);
#                     elle girilen değer her zaman önceliklidir.
# v1.14 2026-12-24  FAZ 2 (1. adım): Tube path eğrilerinden tablo.
#                   - Yeni seçim alanı pathCurves (DLX): doğru ve yaylar.
#                   - Eğriler uç uca zincirlenir; kopukluk, dallanma, spline,
#                     kısa eğri, teğet olmayan yay kural numarasıyla (M2–M7)
#                     bildirilir.
#                   - Her yay için köşe noktası (teğetlerin kesişimi) ve R
#                     otomatik; uçlar P1 ve son nokta. P1 = CSYS orijinine
#                     yakın uç (N1).
#                   - Listing'e zincir raporu yazılır. Eğri seçilmemişse
#                     Faz 1 aynen çalışır. FIT_ noktaları v1.15'te.
#                   DLX: "Noktaları Seç" artık zorunlu değil (Faz 2'de nokta
#                   seçmeden OK/Apply açık olsun); hiçbir şey seçilmezse uyarı.
# v1.14.1 2026-12-24 pathCurves alanı Section Builder bloğu da olabilir
#                   (Curve Rule: Tangent Curves ile tek tıkla tüm path).
#                   Seçim Section olarak gelirse eğrileri çıkarılır; aynı eğri
#                   iki kez sayılmaz.
# v1.14.2 2026-12-24 Teşhis: Section Builder'da eğriler okunamıyordu ("Nokta veya
#                   path eğrisi seçin" hatası). Seçim üç farklı yolla okunmaya
#                   çalışılıyor; blok türü, okunan eğri sayısı ve türleri
#                   listing'e [path] satırlarıyla yazılıyor.
# v1.15 2026-12-24  FAZ 2 (2. adım): Fitting noktaları aynı tabloda.
#                   - Faz 2'de "Noktaları Seç" alanındaki noktalar fitting
#                     (flanş yüzü) noktası sayılır, merkez hattına iz düşürülüp
#                     tüp boyunca doğru sıraya yerleştirilir (path uzantısı dahil).
#                   - Merkez hattına 0,01 mm'den uzaksa uyarı, 1 mm'den uzaksa
#                     hata (F2). Path ucuyla çakışan nokta bir kez yazılır.
#                   - Dışında fitting noktası olan path ucu (fitting'in boruya
#                     kaynaklandığı yer) otomatik REFERANS. Dialog alanları
#                     (Referans/Toleranssız/Özel Tolerans) her zaman önceliklidir.
#                   - P1 = CSYS orijinine yakın uç (fitting noktaları dahil).
#                   NX'te test edildi: 11 satır elle hazırlanan tabloyla aynı.
# v1.15.1 2026-12-24 Faz 2'de listeden tıklanan satır ekranda gösterilir:
#                   köşe → o bükümün yayı, path ucu → ilk/son doğru, fitting →
#                   seçilen point. Modele point eklenmez. Özette Faz 2 için
#                   sıralama "path boyunca" yazılır.
# v1.16 2026-12-24  Excel'e aktarma (yeni toggle: excelToggle).
#                   - Ek kütüphane gerektirmeyen .xlsx: Nokta, nokta türü, biçim,
#                     X/Y/Z (sayı), tolerans, R, R toleransı ve tablodaki metinler.
#                   - Dosya: <part adı>_koordinat_<tarih_saat>.xlsx; part'ın
#                     klasörüne, yazılamıyorsa (Teamcenter) Belgeler\tube_c'ye.
#                   - Yol listing'e ve özete yazılır. Excel yazılamazsa tablo
#                     yine oluşur, sadece uyarı verilir.
# v1.16.1 2026-12-24 Listing'deki koordinat listesi sütunları TAB ile ayrılıyor
#                   (LISTING_SEPARATOR): kopyala-yapıştır ile Excel'de her değer
#                   ayrı hücreye düşer. Nokta sütunu "P1, P2..." yazıyor.
# v1.17 2026-12-24  Excel doğrudan açılıyor, otomatik kaydedilmiyor:
#                   - Dosya Windows'un geçici klasörüne (%TEMP%\tube_c) yazılıp
#                     Excel'de açılır; saklamak için Excel'den Farklı Kaydet.
#                   - Yeni düğme excelButton ("Excel'de Aç"): Apply'a basmadan,
#                     tablo oluşturmadan listedeki değerlerle Excel'i açar.
#                   - excelToggle artık Apply'da Excel'i açar (kaydetmez).
# v1.17.1 2026-12-24 Excel sadece "Excel'de Aç" düğmesiyle açılır; excelToggle
#                   kodu kaldırıldı (DLX'e eklenmedi).
# v1.18 2026-12-24  "Noktaları Seç" alanının seçim filtresi dialog açılırken
#                   koddan Point yapılır (DLX'te bu ayar görünmüyordu).
#                   Ayarlanamazsa listing'e [filtre] uyarısı yazılır.
#                   Excel'de Aç ve Point filtresi NX'te test edildi, çalışıyor.
# v1.18.1 2026-12-24 [path] teşhis satırları kaldırıldı (Section Builder okuma
#                   NX'te doğrulandı). Hata mesajları yerinde duruyor.
#                   Önizleme uyarısı (seçim yarımken M3/M4) aynı mesaj için
#                   bir kez yazılır.
#                   Kullanılmayan calculate_radius_from_tangent_lines (Faz 2 R'yi
#                   yaydan okuyor) ve teşhis değişkenleri kaldırıldı.
# v1.19 2026-12-24  FAZ 3: Tube gövdesine tıklayarak tablo.
#                   - Yeni seçim alanı tubeBody (DLX'e eklenir; sadece gövde).
#                   - Gövde → Tube feature → path eğrileri (gizli olsalar da).
#                     Path 3 yolla aranır: TubeBuilder.PathSection,
#                     feature.GetSections, üst feature'lar (sketch).
#                   - Assembly'de: eğrilerin occurrence'ı kullanılır, yoksa
#                     component konumuyla assembly koordinatlarına çevrilir.
#                   - Sonrası Faz 2 ile aynı (zincir, köşe, R, fitting, tablo).
#                   - Öncelik: Faz 3 (gövde) > Faz 2 (eğriler) > Faz 1 (noktalar).
#                   - Teşhis: listing'e [faz3] satırları yazılır.
# v1.19.1 2026-12-24 Hem gövde hem path eğrileri seçiliyse listing'de açık bir
#                   UYARI: gövde kullanıldı, path eğrileri yok sayıldı.
# v1.19.2 2026-12-24 Faz 3 M1 hatası (Tube feature bulunamadı) için: component
#                   part'ı kısmen yüklüyse tam yüklenir; feature adından
#                   tanınmazsa TubeBuilder ile açılabilen feature Tube sayılır;
#                   hata mesajına [faz3] teşhis bilgisi eklenir.
#                   NX'te test edildi: önizleme listesi Faz 2 ile aynı (11 nokta).
# v1.19.3 2026-12-24 Faz 3'te tüp part'ı her liste yenilemesinde değil, gövde
#                   seçildiğinde bir kez okunur. (NX'in "Expression Conversions"
#                   mesajı her gövde seçiminde yine çıkabilir; hata değildir.)
# v1.20 2026-12-24  Faz 3 NX'te Apply ile test edildi (v1.19.2): 11 nokta, R'ler
#                   ve referanslar Faz 2 ile aynı.
#                   - [faz3] teşhis satırları normal çıktıdan kaldırıldı; hata
#                     olursa mesajın içinde yine yazılır.
#                   - Özette otomatik R'ler görünür: "P3-P9 (otomatik)"
#                     (eskiden "yok" yazıyordu).
#                   - Kullanım kılavuzu Faz 1, 2 ve 3'e göre güncellendi.
# v1.21 2026-12-24  Hatalı girişlerde uyarı (DLX değişmedi):
#                   - Tabloda olmayan nokta numarası (11 noktada "15") Apply ve
#                     Excel'de hata verir; ters aralık ("9-3") kabul edilmez.
#                   - Negatif tolerans kabul edilmez.
#                   - Özel Tolerans'ta boşluklu yazım çalışır ("11 = 0,5").
#                   - Tüp part'ının birimi (inç/mm) çizimden farklıysa eğri ölçüsü
#                     gövdenin uçlarıyla karşılaştırılır, gerekirse çevrilir.
#                   - Çıktı sırasında hata olursa NX'e hata kodu döner (OK'te
#                     dialog kapanmasın diye).
#                   - P1, CSYS orijininde değilse listing'de UYARI.
#                   - 180° ve üstü bükümde hata (köşe noktası tanımsız).
#                   - Excel dosya adı her seferinde farklı (saniye + sıra no).
# v1.22 2026-12-24  Kullanıcının gördüğü bütün metinler İngilizce: mesajlar, Listing,
#                   önizleme listesi, sağ tık menüsü ve Excel. Alan adları
#                   İngilizce DLX etiketleriyle aynı (blok ID'leri değişmedi).
#                   Kod açıklamaları ve revizyon notları Türkçe kaldı.
#                   Çizimdeki tablo başlıkları değişmedi (Türkçe / İngilizce).
# v1.23 2026-12-24  Elle yazılan alanlarda özel kodlar (DLX değişmedi):
#                   - ALL, FIRST, LAST; Faz 2 ve 3'te FIT, END (path ucu),
#                     CORNER; hariç tutmak için "!" (ör. "ALL !1").
#                   - Aralıkta da kullanılır: "3-LAST".
#                   - Radius: "ALL=REF" otomatik R'yi parantez içine alır,
#                     "ALL=±1" sadece toleransını değiştirir.
#                   - Aynı alanda numara, koddan önceliklidir (yazım sırası fark etmez).
#                   - Reference alanında "!END" otomatik referansı kapatır.
#                   - Özette her nokta sadece geçerli olan biçimde görünür;
#                     iki alana birden yazılmışsa not düşülür.
# v1.24 2026-12-25  Çatallı fitting (iki hat birleşip tüpe giriyor): eksende
#                   olmayan port noktaları F2 hatası vermez (NX'te görülen hata:
#                   "off the centerline by 37,50 mm").
#                   - Tüpün noktaya en yakın yeri path ucuysa port kabul edilir;
#                     başta ve sonda, birden fazla port olabilir.
#                   - Sıra: CSYS orijinindeki nokta P1, sonra diğer portlar,
#                     sonra path ucu. Sonda: path ucu, yakın port, uzak port.
#                   - Listing'de "Fitting port" satırı, Excel'de ayrı tür adı.
#                   - Tüpün yan tarafındaki noktalar yine F2 hatası verir.
# v1.25 2026-12-25  Faz 3'te listeden satır seçince nokta ekranda görünür. (Path
#                   eğrileri tüp part'ının içinde ve gizli olduğu için onların
#                   vurgusu görünmüyordu.) İki yol birlikte kullanılır:
#                   - Gövdenin büküm yüzeyi / uç kenarı vurgulanır.
#                   - Noktaya geçici daire, büküme geçici yay çizilir. Resme
#                     kaydedilmez; başka satır seçince veya F5 ile silinir.
#                   NX'te test edildi (vurgu ve çatallı fitting).
# v1.26 2026-12-25  Faz 3 kapanış geliştirmeleri (DLX değişmedi):
#                   - Gövdede birden fazla Tube varsa CSYS'ye ve seçilen noktalara
#                     en yakın olan kullanılır, UYARI yazılır (eskiden ilki
#                     sessizce kullanılıyordu).
#                   - Tüp ucu kontrolü: gövdenin ucu path ucundan farklıysa
#                     (kesilmiş/uzatılmış) UYARI.
#                   - TUBE INFO: çap, et kalınlığı, büküm açıları, düz boylar,
#                     açınım boyu. Listing ve Excel'de; çizimdeki tablo aynı.
#                   - Listenin en sağında Type sütunu (Port, Fitting, Path end,
#                     Corner). Tolerans sütununun adı "Tol." oldu.
#                   - Faz 2/3'te aynı uçtaki fitting/port noktaları sağ tıkla
#                     yer değiştirir; bükümlerin sırası kilitli.
# v1.27 2026-12-25  Noktanın neye bağlı olduğu listeden seçilir (DLX değişmedi):
#                   - Fitting/port satırına sağ tık: tüp başı, tüp sonu, tüpün
#                     yanı (boss/kol) veya otomatik.
#                   - Yeri otomatik bulunamayan nokta artık listeyi boşaltmaz:
#                     Type sütununda "?" görünür. Bağlantısı seçilmeden Apply
#                     ve Excel çalışmaz (F2).
#                   - Tüpün yanındaki noktalar path boyunca yerine göre sıralanır
#                     (Type: On tube).
#                   - Gövde veya path değişince seçilen bağlantılar silinir.
# v1.28 2026-12-25  TUBE INFO: dış çap, iç çap ve et kalınlığının yanında inç
#                   karşılığı parantez içinde: 25,40 (1,000 in). Excel'de yan
#                   hücrede; mm değeri sayı olarak kalır.
# v1.29 2026-12-25  Tablonun altına koordinat notu (tabloyla birlikte her zaman):
#                   - P1 ile son nokta arası en kısa mesafe.
#                   - Koordinat düzlemi tanımları. Düzlem adları ve noktalar
#                     tablodaki koordinatlardan bulunur (elle kopyalanan notta
#                     XY yerine XZ yazıyordu).
#                   - Metin 5 mm, P numaraları 1,5 ölçek.
#                   - Uygun üç nokta yoksa tanım yazılmaz, Listing'de UYARI.
#                   NX'te test edildi.
# v1.30 2026-12-25  Sekmeli dialog (DLX'te tabControl, tabTable, tabSheet):
#                   - Apply/OK yalnızca açık olan sekmenin işini yapar.
#                   - "Sheet and Views" sekmesi henüz boş: mesaj verir, hiçbir
#                     şey oluşturmaz.
#                   - DLX'te tabControl yoksa program eskisi gibi çalışır.
#                   NX'te test edildi.
# v1.31 2026-12-25  Fitting gövdesinden port bulma (DLX'e fittingBodies eklenir):
#                   - Fitting/flanş gövdesi seçilir; port = akış ekseninin en
#                     dıştaki düz yüzü kestiği nokta. Kaynak yüzü tüpün ucudur.
#                   - Cıvata delikleri ve köşe yuvarlatmaları elenir.
#                   - Yanlış gelen nokta sağ tıkla çıkarılır (Remove from list);
#                     elle nokta seçmek aynen çalışır, aynı yerdeyse bir kez yazılır.
#                   - Port bulunamazsa veya fitting tüp ucuna değmiyorsa UYARI.
# v1.32 2026-12-26  Fitting kenarları okunamıyordu (NX'te görülen mesaj: "no
#                   circular edge found (7 edges could not be read)").
#                   - Python'da fonksiyon ufs.ModlGeneral.AskCurveProps; kod
#                     ufs.Modl'de arıyordu.
#                   - Olmazsa ufs.Eval.AskArc ile okunur.
#                   - NX kenarı part koordinatında veya başka birimde verirse
#                     kenarın köşesiyle karşılaştırılıp düzeltilir.
#                   - Okunamazsa mesajda NX'in verdiği sebep yazar.
# v1.33 2026-12-26  Otomatik CSYS ve tabloda sıfır gösterimi:
#                   - Specify CSYS boşsa CSYS hesaplanır (Modeling'e geçmek, datum
#                     plane ve WCS gerekmez): orijin P1, +X P1'den ilk büküme (tüpe
#                     doğru), XY düzlemi P1 ve ilk iki büküm noktası, Z buna dik.
#                   - P1 tarafı: ilk seçilen nokta/fitting. Listede sağ tıkla P1
#                     değiştirilir veya Z ters çevrilir.
#                   - Eksenler ekranda geçici X, Y, Z çizgileriyle gösterilir.
#                   - CSYS elle seçilirse eskisi gibi o kullanılır.
#                   - coord_system0 isteğe bağlı oldu (StepStatus = Optional);
#                     dialog Tube Body alanı etkin açılır.
#                   - P1 hücrelerinde "0,00" yerine "-" görünüyordu: NX tablo ayarı
#                     (Zero Display = Dash). Hücreler Zero olarak ayarlanır.
# v1.34 2026-12-26  Boş CSYS alanı ve X, Y, Z okları:
#                   - CSYS seçilmeyince tablo absolute koordinatlarla geliyordu:
#                     NX, boş alandan da bir CSYS (absolute) veriyor, araç bunu
#                     "seçildi" sanıyordu. Artık boş sayılır, CSYS hesaplanır.
#                   - Absolute CSYS veya WCS elle seçilirse sadece P1 orijinindeyse
#                     kullanılır. Yine de kullanmak için listede sağ tık:
#                     "CSYS: use the selected CSYS".
#                   - Seçili CSYS'den otomatiğe dönmek için sağ tık:
#                     "CSYS: calculate automatically".
#                   - Otomatik CSYS, tabloyla birlikte part'a TABLE_CSYS adıyla
#                     kaydedilir (WCS > Save gibi). Görünümlerde X, Y, Z okları çıkar.
#                     Aynısı varsa yenisi eklenmez. CSYS elle seçildiyse eklenmez.
# v1.35 2026-12-27  Otomatik resim (ikinci sekme, tek Apply):
#                   - Tablo + not (sol üst), boru görünümü, P numaraları ve X, Y, Z
#                     okları birlikte oluşturulur. İlk sekme elle çalışmak için aynen
#                     duruyor; tolerans alanları iki sekmede de geçerli.
#                   - Görünüm CSYS'ye göre yönlenir: Z bize bakar, X sağa (boru
#                     doğrultusu), Y yukarı. Yön oluştuktan sonra ölçülerek kontrol edilir.
#                   - Ölçek sheet'in ölçeğidir. Görünüm tabloya değmeyecek yere konur;
#                     sığmazsa Listing'e hangi sheet boyunun yeteceği yazılır.
#                   - Sheet'te hiç görünüm yoksa tüp seçilebilsin diye model gösterilir,
#                     Apply'da ve kapanışta sheet'e dönülür.
# v1.36 2026-12-27  Otomatik resim (ikinci sekme):
#                   - Hiç seçim yapılmadıysa tüp ve iki ucuna kaynaklı fittingler part'ta
#                     aranıp bulunur. Birden fazla aday varsa durur, seçim ister.
#                   - P numaraları borunun, okların, tablonun ve birbirinin dışına konur.
#                   - Görünüm çerçevesi genişletilir: Y ve Z harfleri kesiliyordu.
# v1.37 2026-12-27  P1 hangi uçta: elle seçim yoksa, tüpün ucundan ilk büküme kadar olan
#                   düz kısmı UZUN olan uç P1 olur (eskiden yolun ilk çizilen ucuydu).
#                   - İki uzunluk da Listing'e yazılır. Eşitse yolun ilk çizilen ucu.
#                   - Öncelik: sağ tık "use this point as P1" > ilk seçilen nokta/fitting
#                     > uzun olan uç. CSYS elle seçildiyse P1 yine onun orijinidir.
# v1.38 2026-12-28  P noktaları model üzerinde (DLX'e isteğe bağlı modelPoints toggle'ı):
#                   - Toggle açıkken her P noktasına part'ta gerçek Point oluşturulur.
#                     Adları TABLE_P1, TABLE_P2... İki sekmede de çalışır.
#                   - Aynı yerde aynı adlı nokta varsa yenisi eklenmez; başka yerde
#                     kalmış eski TABLE_P noktaları varsa UYARI (silinmez).
#                   - DLX'te toggle yoksa hiçbir şey değişmez.
# v1.39 2026-12-28  P noktaları her zaman modele eklenir (modelPoints toggle'ı kaldırıldı):
#                   - P1, P2... numaraları bu noktalara bağlanır (leader'ın ucu Point
#                     nesnesidir). Bağlanamayan numara eskisi gibi konumla atılır, UYARI.
#                   Seçimsiz çalışmada fitting bulunamayıp tüpün ucu P1 oluyordu:
#                   - Bir uçta fitting çıkmazsa part'lar tam yüklenip yeniden bakılır
#                     (kısmen yüklü part'ta kenarlar okunamaz, eskiden sessizce atlanıyordu).
#                   - Tek aday kaynak boşluğundan (1 mm) biraz uzaktaysa UYARI ile kullanılır.
#                   - Yine bulunamazsa yakındaki parçalar ve sebepleri Listing'e yazılır.
# v1.40 2026-12-28  Otomatik eklenen görünümün ayarları:
#                   - Program çalışırken oluşan datum plane/axis'ler 61. layer'a alınır,
#                     61. layer bu görünümde gizlenir (diğer görünümler ve model aynı).
#                     X, Y, Z okları ve P noktaları 61'de olmadığı için görünür kalır.
#                   - Smooth Edges: açık, düz çizgi, 0,25 mm; Show End Gaps ve Override
#                     Angle Tolerance kapalı. Renk NX'in varsayılanı.
#                   - Ayarlanamayan olursa resim yine oluşur, Listing'de UYARI.
# v1.41 2026-12-28  Drawing part'ında önceden duran datum plane/axis'ler de 61. layer'a
#                   alınır (ikinci sekme). Eskiden yalnız yeni oluşanlar taşınıyordu,
#                   part'taki datum plane görünümde kalıyordu (NX'te görüldü).
#                   - Taşınanların adı ve eski layer'ı Listing'e yazılır.
# v1.42 2026-12-28  Layer'lar ayrıldı (iki sekmede de):
#                   - P noktaları 61, datum plane/axis 71 (eskiden 61), TABLE_CSYS 81.
#                   - Part'ta önceden varsa onlar da bu layer'lara taşınır.
#                   - Görünümde 61 ve 81 görünür, 71 gizli. 61 veya 81 part'ta
#                     kapalıysa görünür yapılır (yoksa nokta ve oklar çıkmaz).
# v1.43 2026-12-28  "Sheet and Views" sekmesinde sheet bilgisi (salt okunur):
#                   - DLX'e sheetName, sheetSize, sheetScale (String) eklendi.
#                   - Size, sheet'in dış ölçüsünden bulunur: D, E, J1, J2, J3
#                     (SHEET_SIZES). Listede yoksa "not a standard size".
#                   - Açılışta ve her Apply'dan sonra yenilenir, Listing'e de yazılır.
#                   - read_sheet: antet ve not yerleri de bu bilgiden bulunacak.
# v1.44 2026-12-29  Resimdeki tabloları okuma: ikinci sekmede "Read Tables" düğmesi
#                   (DLX: readTables).
#                   - READ_TABLES'taki tablolar adına göre bulunur; adı yoksa ilk
#                     iki satırında bu yazı olan tabloya bakılır. Hücreler, sol üst köşe
#                     ve ölçü Listing'e yazılır. Hiçbir şey değiştirilmez.
#                   - Resimdeki diğer tablolar da kısaca listelenir.
#                   - Sheet satırı kısaldı: "SHT01 (1/1)" (kutuya sığmıyordu).
# v1.45 2026-12-29  Otomatik 3D Centerline (ikinci sekme, eklenen görünümde):
#                   - Her düz kısma bir çizgi. Uzatma, iki uçtaki P noktasını
#                     CENTERLINE_PAST kadar geçecek şekilde hesaplanır; komşu çizgiler
#                     P noktalarında kesişir. Düz fittingin ekseni de bu çizginin içinde.
#                   - Dirsek ağzı gibi başka eksenlere ayrı çizgi. Cıvata delikleri hariç.
#                   - Çizgi ayarları kullanıcının NX journal'ından (CENTERLINE).
#                   - Atılamazsa resim yine oluşur, Listing'de UYARI.
# v1.46 2026-12-29  Merkez çizgisinin iki ucu ayrı uzatılıyor (Set Extension Individually):
#                   her uç kendi P noktasını CENTERLINE_PAST kadar geçer.
#                   - NX'te C1'in hangi uç olduğu yüzeye göre değişebilir. Çizgi atılınca
#                     uçları ölçülür, ters geldiyse C1 ve C2 değiştirilip yeniden atılır.
#                   - Ölçülemezse iki uçta uzun olan uzatma kullanılır (v1.45), UYARI.
# v1.47 2026-12-29  - Bükümlere de merkez çizgisi (yay), uzatmasız. CENTERLINE_BENDS = False
#                     yapılırsa atılmaz.
#                   - Read Tables her dolu hücreyi adresiyle yazar: "R3C2 = ...".
#                     Resimde kullanılacak hücreler bu adresle ve başlığıyla seçilecek.
#                   - Otomatik resimde tablo ve not görünümün hemen yanında (AUTO_NEAR):
#                     sağında. Yan yana sığmazsa eskisi gibi sol üstte.
# v1.48 2026-12-29  Tablo altı notun uzun satırları kullanıcının düzeltmesine göre ikiye
#                   bölündü (kenara taşıyordu). Metin aynı, yalnız satır sonları değişti.
# v1.49 2026-12-29  Tüpe dik/açılı ağızlı fittingler (kullanıcının çizimi: üstü kapalı, yandan
#                   iki ağız) için port bulma genişledi:
#                   - Tüpe paralel olmayan ağızda alt sınır tüp iç çapının 0,6'sı yerine
#                     0,3'ü (SIDE_RATIO). Tüpe paralel deliklerde 0,6 aynen kaldı.
#                   - Ucu düz halka olmayan ağız (konik, yuvarlak, pahlı) en dıştaki
#                     daireden bulunur, UYARI yazılır.
#                   - Kendi halka yüzü olan ağız, yanındaki daha büyük ağız yüzünden elenmez.
#                   - Port sayılmayan eksenler sebebiyle Listing'e yazılır.
# v1.50 2026-12-30  Kaynaklı takım tablosu (ikinci sekme, hiçbir şey seçilmeden Apply):
#                   - Birden fazla tüp varsa ve ara fittinglerle uç uca bağlılarsa bütün
#                     hat tek tabloda, tek koordinat düzleminde (find_weld_line,
#                     build_weld_rows). Tek tüp seçilirse eskisi gibi o tüpün tablosu.
#                   - Noktalar hat boyunca: uç fittingin ağzı, tüp uçları, bükümler, ara
#                     kaynak uçları (referans). P1 kuralı hattın iki ucuna uygulanır.
#                   - Dallanma (T), kapalı hat veya bağlı olmayan tüp varsa durur, yazar.
#                   - TUBE INFO ve merkez çizgileri her tüp için ayrı. Excel düğmesi (ilk
#                     sekme) şimdilik yalnız seçili tek tüp için.
# v1.51 2026-12-30  Kullanıcı Absolute CSYS veya WCS seçtiyse ve P1 onun orijininde değilse
#                   Apply'da sorulur: "Use the selected CSYS?" Yes: tablo ona göre, No:
#                   otomatik. Eskiden sessizce otomatiğe dönülüyordu (yalnız sağ tıkla
#                   zorlanabiliyordu, ikinci sekmede yolu yoktu). Hiç dokunulmadıysa sorulmaz.
# v1.52 2026-12-30  Kaynaklı takımda ara fittingin (T vb.) açıktaki ağızları da tabloya girer:
#                   iki kaynak ucunun arasına, kendi P numarasıyla. Ağız eksenine merkez
#                   çizgisi atılır. Bulunamayan ağzın sebebi Listing'e yazılır.
# v1.53 2026-12-30  Dialog model ekranındayken açıldıysa (CSYS'yi modelde seçmek için) Apply
#                   "No drawing sheet is open" deyip duruyordu. Artık sheet'i program açar:
#                   part'ta tek sheet varsa onu, birden fazlaysa görünümü olmayan tek sheet'i
#                   (pick_sheet). Kararsızsa sheet adlarını yazıp durur.
#                   - P1 tüp ekseninde değilse (dirsek, yandan ağızlı fitting) otomatik CSYS
#                     eğik çıkıyordu (X, P1'den ilk büküme). Artık orijin yine P1, ama yönler
#                     tüpün ucundan hesaplanır: X tüpün ilk düz kısmına paralel.
# v1.54 2026-12-30  Süre ölçümü: Listing'in sonunda "Time" satırı, Apply'daki her adım kaç
#                   saniye sürdü (lap). Yavaş kısmı bulmak için.
#                   Hızlandırma (sonuç aynı kalmalı):
#                   - Tablo, P numaraları ve merkez çizgileri yazılırken ekran çizilmez, sonunda
#                     bir kez yenilenir (quiet; UF Disp.SetDisplay). Sorun olursa QUIET_DISPLAY = False.
#                   - Fitting ararken tüp uçlarından uzak gövdelerin kenarları okunmaz (is_far).
#                   - Part'lar bir Apply içinde ikinci kez boşuna taranmaz.
# v1.55 2026-12-30  Apply çalışırken NX'in mesaj satırında (prompt ve status alanı) hangi adımda
#                   olduğu yazar: "tube_c is working, please wait - step 4 of 8: table" (say, say_end;
#                   UF Ui.SetPrompt / SetStatus). Bitince süre, hata olursa "stopped" yazılır.
# v1.56 2026-12-30  "Sheet and Views" sekmesine "P1 at the Other End" (DLX: otherEnd). Açıkken otomatik
#                   resimde P1 ve koordinat düzlemi, programın seçeceği ucun karşısındaki uca konur
#                   (tek boru ve kaynaklı takım). Dialog her açılışta kapalı gelir.
# v1.57 2026-12-30  Dallı (Y, T) kaynaklı takım. Hat bir ağaç olarak okunur (weld_tree): önce ortak
#                   boru, sonra uzun kol, sonra diğer kol; numaralar kesintisiz devam eder.
#                   - Kollar eşitse, ortak boru belli değilse veya birden fazla dallanma varsa
#                     program tahmin etmez: borular "Tube Body"de numara sırasıyla seçilir.
#                   - "Tube Body" çoklu seçim oldu (DLX). Birden fazla boru yalnız ikinci sekmede.
# v1.58 2026-12-30  Dallı hatta tablo altı not ve Listing, en kısa mesafeyi P1'den her dalın son
#                   noktasına ayrı ayrı yazar (line_ends).
# v1.59 2026-12-30  "P1 at the Other End" kaldırıldı, yerine "Next CSYS" düğmesi (DLX: nextCsys, csysOption).
#                   Olası koordinat düzlemleri modelde numaralı geçici oklarla gösterilir: her serbest uç
#                   için iki tane (Y ve Z ters). Her basışta sıradaki seçilir, Apply seçili olanı kullanır.
#                   Düğmeye basılmazsa düzlemi eskisi gibi program seçer.
# =====================================================================

import NXOpen.BlockStyler
import math
import os
import re
import sys
import time
import NXOpen
import NXOpen.Annotations
import NXOpen.Drawings
try:
    import NXOpen.Layer
    import NXOpen.Preferences
except ImportError:
    pass
import NXOpen.UF

# Sürüm (dialog'daki string0 alanında görünür)
VERSION = "v1.59"

# Noktalara atılan P1, P2... notlarının yazı yüksekliği (mm)
NOTE_TEXT_SIZE = 5.0

# Listing penceresindeki koordinat listesinin sütun ayırıcısı.
# "\t" (TAB): kopyalayıp Excel'e yapıştırınca her değer ayrı hücreye düşer.
# Listing penceresi TAB'ı boşluğa çevirirse ";" yapın ve Excel'de
# Veri > Metni Sütunlara Dönüştür > Sınırlandırılmış > Noktalı virgül kullanın.
LISTING_SEPARATOR = "\t"

# Nokta notlarındaki okun ucu: "FilledDot" (dolu nokta), "FilledArrow" (ok)
NOTE_ARROWHEAD = "FilledDot"

# Tablonun başlığı (\n = alt satır)
TABLE_TITLE = "KOORDINAT TABLOSU /\nCoordinate Table"

# Tablonun altındaki koordinat notu: yazı yüksekliği (mm), P numaralarının ölçeği,
# tabloyla not arasındaki boşluk (mm)
TABLE_NOTE_SIZE = 5.0
TABLE_NOTE_POINT_SCALE = 1.5
TABLE_NOTE_GAP = 10.0

# Notun metni. {first} {last} {a} {b}: nokta numaraları, {line}: eksen üzerindeki nokta,
# {dist}: mesafe, {p1} {p2} {p3}: düzlem adları (hepsini program doldurur)
TABLE_NOTE_DISTANCE = [
    "{first} NOKTASI VE {last} NOKTASI ARASI EN KISA MESAFE: /",
    "Minimum distance between point {first} and point {last}: ({dist} mm)"]
TABLE_NOTE_PLANES = [
    "KOORDİNAT DÜZLEMİ TANIMLARI / Coordinate Plane Definitions :",
    "",
    "1) {p1} KOORDİNAT DÜZLEMİ {first}, {a} VE {b} NOKTALARINDAN",
    "GEÇEN BİR DÜZLEMDİR.",
    "Coordinate plane {p1} is a plane passing through points {first}, {a} and {b}.",
    "",
    "2) {p2} KOORDİNAT DÜZLEMİ {first}-{line} DOĞRUSUNA DİK VE {first}",
    "NOKTASINDAN GEÇEN BİR DÜZLEMDİR.",
    "Coordinate plane {p2} is a plane perpendicular to line {first}-{line} and passing",
    "through point {first}.",
    "",
    "3) {p3} KOORDİNAT DÜZLEMİ {p1} VE {p2} KOORDİNAT DÜZLEMLERİNE",
    "DİK VE {first} NOKTASINDAN GEÇEN BİR DÜZLEMDİR.",
    "Coordinate plane {p3} is a plane perpendicular to planes {p1} and",
    "{p2} and passing through point {first}."]

# Tablo hücrelerinin sığdırma yöntemi (NX: Cell Settings > Fit Methods)
# Journal'da kaydedilen: AutoSizeRow + AutoSizeText
# Yazı boyu sabit kalsın, sütun genişlesin istersen: ["AutoSizeRow", "AutoSizeColumn"]
TABLE_FIT_METHODS = ["AutoSizeRow", "AutoSizeText"]

# Otomatik resim (ikinci sekme) yerleşimi, mm
AUTO_MARGIN = 35.0      # sheet kenarından boşluk (çerçeve payı netleşince değişecek)
AUTO_GAP = 25.0         # tablo ile görünüm arası
AUTO_NEAR = 10.0        # tablo, görünüm çerçevesinin bu kadar yanında durur
AUTO_BORDER = 35.0      # borunun çevresinde P numaraları için boşluk (görünüm çerçevesi)
POINT_LAYER = 61        # modeldeki P noktaları (TABLE_P1...); görünür
DATUM_LAYER = 71        # datum plane/axis'ler; eklenen görünümde gizlenir
CSYS_LAYER = 81         # TABLE_CSYS (X, Y, Z okları); görünür
SMOOTH_EDGE_WIDTH = "Three"     # Smooth Edges kalınlığı: One=0,13 Two=0,18 Three=0,25 Four=0,35 mm
# "Read Tables" düğmesinin okuduğu tablolar (NX'teki tablo adları)
READ_TABLES = ("DATUM TABLE", "ANTET TABLE 1", "ANTET TABLE 2", "LAST LETTER TABLE")
# 3D Centerline ayarları (kullanıcının NX'teki değerleri, mm)
CENTERLINE = {"Gap": 1.5, "Size": 3.0}
CENTERLINE_PAST = 10.0  # çizgi, uçtaki P noktasını bu kadar geçer (sheet üzerinde mm)
QUIET_DISPLAY = True    # yazarken ekran çizimini kapat (hız); False: eskisi gibi
CENTERLINE_BENDS = True   # bükümlere de merkez çizgisi
CENTERLINE_COLOR, CENTERLINE_WIDTH = "Pale Brown", "Three"
# Sheet dış ölçüleri, inç (genişlik, yükseklik)
SHEET_SIZES = (("D", 34, 22), ("E", 44, 34), ("J1", 66, 34), ("J2", 88, 34), ("J3", 99, 34))

# .dlx dosyasının adı (bu .py ile AYNI klasörde olmalı)
DLX_NAME = "tube_c.dlx"

def script_folder():
    # Bu .py dosyasının bulunduğu klasör
    try:
        return os.path.dirname(os.path.abspath(__file__))
    except NameError:
        return os.path.dirname(os.path.abspath(sys.argv[0]))

class FittingPort:
    # Fitting gövdesinden hesaplanan nokta. Elle seçilen NX noktası gibi kullanılır
    # (Coordinates, Tag, Highlight); part'a nokta eklenmez.
    def __init__(self, p, tag, body, side):
        self.Coordinates = NXOpen.Point3d(*p)
        self.Tag, self.body, self.side = tag, body, side

    def Highlight(self):
        self.body.Highlight()

    def Unhighlight(self):
        self.body.Unhighlight()


class CsysAxes:
    # Hesaplanan eksenler; NX'in CSYS yönü gibi kullanılır (orientation.Element.Xx, Xy ...)
    def __init__(self, x, y, z):
        self.Xx, self.Xy, self.Xz = x
        self.Yx, self.Yy, self.Yz = y
        self.Zx, self.Zy, self.Zz = z
        self.Element = self


class Deep_test:
    # static class members
    theSession = None
    theUI = None

    def __init__(self):
        try:
            self.theSession = NXOpen.Session.GetSession() #type: NXOpen.Session
            self.theUI = NXOpen.UI.GetUI()
            self.ufs = NXOpen.UF.UFSession.GetUFSession()
            self.theDlxFileName = os.path.join(script_folder(), DLX_NAME)
            if not os.path.isfile(self.theDlxFileName):
                raise Exception("DLX file not found:\n" + self.theDlxFileName +
                                "\nPut the .dlx file in the same folder as the .py file, or correct DLX_NAME.")
            self.theDialog = self.theUI.CreateDialog(self.theDlxFileName)
            self.theDialog.AddApplyHandler(self.apply_cb)
            self.theDialog.AddOkHandler(self.ok_cb)
            self.theDialog.AddUpdateHandler(self.update_cb)
            self.theDialog.AddInitializeHandler(self.initialize_cb)
            self.theDialog.AddDialogShownHandler(self.dialogShown_cb)
            self.workPart = self.theSession.Parts.Work

        except Exception as ex:

            raise ex

    def Show(self):
        try:
            self.theDialog.Show()
        except Exception as ex:
            # ---- Enter your exception handling code here -----
            self.theUI.NXMessageBox.Show("Block Styler", NXOpen.NXMessageBox.DialogType.Error, str(ex))

    def Dispose(self):
        try:
            self.clear_highlight()
        except Exception:
            pass
        if getattr(self, "_model_shown", False):        # açılışta kapatılan sheet'e dön
            try:
                self.show_sheet()
            except Exception:
                pass
        if self.theDialog != None:
            self.theDialog.Dispose()
            self.theDialog = None

    def initialize_cb(self):
        try:
            top = self.theDialog.TopBlock
            self.coord_system0 = top.FindBlock("coord_system0")
            # v1.33: CSYS isteğe bağlı (boş = otomatik). StepStatus sadece burada değiştirilebilir;
            # olmazsa OK/Apply gri kalır, o zaman DLX'te StepStatus = Optional yapılmalı.
            for name, value in (("StepStatusAsString", "Optional"),
                                ("LabelString", "Specify CSYS (empty = automatic)"),
                                ("BalloonTooltipText", self.CSYS_TOOLTIP)):
                try:
                    setattr(self.coord_system0, name, value)
                except Exception:
                    pass
            self.PointSelection = top.FindBlock("PointSelection")
            self.pathCurves = self.find_optional("pathCurves")   # Faz 2: Tube path eğrileri
            self.set_point_filter()   # "Noktaları Seç" sadece point seçsin
            self.tubeBody = self.find_optional("tubeBody")       # Faz 3: Tube gövdesi
            self.fittingBodies = self.find_optional("fittingBodies")   # v1.31: fitting gövdeleri
            self.set_body_filter()
            self.toggle0 = top.FindBlock("toggle0")          # Koordinat tablosu
            self.string0 = top.FindBlock("string0")          # Sürüm etiketi (salt okunur)
            # v1.4 ile eklenen bloklar (DLX'te yoksa None kalır, kod yine çalışır)
            self.noteToggle = self.find_optional("noteToggle")
            self.autoSortToggle = self.find_optional("autoSortToggle")
            self.pointList = self.find_optional("pointList")
            self.tablePoint = self.find_optional("tablePoint")
            self.tolerance = self.find_optional("tolerance")
            self.noteOffset = self.find_optional("noteOffset")
            self.refPoints = self.find_optional("refPoints")
            self.plainPoints = self.find_optional("plainPoints")
            self.tolOverrides = self.find_optional("tolOverrides")
            self.noteView = self.find_optional("noteView")
            self.radiusValues = self.find_optional("radiusValues")
            self.tabControl = self.find_optional("tabControl")     # v1.30: sekmeler
            self.sheetName = self.find_optional("sheetName")       # v1.43: sheet bilgisi (salt okunur)
            self.sheetSize = self.find_optional("sheetSize")
            self.sheetScale = self.find_optional("sheetScale")
            self.readTables = self.find_optional("readTables")     # v1.44: tablo okuma düğmesi
            self.nextCsys = self.find_optional("nextCsys")         # v1.59: olası düzlemler
            self.csysOption = self.find_optional("csysOption")
            self.excelButton = self.find_optional("excelButton")   # v1.17: anında Excel'de aç
            # Sıra düğmeleri (DLX'te varsa)
            self.btnUp = self.find_optional("btnUp")
            self.btnDown = self.find_optional("btnDown")
            self.btnStart = self.find_optional("btnStart")
            self.btnRemove = self.find_optional("btnRemove")
            self.btnReset = self.find_optional("btnReset")

            if self.string0 is not None:
                self.string0.Value = VERSION
            self.list_ready = False  # Tree List sütunları dialogShown_cb'de eklenir
        except Exception as ex:
            # ---- Enter your exception handling code here -----
            self.theUI.NXMessageBox.Show("Block Styler", NXOpen.NXMessageBox.DialogType.Error, str(ex))

    def dialogShown_cb(self):
        try:
            # Sürüm etiketi burada da yazılır: NX, "Retain Value" açık alanlara
            # bir önceki çalıştırmanın değerini initialize_cb'den SONRA geri yüklüyor
            if self.string0 is not None:
                self.string0.Value = VERSION
            self.clear_options()
            # Tree List ancak dialog göründükten sonra düzenlenebilir
            self.setup_point_list()
            self.refresh_point_list()
            self.show_sheet_info()           # model gösterilmeden önce: açık sheet burada okunur
            self.show_model_if_empty()
            # İlk tıklama tüpü seçsin; CSYS alanı etkin kalırsa tıklama yanlışlıkla CSYS seçer
            if getattr(self, "tubeBody", None) is not None:
                try:
                    self.tubeBody.Focus()
                except Exception:
                    pass
        except Exception as ex:
            # ---- Enter your exception handling code here -----
            self.theUI.NXMessageBox.Show("Block Styler", NXOpen.NXMessageBox.DialogType.Error, str(ex))

    # Sekme sırası (DLX'teki Tab Page sırasıyla aynı olmalı; ilk sayfa 0)
    TAB_TABLE, TAB_AUTO = 0, 1

    def active_tab(self):
        # Açık olan sekmenin numarası. Sekme yoksa veya okunamazsa tablo sekmesi.
        tab = getattr(self, "tabControl", None)
        if tab is None:
            return self.TAB_TABLE
        try:
            return int(tab.ActivePage)
        except Exception as first:
            try:
                return int(tab.GetProperties().GetInteger("ActivePage"))
            except Exception:
                self.log(f"[tab] WARNING: active tab could not be read, Coordinate Table is used: {first}")
                return self.TAB_TABLE

    def apply_cb(self):
        # Apply/OK: açık olan sekmenin işini yapar. Dönüş 0 = tamam, 1 = dialog açık kalsın
        page = self.active_tab()
        if page == self.TAB_TABLE:
            return self.apply_table()
        if page == self.TAB_AUTO:
            return self.apply_table(auto=True)
        self.theUI.NXMessageBox.Show("Tube Drawing", NXOpen.NXMessageBox.DialogType.Information,
                                     f"Tab number {page + 1} is not ready yet. Nothing was created.")
        return 1

    def apply_table(self, auto=False):
        # "Coordinate Table" sekmesi: tablo, not, numaralar, listing.
        # auto (ikinci sekme): görünüm de eklenir, yerleşimi program yapar.
        errorCode = 0
        self._laps = []
        self.lap()
        self._steps, self._step = (self.STEPS_AUTO if auto else self.STEPS_MANUAL), None
        option = self.chosen_option() if auto else None
        self._choice = option
        if auto:
            self.erase_marks()
        self.say("searching the tube and fittings" if auto else "reading the tube")
        try:
            if not auto and len(self.selected_tubes()) > 1:
                raise Exception("Several tubes are selected in 'Tube Body'. The table of a welded assembly is created "
                                "in the 'Sheet and Views' tab.\nFor the table of a single tube, select only that tube.")
            found = self.find_tube_and_fittings() if auto else []
            if auto:
                self.lap("search")
                self.say("reading the tube")
            # Faz 3 (gövde) veya Faz 2 (path eğrileri): noktalar eğrilerden hesaplanır
            curves, phase = self.source_curves() if self.is_faz2() else ([], None)
            origin, orientation = self.get_csys()      # seçilmediyse (None, None): otomatik hesaplanır
            weld = bool((self.__dict__.get("_found") or {}).get("line"))
            if curves:
                build = lambda o, m: self.build_weld_rows(o, m) if weld else \
                    self.build_rows_from_curves(curves, o, m, self.get_ordered_points())
                rows, report = build(origin, orientation)
                if self.__dict__.get("_csys_ignored") == "P1" and self.ask_selected_csys():
                    rows, report = build(*self.get_csys())
                if self._csys_missing:
                    raise Exception(self.csys_help())
                if option and not self.same_csys(option["csys"], self._auto_csys):
                    self.clear_options()
                    raise Exception("The tube changed after 'Next CSYS'. Click 'Next CSYS' again and select the CSYS.")
                if phase == "Phase 3" and not weld:
                    report[0] = report[0].replace("Phase 2 (path)", "Phase 3 (tube body)")
                    if self._faz3_unit_note:
                        report.insert(1, self._faz3_unit_note)
                    if self.selected_path_curves():
                        report.insert(1, "WARNING: Both a tube body and path curves are selected. The body (Phase 3) "
                                         "was used, the selected path curves were IGNORED. If they belong to "
                                         "different tubes, clear one of the selections.")
                errorCode = self.create_outputs(rows, found + report, auto)
                if auto and not errorCode:
                    self.clear_options()
                return errorCode

            selected_points = self.get_ordered_points()
            if not selected_points:
                raise Exception("Select points (Phase 1), tube path curves (Phase 2) or a tube body (Phase 3).")
            # Noktaların koordinatlarını koordinat sistemine göre dönüştür
            return self.print_transformed_points_table(selected_points, origin, orientation, auto)
        except Exception as ex:
            # ---- Enter your exception handling code here -----
            errorCode = 1
            self.say_end(False)
            self.theUI.NXMessageBox.Show("Block Styler", NXOpen.NXMessageBox.DialogType.Error, str(ex))
        finally:
            self._steps = None
            self._choice = None
            self._found = None
            self.show_sheet_info()

        return errorCode

    def update_cb(self, block):
        try:
            # Nokta seçimi, CSYS veya sıralama değişince listeyi yenile
            # "Excel'de Aç" düğmesi: tablo oluşturmadan, listedeki değerlerle
            eb = getattr(self, "excelButton", None)
            if eb is not None and block == eb:
                try:
                    path = self.open_in_excel()
                    self.log("Opened in Excel: " + path)
                except Exception as ex:
                    self.theUI.NXMessageBox.Show("Excel", NXOpen.NXMessageBox.DialogType.Warning, str(ex))
                return 0
            rt = getattr(self, "readTables", None)
            if rt is not None and block == rt:
                self.list_tables()
                return 0
            nc = getattr(self, "nextCsys", None)
            if nc is not None and block == nc:
                self.next_csys()
                return 0
            if block is not None and any(block == b for b in (
                    getattr(self, "tubeBody", None), getattr(self, "fittingBodies", None), self.coord_system0,
                    self.pathCurves, self.PointSelection) if b is not None):
                self.clear_options()             # seçim değişti: gösterilen düzlemler geçersiz
            # Not: blokları == ile karşılaştır (NX her çağrıda farklı nesne verebilir)
            buttons = [(self.btnUp, self.MENU_UP), (self.btnDown, self.MENU_DOWN),
                       (self.btnStart, self.MENU_START), (self.btnRemove, self.MENU_REMOVE),
                       (self.btnReset, self.MENU_RESET)]
            action = next((a for b, a in buttons if b is not None and block == b), None)
            if action is not None:
                i = getattr(self, "_selected_index", None)
                if not i and action != self.MENU_RESET:
                    self.theUI.NXMessageBox.Show("Point List", NXOpen.NXMessageBox.DialogType.Information,
                                                 "Select a point in the list first.")
                else:
                    self.apply_list_action(action, i)
                return 0
            if block is self.autoSortToggle and block is not None:
                self.order_override = None   # sıralama değişti: elle yapılan düzeltmeyi sıfırla
            tb = getattr(self, "tubeBody", None)
            if tb is not None and block == tb:
                self._faz3_cache = None      # gövde yeniden seçildi: baştan oku
                self._seen_notes = set()
            if block is not None and block == self.coord_system0:
                self.csys_auto = False       # yeni seçim, sağ tıkla verilen "otomatik hesapla"yı kaldırır
                self._csys_picked = self.csys_key(self.block_csys())
            if block in (self.coord_system0, self.pathCurves, tb) and block is not None:
                self.fit_order = {}          # tüp veya yön değişti: elle verilen sıra geçersiz
            fb = getattr(self, "fittingBodies", None)
            if fb is not None and block == fb:
                self._fitting_cache = {}     # fitting seçimi değişti: baştan oku
                self.port_removed = set()    # çıkarılan portlar geri gelir
                self._seen_notes = set()
                self.refresh_point_list()
                return 0
            if block in (self.pathCurves, tb) and block is not None:
                self.fit_attach = {}         # başka tüp: seçilen bağlantılar geçersiz
                self.auto_start, self.auto_flip = None, False    # otomatik CSYS ayarları da
            if block in (self.coord_system0, self.PointSelection, self.pathCurves,
                         getattr(self, "tubeBody", None), self.autoSortToggle,
                         self.refPoints, self.plainPoints, self.tolOverrides, self.tolerance,
                         self.radiusValues):
                self.refresh_point_list()
        except Exception as ex:
            # ---- Enter your exception handling code here -----
            self.theUI.NXMessageBox.Show("Block Styler", NXOpen.NXMessageBox.DialogType.Error, str(ex))

        return 0

    # ------------------------------------------------------------------
    # v1.4 yardımcı fonksiyonlar
    # ------------------------------------------------------------------
    def set_point_filter(self):
        # "Noktaları Seç" alanının seçim filtresini sadece Point yapar.
        # Olmazsa dialog yine çalışır (nokta olmayan seçimleri kod zaten atlar).
        try:
            point_type = getattr(NXOpen.UF.UFConstants, "UF_point_type", 2)
            try:
                mask = NXOpen.Selection.MaskTriple(point_type, 0, 0)
            except Exception:
                mask = NXOpen.Selection.MaskTriple()
                mask.Type, mask.Subtype, mask.SolidBodySubtype = point_type, 0, 0
            self.PointSelection.SetSelectionFilter(
                NXOpen.Selection.SelectionAction.ClearAndEnableSpecific, [mask])
        except Exception as ex:
            self.log(f"[filter] Point filter could not be set: {ex}")

    def find_optional(self, block_id):
        # DLX'te olmayan blok için hata vermez, None döner
        try:
            return self.theDialog.TopBlock.FindBlock(block_id)
        except Exception:
            return None

    def toggle_value(self, block, default):
        return block.Value if block is not None else default

    def double_value(self, block, default):
        return block.Value if block is not None else default

    # ---- CSYS seçili mi? ----
    # NX, "Specify CSYS" alanı boşken de bir CSYS veriyor (absolute). Alandaki CSYS absolute veya
    # WCS ile aynıysa ve kullanıcı seçmediyse alan boş sayılır.
    ABSOLUTE_CSYS = (0, 0, 0, 1, 0, 0, 0, 1, 0)      # orijin, X ekseni, Y ekseni

    def block_csys(self):
        return next((o for o in self.coord_system0.GetSelectedObjects() or [] if o is not None), None)

    @staticmethod
    def csys_key(cs):
        # CSYS'leri karşılaştırmak için: orijin + X ve Y eksenleri
        if cs is None:
            return None
        o, e = cs.Origin, cs.Orientation.Element
        return tuple(round(v, 4) + 0.0 for v in (o.X, o.Y, o.Z, e.Xx, e.Xy, e.Xz, e.Yx, e.Yy, e.Yz))

    def default_csys_keys(self):
        keys = {self.ABSOLUTE_CSYS}
        try:
            keys.add(self.csys_key(self.workPart.WCS.CoordinateSystem))
        except Exception:
            pass
        return keys

    def get_csys(self):
        # Tabloda kullanılacak CSYS; (None, None) = otomatik hesaplanacak
        # _csys_ignored: seçili CSYS kullanılmadıysa sebebi; _csys_unsure: P1'e göre karar verilecek
        self._csys_ignored, self._csys_unsure = None, False
        cs = self.block_csys()
        key = self.csys_key(cs)
        by_user = key == getattr(self, "_csys_confirmed", None)
        if cs is None or (key in self.default_csys_keys() and not by_user
                          and key != getattr(self, "_csys_picked", None)):
            return None, None
        if getattr(self, "csys_auto", False):
            self._csys_ignored = "user"
            return None, None
        self._csys_unsure = key in self.default_csys_keys() and not by_user
        return cs.Origin, cs.Orientation

    def ask_selected_csys(self):
        # Seçili Absolute CSYS/WCS'nin orijini P1'de değil: bilerek mi seçildi? Evetse True
        if self.__dict__.get("_steps"):
            self.show_status("tube_c is waiting for your answer")
        yes = self.theUI.NXMessageBox.Show(
            "Tube Drawing", NXOpen.NXMessageBox.DialogType.Question,
            "The selected CSYS is the absolute CSYS or the WCS, and P1 is not at its origin.\n\n"
            "Use the selected CSYS for the table?\n"
            "Yes: coordinates are given in the selected CSYS.\n"
            "No: the CSYS is calculated automatically (origin P1, X along the tube).") == 1
        self.lap()                                       # kullanıcının cevap süresi sayılmasın
        self.__dict__["_said_at"] = 0.0
        self.say(None)
        self._csys_confirmed = self.csys_key(self.block_csys()) if yes else None
        self.csys_auto = not yes                         # aynı seçim için bir daha sorma
        return yes

    def csys_fits(self, origin, starts):
        # Absolute CSYS / WCS seçilmişse sadece P1 onun orijinindeyse kullanılır (starts: P1 adayları)
        if origin is None:
            return False
        if self.__dict__.get("_csys_unsure") and \
                not any(self._dist(p, self._v(origin)) <= 0.1 for p in starts):
            self._csys_ignored = "P1"
            return False
        return True

    def get_ordered_points(self):
        # Sadece nokta olan nesneleri al (Coordinates özelliği olmayanları atla)
        objs = []
        for o in self.PointSelection.GetSelectedObjects():
            try:
                o.Coordinates
                objs.append(o)
            except Exception:
                pass
        # Sağ tık menüsüyle elle düzeltilmiş bir sıra varsa onu kullan
        override = getattr(self, "order_override", None)
        if override is not None:
            by_tag = {o.Tag: o for o in objs}
            ordered = [by_tag[t] for t in override if t in by_tag]
            known = set(override)
            ordered += [o for o in objs if o.Tag not in known]   # sonradan seçilenler sona
            return ordered
        if self.toggle_value(self.autoSortToggle, False) and len(objs) > 2:
            objs = self.sort_nearest(objs)
        return objs

    @staticmethod
    def sort_nearest(objs):
        # İlk seçilen nokta başlangıç; her adımda en yakın noktaya geçer
        ordered = [objs[0]]
        rest = list(objs[1:])
        while rest:
            last = ordered[-1].Coordinates
            nxt = min(rest, key=lambda o: (o.Coordinates.X - last.X) ** 2 +
                                          (o.Coordinates.Y - last.Y) ** 2 +
                                          (o.Coordinates.Z - last.Z) ** 2)
            ordered.append(nxt)
            rest.remove(nxt)
        return ordered

    @staticmethod
    def fmt(val):
        v = round(val, 2)
        if v == 0.0:
            v = 0.0  # -0.00 → 0.00
        return f"{v:.2f}".replace(".", ",")

    def setup_point_list(self):
        if self.pointList is None or self.list_ready:
            return
        if not hasattr(self.pointList, "SetListItems"):  # Tree List ise sütun ekle
            for i, title in enumerate(["No", "X", "Y", "Z", "Tol.", "R", "Type"]):
                self.pointList.InsertColumn(i, title, 70 if i in (0, 4) else 90)
                # Başlığa tıklayınca liste yeniden sıralanmasın: sıra hep P1, P2... kalsın
                try:
                    self.pointList.SetColumnSortable(i, False)
                except Exception as ex:
                    self.log(f"[list] column sorting could not be disabled: {ex}")
            # Satıra tıklayınca vurgula, sağ tıkta menü göster
            for setter, handler in (("SetOnSelectHandler", self.on_tree_select),
                                    ("SetOnMenuHandler", self.on_tree_menu),
                                    ("SetOnMenuSelectionHandler", self.on_tree_menu_select)):
                try:
                    getattr(self.pointList, setter)(handler)
                except Exception as ex:
                    self.log(f"[list] {setter} could NOT be connected: {ex}")
        self.list_ready = True

    # ------------------------------------------------------------------
    # v1.11 Listeden vurgulama ve sağ tık menüsü
    # ------------------------------------------------------------------
    MENU_UP, MENU_DOWN, MENU_START, MENU_REMOVE, MENU_RESET = 1, 2, 3, 4, 5
    MENU_AT_START, MENU_AT_END, MENU_ON_TUBE, MENU_AUTO = 6, 7, 8, 9    # Faz 2/3: nokta neye bağlı
    MENU_ORIGIN, MENU_FLIP, MENU_CSYS_AUTO, MENU_CSYS_USE = 10, 11, 12, 13    # CSYS

    def log(self, msg):
        # Teşhis mesajı: Listing penceresine yazar
        try:
            lw = self.theSession.ListingWindow
            lw.Open()
            lw.WriteLine(msg)
        except Exception:
            pass

    @staticmethod
    def node_index(node):
        # "P7" → 7 (1'den başlar)
        try:
            return int(str(node.DisplayText).strip().upper().lstrip("P"))
        except Exception:
            return None

    def clear_highlight(self):
        for p in getattr(self, "_highlighted", []):
            try:
                p.Unhighlight()
            except Exception:
                pass
        self._highlighted = []
        self.erase_marks()

    def on_tree_select(self, tree, node, column_id, selected):
        if self.is_faz2():
            self.highlight_faz2_rows(tree, node, selected)
            return
        if selected:
            self._selected_index = self.node_index(node)
        try:
            self.clear_highlight()
            if not selected:
                self.show_auto_axes()
                return
            pts = self.get_ordered_points()
            # Çoklu seçimde seçili tüm satırlar
            nodes = []
            try:
                nodes = list(tree.GetSelectedNodes())
            except Exception:
                nodes = [node]
            chosen = []
            for n in nodes:
                i = self.node_index(n)
                if i and 1 <= i <= len(pts):
                    chosen.append(pts[i - 1])
            chosen_tags = {c.Tag for c in chosen}
            # Nokta seçme adımı açıkken NX tüm seçili noktaları vurgular. Diğerlerinin
            # vurgusunu kaldırıp sadece tıklananı vurgula. Seçim listesi DEĞİŞMEZ,
            # sadece ekrandaki görünüm değişir.
            for p in pts:
                if p.Tag not in chosen_tags:
                    try:
                        p.Unhighlight()
                    except Exception:
                        pass
            for c in chosen:
                c.Highlight()
                self._highlighted.append(c)
            self.draw_axes()
        except Exception as ex:
            self.log(f"[list] highlight error: {ex}")

    def highlight_faz2_rows(self, tree, node, selected):
        # Faz 2: köşe → yay, path ucu → ilk/son doğru, fitting → seçilen point vurgulanır
        try:
            self.clear_highlight()
            if not selected:
                self.show_auto_axes()
                return
            rows = self.current_rows()
            try:
                nodes = list(tree.GetSelectedNodes())
            except Exception:
                nodes = [node]
            chosen, picked = [], []
            for n in nodes:
                i = self.node_index(n)
                if i and 1 <= i <= len(rows):
                    picked.append(rows[i - 1])
                    if rows[i - 1].get("obj") is not None:
                        chosen.append(rows[i - 1]["obj"])
            chosen_tags = {getattr(c, "Tag", id(c)) for c in chosen}
            # seçim adımının genel vurgusunu kaldır (seçimler değişmez)
            others = self.selected_path_curves() + list(self.get_ordered_points())
            body = self.selected_tube_body()
            if body is not None:
                others += [body] + self.selected_fittings()
                # Faz 3: path eğrileri görünmez; gövdenin ilgili yüzey/kenarlarını kullan
                chosen = [r["obj"] for r in picked if r["kind"] == "fit" and r.get("obj") is not None]
                for r in picked:
                    chosen += self.body_parts_of_row(body, rows, r)
                chosen_tags = {getattr(c, "Tag", id(c)) for c in chosen}
            for o in others:
                if getattr(o, "Tag", id(o)) not in chosen_tags:
                    try:
                        o.Unhighlight()
                    except Exception:
                        pass
            for c in chosen:
                try:
                    c.Highlight()
                    self._highlighted.append(c)
                except Exception:
                    if body is None:
                        raise
            if body is not None:
                self.draw_marks(picked)
            self.draw_axes()
        except Exception as ex:
            self.log(f"[list] highlight error: {ex}")

    # ---- v1.25 Faz 3 vurgusu ----
    MARK_RADIUS = 4.0      # mm: noktanın çevresine çizilen geçici daire (sheet üzerinde)
    MARK_COLOR = 186       # NX renk numarası (varsayılan palette kırmızı)

    def body_parts_of_row(self, body, rows, row):
        # Köşe → büküm yüzeyi (ve kenarları), path ucu → uç kenarı. Bulunamazsa [].
        # Her kenar köşesi en yakın path ek yerine bağlanır, ona göre seçilir.
        if row["kind"] == "fit":
            return []
        try:
            ends = {"kose": lambda r: [r["seg"]["p0"], r["seg"]["p1"]],
                    "uc": lambda r: [self._v(r["abs"])], "fit": lambda r: []}
            joints = [p for r in rows for p in ends[r["kind"]](r)]
            wanted = {min(range(len(joints)), key=lambda k: self._dist(joints[k], p))
                      for p in ends[row["kind"]](row)}
            def joints_of(edge):
                return {min(range(len(joints)), key=lambda k: self._dist(joints[k], self._v(v)))
                        for v in edge.GetVertices()}
            parts = [e for e in body.GetEdges() if joints_of(e) <= wanted]
            if row["kind"] == "kose":
                for f in body.GetFaces():
                    near = set().union(*[joints_of(e) for e in f.GetEdges()])
                    if near == wanted:
                        parts.append(f)
            return parts
        except Exception:
            return []

    def uf_enum(self, group, name, *wanted):
        # UF enum üyesi; ad yazımı NX sürümüne göre değişebiliyor (UseWorkView / USE_WORK_VIEW)
        for holder in (getattr(getattr(NXOpen.UF, group, None), name, None),
                       getattr(NXOpen.UF, group + name, None)):
            for member in dir(holder) if holder is not None else ():
                if member.replace("_", "").lower() in wanted:
                    return getattr(holder, member)
        raise Exception(f"NXOpen.UF.{group}.{name}: {wanted[0]} not found")

    def on_drawing(self):
        # Ekranda drawing sheet mi var, model mi?
        try:
            return self.ufs.Draw.AskDisplayState() == 2
        except Exception:
            return self.workPart.DrawingSheets.CurrentDrawingSheet is not None

    def mark_pen(self, body=None):
        # Geçici çizgi çizen araç. Dönüş: (pen(noktalar, renk), model → ekran, sheet mi)
        objs = [body, self.selected_tube_body()] + list(self.selected_path_curves()) + list(self.get_ordered_points())
        props = self.ufs.Obj.AskDisplayProperties(next(o.Tag for o in objs if o is not None))
        work_view = self.uf_enum("Disp", "ViewType", "useworkview", "ufdispuseworkview")
        on_sheet = self.on_drawing()
        if on_sheet:
            name = self.noteView.Value.strip() if self.noteView is not None else ""
            view = self.get_drafting_view(name or None)
            to_screen = lambda p: self._v(self.model_to_drawing(view, NXOpen.Point3d(*p)))
        else:
            to_screen = lambda p: p
        def pen(pts, color):
            for field in ("Color", "color"):
                if hasattr(props, field):
                    setattr(props, field, color)
            for a, b in zip(pts, pts[1:]):
                self._marks_on = True
                self.ufs.Disp.DisplayTemporaryLine(0, work_view, list(a), list(b), props)
        return pen, to_screen, on_sheet

    def mark_failed(self, ex):
        if not getattr(self, "_mark_error", False):         # aynı mesajı her tıklamada yazma
            self._mark_error = True
            self.log(f"[list] temporary mark could not be drawn: {ex}")

    @staticmethod
    def circle_points(c, r):
        return [(c[0] + r * math.cos(k * math.pi / 12), c[1] + r * math.sin(k * math.pi / 12), c[2]) for k in range(25)]

    def draw_marks(self, picked):
        # Seçilen satırları geçici çizgilerle gösterir (part'a hiçbir şey eklenmez)
        try:
            pen, to_screen, _ = self.mark_pen()
            for r in picked:
                pen(self.circle_points(to_screen(self._v(r["abs"])), self.MARK_RADIUS), self.MARK_COLOR)
                if r.get("seg"):
                    pen([to_screen(p) for p in self._arc_samples(r["seg"], 24)], self.MARK_COLOR)
        except Exception as ex:
            self.mark_failed(ex)

    # ---- v1.33 otomatik CSYS'nin ekranda gösterimi ----
    AXIS_SIZE = 25.0       # mm: eksenlerin sheet üzerindeki boyu
    AXIS_COLORS = {"X": 186, "Y": 36, "Z": 211}    # NX varsayılan paleti: kırmızı, yeşil, mavi
    AXIS_LETTERS = {"X": (((0, 0), (1, 1)), ((0, 1), (1, 0))),
                    "Y": (((0, 1), (0.5, 0.5), (1, 1)), ((0.5, 0.5), (0.5, 0))),
                    "Z": (((0, 1), (1, 1), (0, 0), (1, 0)),)}

    def draw_axes(self, cs=None, body=None, frame=None):
        # Otomatik CSYS'yi P1'de geçici X, Y, Z çizgileriyle gösterir (part'a bir şey eklenmez)
        # frame: harflerin sağ ve yukarı yönü (ekran); verilmezse CSYS'nin kendi eksenleri
        cs = cs or getattr(self, "_auto_csys", None)
        if not cs:
            return
        try:
            pen, to_screen, on_sheet = self.mark_pen(body)
            axes = dict(cs["axes"])
            o = to_screen(cs["p"])
            v = {n: self._sub(to_screen(self._add(cs["p"], self._mul(d, 100.0))), o) for n, d in axes.items()}
            # Kısalmamış bir eksenin ekrandaki boyu (dik izdüşümde kareler toplamı = 2 x boy²)
            full = math.sqrt(sum(self._dot(w, w) for w in v.values()) / (2.0 if on_sheet else 3.0))
            size = self.AXIS_SIZE if on_sheet else max(self.AXIS_SIZE, 0.1 * cs["reach"])
            h = 0.16 * size                                   # harf yüksekliği
            for n in "XYZ":
                w, color = self._mul(v[n], size / full), self.AXIS_COLORS[n]
                if self._len(w) < 0.15 * size:                # eksen ekrana dik: daire
                    pen(self.circle_points(o, h / 2), color)
                    c = self._add(o, (-1.5 * h, -1.5 * h, 0.0))
                else:
                    tip = self._add(o, w)
                    pen([o, tip], color)
                    c = self._add(tip, self._mul(self._unit(w), h))
                right = (1.0, 0.0, 0.0) if on_sheet else axes["X"]
                up = (0.0, 1.0, 0.0) if on_sheet else axes["Z" if n == "Z" else "Y"]
                if frame and not on_sheet:
                    right, up = frame
                for stroke in self.AXIS_LETTERS[n]:
                    pen([self._add(c, self._add(self._mul(right, (a - 0.5) * 0.7 * h), self._mul(up, (b - 0.5) * h)))
                         for a, b in stroke], color)
        except Exception as ex:
            self.mark_failed(ex)

    # ---- v1.59 "Next CSYS": olası koordinat düzlemleri ----
    OPTION_COLOR = 87      # seçili olmayan düzlemler (NX varsayılan paleti: gri)
    DIGIT_LINES = {"a": ((0, 1), (1, 1)), "b": ((1, 1), (1, 0.5)), "c": ((1, 0.5), (1, 0)), "d": ((0, 0), (1, 0)),
                   "e": ((0, 0.5), (0, 0)), "f": ((0, 1), (0, 0.5)), "g": ((0, 0.5), (1, 0.5))}
    DIGITS = ("abcdef", "bc", "abged", "abgcd", "fgbc", "afgcd", "afgcde", "abc", "abcdefg", "abcdfg")

    def option_key(self):
        # Seçimin kimliği: değişirse gösterilen düzlemler geçersizdir
        groups = (self.selected_tubes(), self.selected_fittings(), self.selected_path_curves(), self.get_ordered_points())
        return (self.workPart.Tag,) + tuple(tuple(o.Tag for o in g) for g in groups)

    def chosen_option(self):
        # "Next CSYS" ile seçili düzlem; düğmeye basılmadıysa None
        options = self.__dict__.get("_options")
        if not options:
            return None
        if self._options_for != self.option_key():
            self.clear_options()
            return None
        return options[self._option_no]

    def clear_options(self):
        if self.__dict__.get("_options"):
            self.erase_marks()
            if self._option_auto:
                self.csys_auto = False                   # seçili CSYS varsa yine geçerli
        self._options = None
        self.show_option_text("Automatic (click Next CSYS to see the options)")

    def show_option_text(self, text):
        block = self.__dict__.get("csysOption")
        if block is not None:
            try:
                block.Value = text
            except Exception as ex:
                self.log(f"[csys] {ex}")

    def same_csys(self, a, b):
        return bool(a and b) and self._dist(a["p"], b["p"]) <= 0.1 and \
            all(self._dot(u[1], v[1]) > 0.9999 for u, v in zip(a["axes"], b["axes"]))

    def next_csys(self):
        # İlk basış: düzlemleri bul ve göster, programın seçeceği seçili gelir. Sonraki basış: sıradaki
        if self.chosen_option():
            self._option_no = (self._option_no + 1) % len(self._options)
        else:
            self.show_status("tube_c is working, please wait - searching the CSYS options")
            try:
                self.find_options()
            finally:
                self.show_status("")
        n = len(self._options)
        self.show_option_text(f"Option {self._option_no + 1} of {n}" + (" (program's choice)" if not self._option_no and
                                                                       self._option_default else ""))
        self.draw_options()

    def find_options(self):
        # Olası düzlemler Apply'daki hesapla bulunur: gösterilen ile oluşan aynıdır
        auto_before, axes_before = getattr(self, "csys_auto", False), getattr(self, "_auto_csys", None)
        selected = self.get_csys()[0] is not None
        key, options, error, default = self.option_key(), [], None, False
        self._choice, self._tree_args, self._free_ends, self._end_used = None, None, [], None
        self.csys_auto = True                            # düğme, seçili CSYS yerine otomatik düzlem ister
        try:
            def axes():                                  # şimdiki _choice ile düzlem
                curves = self.source_curves()[0] if self.is_faz2() else []
                if not curves:
                    raise Exception("Select the tube in 'Tube Body' to see the CSYS options.")
                if (self.__dict__.get("_found") or {}).get("line"):
                    self.build_weld_rows(None, None)
                else:
                    self.build_rows_from_curves(curves, None, None, self.get_ordered_points())
                if not self._auto_csys:
                    raise Exception(self.csys_help())
                return dict(self._auto_csys)
            try:
                self.find_tube_and_fittings()
                axes()
                default = True
            except Exception as ex:                      # ortak boru belli değilse uçlar yine gösterilebilir
                error = ex
                if not self._tree_args:
                    raise
            body = self.selected_tube_body()
            used, flip = self._end_used if default else None, bool(getattr(self, "auto_flip", False))
            for p in sorted(self._free_ends, key=lambda q: used is not None and self._dist(q, used) > 0.01):
                for f in (flip, not flip):
                    self._choice = {"p": p, "flip": f}
                    try:
                        if self._tree_args:
                            self.found_tree(*self._tree_args)
                        options.append({"p": p, "flip": f, "csys": axes()})
                    except Exception as ex:
                        error = error or ex
            if not options or (not default and len(options) < 2 * len(self._free_ends)):
                raise error                              # bazı uçlar hesaplanamadı (eşit kollar): sıra seçilmeli
        except Exception:
            self.csys_auto = auto_before
            raise
        finally:
            self._choice = self._found = self._tree_args = None
            self._auto_csys = axes_before
        self._options, self._option_no, self._options_for = options, 0, key
        self._option_auto, self._option_default, self._option_body = not auto_before, default, body
        if selected:
            self.log("[csys] 'Next CSYS': the selected CSYS is not used.")

    def draw_options(self):
        self.erase_marks()
        try:
            if self.on_drawing():                        # sheet görünüyorsa modeli göster; Apply aynı sheet'i açar
                self._sheet = self.workPart.DrawingSheets.CurrentDrawingSheet or self.__dict__.get("_sheet")
                self.ufs.Draw.SetDisplayState(1)
                self._model_shown = True
            m = self.workPart.ModelingViews.WorkView.Matrix
            frame = ((m.Xx, m.Xy, m.Xz), (m.Yx, m.Yy, m.Yz))
        except Exception as ex:
            self.log(f"[csys] {ex}")
            first = dict(self._options[0]["csys"]["axes"])
            frame = (first["X"], first["Y"])
        try:
            pen, to_screen, _ = self.mark_pen(self._option_body)
            order = sorted(enumerate(self._options), key=lambda x: x[0] == self._option_no)   # seçili en üstte
            for k, option in order:
                cs, on = option["csys"], k == self._option_no
                y = dict(cs["axes"])["Y"]
                size = max(self.AXIS_SIZE, 0.1 * cs["reach"])
                color = self.AXIS_COLORS["Y"] if on else self.OPTION_COLOR
                tip = self._add(cs["p"], self._mul(y, size))
                if on:
                    self.draw_axes(cs, self._option_body, frame)
                else:
                    pen([to_screen(cs["p"]), to_screen(tip)], color)
                self.pen_number(pen, to_screen, self._add(tip, self._mul(y, 0.5 * size)), k + 1, frame, 0.3 * size, color)
        except Exception as ex:
            self.mark_failed(ex)

    def pen_number(self, pen, to_screen, center, number, frame, h, color):
        # Sayıyı çizgilerle yazar (geçici yazı komutu gerekmez)
        text, (right, up) = str(number), frame
        for i, c in enumerate(text):
            x0 = (i - (len(text) - 1) / 2) * 0.8 * h
            for name in self.DIGITS[int(c)]:
                pen([to_screen(self._add(center, self._add(self._mul(right, x0 + (a - 0.5) * 0.55 * h),
                                                           self._mul(up, (b - 0.5) * h))))
                     for a, b in self.DIGIT_LINES[name]], color)

    def show_auto_axes(self):
        # Liste yenilenince: otomatik CSYS değiştiyse eksenleri yeniden çiz
        cs = getattr(self, "_auto_csys", None)
        key = tuple(round(v, 3) for v in cs["p"] + sum((d for _, d in cs["axes"]), ())) if cs else None
        if key == getattr(self, "_axes_key", None):
            return
        self.erase_marks()
        self._axes_key = key
        self.draw_axes()

    def erase_marks(self):
        self._axes_key = None
        if not getattr(self, "_marks_on", False):
            return
        self._marks_on = False
        try:
            self.ufs.Disp.Refresh()
        except Exception as ex:
            self.log(f"[list] temporary mark could not be erased (press F5): {ex}")

    def on_tree_menu(self, tree, node, column_id):
        if self.is_faz2():
            # Büküm sırası path'ten gelir; sıra ve bağlantı sadece fitting/port noktalarında değişir
            try:
                rows, i = self.current_rows(), self.node_index(node)
                if not i or i > len(rows):
                    return
                items = ()
                if rows[i - 1]["kind"] == "fit":
                    items = ((self.MENU_AT_START, "Attach to tube start (P1 side)"),
                             (self.MENU_AT_END, "Attach to tube end (last point side)"),
                             (self.MENU_ON_TUBE, "Attach to tube side (boss / branch)"),
                             (self.MENU_AUTO, "Attach automatically"))
                    if self.fit_group(rows, i):
                        items = ((self.MENU_UP, "Move up"), (self.MENU_DOWN, "Move down"),
                                 (self.MENU_RESET, "Reset order")) + items
                    if isinstance(rows[i - 1].get("obj"), FittingPort):
                        items += ((self.MENU_REMOVE, "Remove from list"),)
                items += self.csys_menu(rows, i)
                if not items:
                    return
            except Exception:
                return
        else:
            items = ((self.MENU_UP, "Move up"), (self.MENU_DOWN, "Move down"),
                     (self.MENU_START, "Start from here (auto sort)"),
                     (self.MENU_REMOVE, "Remove from list"), (self.MENU_RESET, "Reset order")) + self.csys_menu()
        try:
            if node is None or self.node_index(node) is None:
                return
            menu = tree.CreateMenu()
            for item_id, text in items:
                try:
                    menu.AddMenuItem(item_id, text)
                except TypeError:
                    menu.AddMenuItem(item_id, text, "")
            tree.SetMenu(menu)   # menu.Dispose() çağrılmıyor: menü gösterilmeden kapanıyordu
            self._last_menu = menu
        except Exception as ex:
            self.theUI.NXMessageBox.Show("Point List", NXOpen.NXMessageBox.DialogType.Warning,
                                         "Right-click menu could not be opened: " + str(ex))

    def on_tree_menu_select(self, tree, node, menu_item_id):
        self.apply_list_action(menu_item_id, self.node_index(node))

    @staticmethod
    def fit_group(rows, i):
        # i. satır bir uçtaki fitting/port grubundaysa ve grupta en az 2 nokta varsa
        # grubun (ilk, son) satır numaraları, değilse None
        ends = [k for k, r in enumerate(rows, 1) if r.get("kind") == "uc"]
        if not i or len(ends) != 2:
            return None
        for a, b in ((1, ends[0] - 1), (ends[1] + 1, len(rows))):
            if a <= i <= b and b > a:
                return a, b
        return None

    # ---- v1.33 otomatik CSYS: P1'i değiştirme ve Z'yi ters çevirme ----
    def start_side(self, rows, i):
        # i. satır P1 olabilir mi? Olabilirse zincirdeki tarafı ("start"/"end"), değilse None.
        # Bükümler ve dışında fitting olan kaynak uçları P1 olamaz.
        ends = [k for k, r in enumerate(rows, 1) if r.get("kind") == "uc"]
        if not i or len(ends) != 2:
            return None
        if not (i < ends[0] or i > ends[1] or (i in ends and i in (1, len(rows)))):
            return None
        return "start" if (i <= ends[0]) != getattr(self, "_table_reversed", False) else "end"

    def csys_menu(self, rows=(), i=None):
        # Sağ tık menüsünün CSYS seçenekleri
        use = ((self.MENU_CSYS_USE, "CSYS: use the selected CSYS"),) if self.__dict__.get("_csys_ignored") else ()
        if self.__dict__.get("_csys_missing", True):
            return use
        if not getattr(self, "_auto_csys", None):
            return ((self.MENU_CSYS_AUTO, "CSYS: calculate automatically"),)
        items = ((self.MENU_FLIP, "CSYS: flip Z direction"),)
        if i and i > 1 and self.start_side(rows, i):
            items = ((self.MENU_ORIGIN, "CSYS: use this point as P1 (origin)"),) + items
        return items + use

    def set_auto_start(self, i):
        # Otomatik CSYS'nin orijinini (P1) seçilen satıra taşır
        rows = self.current_rows()
        side = self.start_side(rows, i)
        if side is None:
            return
        obj = rows[i - 1].get("obj") if rows[i - 1]["kind"] == "fit" else None
        self.auto_start = {"side": side, "tag": getattr(obj, "Tag", None)}
        self.fit_order = {}
        self.clear_highlight()
        self.refresh_point_list()

    def attach_fit_row(self, action, i):
        # Noktanın neye bağlı olduğunu kaydeder. "Start" tabloda P1 tarafıdır; tablo
        # zincire göre ters yöndeyse zincirin sonuna karşılık gelir.
        rows = self.current_rows()
        if not i or i > len(rows) or rows[i - 1]["kind"] != "fit":
            return
        tag = rows[i - 1]["obj"].Tag
        self.fit_attach = dict(getattr(self, "fit_attach", {}))
        flipped = getattr(self, "_table_reversed", False)
        side = {self.MENU_AT_START: "end" if flipped else "start",
                self.MENU_AT_END: "start" if flipped else "end", self.MENU_ON_TUBE: "tube"}.get(action)
        if side:
            self.fit_attach[tag] = side
        else:
            self.fit_attach.pop(tag, None)
        if getattr(self, "_auto_csys", None):    # otomatik CSYS: bağlantı seçmek P1 tarafını değiştirmesin
            self.auto_start = dict(getattr(self, "auto_start", None) or {}, side="end" if flipped else "start")
        self.clear_highlight()
        self.refresh_point_list()

    def remove_port_row(self, i):
        # Fitting gövdesinden gelen noktayı listeden çıkarır (fitting yeniden seçilince geri gelir)
        rows = self.current_rows()
        obj = rows[i - 1].get("obj") if i and i <= len(rows) else None
        if isinstance(obj, FittingPort):
            self.port_removed = set(getattr(self, "port_removed", ())) | {obj.Tag}
            self.clear_highlight()
            self.refresh_point_list()

    def move_fit_row(self, action, i):
        # Faz 2/3: fitting/port noktasını kendi grubunda bir sıra taşır
        if action == self.MENU_RESET:
            self.fit_order, self.auto_start = {}, None
        else:
            rows = self.current_rows()
            group = self.fit_group(rows, i)
            j = i + {self.MENU_UP: -1, self.MENU_DOWN: 1}.get(action, 0) if i else 0
            if group is None or j == i or not group[0] <= j <= group[1]:
                return
            tags = [r["obj"].Tag for r in rows[group[0] - 1:group[1]]]
            a, b = i - group[0], j - group[0]
            tags[a], tags[b] = tags[b], tags[a]
            self.fit_order = dict(getattr(self, "fit_order", {}))
            self.fit_order.update({t: k for k, t in enumerate(tags)})
            self._selected_index = j
        self.clear_highlight()
        self.refresh_point_list()

    def apply_fit_order(self, items):
        # Elle verilen sırayı uygular. Gruba yeni nokta eklendiyse o grup otomatik sıraya döner.
        order = getattr(self, "fit_order", None)
        if not order:
            return items
        ends = [k for k, q in enumerate(items) if q["kind"] == "uc"]
        for a, b in ((0, ends[0]), (ends[1] + 1, len(items))):
            tags = [getattr(q.get("obj"), "Tag", None) for q in items[a:b]]
            if tags and sorted(order.get(t, -1) for t in tags) == list(range(len(tags))):
                items[a:b] = sorted(items[a:b], key=lambda q: order[q["obj"].Tag])
        return items

    def apply_list_action(self, menu_item_id, i):
        # Menüden veya düğmelerden gelen sıra işlemleri (i: 1'den başlayan satır no)
        try:
            if menu_item_id == self.MENU_FLIP:
                self.auto_flip = not getattr(self, "auto_flip", False)
                self.clear_highlight()
                self.refresh_point_list()
                return
            if menu_item_id in (self.MENU_CSYS_AUTO, self.MENU_CSYS_USE):
                self.csys_auto = menu_item_id == self.MENU_CSYS_AUTO
                self._csys_confirmed = None if self.csys_auto else self.csys_key(self.block_csys())
                self.fit_order = {}
                self.clear_highlight()
                self.refresh_point_list()
                return
            if self.is_faz2():
                if menu_item_id == self.MENU_ORIGIN:
                    self.set_auto_start(i)
                elif menu_item_id in (self.MENU_AT_START, self.MENU_AT_END, self.MENU_ON_TUBE, self.MENU_AUTO):
                    self.attach_fit_row(menu_item_id, i)
                elif menu_item_id == self.MENU_REMOVE:
                    self.remove_port_row(i)
                else:
                    self.move_fit_row(menu_item_id, i)
                return
            pts = self.get_ordered_points()
            if not i or not (1 <= i <= len(pts)):
                return
            k = i - 1
            if menu_item_id == self.MENU_UP and k > 0:
                pts[k - 1], pts[k] = pts[k], pts[k - 1]
            elif menu_item_id == self.MENU_DOWN and k < len(pts) - 1:
                pts[k + 1], pts[k] = pts[k], pts[k + 1]
            elif menu_item_id == self.MENU_START:
                rest = pts[:k] + pts[k + 1:]
                pts = self.sort_nearest([pts[k]] + rest)
            elif menu_item_id == self.MENU_REMOVE:
                removed = pts.pop(k)
                try:
                    removed.Unhighlight()
                except Exception:
                    pass
                remain = [o for o in self.PointSelection.GetSelectedObjects() if o.Tag != removed.Tag]
                self.PointSelection.SetSelectedObjects(remain)
            elif menu_item_id == self.MENU_RESET:
                self.order_override = None
                self.refresh_point_list()
                return
            else:
                return
            self.order_override = [p.Tag for p in pts]
            self.clear_highlight()
            self.refresh_point_list()
            # Taşınan nokta seçili kalsın (art arda yukarı/aşağı basılabilsin)
            if menu_item_id == self.MENU_UP and k > 0:
                self._selected_index = k
            elif menu_item_id == self.MENU_DOWN and k < len(pts) - 1:
                self._selected_index = k + 2
            elif menu_item_id == self.MENU_START:
                self._selected_index = 1
            else:
                self._selected_index = None
        except Exception as ex:
            self.theUI.NXMessageBox.Show("Point List", NXOpen.NXMessageBox.DialogType.Warning,
                                         "Operation failed: " + str(ex))

    @classmethod
    def unresolved_text(cls, rows):
        # Neye bağlı olduğu bilinmeyen noktalar için mesaj, yoksa None
        bad = [f"P{i} {cls.fmt_pt(cls._v(r['abs']))}, " + f"{r['away']:.2f}".replace(".", ",") + " mm from the axis"
               for i, r in enumerate(rows, 1) if r.get("side") == "?"]
        if not bad:
            return None
        return ("F2: It is not clear where these points belong:\n" + "\n".join(bad) +
                "\nRight-click the row marked '?' in the list and select what the point is attached to. "
                "If the point is wrong, remove it from the selection.")

    @staticmethod
    def row_type(row):
        # Listedeki Type sütunu
        if row.get("side"):
            return "On tube" if row["side"] == "tube" else "?"
        if row.get("port"):
            return "Port"
        return {"fit": "Fitting", "uc": "Path end", "kose": "Corner"}.get(row.get("kind"), "Point")

    def refresh_point_list(self):
        if self.pointList is None or not getattr(self, "list_ready", False):
            return
        try:
            origin, orientation = self.get_csys()
            rows = []
            # Tablo ile aynı nokta listesi (KAYNAK katmanı)
            self._auto_csys = None
            try:
                point_rows = self.current_rows()
                missing = self.csys_help() + " Until then the list shows absolute coordinates." \
                    if self._csys_missing and self.is_faz2() else None
                unused = self.CSYS_NOT_USED if self.__dict__.get("_csys_ignored") == "P1" and not missing else None
                for note in getattr(self, "_source_notes", []) + [self.unresolved_text(point_rows), missing, unused]:
                    # aynı uyarıyı bir kez yaz
                    if note and note not in self.__dict__.setdefault("_seen_notes", set()):
                        self._seen_notes.add(note)
                        self.log("[list] " + note)
            except Exception as ex:
                point_rows = []
                # Seçim sürerken (zincir yarımken) aynı uyarıyı tekrar tekrar yazma
                msg = str(ex)
                if msg != getattr(self, "_last_preview_error", None):
                    self._last_preview_error = msg
                    self.log("[list] Preview: " + msg + "  (goes away when the selection is complete)")
            self.show_auto_axes()
            try:
                rules = self.get_point_rules(point_rows, strict=False)
            except Exception:
                rules = None  # yazım hatası varsa önizlemede "?" göster
            for i, r in enumerate(point_rows, start=1):
                x, y, z = r["local"]
                if rules is None:
                    tip, rtext = "?", "?"
                else:
                    kind, tol = self.point_kind(i, rules, r.get("default"))
                    tip = {"ref": "Ref", "plain": "-"}.get(kind) or ("±" + self.fmt(tol))
                    rtext = self.radius_text(i, rules, r["radius"])
                rows.append((f"P{i}", self.fmt(x), self.fmt(y), self.fmt(z), tip, rtext, self.row_type(r)))

            t = self.pointList
            if hasattr(t, "SetListItems"):
                # List Box bloğu kullanılıyorsa: tek sütun, hizalı metin
                t.SetListItems(["{:<5}{:>10}{:>10}{:>10}{:>8}{:>16}  {}".format(*r) for r in rows])
                return

            # Tree List bloğu
            node = t.RootNode
            while node is not None:
                nxt = node.NextSiblingNode
                t.DeleteNode(node)
                node = nxt
            opt = NXOpen.BlockStyler.Tree.NodeInsertOption.Last
            for r in rows:
                node = t.CreateNode(r[0])
                self.insert_root_node(t, node, opt)
                for col in (1, 2, 3, 4, 5, 6):
                    node.SetColumnDisplayText(col, r[col])
        except Exception as ex:
            # Liste çalışmazsa ana işi engellemesin: listeyi kapat, bir kez uyar
            self.pointList = None
            self.theUI.NXMessageBox.Show("Point List", NXOpen.NXMessageBox.DialogType.Warning,
                "The point list cannot be shown and has been turned off.\n"
                "The table and point numbers still work normally.\n\nError: " + str(ex))

    def insert_root_node(self, t, node, opt):
        # Üst seviyeye satır ekler. "Boş node" NX sürümüne göre farklı yazılıyor,
        # çalışan ilk yöntem hatırlanır.
        if getattr(self, "_insert_way", None) is not None:
            return self._insert_way(t, node, opt)
        ways = []
        null_node = getattr(NXOpen.BlockStyler.Node, "Null", None)
        if null_node is not None:
            ways.append(lambda t, n, o: t.InsertNode(n, null_node, null_node, o))
        ways.append(lambda t, n, o: t.InsertNode(n, None, None, o))
        last_err = None
        for way in ways:
            try:
                way(t, node, opt)
                self._insert_way = way
                return
            except Exception as ex:
                last_err = ex
        raise last_err

    # ------------------------------------------------------------------
    # v1.6 Referans / toleranslı / toleranssız hücre biçimi
    # ------------------------------------------------------------------
    # ---- v1.23 özel kodlar ----
    #   ALL = bütün noktalar, FIRST / LAST = ilk / son nokta
    #   FIT = seçilen fitting noktaları, END = path uçları, CORNER = köşeler (Faz 2 ve 3)
    #   ! = hariç tut:  "ALL !1"
    GROUP_CODES = {"FIT": "fit", "END": "uc", "CORNER": "kose"}

    @staticmethod
    def rule_context(rows, strict=True):
        # Kodların hangi noktalara denk geldiğini bulmak için satırların özeti.
        # strict=False (önizleme): seçim yarımken "eşleşen nokta yok" hatası verme
        return {"count": len(rows), "kinds": [r.get("kind") for r in rows],
                "radii": {i: r["radius"] for i, r in enumerate(rows, 1) if r.get("radius") is not None},
                "strict": strict}

    @staticmethod
    def _norm_code(tok):
        # Büyük/küçük harf ve Türkçe i/ı farkını yok say ("FİT" → "FIT")
        return tok.replace("ı", "i").replace("İ", "I").upper()

    @classmethod
    def _expand_token(cls, tok, field_name, ctx):
        # Tek bir yazımı (5, P5, 3-9, 3-LAST, ALL, FIT ...) nokta numaralarına çevirir
        count = ctx["count"] if ctx else None
        def number(t):
            if ctx and t in ("FIRST", "LAST"):
                return 1 if t == "FIRST" else count
            return int(t.lstrip("P"))
        t = cls._norm_code(tok)
        if ctx and t == "ALL":
            return set(range(1, count + 1))
        if ctx and t in ("FIRST", "LAST") and count == 0:
            return set()
        if ctx and t in cls.GROUP_CODES:
            if count and not any(ctx["kinds"]):
                raise Exception(f"'{field_name}' field: '{t}' works only in Phase 2 and 3.\n"
                                "In Phase 1 use point numbers, ALL, FIRST or LAST.")
            nums = {i for i, k in enumerate(ctx["kinds"], 1) if k == cls.GROUP_CODES[t]}
            if not nums and ctx["strict"]:
                raise Exception(f"'{field_name}' field: there is no '{t}' point in the table.")
            return nums
        try:
            if "-" in t:
                a, b = t.split("-", 1)
                first, last = number(a), number(b)
                if first > last:
                    raise ValueError
                return set(range(first, last + 1))
            return {number(t)}
        except ValueError:
            raise Exception(f"'{field_name}' field: invalid value '{tok}'\n"
                            "Example: 2, 10  or  3-9  or  ALL !1\n"
                            "Codes: ALL, FIRST, LAST, FIT, END, CORNER")

    @classmethod
    def split_points(cls, text, field_name, ctx=None):
        # Dönüş: (yazılan noktalar, "!" ile hariç tutulanlar)
        text = re.sub(r"\s*-\s*", "-", (text or "").strip())      # "3 - 9" → "3-9"
        text = re.sub(r"\s*!\s*", " !", text)                    # "ALL!1", "ALL ! 1" → "ALL !1"
        include, exclude = set(), set()
        for tok in re.split(r"[,;\s]+", text):
            if not tok:
                continue
            if tok.startswith("!"):
                nums = cls._expand_token(tok[1:], field_name, ctx)
                wrong = [n for n in nums if ctx and not 1 <= n <= ctx["count"]]
                if wrong and ctx["strict"]:
                    raise Exception(f"'{field_name}' field: '{tok}' does not exist. "
                                    f"The table has {ctx['count']} points.")
                exclude |= nums
            else:
                include |= cls._expand_token(tok, field_name, ctx)
        return include, exclude

    @classmethod
    def parse_point_list(cls, text, field_name, ctx=None):
        # "2, 10", "3-9" veya "ALL !1" gibi yazımları nokta numarası kümesine çevirir
        include, exclude = cls.split_points(text, field_name, ctx)
        if exclude and not re.sub(r"!\s*[^,;\s]+", "", text).strip(" ,;"):
            raise Exception(f"'{field_name}' field: '!' only removes points, nothing is selected.\n"
                            "Example: ALL !1")
        return include - exclude

    @classmethod
    def _by_priority(cls, entries):
        # Aynı alanda: ALL < FIT/END/CORNER < numara, FIRST, LAST. Sonra işlenen kazanır.
        def rank(entry):
            toks = [cls._norm_code(t) for t in re.split(r"[,\s]+", re.sub(r"!\s*[^,\s]+", " ", entry[0])) if t]
            return 0 if "ALL" in toks else 1 if any(t in cls.GROUP_CODES for t in toks) else 2
        return sorted(entries, key=rank)

    @classmethod
    def parse_tol_overrides(cls, text, ctx=None):
        # "11=0,5; 12-14=0,3" → {11: 0.5, 12: 0.3, 13: 0.3, 14: 0.3};  "CORNER=1; LAST=0,5"
        entries = []
        for part in re.split(r"[;\n]+", re.sub(r"[ \t]*=[ \t]*", "=", text or "")):
            part = part.strip()
            while part:
                m = re.match(r"([^=]+)=(-?\s*[^\s=]+)(?=\s|$)", part)
                if not m:
                    if "=" in part:
                        raise Exception(f"'Custom Tolerance' field: invalid value '{part}'\n"
                                        "Example: 11=0,5; 12-14=0,3")
                    raise Exception(f"'Custom Tolerance' field: missing '=' in '{part}'\n"
                                    "Example: 11=0,5; 12-14=0,3")
                entries.append((m.group(1), m.group(2).replace(" ", "")))
                part = part[m.end():].strip()
        result = {}
        for pts, val in cls._by_priority(entries):
            try:
                tol = float(val.replace(",", "."))
            except ValueError:
                raise Exception(f"'Custom Tolerance' field: invalid tolerance '{val}'")
            if not 0 <= tol < float("inf"):
                raise Exception(f"'Custom Tolerance' field: tolerance cannot be negative: '{pts.strip()}={val}'")
            for n in cls.parse_point_list(pts, "Custom Tolerance", ctx):
                result[n] = tol
        return result

    @classmethod
    def parse_radius_values(cls, text, ctx=None):
        # "4-9=50,8±1,5; 12=38; 14=(25)" →
        #   {4..9: (50.8, 1.5, False), 12: (38, None, False), 14: (25, None, True)}
        # ± yerine +- veya +/- de yazılabilir. Tolerans yazılmazsa genel tolerans,
        # ±0 yazılırsa toleranssız, parantez içinde yazılırsa referans.
        # Otomatik R'yi (Faz 2 ve 3) koruyan yazımlar: "ALL=REF", "ALL=±1"
        entries = []
        for entry in re.split(r"[;\n]+", text or ""):
            if not entry.strip():
                continue
            if "=" not in entry:
                raise Exception(f"'Radius' field: missing '=' in '{entry.strip()}'\n"
                                "Example: 4-9=50,8±1,5; 12=38")
            pts, val = entry.split("=", 1)
            entries.append((pts, re.sub(r"\s+", "", val)))
        result = {}
        for pts, val in cls._by_priority(entries):
            nums = cls.parse_point_list(pts, "Radius", ctx)
            only_tol = re.fullmatch(r"(?:±|\+/-|\+-)(\d+(?:[.,]\d+)?)", val)
            if only_tol or cls._norm_code(val) == "REF":
                radii = ctx["radii"] if ctx else {}
                found = [n for n in nums if n in radii]
                if not found and ctx and ctx["strict"]:
                    raise Exception(f"'Radius' field: no automatic R for '{pts.strip()}={val}'.\n"
                                    "REF and ±tolerance need an R from an arc (Phase 2 and 3, CORNER points).")
                for n in found:
                    result[n] = ((radii[n], float(only_tol.group(1).replace(",", ".")), False) if only_tol
                                 else (radii[n], None, True))
                continue
            ref = val.startswith("(") and val.endswith(")")
            if ref:
                val = val[1:-1]
            m = re.fullmatch(r"(-?\d+(?:[.,]\d+)?)(?:(?:±|\+/-|\+-)(\d+(?:[.,]\d+)?))?", val)
            if not m:
                raise Exception(f"'Radius' field: invalid value '{val}'\n"
                                "Example: 4-9=50,8±1,5; 12=38; ALL=REF")
            r = float(m.group(1).replace(",", "."))
            tol = float(m.group(2).replace(",", ".")) if m.group(2) else None
            for n in nums:
                result[n] = (r, tol, ref)
        return result

    def radius_text(self, index, rules, auto_radius=None):
        # Öncelik: elle girilen değer > otomatik R (Faz 2) > "-"
        item = rules["radius"].get(index)
        if item is None and auto_radius is not None:
            item = (auto_radius, None, False)  # otomatik R, genel toleransla
        if item is None:
            return "-"                       # bu noktada radius yok
        r, tol, ref = item
        v = self.fmt(r)
        if ref:
            return f"({v})"
        if tol is None:
            tol = rules["default"]           # tolerans yazılmadıysa genel tolerans
        if tol == 0:
            return v
        return f"{v} ± {self.fmt(tol)}"

    def get_point_rules(self, rows, strict=True):
        # rows: tablodaki satırlar (ALL, LAST, FIT ... kodları bunlara göre çözülür)
        ctx = self.rule_context(rows, strict)
        def text_of(block):
            return block.Value if block is not None else ""
        if self.double_value(self.tolerance, 1.5) < 0:
            raise Exception("'Tolerance' field cannot be negative.")
        ref, not_ref = self.split_points(text_of(self.refPoints), "Reference Points", ctx)
        return {
            "ref": ref - not_ref,
            "not_ref": not_ref,       # "!END" → otomatik referans da yapma
            "plain": self.parse_point_list(text_of(self.plainPoints), "Points Without Tolerance", ctx),
            "tol": self.parse_tol_overrides(text_of(self.tolOverrides), ctx),
            "radius": self.parse_radius_values(text_of(self.radiusValues), ctx),
            "default": self.double_value(self.tolerance, 1.5),
        }

    def check_point_numbers(self, rules, count):
        # Tabloda olmayan nokta numarası yazılmışsa durdur (önceki tüpten kalmış olabilir)
        bad = []
        for key, name in (("ref", "Reference Points"), ("plain", "Points Without Tolerance"),
                          ("tol", "Custom Tolerance"), ("radius", "Radius")):
            wrong = [n for n in rules[key] if not 1 <= n <= count]
            if wrong:
                bad.append(f"'{name}' field: " + self.points_text(wrong))
        if bad:
            raise Exception(f"The table has {count} points (P1-P{count}). These points do not exist:\n"
                            + "\n".join(bad)
                            + "\n\nValues from the previous tube may still be in these fields. Check all of them.")

    def position_warnings(self, rows):
        # Tabloyu durdurmayan uyarılar: P1 orijinde mi, çalışma part'ı inç mi
        out = []
        if rows and any(abs(v) > 0.01 for v in rows[0]["local"]):
            out.append("WARNING: P1 is not at the origin of the selected CSYS (" +
                       "; ".join(self.fmt(v) for v in rows[0]["local"]) +
                       "). If this is not intended, select another CSYS, or right-click the list and "
                       "choose 'CSYS: calculate automatically'.")
        if self.part_is_inch(self.__dict__.get("workPart")):
            out.append("WARNING: The work part is in inches, table values may be in inches.")
        return out

    @staticmethod
    def part_is_inch(part):
        # True: inç, False: mm, None: okunamadı
        try:
            units = NXOpen.BasePart.Units
            if part.PartUnits == units.Inches:
                return True
            if part.PartUnits == units.Millimeters:
                return False
        except Exception:
            pass
        return None

    @staticmethod
    def point_kind(index, rules, row_default=None):
        # Öncelik: dialog alanları (referans > toleranssız > özel tolerans)
        #          > satırın varsayılanı (Faz 2: fitting kaynak ucu = referans) > genel tolerans
        if index in rules["ref"]:
            return "ref", None
        if index in rules["plain"]:
            return "plain", None
        if index in rules["tol"]:
            return "tol", rules["tol"][index]
        if row_default == "ref" and index not in rules.get("not_ref", ()):
            return "ref", None
        return "tol", rules["default"]

    def cell_text(self, index, value, rules, row_default=None):
        v = self.fmt(value)
        kind, tol = self.point_kind(index, rules, row_default)
        if kind == "ref":
            return f"({v})"
        if kind == "plain":
            return v
        return f"{v} ± {self.fmt(tol)}"

    def get_table_of_section(self, section):
        # Tablo bölümünden (TableSection) tablonun kendisini bulur
        tabnote = self.ufs.Tabnot.AskTabularNoteOfSection(section.Tag)
        table = NXOpen.TaggedObjectManager.GetTaggedObject(tabnote)
        return table, tabnote

    def cell_tag(self, tabnote, row, col):
        row_tag = self.ufs.Tabnot.AskNthRow(tabnote, row)
        col_tag = self.ufs.Tabnot.AskNthColumn(tabnote, col)
        return self.ufs.Tabnot.AskCellAtRowCol(row_tag, col_tag)

    def merge_cells(self, tabnote, row1, col1, row2, col2):
        # (row1,col1)'den (row2,col2)'ye kadar olan hücreleri birleştirir
        try:
            self.ufs.Tabnot.MergeCells(self.cell_tag(tabnote, row1, col1),
                                       self.cell_tag(tabnote, row2, col2))
            return True
        except Exception:
            return False

    @staticmethod
    def set_zero_display(cell_style):
        # Yalnızca sıfır içeren hücreyi ("0,00") NX, tablo ayarına göre "-" gösterebilir
        # (Cell Settings > Zero Display = Dash). Tabloda her zaman 0,00 görünsün.
        A = NXOpen.Annotations
        kinds = getattr(A.TableCellStyleBuilder, "ZeroDisplayType", None) or A.TableCellStyleBuilderZeroDisplayType
        cell_style.ZeroDisplay = kinds.Zero

    def apply_fit_methods(self, tabnote, rows, cols):
        # NX journal'ındaki yöntem: her hücre için TableEditSettingsBuilder
        fit_type = NXOpen.Annotations.TableCellStyleBuilder.FitMethodType
        methods = [getattr(fit_type, name) for name in TABLE_FIT_METHODS]
        done, failed = set(), 0
        for r in range(rows):
            for c in range(cols):
                try:
                    tag = self.cell_tag(tabnote, r, c)
                    if tag in done:          # birleştirilmiş hücre: bir kez yeter
                        continue
                    done.add(tag)
                    cell = NXOpen.TaggedObjectManager.GetTaggedObject(tag)
                    builder = self.workPart.SettingsManager.CreateTableEditSettingsBuilder([cell])
                    try:
                        builder.TableCell.SetFitMethods(methods)
                        try:
                            self.set_zero_display(builder.TableCell)
                        except Exception as ex:
                            self._zero_error = str(ex)
                        builder.Commit()
                    finally:
                        builder.Destroy()
                except Exception:
                    failed += 1
        return failed

    def set_cell(self, table, tabnote, row, col, text):
        # Satır/sütun numarasıyla hücreyi bulup yazar (0'dan başlar)
        cell = NXOpen.TaggedObjectManager.GetTaggedObject(self.cell_tag(tabnote, row, col))
        table.EditCellText(cell, text)

    def get_table_origin(self):
        # Tablo konumu seçildiyse onu, seçilmediyse eski sabit konumu kullan
        if self.__dict__.get("_auto_origin") is not None:       # otomatik resim: yeri program seçer
            return self._auto_origin
        if self.tablePoint is not None:
            p = self.tablePoint.Point
            if abs(p.X) + abs(p.Y) + abs(p.Z) > 1e-9:
                return NXOpen.Point3d(p.X, p.Y, 0.0)
        return NXOpen.Point3d(-300.0, -20.0, 0.0)

    def ok_cb(self):
        errorCode = 0
        try:
            # Apply işlemini çağır
            self._closing = True
            errorCode = self.apply_cb()
        except Exception as ex:
            # ---- Enter your exception handling code here -----
            errorCode = 1
            self.theUI.NXMessageBox.Show("Block Styler", NXOpen.NXMessageBox.DialogType.Error, str(ex))
        finally:
            self._closing = False

        return errorCode

    # Note'ların konacağı drafting view'u bulur
    def sheet_view_names(self):
        try:
            return [v.Name for v in self.workPart.DrawingSheets.CurrentDrawingSheet.GetDraftingViews()]
        except Exception:
            return []

    @staticmethod
    def view_scale_text(view):
        try:
            sc = view.Style.General.Scale
            return f" (scale {sc:g})"
        except Exception:
            return ""

    def get_drafting_view(self, view_name=None):
        sheet = self.workPart.DrawingSheets.CurrentDrawingSheet
        if sheet is None:
            raise Exception("No drawing sheet is open. Open the sheet in Drafting first.")
        views = sheet.GetDraftingViews()
        if not views:
            raise Exception("No view found on the sheet.")
        if view_name:
            for v in views:
                if v.Name.upper() == view_name.upper():
                    return v
            raise Exception(f"View '{view_name}' was not found.\n"
                            "Views on the sheet: " + ", ".join(v.Name for v in views))
        return views[0]  # isim verilmezse sheet'teki ilk view

    # Mutlak model koordinatını (3D) drawing sheet koordinatına (2D) çevirir
    def model_to_drawing(self, view, model_pt):
        xy = self.ufs.View.MapModelToDrawing(view.Tag, [model_pt.X, model_pt.Y, model_pt.Z])
        k = self.map_unit_factor(view)
        return NXOpen.Point3d(xy[0] * k, xy[1] * k, 0.0)

    def map_unit_factor(self, view):
        # MapModelToDrawing bazı dosyalarda sonucu İNÇ olarak veriyor, notlar ise mm
        # bekliyor. Model uzayında 100 mm'lik üç adımın sheet'teki boyunu ölçüp,
        # view ölçeğiyle karşılaştırarak birimi buluruz (1 veya 25,4).
        cache = self.__dict__.setdefault("_unit_factor", {})
        if view.Tag in cache:
            return cache[view.Tag]
        m = lambda x, y, z: self.ufs.View.MapModelToDrawing(view.Tag, [x, y, z])
        b = m(0.0, 0.0, 0.0)
        total = 0.0
        for d in ((100.0, 0.0, 0.0), (0.0, 100.0, 0.0), (0.0, 0.0, 100.0)):
            q = m(*d)
            total += (q[0] - b[0]) ** 2 + (q[1] - b[1]) ** 2
        measured = (total / 2.0) ** 0.5 / 100.0   # sheet birimi / model mm
        try:
            scale = view.Style.General.Scale
        except Exception:
            scale = 1.0
        factor = 1.0
        if measured > 0 and scale > 0:
            ratio = scale / measured
            if abs(ratio - 25.4) < 1.0:
                factor = 25.4          # sonuç inç gelmiş → mm'ye çevir
            elif abs(ratio - 1 / 25.4) < 0.01:
                factor = 1 / 25.4
        cache[view.Tag] = factor
        return factor

    @staticmethod
    def points_text(nums):
        # {2,3,4,10} → "P2-P4, P10"
        nums = sorted(nums)
        if not nums:
            return "none"
        parts, start, prev = [], nums[0], nums[0]
        for n in nums[1:] + [None]:
            if n is not None and n == prev + 1:
                prev = n
                continue
            parts.append(f"P{start}" if start == prev else f"P{start}-P{prev}")
            if n is not None:
                start = prev = n
        return ", ".join(parts)

    def write_summary(self, lw, count, notes_on, note_view, rules, table_size):
        lw.WriteLine("")
        lw.WriteLine("=" * 45)
        lw.WriteLine("SUMMARY")
        lw.WriteLine("=" * 45)
        lw.WriteLine(f"Point count       : {count}")
        if self.selected_tube_body() is not None:
            order_text = "along the path (Phase 3)"
        elif self.is_faz2():
            order_text = "along the path (Phase 2)"
        elif self.toggle_value(self.autoSortToggle, False):
            order_text = "automatic (nearest point)"
        else:
            order_text = "selection order"
        if self.is_faz2() and getattr(self, "fit_order", None):
            order_text += ", fitting order edited"
        lw.WriteLine("Order             : " + order_text)
        lw.WriteLine("CSYS              : " + self.csys_text())
        if self.__dict__.get("_csys_saved"):
            lw.WriteLine("CSYS object       : " + self._csys_saved)
        if self.__dict__.get("_points_text"):
            lw.WriteLine("Model points      : " + self._points_text)
        if self.__dict__.get("_view_text"):
            lw.WriteLine("Tube view         : " + self._view_text)
        for line in self.__dict__.get("_view_lines") or []:
            lw.WriteLine(line)
        if notes_on and note_view is not None:
            loose = self.__dict__.get("_loose_notes") or []
            lw.WriteLine(f"Point numbers     : P1-P{count} created ({note_view.Name})" +
                         ("" if loose else ", attached to the model points"))
            if loose:
                lw.WriteLine("WARNING: Not attached to a model point: " +
                             self.points_text([i for i, _ in loose]) + f" ({loose[0][1]})")
        else:
            lw.WriteLine("Point numbers     : off")
        if table_size:
            r, c = table_size
            lw.WriteLine(f"Table             : created ({r} rows x {c} columns)")
        else:
            lw.WriteLine("Table             : off")
        lw.WriteLine("General tolerance : ± " + self.fmt(rules["default"]))
        lw.WriteLine("Reference         : " + self.points_text(rules["ref"]))
        lw.WriteLine("No tolerance      : " + self.points_text(rules["plain"]))
        lw.WriteLine("Custom tolerance  : " + self.points_text(rules["tol"].keys()))
        parts = []
        if rules.get("auto_radius"):
            parts.append(self.points_text(rules["auto_radius"]) + " (automatic)")
        if rules["radius"]:
            parts.append(self.points_text(rules["radius"].keys()) + (" (manual)" if parts else ""))
        lw.WriteLine("Radius            : " + (", ".join(parts) or "none"))
        lw.WriteLine(f"Version           : tube_c {VERSION}")

    @staticmethod
    def layout_labels(points, texts, size, offset):
        # Her etiket için noktanın çevresinde 8 yön dener; başka etiketlere ve
        # noktalara çarpmayan ilk yeri seçer. Hepsi doluysa mesafeyi artırır.
        # points: sheet üzerindeki (x, y), sonuç: etiket merkezleri (x, y)
        dirs = [(1, 1), (-1, 1), (1, -1), (-1, -1), (1.4, 0), (-1.4, 0), (0, 1.4), (0, -1.4)]
        pad = size * 0.3
        dot_r = size * 0.4
        placed = []                                   # (xmin, ymin, xmax, ymax)

        def box(cx, cy, text):
            w = len(text) * size * 0.75 / 2 + pad
            h = size / 2 + pad
            return (cx - w, cy - h, cx + w, cy + h)

        def hits(b):
            for o in placed:
                if b[0] < o[2] and b[2] > o[0] and b[1] < o[3] and b[3] > o[1]:
                    return True
            for (px, py) in points:                   # yazı başka bir noktanın üstüne gelmesin
                if b[0] - dot_r < px < b[2] + dot_r and b[1] - dot_r < py < b[3] + dot_r:
                    return True
            return False

        result = []
        for (px, py), text in zip(points, texts):
            chosen = None
            for mult in (1.0, 1.6, 2.3, 3.2):
                for dx, dy in dirs:
                    cx, cy = px + dx * offset * mult, py + dy * offset * mult
                    b = box(cx, cy, text)
                    if not hits(b):
                        chosen = (cx, cy, b)
                        break
                if chosen:
                    break
            if chosen is None:                        # yer yoksa varsayılan yön
                cx, cy = px + offset, py + offset
                chosen = (cx, cy, box(cx, cy, text))
            placed.append(chosen[2])
            result.append((chosen[0], chosen[1]))
        return result

    @staticmethod
    def note_arrowhead():
        # NOTE_ARROWHEAD'deki adı dener; sürümde yoksa sıradakine geçer
        types = NXOpen.Annotations.LeaderData.ArrowheadType
        for name in (NOTE_ARROWHEAD, "FilledDot", "Dot", "FilledArrow"):
            if hasattr(types, name):
                return getattr(types, name)
        return types.FilledArrow

    # Seçili pointlere draft ortamında 1, 2, 3... notlarını atar
    # model_pt: noktanın MUTLAK koordinatı (point.Coordinates), CSYS'ye dönüştürülmüş değil
    def point_note(self, index, model_pt, view, offset_x=8.0, offset_y=8.0, note_xy=None):
        # Numarayı modeldeki TABLE_P noktasına bağlar; olmazsa sheet üzerindeki konuma koyar
        point = (self.__dict__.get("_note_points") or {}).get(index)
        if point is not None:
            mark = self.theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "Point Note")
            try:
                return self.create_point_note(index, model_pt, view, offset_x, offset_y, note_xy, point)
            except Exception as ex:
                self.theSession.UndoToMark(mark, None)
                self.__dict__.setdefault("_loose_notes", []).append((index, str(ex)))
        else:
            self.__dict__.setdefault("_loose_notes", []).append((index, "no model point"))
        return self.create_point_note(index, model_pt, view, offset_x, offset_y, note_xy)

    def create_point_note(self, index, model_pt, view, offset_x, offset_y, note_xy, point=None):
        try:
            markId1 = self.theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "Point Note")

            draw_pt = self.model_to_drawing(view, model_pt)  # noktanın sheet üzerindeki yeri
            if note_xy is None:
                note_xy = (draw_pt.X + offset_x, draw_pt.Y + offset_y)

            draftingNoteBuilder1 = self.workPart.Annotations.CreateDraftingNoteBuilder(NXOpen.Annotations.SimpleDraftingAid.Null)
            draftingNoteBuilder1.TextAlignment = NXOpen.Annotations.DraftingNoteBuilder.TextAlign.Top
            draftingNoteBuilder1.VerticalText = False

            text1 = [None] * 1
            text1[0] = f"P{index}"
            draftingNoteBuilder1.Text.TextBlock.SetText(text1)
            draftingNoteBuilder1.Style.LetteringStyle.GeneralTextSize = NOTE_TEXT_SIZE
            draftingNoteBuilder1.Origin.Anchor = NXOpen.Annotations.OriginBuilder.AlignmentPosition.MidCenter

            leaderData1 = self.workPart.Annotations.CreateLeaderData()
            leaderData1.StubSize = 6.0
            leaderData1.Arrowhead = self.note_arrowhead()
            leaderData1.VerticalAttachment = NXOpen.Annotations.LeaderVerticalAttachment.Center
            # Yazı noktanın solundaysa leader yazının sağından, sağındaysa solundan çıkar
            leaderData1.StubSide = (NXOpen.Annotations.LeaderSide.Right if note_xy[0] < draw_pt.X
                                    else NXOpen.Annotations.LeaderSide.Left)
            draftingNoteBuilder1.Leader.Leaders.Append(leaderData1)

            if point is not None:
                # Ok ucu modeldeki Point nesnesine bağlı (görünüm + model koordinatı)
                leaderData1.Leader.SetValue(NXOpen.InferSnapType.SnapType.Exist, point, view, point.Coordinates,
                                            NXOpen.TaggedObject.Null, NXOpen.View.Null, NXOpen.Point3d(0.0, 0.0, 0.0))
            else:
                # Ok ucu: noktanın drawing üzerindeki yeri
                leaderData1.Leader.SetValue(NXOpen.InferSnapType.SnapType.NotSet, NXOpen.TaggedObject.Null, NXOpen.View.Null, draw_pt, NXOpen.TaggedObject.Null, NXOpen.View.Null, draw_pt)

            # Not yazısı: noktanın biraz sağ-üstü
            note_pt = NXOpen.Point3d(note_xy[0], note_xy[1], 0.0)
            draftingNoteBuilder1.Origin.Origin.SetValue(NXOpen.TaggedObject.Null, NXOpen.View.Null, note_pt)
            draftingNoteBuilder1.Origin.SetInferRelativeToGeometry(False)

            nXObject1 = draftingNoteBuilder1.Commit()
            draftingNoteBuilder1.Destroy()

            self.theSession.SetUndoMarkName(markId1, "Point Note")
            return

        except Exception as ex:
            # Hata üstteki fonksiyona iletilir; orada tek mesaj gösterilip geri alınır
            raise Exception(f"Point number P{index} could not be created: {ex}")

    # ==================================================================
    # FAZ 2 — KAYNAK: Tube path eğrilerinden nokta listesi
    #   Eğriler → segment (doğru/yay) → zincir → uç + köşe noktaları (+R)
    #   Kurallar: "Tüp Modelleme Kuralları" dokümanı (M1–M8, N1)
    # ==================================================================
    PATH_TOL = 0.01          # mm: uç uca bağlantı toleransı (M4)
    MIN_LEN = 0.1            # mm: en kısa eğri (M6)
    TANGENT_TOL_DEG = 0.5    # derece: yay-doğru teğetlik toleransı (M3)

    # ---- küçük vektör yardımcıları (tuple (x, y, z)) ----
    @staticmethod
    def _v(p):
        if isinstance(p, (tuple, list)):
            return (float(p[0]), float(p[1]), float(p[2]))
        return (p.X, p.Y, p.Z)

    @staticmethod
    def _sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])

    @staticmethod
    def _add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])

    @staticmethod
    def _mul(a, k): return (a[0] * k, a[1] * k, a[2] * k)

    @staticmethod
    def _dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]

    @classmethod
    def _len(cls, a): return cls._dot(a, a) ** 0.5

    @classmethod
    def _unit(cls, a):
        n = cls._len(a)
        return (a[0] / n, a[1] / n, a[2] / n) if n > 1e-12 else (0.0, 0.0, 0.0)

    @classmethod
    def _dist(cls, a, b): return cls._len(cls._sub(a, b))

    # ---- NX eğrisinden segment ----
    def curve_segment(self, c):
        # Doğru veya yayı {"type","p0","p1","t0","t1","r","len","obj"} sözlüğüne çevirir
        kind = type(c).__name__.lower()
        if kind not in ("line", "arc"):
            raise Exception(f"M2: The path may contain only lines and arcs. One selected curve is: {type(c).__name__}.")
        p0 = t0 = p1 = t1 = None
        try:
            # UF eğri değerlendirme: parametre 0 = başlangıç, 1 = bitiş
            r0 = self.ufs.Modl.AskCurveProps(c.Tag, 0.0)
            r1 = self.ufs.Modl.AskCurveProps(c.Tag, 1.0)
            p0, t0 = self._v(r0[0]), self._unit(self._v(r0[1]))
            p1, t1 = self._v(r1[0]), self._unit(self._v(r1[1]))
        except Exception:
            p0 = None
        if p0 is None:
            if kind == "line":
                p0, p1 = self._v(c.StartPoint), self._v(c.EndPoint)
                t0 = t1 = self._unit(self._sub(p1, p0))
            else:
                import math
                cen, R, m = self._v(c.CenterPoint), c.Radius, c.Matrix.Element
                X, Y = (m.Xx, m.Xy, m.Xz), (m.Yx, m.Yy, m.Yz)
                def at(a):
                    return (self._add(cen, self._add(self._mul(X, R * math.cos(a)), self._mul(Y, R * math.sin(a)))),
                            self._unit(self._add(self._mul(X, -math.sin(a)), self._mul(Y, math.cos(a)))))
                (p0, t0), (p1, t1) = at(c.StartAngle), at(c.EndAngle)
        seg = {"type": kind, "p0": p0, "p1": p1, "t0": t0, "t1": t1,
               "r": float(c.Radius) if kind == "arc" else None, "obj": c}
        try:
            seg["len"] = float(c.GetLength())
        except Exception:
            seg["len"] = self._dist(p0, p1)
        return seg

    # ---- zincir ----
    @classmethod
    def _flip(cls, s):
        f = dict(s)
        f["p0"], f["p1"] = s["p1"], s["p0"]
        f["t0"], f["t1"] = cls._mul(s["t1"], -1), cls._mul(s["t0"], -1)
        return f

    @classmethod
    def chain_segments(cls, segs, tol=None):
        # Segmentleri uç uca dizer, gerekirse ters çevirir. Kural ihlalinde Exception.
        tol = cls.PATH_TOL if tol is None else tol
        if not segs:
            raise Exception("No path curve selected.")
        for i, s in enumerate(segs, 1):
            if s["len"] < cls.MIN_LEN:
                raise Exception(f"M6: Curve {i} is too short ({s['len']:.3f} mm < {cls.MIN_LEN} mm).".replace(".", ",", 2))
        ends = [(i, k, s[k]) for i, s in enumerate(segs) for k in ("p0", "p1")]
        # her uç için diğer segmentlerde eşleşen uçlar
        def matches(i, p):
            return [(j, k) for j, k, q in ends if j != i and cls._dist(p, q) <= tol]
        degree = {}
        for i, k, p in ends:
            m = matches(i, p)
            if len(m) > 1:
                raise Exception(f"M5: The path branches ({len(m) + 1} curves meet at {cls.fmt_pt(p)}).")
            degree[(i, k)] = len(m)
        free = [(i, k) for (i, k), d in degree.items() if d == 0]
        if len(free) != 2:
            # kopukluk: en yakın iki serbest ucu bul
            msg = "The path is a closed loop." if not free else ""
            if len(free) > 2:
                pts = [(i, k, segs[i][k]) for i, k in free]
                best = min(((cls._dist(a[2], b[2]), a, b) for x, a in enumerate(pts) for b in pts[x + 1:]
                            if a[0] != b[0]), default=None)
                if best:
                    msg = (f"The path is broken: gap between {cls.fmt_pt(best[1][2])} and {cls.fmt_pt(best[2][2])} is "
                           f"{best[0]:.3f}".replace(".", ",") + " mm.")
            raise Exception("M4: " + msg)
        # bir serbest uçtan başlayıp yürü
        i, k = free[0]
        chain, used = [], set()
        cur = segs[i] if k == "p0" else cls._flip(segs[i])
        chain.append(cur); used.add(i)
        while len(used) < len(segs):
            nxt = [(j, kk) for j, kk, q in ends if j not in used and cls._dist(cur["p1"], q) <= tol]
            if not nxt:
                raise Exception(f"M4: The path is broken: no curve continues after {cls.fmt_pt(cur['p1'])}.")
            j, kk = nxt[0]
            cur = segs[j] if kk == "p0" else cls._flip(segs[j])
            chain.append(cur); used.add(j)
        return chain

    @staticmethod
    def fmt_pt(p):
        return "(" + ", ".join(f"{v:.2f}".replace(".", ",") for v in p) + ")"

    # ---- köşe noktaları ----
    @classmethod
    def _line_closest(cls, p, d, q, e):
        # p + s*d ve q + u*e doğrularının birbirine en yakın noktalarının ortası
        w = cls._sub(p, q)
        a, b, c = cls._dot(d, d), cls._dot(d, e), cls._dot(e, e)
        dd, ee = cls._dot(d, w), cls._dot(e, w)
        den = a * c - b * b
        if abs(den) < 1e-12:
            return None
        s = (b * ee - c * dd) / den
        u = (a * ee - b * dd) / den
        return cls._mul(cls._add(cls._add(p, cls._mul(d, s)), cls._add(q, cls._mul(e, u))), 0.5)

    @classmethod
    def path_points(cls, chain):
        # Zincirden tablo noktaları: başlangıç, her yayın köşesi (R ile), bitiş.
        # Dönüş: (noktalar, uyarılar); nokta = {"p": (x,y,z), "r": R veya None, "kind": "uc"/"kose"}
        import math
        warns = []
        tol_cos = math.cos(math.radians(cls.TANGENT_TOL_DEG))
        pts = [{"p": chain[0]["p0"], "r": None, "kind": "uc", "obj": chain[0].get("obj")}]
        for n, s in enumerate(chain):
            prev = chain[n - 1] if n > 0 else None
            nxt = chain[n + 1] if n + 1 < len(chain) else None
            if s["type"] == "line":
                if prev is not None and prev["type"] == "line":
                    if cls._dot(prev["t1"], s["t0"]) > tol_cos:
                        warns.append(f"M7: Two collinear lines meet at {cls.fmt_pt(s['p0'])} (merged).")
                    else:
                        raise Exception(f"M3: Two lines meet at {cls.fmt_pt(s['p0'])} without an arc (sharp corner).")
                continue
            # yay: komşu doğrulara teğet mi?
            for nb, t_arc, t_nb, where in ((prev, s["t0"], prev["t1"] if prev else None, s["p0"]),
                                           (nxt, s["t1"], nxt["t0"] if nxt else None, s["p1"])):
                if nb is None:
                    continue
                if nb["type"] == "arc":
                    warns.append(f"M3: Two arcs meet at {cls.fmt_pt(where)} (no straight section between them).")
                elif cls._dot(t_arc, t_nb) < tol_cos:
                    raise Exception(f"M3: The arc is not tangent to the adjacent line at {cls.fmt_pt(where)}.")
            if cls._dot(cls._sub(s["p1"], s["p0"]), s["t0"]) < -1e-6 * s["r"]:
                raise Exception(f"M3: The arc at {cls.fmt_pt(s['p0'])} is larger than 180 deg: its corner point cannot be calculated.")
            corner = cls._line_closest(s["p0"], s["t0"], s["p1"], cls._mul(s["t1"], -1))
            if corner is None:
                raise Exception(f"M3: The arc at {cls.fmt_pt(s['p0'])} is 180 deg: its corner point cannot be calculated.")
            pts.append({"p": corner, "r": s["r"], "kind": "kose", "obj": s.get("obj"), "seg": s})   # köşe → yay
        pts.append({"p": chain[-1]["p1"], "r": None, "kind": "uc", "obj": chain[-1].get("obj")})
        return pts, warns

    # ---- FIT_ noktalarını path'e yerleştirme (v1.15) ----
    FIT_WARN_DIST = 0.01   # mm: bundan uzak FIT noktası için uyarı (F2)
    FIT_MAX_DIST = 1.0     # mm: bundan uzaksa eksende değil: port mu diye bakılır, değilse hata

    @classmethod
    def locate_port(cls, chain, p):
        # Eksende olmayan nokta fittingin başka bir portu mu? Tüpün o noktaya en yakın
        # yeri path ucuysa evet; tüpün ortası daha yakınsa hayır (yanlış nokta).
        # Dönüş: ("start"/"end", uca uzaklık) veya None
        side, base = min((("start", chain[0]["p0"]), ("end", chain[-1]["p1"])),
                         key=lambda e: cls._dist(p, e[1]))
        nearest = cls.locate_on_chain(chain, p, extend=False)[1]
        if nearest < cls._dist(p, base) - cls.FIT_MAX_DIST:
            return None
        return side, cls._dist(p, base)

    @classmethod
    def _arc_samples(cls, s, n=48):
        # Yayı n parçalı kirişlerle yaklaşık noktalara böler (sadece sıralama/uzaklık için)
        import math
        p0, p1, t0, R = s["p0"], s["p1"], s["t0"], s["r"]
        chord = cls._sub(p1, p0)
        perp = cls._sub(chord, cls._mul(t0, cls._dot(chord, t0)))
        nrm = cls._unit(perp)
        cen = cls._add(p0, cls._mul(nrm, R))
        u = cls._unit(cls._sub(p0, cen))
        v = t0
        ang = s["len"] / R if R else 0.0
        return [cls._add(cen, cls._add(cls._mul(u, R * math.cos(ang * k / n)), cls._mul(v, R * math.sin(ang * k / n))))
                for k in range(n + 1)]

    @classmethod
    def locate_on_chain(cls, chain, p, extend=True):
        # p noktasının merkez hattı boyunca konumu (s, mm) ve hatta uzaklığı.
        # İlk doğrunun başından öncesi (s < 0) ve son doğrunun sonundan sonrası da sayılır (F2).
        best = None
        s0 = 0.0
        for seg in chain:
            pts = [seg["p0"], seg["p1"]] if seg["type"] == "line" else cls._arc_samples(seg)
            acc = s0
            for a, b in zip(pts, pts[1:]):
                ab = cls._sub(b, a)
                L = cls._len(ab)
                t = 0.0 if L < 1e-12 else max(0.0, min(1.0, cls._dot(cls._sub(p, a), ab) / (L * L)))
                q = cls._add(a, cls._mul(ab, t))
                d = cls._dist(p, q)
                if best is None or d < best[1]:
                    best = (acc + t * L, d)
                acc += L
            s0 += seg["len"]
        total = s0
        if not extend:                      # sadece path'in kendisi
            return best[0], best[1], total
        # uzantılar
        for base, tdir, sign, s_base in ((chain[0]["p0"], chain[0]["t0"], -1, 0.0),
                                         (chain[-1]["p1"], chain[-1]["t1"], 1, total)):
            w = cls._sub(p, base)
            u = cls._dot(w, tdir) * sign
            if u > 0:
                q = cls._add(base, cls._mul(tdir, u * sign))
                d = cls._dist(p, q)
                if d < best[1]:
                    best = (s_base + sign * u, d)
        return best[0], best[1], total

    @classmethod
    def merge_fit_points(cls, chain, path_pts, fit_pts, fit_objs=None, attach=None, hints=None):
        # attach: her nokta için kullanıcının seçtiği yer: "start"/"end" (zincir yönünde),
        #         "tube" (tüpün yanı) veya None (otomatik)
        # hints: fitting gövdesinden gelen noktanın bağlı olduğu uç (kullanıcı seçmediyse)
        # path_pts: path_points() çıktısı; fit_pts: [(x,y,z), ...]
        # Dönüş: (noktalar s sırasıyla, uyarılar). Nokta: {"p","r","kind","s","default"}
        warns = []
        total = sum(seg["len"] for seg in chain)
        # path noktalarının s değerleri: başlangıç 0, köşe = yayın ortası, bitiş = toplam
        s_acc, corner_s = 0.0, []
        for seg in chain:
            if seg["type"] == "arc":
                corner_s.append(s_acc + seg["len"] / 2)
            s_acc += seg["len"]
        items = []
        ci = 0
        for q in path_pts:
            if q["kind"] == "kose":
                s = corner_s[ci]; ci += 1
            else:
                s = 0.0 if not items else total
            items.append(dict(q, s=s, default=None))
        for n, fp in enumerate(fit_pts, 1):
            s, d, _ = cls.locate_on_chain(chain, fp)
            obj = fit_objs[n - 1] if fit_objs and n - 1 < len(fit_objs) else None
            manual = attach[n - 1] if attach else None
            base = {"p": tuple(fp), "r": None, "kind": "fit", "default": None, "obj": obj, "manual": manual}
            at_end = any(it["kind"] == "uc" and cls._dist(it["p"], fp) <= cls.PATH_TOL for it in items)
            if not at_end and (manual or d > cls.FIT_MAX_DIST):
                off = d if d > cls.FIT_MAX_DIST else None
                side = manual or (hints[n - 1] if hints else None) or (cls.locate_port(chain, fp) or (None,))[0]
                if side in ("start", "end"):
                    dist = cls._dist(fp, chain[0]["p0"] if side == "start" else chain[-1]["p1"])
                    items.append(dict(base, s=-dist if side == "start" else total + dist, port=off))
                else:
                    # tüpün yanı: path boyunca en yakın yere konur; kullanıcı seçmediyse belirsiz
                    where, away, _ = cls.locate_on_chain(chain, fp, extend=False)
                    items.append(dict(base, s=min(max(where, 1e-6), total - 1e-6), away=away,
                                      side="tube" if manual else "?"))
                continue
            if d > cls.FIT_WARN_DIST:
                warns.append(f"F2: {cls.fmt_pt(fp)} is off the centerline by " + f"{d:.3f}".replace(".", ",") + " mm (tolerance 0,01 mm).")
            # path ucuyla çakışıyorsa ayrı nokta ekleme
            dup = [it for it in items if it["kind"] == "uc" and cls._dist(it["p"], fp) <= cls.PATH_TOL]
            if dup:
                warns.append(f"{cls.fmt_pt(fp)} is at the path end; listed once.")
                continue
            items.append({"p": tuple(fp), "r": None, "kind": "fit", "s": s, "default": None, "obj": obj})
        items.sort(key=lambda it: it["s"])
        # Fitting'in boruya kaynaklandığı path uçları: dışında FIT noktası varsa referans
        if any(it["kind"] == "fit" and it["s"] < 0 for it in items):
            for it in items:
                if it["kind"] == "uc" and it["s"] == 0.0:
                    it["default"] = "ref"
        if any(it["kind"] == "fit" and it["s"] > total for it in items):
            for it in items:
                if it["kind"] == "uc" and it["s"] == total:
                    it["default"] = "ref"
        return items, warns

    # ---- NX bağlantısı ----
    def selected_path_curves(self):
        # pathCurves bir Select Object ya da Section Builder bloğu olabilir.
        # Section Builder'da Curve Rule (Tangent Curves vb.) kullanılabilir;
        # seçim Section nesnesi olarak gelirse içindeki eğriler çıkarılır.
        blk = getattr(self, "pathCurves", None)
        if blk is None:
            return []
        objs, errors = [], []
        # Seçimi okumanın olası yolları (blok türüne göre değişir), sırayla denenir
        readers = (
            ("GetSelectedObjects", lambda: blk.GetSelectedObjects()),
            ("Properties.SelectedObjects", lambda: blk.GetProperties().GetTaggedObjectVector("SelectedObjects")),
            ("Properties.Section", lambda: [blk.GetProperties().GetTaggedObject("Section")]),
        )
        for name, read in readers:
            try:
                got = [o for o in (read() or []) if o is not None]
            except Exception as ex:
                errors.append(f"{name}: {ex}")
                continue
            if got:
                objs = got
                break
            errors.append(f"{name}: empty")
        curves = []
        for o in objs:
            if type(o).__name__ == "Section":
                try:
                    curves.extend(o.GetOutputCurves())
                    continue
                except Exception as ex:
                    self.log(f"[path] Section curves could not be read: {ex}")
            curves.append(o)
        # aynı eğri iki kez gelirse bir kez say
        seen, unique = set(), []
        for c in curves:
            tag = getattr(c, "Tag", id(c))
            if tag not in seen:
                seen.add(tag)
                unique.append(c)
        return unique

    def build_rows_from_curves(self, curves, origin=None, orientation=None, fit_points=None):
        # KAYNAK (Faz 2): path eğrileri + elle seçilen fitting noktaları.
        # Dönüş: (rows, rapor satırları)
        segs = self.segments_for(curves)
        chain = self.chain_segments(segs)
        pts, warns = self.path_points(chain)
        fit_objs = list(fit_points or [])
        found, fitting_report, fitting_notes = self.ports_of_fittings(chain, fit_objs)
        fit_objs += found
        items, fit_warns = self.merge_fit_points(chain, pts, [self._v(f.Coordinates) for f in fit_objs], fit_objs,
                                                 [getattr(self, "fit_attach", {}).get(getattr(f, "Tag", None))
                                                  for f in fit_objs],
                                                 [getattr(f, "side", None) if isinstance(f, FittingPort) else None
                                                  for f in fit_objs])
        warns += fit_warns
        # N1: P1, CSYS orijinine yakın uç olsun. CSYS yoksa ilk seçilen nokta/fitting tarafı.
        def lead(seq):      # path ucundan önceki fitting/port noktaları + path ucu
            return seq[:next(i for i, q in enumerate(seq) if q["kind"] == "uc") + 1]
        self._start_note = None
        sides = [lead(items), lead(items[::-1])]
        if not self.csys_fits(origin, [q["p"] for seq in sides for q in (seq[:-1] or seq)]):
            origin = orientation = None
        if origin is not None:
            o = self._v(origin)
            near = lambda seq: min(self._dist(q["p"], o) for q in lead(seq))
            self._table_reversed = near(items[::-1]) < near(items)
        else:
            o, side = self.auto_start_point(items, fit_objs, chain)
            self._table_reversed = side == "end"
        if self._table_reversed:
            items.reverse()
        # Birden fazla port varsa CSYS orijinindeki nokta P1 olsun
        first = next((i for i, q in enumerate(lead(items))
                      if q["kind"] == "fit" and self._dist(q["p"], o) <= self.PATH_TOL), 0)
        items.insert(0, items.pop(first))
        items = self.apply_fit_order(items)
        # CSYS yoksa: P1, büküm noktaları ve karşı uçtaki son noktadan hesapla
        last = next(k for k in range(len(items) - 1, -1, -1) if items[k]["kind"] == "uc" or
                    (items[k]["kind"] == "fit" and items[k].get("port") is None and not items[k].get("side")))
        used = [0] + [k for k, q in enumerate(items) if q["kind"] == "kose"] + [last]
        # P1 tüp ekseninde değilse yönler tüpün ucundan (ilk "uc") hesaplanır
        first = next(k for k, q in enumerate(items) if q["kind"] == "uc")
        start = (items[first]["p"], first + 1) if items[0].get("port") else None
        origin, orientation = self.use_auto_csys(origin, orientation, [items[k]["p"] for k in used],
                                                 [k + 1 for k in used], start)
        rows = []
        for q in items:
            abs_pt = NXOpen.Point3d(*q["p"])
            loc = self.transform_point(abs_pt, origin, orientation) if origin is not None else abs_pt
            rows.append({"abs": abs_pt,
                         "local": (self.norm(loc.X), self.norm(loc.Y), self.norm(loc.Z)),
                         "radius": q["r"], "obj": q.get("obj"), "kind": q["kind"], "default": q["default"],
                         "port": q.get("port"), "seg": q.get("seg"),
                         "side": q.get("side"), "away": q.get("away"), "manual": q.get("manual")})
        n_line = sum(1 for s in chain if s["type"] == "line")
        n_arc = len(chain) - n_line
        n_fit = sum(1 for q in items if q["kind"] == "fit")
        report = [f"Phase 2 (path): {len(chain)} curves ({n_line} lines, {n_arc} arcs) -> "
                  f"{len(rows)} points ({n_arc} corners + 2 path ends + {n_fit} fitting points)"]
        if self._start_note:
            report.append(self._start_note)
        refs = [f"P{i}" for i, r in enumerate(rows, 1) if r["default"] == "ref"]
        if refs:
            report.append("Automatic reference (path ends welded to a fitting): " + ", ".join(refs))
        ports = [f"P{i} ({r['port']:.2f} mm)".replace(".", ",") for i, r in enumerate(rows, 1) if r["port"]]
        if ports:
            report.append("Fitting port, not on the tube axis (distance): " + ", ".join(ports)
                          + ". Check that these are the points you want.")
        on_tube = [f"P{i} ({r['away']:.2f} mm)".replace(".", ",") for i, r in enumerate(rows, 1) if r["side"] == "tube"]
        if on_tube:
            report.append("Point on the tube side (distance from the axis): " + ", ".join(on_tube))
        manual = [f"P{i}" for i, r in enumerate(rows, 1) if r["manual"]]
        if manual:
            report.append("Attachment selected by the user: " + ", ".join(manual))
        report += ["Warning " + w for w in warns]
        report += fitting_report
        self._source_notes = list(fitting_notes)
        if self._auto_csys and self._auto_csys["start"]:
            self._source_notes.append("P1 is not on the tube axis: the origin is P1, the automatic +X is parallel to the "
                                      f"tube (P{self._auto_csys['start']} to P{self._auto_csys['a']}).")
        cand = getattr(self, "_faz3_sel", None)
        if cand:
            self._source_notes += [n for n in (cand.get("note"), self.check_tube_ends(chain, rows, cand)) if n]
        report += self._source_notes
        self._tube_info = self.tube_info(rows, chain, cand)
        return rows, report

    def source_curves(self):
        # Faz 3 (gövde seçiliyse) > Faz 2 (path eğrileri) — dönüş: (eğriler, faz adı)
        self._faz3_component, self._faz3_sel = None, None
        self._faz3_scale, self._faz3_unit_note = 1.0, None
        body = self.selected_tube_body()
        if body is not None:
            # Aynı gövde için part bir kez okunur; sonuç saklanır. (Her liste
            # yenilemesinde tekrar okumak NX mesajlarını tekrarlatıyordu.)
            tag = getattr(body, "Tag", None)
            cache = getattr(self, "_faz3_cache", None)
            if tag is None or cache is None or cache[0] != tag:
                cache = (tag, self.tubes_of_body(body))
                self._faz3_cache = cache if tag is not None else None
            cand = self.choose_tube(cache[1])
            self._faz3_sel = cand
            self._faz3_component, self._faz3_scale = cand["component"], cand["scale"]
            self._faz3_unit_note = cand["unit_note"]
            return cand["curves"], "Phase 3"
        curves = self.selected_path_curves()
        return curves, ("Phase 2" if curves else None)

    def choose_tube(self, tubes):
        # Gövdede birden fazla Tube varsa: ucu CSYS'ye / seçilen noktalara en yakın olan
        if len(tubes) == 1:
            return tubes[0]
        origin, _ = self.get_csys()
        refs = [self._v(p.Coordinates) for p in self.get_ordered_points()]
        if origin is not None and not self.__dict__.get("_csys_unsure"):
            refs.append(self._v(origin))
        for b in self.selected_fittings():        # CSYS otomatikse tüpü fittingler belirler
            try:
                refs += [c["c"] for c in self.fitting_data(b)[0]]
            except Exception:
                pass
        def score(t):
            return min((self._dist(e, r) for e in t["ends"] for r in refs), default=float("inf"))
        best = min(tubes, key=score)
        where = " " + self.fmt_pt(best["ends"][0]) + " - " + self.fmt_pt(best["ends"][1]) if best["ends"] else ""
        why = "the one closest to the CSYS, the selected points and fittings" if refs else "the first one"
        return dict(best, note=f"WARNING: The body contains {len(tubes)} Tube features. Used {why}: "
                               f"{best['name']}{where}. Check that this is the correct tube.")

    def is_faz2(self):
        # Eğrilerden çalışan fazlar (2 ve 3) için True
        return self.selected_tube_body() is not None or bool(self.selected_path_curves())

    def current_rows(self):
        # Önizleme için: Faz 3 / Faz 2 (eğriler) veya Faz 1 (noktalar)
        origin, orientation = self.get_csys()
        if self.is_faz2():
            curves, _ = self.source_curves()
            rows, _ = self.build_rows_from_curves(curves, origin, orientation, self.get_ordered_points())
            return rows
        return self.build_rows_from_points(self.get_ordered_points(), origin, orientation)

    # ==================================================================
    # FAZ 3 — KAYNAK: Tube gövdesine tıklayarak path'i bulma
    #   Gövde (assembly'de occurrence) → prototip gövde → Tube feature →
    #   path eğrileri (gizli olsalar da) → assembly koordinatlarına çevrim →
    #   Faz 2'nin zincir/köşe/fitting kodu aynen kullanılır.
    # ==================================================================
    def selected_tube_body(self):
        blk = getattr(self, "tubeBody", None)
        try:
            objs = [o for o in blk.GetSelectedObjects() if o is not None] if blk is not None else []
        except Exception:
            objs = []
        if len(objs) > 1 and self.__dict__.get("_found"):
            return self._found["tube"]              # dallı takım: o an okunan boru
        if objs:
            return objs[0]
        found = self.__dict__.get("_found")         # otomatik resim: programın bulduğu tüp
        return found["tube"] if found else None

    def selected_tubes(self):
        # "Tube Body"de seçilen bütün borular, seçim sırasıyla
        try:
            return [o for o in self.tubeBody.GetSelectedObjects() if o is not None]
        except Exception:
            return []

    def set_body_filter(self):
        # "Tüp Gövdesi" ve "Fitting" alanları sadece solid gövde seçsin
        for name in ("tubeBody", "fittingBodies"):
            blk = getattr(self, name, None)
            if blk is not None:
                self.set_solid_filter(blk)

    def set_solid_filter(self, blk):
        try:
            C = NXOpen.UF.UFConstants
            solid = getattr(C, "UF_solid_type", 70)
            body_sub = getattr(C, "UF_UI_SEL_FEATURE_BODY", 1)
            try:
                mask = NXOpen.Selection.MaskTriple(solid, 0, body_sub)
            except Exception:
                mask = NXOpen.Selection.MaskTriple()
                mask.Type, mask.Subtype, mask.SolidBodySubtype = solid, 0, body_sub
            blk.SetSelectionFilter(NXOpen.Selection.SelectionAction.ClearAndEnableSpecific, [mask])
        except Exception as ex:
            self.log(f"[filter] Body filter could not be set: {ex}")

    @staticmethod
    def _is_tube_feature(f):
        name = type(f).__name__
        try:
            ftype = str(f.FeatureType).upper()
        except Exception:
            ftype = ""
        return name == "Tube" or ftype in ("TUBE", "TUBE_FEATURE") or ftype.startswith("TUBE")

    def ensure_fully_loaded(self, part):
        # Assembly/Teamcenter'da component part'ı kısmen yüklü olabilir: feature'lar
        # okunamaz. Gerekirse part tam yüklenir.
        try:
            full = bool(part.IsFullyLoaded)
        except Exception:
            full = None
        self._faz3_log.append(f"part: {getattr(part, 'Leaf', '?')}, fully loaded: {full}")
        if full is False:
            try:
                part.LoadThisPartFully()
                self._faz3_log.append("part fully loaded")
            except Exception as ex:
                self._faz3_log.append(f"part could not be fully loaded: {ex}")

    def find_tube_features(self, proto_body):
        try:
            self.ensure_fully_loaded(proto_body.OwningPart)
        except Exception as ex:
            self._faz3_log.append(f"load check failed: {ex}")
        try:
            feats = list(proto_body.GetFeatures())
        except Exception as ex:
            raise Exception(f"The features of the body could not be read: {ex}\n[phase3] " + " | ".join(self._faz3_log))
        self._faz3_log.append(f"feature count: {len(feats)}: " + ", ".join(
            f"{type(f).__name__}/{getattr(f, 'FeatureType', '?')}" for f in feats[:12]))
        tubes = [f for f in feats if self._is_tube_feature(f)]
        if not tubes:
            # Adından tanınmadıysa: TubeBuilder ile açılabilen feature Tube'dur
            found = None
            for f in feats:
                # Biri tanındıysa aynı türdeki diğerleri de Tube'dur
                if found is not None:
                    if (type(f).__name__, getattr(f, "FeatureType", "?")) == found:
                        tubes.append(f)
                    continue
                b = None
                try:
                    b = proto_body.OwningPart.Features.CreateTubeBuilder(f)
                    tubes.append(f)
                    self._faz3_log.append(f"Tube identified with builder: {type(f).__name__}/{getattr(f, 'FeatureType', '?')}")
                    found = (type(f).__name__, getattr(f, "FeatureType", "?"))
                except Exception:
                    pass
                finally:
                    if b is not None:
                        try:
                            b.Destroy()
                        except Exception:
                            pass
        if not tubes:
            raise Exception("M1: No Tube feature found in the selected body. It may not have been created "
                            "with the Tube command; use Phase 2 and select the path curves.\n[phase3] "
                            + " | ".join(self._faz3_log))
        return tubes

    def tube_path_curves(self, part, tube):
        # Tube feature'ının path eğrilerini (prototip part'ta) bulur; 3 yol sırayla denenir
        tries = []
        # 1) TubeBuilder.PathSection.GetOutputCurves
        builder = None
        try:
            builder = part.Features.CreateTubeBuilder(tube)
            for key, name in (("od", "OuterDiameter"), ("id", "InnerDiameter")):
                try:
                    self._tube_dia[key] = float(getattr(builder, name).Value)
                except Exception:
                    pass
            curves = [c for c in builder.PathSection.GetOutputCurves() if c is not None]
            if curves:
                self._faz3_log.append(f"path: TubeBuilder.PathSection ({len(curves)} curves)")
                return curves
            tries.append("PathSection: empty")
        except Exception as ex:
            tries.append(f"PathSection: {ex}")
        finally:
            if builder is not None:
                try:
                    builder.Destroy()
                except Exception:
                    pass
        # 2) Feature'ın Section'ları
        try:
            curves = []
            for sec in tube.GetSections():
                curves += [c for c in sec.GetOutputCurves() if c is not None]
            if curves:
                self._faz3_log.append(f"path: feature.GetSections ({len(curves)} curves)")
                return curves
            tries.append("GetSections: empty")
        except Exception as ex:
            tries.append(f"GetSections: {ex}")
        # 3) Üst feature'lar: sketch veya eğri feature'ları
        try:
            curves = []
            for parent in tube.GetParents():
                sk = getattr(parent, "Sketch", None)
                if sk is not None:
                    curves += [g for g in sk.GetAllGeometry() if type(g).__name__ in ("Line", "Arc")]
                else:
                    try:
                        curves += [e for e in parent.GetEntities() if type(e).__name__ in ("Line", "Arc")]
                    except Exception:
                        pass
            if curves:
                self._faz3_log.append(f"path: parent features ({len(curves)} curves)")
                return curves
            tries.append("GetParents: no curves")
        except Exception as ex:
            tries.append(f"GetParents: {ex}")
        raise Exception("The path curves of the Tube feature could not be read. Tried: " + " | ".join(tries))

    def tubes_of_body(self, body):
        # Gövdedeki her Tube için: eğriler, dönüşüm bilgisi, uçlar ve çaplar.
        # Biri okunamazsa diğerleriyle devam edilir; hiçbiri okunamazsa hata.
        self._faz3_log = []
        is_occ = bool(getattr(body, "IsOccurrence", False))
        proto = body.Prototype if is_occ else body
        comp = body.OwningComponent if is_occ else None
        self._faz3_log.append(f"body: {'assembly occurrence' if is_occ else 'work part'}"
                              + (f" (component: {getattr(comp, 'DisplayName', getattr(comp, 'Name', '?'))})" if comp else ""))
        features = self.find_tube_features(proto)
        try:
            verts = [self._v(p) for e in body.GetEdges() for p in e.GetVertices()]
        except Exception:
            verts = []
        result, error = [], None
        for k, tube in enumerate(features, 1):
            self._faz3_component, self._faz3_scale, self._faz3_unit_note = None, 1.0, None
            self._tube_dia = {}
            try:
                curves = self.curves_of_tube(proto, comp, tube)
            except Exception as ex:
                error = error or ex
                continue
            self.check_tube_units(body, curves)
            try:
                chain = self.chain_segments(self.segments_for(curves))
                ends = (chain[0]["p0"], chain[-1]["p1"])
            except Exception:
                ends = ()               # zincir hatası daha sonra kullanıcıya söylenir
            try:
                name = str(tube.GetFeatureName())
            except Exception:
                name = f"Tube {k}"
            result.append({"curves": curves, "component": self._faz3_component, "scale": self._faz3_scale,
                           "unit_note": self._faz3_unit_note, "ends": ends, "name": name, "verts": verts,
                           "od": self._tube_dia.get("od"), "id": self._tube_dia.get("id")})
        if not result:
            raise error
        return result

    def curves_of_tube(self, proto, comp, tube):
        # Dönüş: assembly koordinatlarında kullanılabilecek eğri listesi
        curves = self.tube_path_curves(proto.OwningPart, tube)
        if comp is None:
            return curves
        # Prototip eğrileri assembly'deki karşılıklarına çevir
        occ, missing = [], 0
        for c in curves:
            o = None
            try:
                o = comp.FindOccurrence(c)
            except Exception:
                o = None
            if o is None:
                missing += 1
            occ.append(o)
        if missing == 0:
            self._faz3_log.append("coordinates: occurrence curves (assembly)")
            return occ
        # Occurrence bulunamadıysa: component konumuyla dönüşüm yapılacak
        self._faz3_log.append(f"coordinates: {missing} curves have no occurrence -> transformed with the component position")
        self._faz3_component = comp
        return curves

    def component_transform(self, comp):
        # Component'in assembly'deki konumu: p_asm = origin + R^T * p_part
        origin, m = comp.GetPosition()
        e = m
        rows = ((e.Xx, e.Xy, e.Xz), (e.Yx, e.Yy, e.Yz), (e.Zx, e.Zy, e.Zz))
        o = self._v(origin)
        def pt(p):
            return tuple(o[i] + p[0] * rows[0][i] + p[1] * rows[1][i] + p[2] * rows[2][i] for i in range(3))
        def vec(v):
            return tuple(v[0] * rows[0][i] + v[1] * rows[1][i] + v[2] * rows[2][i] for i in range(3))
        return pt, vec

    # ==================================================================
    # v1.31 — Fitting gövdesinden port bulma
    #   Yalnızca kenarlar okunur: daire kenarların merkezi, ekseni, yarıçapı.
    #   1) Tüp ucuyla aynı eksendeki daireler → fittingin bağlı olduğu uç
    #   2) Her akış ekseninde en dıştaki DÜZ yüz → port. Düz yüz yoksa en dıştaki daire
    #      (konik/yuvarlak ağız), yeter ki yanında ikinci bir daire olsun ve yüz dolu olmasın
    # ==================================================================
    AXIS_TOL = 0.5         # mm: iki eksen aynı mı
    WELD_GAP = 1.0         # mm: fitting yüzü ile tüp ucu arasında izin verilen boşluk
    BORE_RATIO = 0.6       # tüp iç çapının bu oranından küçük delikler port sayılmaz (tüpe paralel)
    SIDE_RATIO = 0.3       # aynı sınır, tüpe paralel olmayan ağızlar için

    def selected_fittings(self):
        blk = getattr(self, "fittingBodies", None)
        try:
            objs = [o for o in blk.GetSelectedObjects() if o is not None] if blk is not None else []
        except Exception:
            objs = []
        if objs:
            return objs
        found = self.__dict__.get("_found")
        return list(found["fittings"]) if found else []

    def edge_samples(self, edge):
        # Kenar üzerinde eşit aralıklı 9 nokta (NX'in verdiği koordinatta). İki yol denenir.
        reasons = []
        for group in ("ModlGeneral", "Modl"):
            try:
                ask = getattr(self.ufs, group).AskCurveProps
                return [self._v(ask(edge.Tag, k / 8.0)[0]) for k in range(9)]
            except Exception as ex:
                reasons.append(f"{group}: {ex}")
        try:
            ev = self.ufs.Eval.Initialize2(edge.Tag)
            try:
                if not self.ufs.Eval.IsArc(ev):
                    return None                           # doğru, elips, spline
                arc = self.ufs.Eval.AskArc(ev)
            finally:
                try:
                    self.ufs.Eval.Free(ev)
                except Exception:
                    pass
            def field(*names):                            # alan adı sürüme göre değişebiliyor
                return next(getattr(arc, n) for n in names if hasattr(arc, n))
            c, x, y = (self._v(field(*n)) for n in (("Center", "center"), ("XAxis", "x_axis"), ("YAxis", "y_axis")))
            r, lim = float(field("Radius", "radius")), field("Limits", "limits")
            at = [lim[0] + (lim[1] - lim[0]) * k / 8.0 for k in range(9)]
            return [self._add(c, self._add(self._mul(x, r * math.cos(t)), self._mul(y, r * math.sin(t)))) for t in at]
        except Exception as ex:
            reasons.append(f"Eval: {ex}")
        raise Exception("; ".join(reasons))

    def fit_circle(self, pts):
        # 9 noktadan daire: (merkez, normal, yarıçap, taranan açı°); daire değilse None
        a, b = self._sub(pts[3], pts[0]), self._sub(pts[6], pts[0])
        cross = lambda p, q: (p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0])
        n = cross(a, b)
        nn = self._dot(n, n)
        if nn < 1e-6 * self._dot(a, a) * self._dot(b, b) or nn == 0:
            return None                                   # doğru
        rel = self._mul(self._add(self._mul(cross(b, n), self._dot(a, a)),
                                  self._mul(cross(n, a), self._dot(b, b))), 1 / (2 * nn))
        center, r = self._add(pts[0], rel), self._len(rel)
        normal = self._unit(n)
        if any(abs(self._dist(p, center) - r) > 0.005 + 1e-4 * r or
               abs(self._dot(self._sub(p, center), normal)) > 0.005 for p in pts):
            return None                                   # daire değil (elips, spline)
        sweep = sum(math.degrees(2 * math.asin(min(1.0, self._dist(p, q) / (2 * r)))) for p, q in zip(pts, pts[1:]))
        return center, normal, r, sweep

    def edge_circle(self, edge, comp=None):
        # Daire/yay kenar → (merkez, normal, yarıçap, taranan açı°), değilse None.
        # NX noktaları part koordinatında veya başka birimde verebilir. Kenarın kendi
        # köşesi (GetVertices, assembly koordinatı) dairenin üzerinde kalıyorsa doğrudur.
        raw = self.edge_samples(edge)
        if raw is None or self.fit_circle(raw) is None:
            return None
        try:
            verts = [self._v(v) for v in edge.GetVertices()]
        except Exception:
            verts = []
        moves = [lambda p: p]
        if comp is not None:
            try:
                moves.append(self.component_transform(comp)[0])
            except Exception:
                pass
        for move in moves:
            for k in (1.0, 25.4, 1 / 25.4):
                got = self.fit_circle([move(self._mul(p, k)) for p in raw])
                if got is None:
                    continue
                c, n, r, _ = got
                if all(abs(self._dist(v, c) - r) <= 0.02 and abs(self._dot(self._sub(v, c), n)) <= 0.02 for v in verts):
                    return got
        raise Exception(f"edge position could not be verified: NX point {self.fmt_pt(raw[0])}, "
                        f"edge vertex {self.fmt_pt(verts[0])}")

    def is_ring_face(self, face, center, r, comp=None):
        # Port yüzü halkadır (delik + dış sınır). Tek daireyle sınırlı dolu yüz
        # kör delik dibidir, port olamaz.
        for e in face.GetEdges():
            try:
                got = self.edge_circle(e, comp)
            except Exception:
                return True
            if got is None or self._dist(got[0], center) > 0.01 or abs(got[2] - r) > 0.01:
                return True
        return False

    def read_fitting(self, body):
        # Fittingin tam daireleri [{"c","n","r","flat"}], köşeleri, okunamayan kenar sayısı
        # ve ilk okuma hatasının sebebi
        comp = body.OwningComponent if getattr(body, "IsOccurrence", False) else None
        reason = ""
        planar = NXOpen.Face.FaceType.Planar
        arcs, verts, failed = [], [], 0
        for e in body.GetEdges():
            try:
                verts += [self._v(v) for v in e.GetVertices()]
            except Exception:
                pass
            try:
                got = self.edge_circle(e, comp)
                if got is None:
                    continue
                c, n, r, sweep = got
                flats = [f for f in e.GetFaces() if f.SolidFaceType == planar]
                rings = [self.is_ring_face(f, c, r, comp) for f in flats]
                own = any(self.own_ring(f, c, r, comp) for f in flats)
                flat, solid = any(rings), not all(rings)       # solid: dolu yüz (kapalı uç, kör delik dibi)
                same = next((a for a in arcs if self._dist(a["c"], c) <= 0.01 and abs(a["r"] - r) <= 0.01
                             and abs(self._dot(a["n"], n)) > 0.9999), None)
                if same:                                  # iki yarım daire = bir daire
                    same["sweep"] += sweep
                    same["flat"] = same["flat"] or flat
                    same["solid"] = same["solid"] or solid
                    same["own"] = same["own"] or own
                else:
                    arcs.append({"c": c, "n": n, "r": r, "sweep": sweep, "flat": flat, "solid": solid, "own": own})
            except Exception as ex:
                failed += 1
                reason = reason or str(ex)
        return [a for a in arcs if a["sweep"] > 350], verts, failed, reason

    def own_ring(self, face, center, r, comp=None):
        # Yüz yalnız aynı merkezli iki veya daha çok daireyle mi sınırlı? (boru ağzı gibi;
        # flanştaki cıvata deliğinin yüzünde başka kenarlar da vardır)
        radii = {round(r, 2)}
        for e in face.GetEdges():
            try:
                got = self.edge_circle(e, comp)
            except Exception:
                return False
            if got is None or self._dist(got[0], center) > 0.01:
                return False
            radii.add(round(got[2], 2))
        return len(radii) > 1

    def fitting_data(self, body):
        # read_fitting sonucu; aynı fitting bir kez okunur
        cache = self.__dict__.setdefault("_fitting_cache", {})
        if body.Tag not in cache:
            cache[body.Tag] = self.read_fitting(body)
        return cache[body.Tag]

    def ports_of_fitting(self, chain, data, bore):
        # Dönüş: (bağlı uç "start"/"end"/None, kaynak boşluğu veya None, [port noktaları])
        circles, verts = data[:2]
        off = lambda p, q, d: self._len(self._sub(self._sub(p, q), self._mul(d, self._dot(self._sub(p, q), d))))
        ends = (("start", chain[0]["p0"], self._mul(chain[0]["t0"], -1)), ("end", chain[-1]["p1"], chain[-1]["t1"]))
        links = []
        for side, base, out in ends:
            us = [abs(self._dot(self._sub(c["c"], base), out)) for c in circles
                  if abs(self._dot(c["n"], out)) > 0.9998 and off(c["c"], base, out) <= self.AXIS_TOL]
            if us:
                links.append((min(us), side, base, out))
        if links:
            gap, side, base, out = min(links, key=lambda k: k[0])
        else:
            gap, out = None, None
            _, side, base = min((min(self._dist(c["c"], b) for c in circles), sd, b) for sd, b, _ in ends)
        # Daireleri eksenlere ayır
        axes = []
        for c in circles:
            ax = next((a for a in axes if abs(self._dot(a["d"], c["n"])) > 0.9998
                       and off(c["c"], a["p"], a["d"]) <= self.AXIS_TOL), None)
            if ax is None:
                ax = {"p": c["c"], "d": c["n"], "list": []}
                axes.append(ax)
            ax["list"].append(c)
        ports, skipped, rounded = [], [], []
        mm = lambda v: f"{v:.2f}".replace(".", ",")
        middle = self._mul([sum(c["c"][i] for c in circles) for i in range(3)], 1.0 / len(circles))
        def outward(q, d):
            # d yönü ağızda fittingden dışarı mı bakıyor? Tüp eksenine (yoksa fittingin ortasına) göre
            w = self._sub(q, middle if out is None else base)
            if out is not None:
                w = self._sub(w, self._mul(out, self._dot(w, out)))
            return self._dot(w, d) > 0.1
        # Tüp ekseni en son: düz yüzü yoksa ancak başka ağız bulunmadıysa kullanılır (dirsek gövdesi)
        is_main = lambda ax: out is not None and abs(self._dot(ax["d"], out)) > 0.9998 and off(ax["p"], base, out) <= self.AXIS_TOL
        for ax in sorted(axes, key=is_main):
            along = out is not None and abs(self._dot(ax["d"], out)) > 0.9998
            main = along and off(ax["p"], base, out) <= self.AXIS_TOL
            small, big = min(c["r"] for c in ax["list"]), max(c["r"] for c in ax["list"])
            what = f"{'tube axis' if main else 'hole' if along else 'side opening'} D{mm(2 * small)}"
            ratio = self.BORE_RATIO if along or out is None else self.SIDE_RATIO
            if not main and small < ratio * bore:
                if not along:                             # tüpe paralel küçük delikler cıvata deliğidir, yazma
                    skipped.append(f"{what}: smaller than {ratio:g} x tube bore D{mm(2 * bore)}")
                continue
            why, before = "", len(ports)
            for d in ((out,) if main else (ax["d"], self._mul(ax["d"], -1))):
                u = lambda p: self._dot(self._sub(p, ax["p"]), d)
                ahead = lambda q: any(u(v) > u(q["c"]) + 0.05 and off(v, ax["p"], d) <= 1.05 * big for v in verts)
                weld = lambda q: self._dot(self._sub(q["c"], base), d) <= 0.5 if main else \
                    self._dist(q["c"], base) <= max(bore, 0.5)
                flats = [c for c in ax["list"] if c["flat"]]
                top = max(flats, key=lambda c: u(c["c"])) if flats else None
                if top is not None and weld(top) and main and len(flats) == len(ax["list"]):
                    continue                              # yalnız kaynak yüzü var
                if top is None or weld(top) or ahead(top):
                    # Düz uç yüzü yok veya önünde malzeme var: konik/yuvarlak ağız olabilir
                    rim = max(ax["list"], key=lambda c: (u(c["c"]), -c["r"]))
                    level = [c for c in ax["list"] if u(rim["c"]) - u(c["c"]) <= big]
                    if weld(rim) or (ports if main else not outward(rim["c"], d)):
                        continue                          # kaynak yüzü veya ağzın içeri bakan ucu
                    if any(c["solid"] for c in level) or ahead(rim) or \
                            max(c["r"] for c in level) < 1.03 * min(c["r"] for c in level):
                        why = "closed end or blind hole"
                        continue
                    if top is not None and u(rim["c"]) - u(top["c"]) <= 0.05:
                        continue
                    top = rim
                    rounded.append(what)
                if not along and small < self.BORE_RATIO * bore and not outward(top["c"], d):
                    continue                              # flanş deliğinin tüpe bakan arka yüzü
                ports.append({"p": top["c"], "d": d, "r": small, "what": what, "own": top["own"]})
            if len(ports) == before and why:
                skipped.append(f"{what}: {why}")
        # Aynı yöne bakan çok daha küçük delikler port değildir (flanştaki cıvata delikleri)
        keep = [q for q in ports if q["own"] or not any(self._dot(q["d"], w["d"]) > 0.9998 and w["r"] > 1.25 * q["r"] for w in ports)]
        skipped += [f"{q['what']}: smaller than another opening in the same direction" for q in ports
                    if q not in keep and not (out is not None and abs(self._dot(q["d"], out)) > 0.9998)]
        ports = keep
        self._port_notes = (skipped, [w for w in rounded if any(q["what"] == w for q in ports)])
        return side, gap, [q["p"] for q in ports]

    def ports_of_fittings(self, chain, picked, bodies=None):
        # Seçilen bütün fittingler. Dönüş: (FittingPort listesi, rapor satırları, uyarılar)
        found, report, notes = [], [], []
        bodies = self.selected_fittings() if bodies is None else bodies
        if not bodies:
            return found, report, notes
        bore, cand = 0.0, getattr(self, "_faz3_sel", None)
        if cand:
            od, inner, _ = self.tube_diameters(chain, cand)
            bore = (inner or 0.8 * (od or 0.0)) / 2
        hidden = getattr(self, "port_removed", ())
        tube = self.selected_tube_body()
        for k, body in enumerate(bodies, 1):
            name = f"Fitting {k}"
            try:
                if tube is not None and body.Tag == tube.Tag:
                    notes.append(f"WARNING: {name} is the tube body itself. Remove it from the fitting selection.")
                    continue
                data = self.fitting_data(body)
                if not data[0]:
                    why = f" ({data[2]} edges could not be read: {data[3]})" if data[2] else ""
                    notes.append(f"WARNING: {name}: no circular edge found{why}. Select its point by hand.")
                    continue
                side, gap, pts = self.ports_of_fitting(chain, data, bore)
            except Exception as ex:
                notes.append(f"WARNING: {name} could not be read: {ex}. Select its point by hand.")
                continue
            if gap is None:
                notes.append(f"WARNING: {name} is not on the axis of a tube end. Check its points and attachment.")
            elif gap > self.WELD_GAP:
                notes.append(f"WARNING: {name} does not touch the tube end (gap " +
                             f"{gap:.2f}".replace(".", ",") + " mm). Check the fitting selection.")
            skipped, rounded = self._port_notes
            if not pts:
                notes.append(f"WARNING: {name}: no port found. Select its point by hand.")
            for w in dict.fromkeys(rounded):
                notes.append(f"WARNING: {name}: {w} has no flat end face, the outermost circle was used. Check the point.")
            for j, p in enumerate(sorted(pts, key=lambda q: tuple(round(v, 3) for v in q)), 1):
                port = FittingPort(p, f"port:{body.Tag}:{j}", body, side)
                same = any(self._dist(self._v(o.Coordinates), p) <= 0.05 for o in list(picked) + found)
                if port.Tag not in hidden and not same:
                    found.append(port)
            if data[2]:
                notes.append(f"WARNING: {name}: {data[2]} edges could not be read ({data[3]}). Check its points.")
            report.append(f"{name}: {len(pts)} port(s) found from the body")
            report += [f"   Not used as a port: {t}" for t in list(dict.fromkeys(skipped))[:6]]
        return found, report, notes

    # ---- v1.26 tüp ucu kontrolü ve tüp bilgileri ----
    INCH_ROWS = ("Outer diameter", "Inner diameter", "Wall thickness")   # yanında inç yazılanlar
    END_TOL = 0.05         # mm: gövde ucu ile path ucu arasında izin verilen fark

    @classmethod
    def verts_near_end(cls, verts, base, outward, diameter):
        # Path ucunun ekseni çevresindeki gövde köşeleri: [(eksen boyunca u, eksene uzaklık)]
        out = []
        for v in verts:
            w = cls._sub(v, base)
            u = cls._dot(w, outward)
            side = cls._len(cls._sub(w, cls._mul(outward, u)))
            if side <= 0.75 * diameter and abs(u) <= 3 * diameter:
                out.append((u, side))
        return out

    def tube_diameters(self, chain, cand):
        # Çaplar builder'dan gelir (part biriminde). Birim, gövdenin uç kenarıyla doğrulanır.
        # Dönüş: (dış çap, iç çap, doğrulandı mı) veya (None, None, False)
        od, inner = cand.get("od"), cand.get("id") or 0.0
        if not od:
            return None, None, False
        for k in (1.0, 25.4, 1 / 25.4):
            for base, out in ((chain[0]["p0"], self._mul(chain[0]["t0"], -1)), (chain[-1]["p1"], chain[-1]["t1"])):
                if any(abs(side - od * k / 2) <= 0.005 * od * k
                       for _, side in self.verts_near_end(cand["verts"], base, out, od * k)):
                    return od * k, inner * k, True
        return od, inner, False

    def check_tube_ends(self, chain, rows, cand):
        # Gövdenin gerçek ucu path ucuyla aynı yerde mi? Farklıysa uyarı metni, değilse None
        cand["end_check"] = "not checked"
        od, _, ok = self.tube_diameters(chain, cand)
        if not ok:
            return None
        diff = []
        for base, out in ((chain[0]["p0"], self._mul(chain[0]["t0"], -1)), (chain[-1]["p1"], chain[-1]["t1"])):
            us = [u for u, _ in self.verts_near_end(cand["verts"], base, out, od)]
            number = next((i for i, r in enumerate(rows, 1)
                           if r["kind"] == "uc" and self._dist(self._v(r["abs"]), base) < 1e-6), "?")
            if not us:
                diff.append(f"P{number}: no tube end found here")
            elif abs(max(us)) > self.END_TOL:
                diff.append(f"P{number}: body is " + f"{abs(max(us)):.2f}".replace(".", ",")
                            + (" mm longer" if max(us) > 0 else " mm shorter") + " than the path")
        cand["end_check"] = "different from the path" if diff else "same as the path"
        if diff:
            return ("WARNING: Tube end and path end are different (" + "; ".join(diff) + "). "
                    "The table uses the path end. The tube may have been trimmed, extended or united.")
        return None

    def tube_info(self, rows, chain, cand=None):
        # Tüpün büküm ve boy bilgileri, tablo sırasıyla (ileride notlarda da kullanılacak)
        if self._dist(self._v(next(r for r in rows if r["kind"] == "uc")["abs"]), chain[0]["p0"]) > 1e-6:
            chain = [self._flip(g) for g in reversed(chain)]      # tablo ters yönde
        corner = [i for i, r in enumerate(rows, 1) if r["kind"] == "kose"]
        bends, straights, run = [], [], 0.0
        for g in chain:
            if g["type"] == "arc":
                angle = math.acos(max(-1.0, min(1.0, self._dot(g["t0"], g["t1"]))))
                straights.append(run)
                run = 0.0
                bends.append({"point": corner[len(bends)], "angle": math.degrees(angle), "r": g["r"],
                              "length": g["r"] * angle})
            else:
                run += self._dist(g["p0"], g["p1"])
        straights.append(run)
        info = {"bends": bends, "straights": straights, "od": None, "id": None, "wall": None,
                "verified": False, "end_check": None,
                "developed": sum(straights) + sum(b["length"] for b in bends)}
        if cand:
            info["od"], info["id"], info["verified"] = self.tube_diameters(chain, cand)
            if info["od"] and info["id"]:
                info["wall"] = (info["od"] - info["id"]) / 2
            info["end_check"] = cand.get("end_check")
        return info

    def info_of_rows(self, rows):
        # Faz 1'de (elle seçilen noktalar) tüp bilgisi yoktur
        return getattr(self, "_tube_info", None) if rows and rows[0].get("kind") else None

    def inch_text(self, mm):
        # 25.4 → "(1,000 in)". Çalışılan part inç ise değer zaten inçtir, ek yazılmaz.
        if self.part_is_inch(self.__dict__.get("workPart")):
            return ""
        return "(" + f"{mm / 25.4:.3f}".replace(".", ",") + " in)"

    def tube_info_rows(self, info):
        # Listing ve Excel için ortak satırlar: [(ad, değer veya metin), ...]
        out = []
        if info["od"]:
            note = "" if info["verified"] else " (check units)"
            out.append(("Outer diameter" + note, info["od"]))
            if info["wall"]:
                out.append(("Inner diameter" + note, info["id"]))
                out.append(("Wall thickness" + note, info["wall"]))
        out.append(("Developed length", info["developed"]))
        if info["end_check"]:
            out.append(("Tube ends", info["end_check"]))
        out.append(("Bend count", str(len(info["bends"]))))
        return out

    def write_tube_info(self, lw, info):
        lw.WriteLine("")
        lw.WriteLine("=" * 45)
        lw.WriteLine("TUBE INFO")
        lw.WriteLine("=" * 45)
        for part in info.get("tubes") or [info]:         # kaynaklı takımda her tüp ayrı
            if part.get("name"):
                lw.WriteLine("-" * 45)
                lw.WriteLine(part["name"])
            for name, val in self.tube_info_rows(part):
                text = val if isinstance(val, str) else self.fmt(val)
                if name.startswith(self.INCH_ROWS):
                    text += " " + self.inch_text(val)
                lw.WriteLine(f"{name:<18}: " + text.rstrip())
            sep = LISTING_SEPARATOR
            lw.WriteLine(sep.join(["Bend", "Angle (deg)", "R", "Straight before", "Straight after"]))
            for k, b in enumerate(part["bends"]):
                lw.WriteLine(sep.join([f"P{b['point']}"] + [self.fmt(v) for v in (
                    b["angle"], b["r"], part["straights"][k], part["straights"][k + 1])]))

    def check_tube_units(self, body, curves):
        # Tüp part'ının birimi çizimden farklıysa: NX eğrileri hangi birimde verdi?
        # Tahmin yok: path'in uçları ve ek yerleri, gövdenin kenar köşelerine hangi
        # ölçekte denk geliyorsa o kullanılır. Birimler aynıysa hiçbir şey değişmez.
        proto = body.Prototype if getattr(body, "IsOccurrence", False) else body
        tube_inch = self.part_is_inch(getattr(proto, "OwningPart", None))
        work_inch = self.part_is_inch(self.__dict__.get("workPart"))
        if tube_inch is None or work_inch is None or tube_inch == work_inch:
            return
        factor = 25.4 if tube_inch else 1 / 25.4
        names = "tube part is in inches, drawing is in mm" if tube_inch else "tube part is in mm, drawing is in inches"
        error = {}
        try:
            verts = [self._v(p) for e in body.GetEdges() for p in e.GetVertices()]
            for k in (1.0, factor):
                self._faz3_scale = k
                try:
                    chain = self.chain_segments(self.segments_for(curves))
                    joints = [chain[0]["p0"]] + [g["p1"] for g in chain]
                    # iki yönlü: path uçları → gövde köşeleri ve gövde köşeleri → path
                    error[k] = max([min(self._dist(end, v) for v in verts)
                                    for end in (joints[0], joints[-1])] +
                                   [min(self._dist(v, j) for j in joints) for v in verts])
                except Exception:
                    pass
        except Exception:
            pass
        self._faz3_scale = 1.0
        a, b = error.get(1.0), error.get(factor)
        if a is not None and b is not None and b < a / 5:
            self._faz3_scale = factor
            self._faz3_unit_note = f"Units: {names}. Coordinates and R were converted to drawing units."
        elif a is not None and b is not None and a < b / 5:
            self._faz3_unit_note = f"Units: {names}. NX already returned drawing units, no conversion."
        else:
            self._faz3_unit_note = (f"WARNING: {names}. Units could not be verified against the body; "
                                    "check the coordinates and R by measuring.")

    def segments_for(self, curves):
        # Eğrileri segmentlere çevirir; Faz 3'te gerekiyorsa birim ve component dönüşümü uygular
        segs = [self.curve_segment(c) for c in curves]
        k = getattr(self, "_faz3_scale", 1.0)
        if k != 1.0:
            for s in segs:
                s["p0"], s["p1"], s["len"] = self._mul(s["p0"], k), self._mul(s["p1"], k), s["len"] * k
                if s["r"] is not None:
                    s["r"] *= k
        comp = getattr(self, "_faz3_component", None)
        if comp is not None:
            pt, vec = self.component_transform(comp)
            for s in segs:
                s["p0"], s["p1"] = pt(s["p0"]), pt(s["p1"])
                s["t0"], s["t1"] = vec(s["t0"]), vec(s["t1"])
        return segs

    # ==================================================================
    # EXCEL'E AKTARMA (v1.16) — ek kütüphane gerektirmez (zipfile + XML)
    # ==================================================================
    @staticmethod
    def _xml_text(t):
        return (str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                .replace('"', "&quot;"))

    @classmethod
    def write_xlsx(cls, path, sheet_name, rows, col_widths=None):
        # rows: [[hücre, ...], ...]; hücre = str | float | int | None | ("b", metin) kalın
        #       | ("t", metin) kenarlıklı metin
        #       | ("h", metin) başlık | ("n", sayı) 0,00 biçimli sayı
        import zipfile
        def col(n):
            s = ""
            while n >= 0:
                s = chr(65 + n % 26) + s
                n = n // 26 - 1
            return s
        xml_rows = []
        for r, row in enumerate(rows, 1):
            cells = []
            for c, v in enumerate(row):
                ref = f"{col(c)}{r}"
                style, val = 0, v
                if isinstance(v, tuple):
                    style = {"b": 1, "h": 3, "n": 2, "t": 4}[v[0]]
                    val = v[1]
                if val is None or val == "":
                    if style:
                        cells.append(f'<c r="{ref}" s="{style}"/>')
                    continue
                if isinstance(val, (int, float)) and not isinstance(val, bool):
                    cells.append(f'<c r="{ref}" s="{style or 2}"><v>{float(val)!r}</v></c>')
                else:
                    cells.append(f'<c r="{ref}" s="{style}" t="inlineStr"><is><t xml:space="preserve">'
                                 f'{cls._xml_text(val)}</t></is></c>')
            xml_rows.append(f'<row r="{r}">{"".join(cells)}</row>')
        cols = ""
        if col_widths:
            cols = "<cols>" + "".join(f'<col min="{i}" max="{i}" width="{w}" customWidth="1"/>'
                                      for i, w in enumerate(col_widths, 1)) + "</cols>"
        sheet = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                 '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
                 f'{cols}<sheetData>{"".join(xml_rows)}</sheetData></worksheet>')
        styles = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                  '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
                  '<numFmts count="1"><numFmt numFmtId="164" formatCode="0.00"/></numFmts>'
                  '<fonts count="3"><font><sz val="11"/><name val="Calibri"/></font>'
                  '<font><b/><sz val="11"/><name val="Calibri"/></font>'
                  '<font><b/><sz val="11"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font></fonts>'
                  '<fills count="3"><fill><patternFill patternType="none"/></fill>'
                  '<fill><patternFill patternType="gray125"/></fill>'
                  '<fill><patternFill patternType="solid"><fgColor rgb="FF1F4E79"/><bgColor indexed="64"/></patternFill></fill></fills>'
                  '<borders count="2"><border><left/><right/><top/><bottom/><diagonal/></border>'
                  '<border><left style="thin"/><right style="thin"/><top style="thin"/><bottom style="thin"/><diagonal/></border></borders>'
                  '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
                  '<cellXfs count="5">'
                  '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
                  '<xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/>'
                  '<xf numFmtId="164" fontId="0" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyBorder="1"/>'
                  '<xf numFmtId="0" fontId="2" fillId="2" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1">'
                  '<alignment horizontal="center" vertical="center" wrapText="1"/></xf>'
                  '<xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1"/>'
                  '</cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>'
                  '</styleSheet>')
        name = cls._xml_text(sheet_name[:31])
        files = {
            "[Content_Types].xml": ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                '<Default Extension="xml" ContentType="application/xml"/>'
                '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
                '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
                '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
                '</Types>'),
            "_rels/.rels": ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
                '</Relationships>'),
            "xl/workbook.xml": ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
                'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
                f'<sheets><sheet name="{name}" sheetId="1" r:id="rId1"/></sheets></workbook>'),
            "xl/_rels/workbook.xml.rels": ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>'
                '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
                '</Relationships>'),
            "xl/worksheets/sheet1.xml": sheet,
            "xl/styles.xml": styles,
        }
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
            for n, data in files.items():
                z.writestr(n, data.encode("utf-8"))
        return path

    def export_folder(self):
        # Excel dosyası Windows'un geçici klasörüne yazılır ve hemen açılır.
        # Saklamak isteyen Excel'den "Farklı Kaydet" ile istediği yere kaydeder.
        import tempfile
        folder = os.path.join(tempfile.gettempdir(), "tube_c")
        os.makedirs(folder, exist_ok=True)
        return folder

    def open_in_excel(self, rows=None):
        # Satırları geçici .xlsx'e yazar ve Excel'de açar. Dosya yolunu döndürür.
        if rows is None:
            rows = self.current_rows()
        if not rows:
            raise Exception("No points to export to Excel. Select points, path curves or a tube body.")
        if self.unresolved_text(rows):
            raise Exception(self.unresolved_text(rows))
        rules = self.get_point_rules(rows)
        self.check_point_numbers(rules, len(rows))
        path = self.export_excel(rows, rules)
        try:
            os.startfile(path)          # Windows: varsayılan programla (Excel) aç
        except AttributeError:
            pass                        # Windows değilse sadece dosya yazılır
        return path

    def radius_parts(self, index, rules, auto_radius=None):
        # R değeri, toleransı ve referans mı: (r, tol, ref) veya None
        item = rules["radius"].get(index)
        if item is None and auto_radius is not None:
            item = (auto_radius, None, False)
        if item is None:
            return None
        r, tol, ref = item
        if ref:
            return (r, None, True)
        if tol is None:
            tol = rules["default"]
        return (r, tol if tol != 0 else None, False)

    def export_excel(self, rows, rules):
        import datetime
        KIND = {"fit": "Fitting point", "uc": "Path end", "kose": "Corner (bend)"}
        FORM = {"ref": "Reference", "plain": "No tolerance", "tol": "With tolerance"}
        try:
            part_name = self.workPart.Leaf
        except Exception:
            part_name = "tube"
        now = datetime.datetime.now()
        safe = "".join(ch if (ch.isalnum() or ch in "-_ ") else "_" for ch in str(part_name)).strip() or "tube"
        base = os.path.join(self.export_folder(), f"{safe}_coordinates_{now:%Y%m%d_%H%M%S}")
        path, k = base + ".xlsx", 2
        while os.path.exists(path):         # önceki dosya Excel'de açık olabilir
            path, k = f"{base}_{k}.xlsx", k + 1
        header = [("h", t) for t in ("Point", "Point type", "Format", "X", "Y", "Z", "Tolerance ±",
                                      "R", "R tolerance ±", "R format", "X in table", "Y in table", "Z in table", "R in table")]
        data = [
            [("b", "COORDINATE TABLE")],
            [("b", "Part"), str(part_name)],
            [("b", "Date"), f"{now:%d.%m.%Y %H:%M}"],
            [("b", "Source"), ("Phase 3 (tube body)" if self.selected_tube_body() is not None else
                               "Phase 2 (path curves)" if self.is_faz2() else "Phase 1 (selected points)")],
            [("b", "CSYS"), self.csys_text()],
            [("b", "General tolerance ±"), float(rules["default"])],
            [("b", "Version"), f"tube_c {VERSION}"],
            [],
            header,
        ]
        for i, r in enumerate(rows, 1):
            x, y, z = r["local"]
            kind, tol = self.point_kind(i, rules, r.get("default"))
            rp = self.radius_parts(i, rules, r.get("radius"))
            T = lambda v: ("t", v)
            data.append([
                T(f"P{i}"), T("Fitting port (off axis)" if r.get("port") else "Point on tube side" if r.get("side") else
                  KIND.get(r.get("kind"), "Selected point")), T(FORM[kind]),
                x, y, z, tol if kind == "tol" else ("t", ""),
                rp[0] if rp else ("t", ""), rp[1] if (rp and rp[1] is not None) else ("t", ""),
                T(("Reference" if rp[2] else ("With tolerance" if rp[1] else "No tolerance")) if rp else "-"),
                T(self.cell_text(i, x, rules, r.get("default"))),
                T(self.cell_text(i, y, rules, r.get("default"))),
                T(self.cell_text(i, z, rules, r.get("default"))),
                T(self.radius_text(i, rules, r.get("radius"))),
            ])
        info = self.info_of_rows(rows)
        if info:
            for part in info.get("tubes") or [info]:
                data += [[], [("b", "TUBE INFO" + (" - " + part["name"] if part.get("name") else ""))]]
                data += [[("b", name), val, self.inch_text(val) if name.startswith(self.INCH_ROWS) else None]
                         for name, val in self.tube_info_rows(part)]
                data += [[], [("h", t) for t in ("Bend", "Angle (deg)", "R", "Straight before", "Straight after")]]
                data += [[("t", f"P{b['point']}"), b["angle"], b["r"], part["straights"][k], part["straights"][k + 1]]
                         for k, b in enumerate(part["bends"])]
        widths = [24, 24, 13, 11, 11, 11, 11, 10, 12, 12, 15, 15, 15, 15]
        return self.write_xlsx(path, "Coordinates", data, widths)

    # ==================================================================
    # KATMANLAR:  KAYNAK  →  NOKTA LİSTESİ (rows)  →  ÇIKTI
    #
    #   Kaynak : Noktaların nereden geldiği.
    #            Faz 1: build_rows_from_points (seçilen pointler)
    #            Faz 2/3: eğrilerden / Tube gövdesinden aynı biçimde row üretecek.
    #   Row    : {"abs":    Point3d   mutlak koordinat (numaralar için)
    #             "local":  (x, y, z) CSYS'ye göre, 2 basamağa yuvarlanmış (tablo için)
    #             "radius": otomatik R (Faz 1'de None; Faz 2'de yaydan gelecek)
    #             "obj":    NX nesnesi (vurgulama için) veya None}
    #   Çıktı  : write_point_listing, place_point_notes, create_coordinate_table,
    #            write_summary. Kaynaktan bağımsızdır.
    # ==================================================================
    @staticmethod
    def norm(val):
        # 2 basamağa yuvarla, -0.00 → 0.00
        r = round(val, 2)
        return 0.0 if r == 0.0 else r

    def build_rows_from_points(self, points, origin=None, orientation=None):
        # KAYNAK (Faz 1): seçilen NX pointlerinden nokta listesi
        points = list(points)
        if not self.csys_fits(origin, [self._v(p.Coordinates) for p in points[:1]]):
            origin = orientation = None
        origin, orientation = self.use_auto_csys(origin, orientation, [self._v(p.Coordinates) for p in points],
                                                 range(1, len(points) + 1))
        rows = []
        for p in points:
            abs_pt = p.Coordinates
            loc = self.transform_point(abs_pt, origin, orientation) if origin is not None else abs_pt
            rows.append({"abs": abs_pt,
                         "local": (self.norm(loc.X), self.norm(loc.Y), self.norm(loc.Z)),
                         "radius": None,
                         "obj": p})
        return rows

    # ==================================================================
    # v1.33 — Otomatik CSYS (Specify CSYS boşsa)
    #   Elle yapılan işin aynısı, Modeling'e geçmeden:
    #     orijin = P1;  +X = P1'den tüpe doğru (ilk büküm noktasına)
    #     XY düzlemi = P1 ve ilk iki büküm noktası;  Z bu düzleme dik
    #   İkinci büküm noktası +Y tarafında kalır (sağ el kuralı).
    # ==================================================================
    CSYS_LINE_TOL = 0.02   # mm: noktalar P1 ile aynı doğru üzerinde mi
    CSYS_TOOLTIP = ("Optional. If empty, the CSYS is calculated: origin at P1, +X from P1 toward the tube, XY plane "
                    "through P1 and the first two bends. The axes are shown on the screen. Right-click the list to "
                    "change P1 or to flip Z.")
    CSYS_HELP = ("The CSYS could not be calculated automatically. P1 and two more points that are not on one "
                 "line are needed (a tube with at least one bend). Select a CSYS.")

    CSYS_NOT_USED = ("The selected CSYS was not used: it is the absolute CSYS or the WCS and P1 is not at its origin. "
                     "The CSYS was calculated automatically. To use the selected one, right-click the list and "
                     "choose 'CSYS: use the selected CSYS'.")

    def csys_help(self):
        # Otomatik CSYS hesaplanamadığında gösterilen mesaj
        text = self.CSYS_HELP
        if self.__dict__.get("_csys_ignored"):
            text += " To use the CSYS that is already selected, right-click the list and choose " \
                    "'CSYS: use the selected CSYS'."
        return text

    @classmethod
    def axes_from_points(cls, pts, flip=False):
        # pts: P1 ve sırayla aday noktalar. Dönüş: (x, y, z, a, b) veya None
        # a: +X üzerindeki nokta, b: XY düzlemini tamamlayan nokta (pts içindeki sıra no)
        rel = [cls._sub(p, pts[0]) for p in pts]
        off = lambda v, d: cls._len(cls._sub(v, cls._mul(d, cls._dot(v, d))))      # doğruya uzaklık
        far = [k for k in range(1, len(pts)) if cls._len(rel[k]) > cls.CSYS_LINE_TOL]
        a, seen = None, []
        for k in far:          # P1 ile aynı doğruda art arda duran noktaların en uzağı (yön daha hassas olur)
            d = cls._unit(rel[k])
            if any(off(rel[j], d) > cls.CSYS_LINE_TOL or cls._dot(rel[j], d) < 0 for j in seen):
                break
            if a is None or cls._len(rel[k]) > cls._len(rel[a]):
                a = k
            seen.append(k)
        if a is None:
            return None
        x = cls._unit(rel[a])
        # Tablo altındaki notla aynı sınır (find_planes): doğruya çok yakın nokta düzlem tanımlamaz
        b = next((k for k in far if k > a and off(rel[k], x) >= max(0.1, 0.02 * cls._len(rel[k]))), None)
        if b is None:
            return None
        y = cls._unit(cls._sub(rel[b], cls._mul(x, cls._dot(rel[b], x))))
        z = (x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0])
        if flip:
            y, z = cls._mul(y, -1), cls._mul(z, -1)
        return x, y, z, a, b

    def csys_flipped(self):
        choice = self.__dict__.get("_choice")
        return choice["flip"] if choice else getattr(self, "auto_flip", False)

    def use_auto_csys(self, origin, orientation, pts, numbers, start=None):
        # CSYS seçiliyse aynen döner. Değilse pts'ten hesaplar; hesaplanamazsa (None, None).
        # numbers: pts'teki noktaların tablo numaraları
        # start: P1 tüp ekseninde değilse tüpün ucu (nokta, numara). Orijin P1'de kalır, yönler tüpün ucundan
        self._auto_csys = None
        if origin is None:
            way, no = (pts, numbers) if start is None else ([start[0]] + list(pts[1:]), [start[1]] + list(numbers[1:]))
            got = self.axes_from_points(way, self.csys_flipped()) if len(way) > 2 else None
            if got:
                x, y, z, a, b = got
                origin, orientation = NXOpen.Point3d(*pts[0]), CsysAxes(x, y, z)
                self._auto_csys = {"p": tuple(pts[0]), "axes": (("X", x), ("Y", y), ("Z", z)),
                                   "a": no[a], "b": no[b], "start": None if start is None else start[1],
                                   "reach": max(self._dist(p, pts[0]) for p in pts)}
        self._csys_missing = origin is None
        return origin, orientation

    @staticmethod
    def first_straights(chain):
        # Tüpün iki ucunda, ilk büküme kadar olan düz boy: (zincirin başı, zincirin sonu)
        def run(segs):
            total = 0.0
            for g in segs:
                if g["type"] == "arc":
                    break
                total += g["len"]
            return total
        return run(chain), run(chain[::-1])

    def longer_side(self, chain):
        # P1 kuralı: ilk düz kısmı uzun olan uç. Fark 0,5 mm'den azsa yolun ilk çizilen ucu.
        # Dönüş: ("start"/"end", Listing satırı)
        a, b = self.first_straights(chain)
        if abs(a - b) < 0.5:
            return "start", (f"P1 side: both first straights are equal ({self.fmt(a)} mm), the first drawn end of the "
                             "path was used. Check that this is the correct end.")
        return ("start" if a > b else "end",
                f"P1 side: the end with the longer first straight ({self.fmt(max(a, b))} mm, "
                f"other end {self.fmt(min(a, b))} mm)")

    CHOICE_NOTE = "P1 side: selected by the user with 'Next CSYS'"

    def end_of_choice(self, ends):
        # "Next CSYS" ile seçilen uç: ends içindeki sırası, seçim yoksa None. Uçlar düğme için saklanır
        self._free_ends = [tuple(p) for p in ends]
        choice = self.__dict__.get("_choice")
        if not choice:
            return None
        return min(range(len(ends)), key=lambda k: self._dist(ends[k], choice["p"]))

    def auto_start_point(self, items, picked, chain):
        # CSYS yokken P1: menüden seçilen nokta > elle ilk seçilen nokta/fitting > ilk düz kısmı uzun uç.
        # items: zincir yönünde; picked: seçim sırasıyla noktalar. Dönüş: (P1, "start"/"end")
        ends = [k for k, q in enumerate(items) if q["kind"] == "uc"]
        base = {"start": items[ends[0]], "end": items[ends[1]]}
        outer = {}
        for side, group in (("start", items[:ends[0]]), ("end", items[ends[1] + 1:])):
            for q in group:
                outer[getattr(q.get("obj"), "Tag", None)] = (side, q)
        def side_of(o):
            if o.Tag in outer:
                return outer[o.Tag][0]
            p = self._v(o.Coordinates)        # tüpün ucuna konmuş nokta tabloda ayrıca yer almaz
            return next((s for s in base if self._dist(p, base[s]["p"]) <= self.PATH_TOL), None)
        chosen = getattr(self, "auto_start", None) or {}
        by_program = {b.Tag for b in (self.__dict__.get("_found") or {}).get("fittings", ())}
        by_user = [o for o in picked if not (isinstance(o, FittingPort) and o.body.Tag in by_program)]
        side = chosen.get("side") or next((s for s in map(side_of, by_user) if s), None)
        if side is None:
            side, self._start_note = self.longer_side(chain)
        k = self.end_of_choice([base["start"]["p"], base["end"]["p"]])
        if k is not None:
            side, self._start_note = ("start", "end")[k], self.CHOICE_NOTE
        self._end_used = tuple(base[side]["p"])
        if outer.get(chosen.get("tag"), (None,))[0] == side:
            return outer[chosen["tag"]][1]["p"], side
        group = [outer[o.Tag][1] for o in picked if outer.get(o.Tag, (None,))[0] == side]
        by_hand = [q for q in group if not isinstance(q["obj"], FittingPort)]
        if by_hand:
            return by_hand[0]["p"], side
        if group:                             # ilk fittingin tüp eksenindeki portu, yoksa ilk portu
            same = [q for q in group if q["obj"].body is group[0]["obj"].body]
            return next((q for q in same if q.get("port") is None), same[0])["p"], side
        return base[side]["p"], side

    def csys_text(self):
        # Listing ve Excel için: tablo hangi CSYS'ye göre
        cs = getattr(self, "_auto_csys", None)
        if cs:
            if cs.get("start"):
                return (f"automatic: origin P1, +X parallel to the tube (P{cs['start']} to P{cs['a']}), XY plane parallel "
                        f"to P{cs['start']}, P{cs['a']} and P{cs['b']}" +
                        (", Z flipped by the user" if self.csys_flipped() else "") +
                        (" (the selected CSYS was not used)" if self.__dict__.get("_csys_ignored") else ""))
            side = "-Y side (Z flipped by the user)" if self.csys_flipped() else "+Y side"
            return (f"automatic: origin P1, +X from P1 to P{cs['a']}, XY plane through P1, P{cs['a']} and "
                    f"P{cs['b']}, P{cs['b']} on the {side}" +
                    (" (the selected CSYS was not used)" if self.__dict__.get("_csys_ignored") else ""))
        return "none, coordinates are absolute" if getattr(self, "_csys_missing", False) else "selected by the user"

    # ---- v1.34 X, Y, Z okları: otomatik CSYS'nin part'a kaydedilmesi ----
    CSYS_NAME = "TABLE_CSYS"
    POINT_NAME = "TABLE_P"          # modeldeki P noktalarının adı: TABLE_P1, TABLE_P2...

    def create_csys(self, p, axes):
        # Kalıcı CSYS (WCS > Save ile aynı tür nesne)
        x, y, z = axes
        try:
            m = NXOpen.Matrix3x3()
            m.Xx, m.Xy, m.Xz = x
            m.Yx, m.Yy, m.Yz = y
            m.Zx, m.Zy, m.Zz = z
            return self.workPart.CoordinateSystems.CreateCoordinateSystem(NXOpen.Point3d(*p), m, False)
        except Exception as first:
            try:
                matrix = self.ufs.Csys.CreateMatrix(list(x) + list(y) + list(z))
                return NXOpen.TaggedObjectManager.GetTaggedObject(self.ufs.Csys.CreateCsys(list(p), matrix))
            except Exception as second:
                raise Exception(f"{first}; {second}")

    def find_table_csys(self, want):
        # Part'taki TABLE_CSYS'ler. Dönüş: (aynı yerdeki veya None, başka yerdekilerin sayısı)
        same, others = None, 0
        try:
            for cs in self.workPart.CoordinateSystems:
                if str(cs.Name).upper() != self.CSYS_NAME:
                    continue
                o, e = cs.Origin, cs.Orientation.Element
                have = (o.X, o.Y, o.Z, e.Xx, e.Xy, e.Xz, e.Yx, e.Yy, e.Yz)
                if all(abs(a - b) <= (0.01 if k < 3 else 1e-4) for k, (a, b) in enumerate(zip(want, have))):
                    same = cs
                else:
                    others += 1
        except Exception:
            pass                     # okunamazsa yenisi oluşturulur
        return same, others

    def save_auto_csys(self):
        # Otomatik CSYS'yi çalışma part'ına ekler; görünümlerde X, Y, Z okları olarak çıkar.
        # Dönüş: özet için metin veya None (CSYS elle seçildiyse kullanıcının kendi CSYS'si vardır)
        auto = getattr(self, "_auto_csys", None)
        if not auto:
            return None
        axes = [d for _, d in auto["axes"]]
        same, others = self.find_table_csys(tuple(auto["p"]) + tuple(axes[0]) + tuple(axes[1]))
        extra = (f". WARNING: the part also contains {others} older {self.CSYS_NAME} at another position. "
                 "Delete it if its table is no longer used") if others else ""
        if same is not None:
            try:
                self.to_layer(same, CSYS_LAYER)
            except Exception as ex:
                self.log(f"[layer] {self.CSYS_NAME}: {ex}")
            return f"{self.CSYS_NAME} is already in the part (layer {same.Layer}), no new one was created" + extra
        # Sheet açıkken oluşturulan nesne modele değil sheet'e gider: kısa süre model görünümüne geç
        on_sheet = self.on_drawing()
        try:
            if on_sheet:
                self.ufs.Draw.SetDisplayState(1)
            cs = self.create_csys(auto["p"], axes)
            cs.SetName(self.CSYS_NAME)
            self.to_layer(cs, CSYS_LAYER)
            text = f"{self.CSYS_NAME} created at P1 (layer {cs.Layer}). X, Y, Z arrows are shown in the views " \
                   "where this layer is visible" + extra
        except Exception as ex:
            text = f"WARNING: {self.CSYS_NAME} could not be created, X, Y, Z arrows are missing: {ex}"
        if on_sheet:
            try:
                self.ufs.Draw.SetDisplayState(2)
            except Exception as ex:
                text += f". WARNING: the sheet could not be displayed again, turn on 'Display Sheet' ({ex})"
        return text

    # ==================================================================
    # v1.35 — Otomatik resim (ikinci sekme): tek Apply ile tablo + not, boru görünümü,
    #   P numaraları ve X, Y, Z okları.
    #   Görünüm, elle yapılan "Base View > Orient View Tool" işleminin aynısıdır:
    #     bize bakan yön (Normal Direction) = CSYS'nin Z'si, sağa bakan yön = CSYS'nin X'i
    # ==================================================================
    def pick_sheet(self):
        # Hiç sheet açık değilken kullanılacak sheet. Dönüş: (sheet veya None, bulunamadıysa mesaj)
        sheets = list(self.workPart.DrawingSheets)
        if not sheets:
            return None, "This part has no drawing sheet. Create the sheet in Drafting first."
        if len(sheets) == 1:
            return sheets[0], None
        empty = [s for s in sheets if not list(s.GetDraftingViews())]
        if len(empty) == 1:
            return empty[0], None
        return None, ("No drawing sheet is open and the part has several sheets: " +
                      ", ".join(s.Name for s in sheets) + ".\nOpen the one you want in Drafting first.")

    def show_model_if_empty(self):
        # Sheet'te hiç görünüm yoksa tüp ekranda görünmez, seçilemez: modeli göster
        try:
            sheet = self.workPart.DrawingSheets.CurrentDrawingSheet
            if sheet is None and self.__dict__.get("_sheet") is None:
                self._sheet = self.pick_sheet()[0]       # dialog model ekranında açıldı: Apply'da bu sheet açılır
                self.show_sheet_info()
            if sheet is not None and self.on_drawing() and not list(sheet.GetDraftingViews()):
                self._sheet = sheet
                self.ufs.Draw.SetDisplayState(1)
                self._model_shown = True
        except Exception as ex:
            self.log("[view] The sheet has no views and the model could not be displayed. "
                     f"Turn off 'Display Sheet' to select the tube. ({ex})")

    def show_sheet(self):
        # Çıktıdan önce sheet ekranda olmalı (model görünürken tablo modele yazılır). Dönüş: sheet
        if not self.on_drawing():
            try:
                self.ufs.Draw.SetDisplayState(2)
            except Exception:
                pass
        sheet = self.workPart.DrawingSheets.CurrentDrawingSheet
        if sheet is None:
            sheet, why = self.__dict__.get("_sheet"), None
            if sheet is None:
                sheet, why = self.pick_sheet()
            if sheet is None:
                raise Exception(why)
            try:
                sheet.Open()
            except Exception as ex:
                raise Exception(f"The sheet {sheet.Name} could not be opened: {ex}.\nSwitch to Drafting and try again.")
            if not self.on_drawing():
                try:
                    self.ufs.Draw.SetDisplayState(2)
                except Exception:
                    pass
        self._model_shown = False
        return sheet

    @staticmethod
    def name_key(text):
        # Ad karşılaştırması: büyük harf, tek boşluk
        return " ".join(str(text or "").replace("İ", "I").replace("ı", "i").upper().split())

    def drawing_tables(self):
        # Part'taki bütün tablolar: [{"names", "cells" (satır listesi), "origin", "size", "error"}]
        tab, found, seen = self.ufs.Tabnot, [], set()
        for section in self.workPart.Annotations.TableSections:
            info = {"names": [], "cells": [], "origin": None, "size": None, "error": ""}
            try:
                note = tab.AskTabularNoteOfSection(section.Tag)
                if note in seen:                         # sayfaya bölünmüş tablonun ikinci parçası
                    continue
                seen.add(note)
                info["names"].append(str(section.Name or ""))
                try:
                    info["names"].append(str(self.ufs.Obj.AskName(note) or ""))
                except Exception:
                    pass                                 # adı yok
                rows = [tab.AskNthRow(note, r) for r in range(tab.AskNmRows(note))]
                cols = [tab.AskNthColumn(note, c) for c in range(tab.AskNmColumns(note))]
                info["cells"] = [[self.read_cell(r, c) for c in cols] for r in rows]
                try:
                    o = section.AnnotationOrigin
                    info["origin"] = (o.X, o.Y)
                    info["size"] = (sum(float(tab.AskColumnWidth(c)) for c in cols),
                                    sum(float(tab.AskRowHeight(r)) for r in rows))
                except Exception as ex:
                    self.log(f"[table] position or size could not be read: {ex}")
            except Exception as ex:
                info["error"] = str(ex)
            info["names"] = [n for n in dict.fromkeys(info["names"]) if n]
            found.append(info)
        return found

    def read_cell(self, row, col):
        # Ekranda görünen yazı (bağlı değerler çözülmüş); birleşik hücrenin boş kısmı ""
        try:
            cell = self.ufs.Tabnot.AskCellAtRowCol(row, col)
            try:
                text = self.ufs.Tabnot.AskEvaluatedCellText(cell)
            except Exception:
                text = self.ufs.Tabnot.AskCellText(cell)
            return " / ".join(t.strip() for t in str(text or "").splitlines() if t.strip())
        except Exception:
            return ""

    def find_table(self, tables, name):
        # Önce tablonun adı, yoksa ilk iki satırındaki yazı. Dönüş: (tablolar, nasıl bulundu)
        key = self.name_key(name)
        by_name = [t for t in tables if key in map(self.name_key, t["names"])]
        if by_name:
            return by_name, "name"
        return [t for t in tables if any(key in self.name_key(c) for row in t["cells"][:2] for c in row)], "text"

    def list_tables(self):
        # "Read Tables": tabloları Listing'e yazar
        lw = self.theSession.ListingWindow
        lw.Open()
        lw.WriteLine("=" * 60)
        lw.WriteLine(f"TABLES ON THE DRAWING ({VERSION})")
        lw.WriteLine("=" * 60)
        tables = self.drawing_tables()
        used = []

        def place(t):
            text = ""
            if t["size"]:
                text += f", {t['size'][0]:.2f} x {t['size'][1]:.2f}"
            if t["origin"]:
                text += f", at X {t['origin'][0]:.2f} Y {t['origin'][1]:.2f}"
            return f"{len(t['cells'])} rows x {len(t['cells'][0]) if t['cells'] else 0} columns" + text

        for name in READ_TABLES:
            hits, how = self.find_table(tables, name)
            if not hits:
                lw.WriteLine(f"{name}: NOT FOUND")
            for t in hits:
                used.append(id(t))
                lw.WriteLine(f"{name}: found by {how}, {place(t)}")
                if t["error"]:
                    lw.WriteLine(f"   WARNING: could not be read: {t['error']}")
                for i, row in enumerate(t["cells"], 1):
                    for j, text in enumerate(row, 1):
                        if text:
                            lw.WriteLine(f"   R{i}C{j} = {text}")
            lw.WriteLine("")
        others = [t for t in tables if id(t) not in used]
        lw.WriteLine(f"Other tables: {len(others)}")
        for t in others:
            first = next((c for row in t["cells"] for c in row if c), "")
            lw.WriteLine(f"   name: {', '.join(t['names']) or '(none)'}; first text: {first[:50] or '(empty)'}; " +
                         (f"could not be read: {t['error']}" if t["error"] else place(t)))

    def read_sheet(self):
        # Açık sheet'in bilgisi; açık sheet yoksa None.
        # w, h: inç; size: "E" gibi ad (standart değilse None)
        sheets = self.workPart.DrawingSheets
        sheet = sheets.CurrentDrawingSheet or self.__dict__.get("_sheet")
        if sheet is None:
            return None
        w, h = float(sheet.Length), float(sheet.Height)
        if max(w, h) > 150:                     # mm sheet (bkz. sheet_layout)
            w, h = w / 25.4, h / 25.4
        size = next((n for n, a, b in SHEET_SIZES if abs(w - a) <= 0.1 and abs(h - b) <= 0.1), None)
        try:
            num, den = sheet.GetScale()
            scale = f"{num:g}:{den:g}"
        except Exception:
            scale = "?"
        try:
            names = [s.Name for s in sheets]
        except Exception:
            names = []
        order = f" ({names.index(sheet.Name) + 1}/{len(names)})" if sheet.Name in names else ""
        return {"name": sheet.Name, "order": order, "w": w, "h": h, "size": size, "scale": scale}

    @staticmethod
    def sheet_size_text(info):
        return f"{info['size'] or 'not a standard size'} ({info['w']:.4g} x {info['h']:.4g} in)"

    def sheet_line(self):
        # Listing satırı; bilgi okunamazsa resim yine oluşsun
        try:
            info = self.read_sheet()
            return [f"Sheet             : {info['name']}{info['order']}, size {self.sheet_size_text(info)}, "
                    f"scale {info['scale']}"] if info else []
        except Exception as ex:
            return [f"WARNING: The sheet information could not be read: {ex}"]

    def show_sheet_info(self):
        # İkinci sekmedeki bilgi satırlarını doldurur
        if not any(self.__dict__.get(n) is not None for n in ("sheetName", "sheetSize", "sheetScale")):
            return                                       # DLX'te bu alanlar yok
        try:
            info = self.read_sheet()
            values = ("No sheet is open", "-", "-") if info is None else \
                (info["name"] + info["order"], self.sheet_size_text(info), info["scale"])
        except Exception as ex:
            values = ("?", "?", "?")
            self.log(f"[sheet] The sheet information could not be read: {ex}")
        for block, value in zip(("sheetName", "sheetSize", "sheetScale"), values):
            block = self.__dict__.get(block)
            if block is not None:
                try:
                    block.Value = value
                except Exception as ex:
                    self.log(f"[sheet] The sheet information could not be shown: {ex}")

    def sheet_layout(self):
        # Dönüş: (genişlik mm, yükseklik mm, ölçek (pay, payda))
        sheet = self.show_sheet()
        w, h = float(sheet.Length), float(sheet.Height)
        if max(w, h) <= 150:                    # inç sheet (en büyüğü J3 = 99); mm sheet'ler daha büyüktür
            w, h = w * 25.4, h * 25.4
        try:
            num, den = sheet.GetScale()         # NX yeni görünüme de bu ölçeği verir
            scale = (float(num), float(den)) if num > 0 and den > 0 else (1.0, 1.0)
        except Exception:
            scale = (1.0, 1.0)
        return w, h, scale

    def find_model_points(self):
        # Part'taki TABLE_P1, TABLE_P2... noktaları: [(numara, (x, y, z), Point)]
        found = []
        try:
            for pt in self.workPart.Points:
                m = re.match(self.POINT_NAME + r"(\d+)$", str(pt.Name).upper())
                if m:
                    c = pt.Coordinates
                    found.append((int(m.group(1)), (c.X, c.Y, c.Z), pt))
        except Exception:
            pass                     # okunamazsa yenisi oluşturulur
        return found

    def save_model_points(self, rows):
        # P noktalarını modele Point olarak ekler; numaralar bunlara bağlanır (_note_points).
        # Aynı yerde aynı adlı nokta varsa o kullanılır. Dönüş: özet için metin
        self._note_points = {}
        want = [(i, tuple(self._v(r["abs"]))) for i, r in enumerate(rows, 1)]
        same = lambda a, b: a[0] == b[0] and self._dist(a[1], b[1]) <= 0.01
        have = self.find_model_points()
        others = sum(1 for h in have if not any(same(h, w) for w in want))
        for w in want:
            old = next((h[2] for h in have if same(h, w)), None)
            if old is not None:
                self._note_points[w[0]] = old
                try:
                    self.to_layer(old, POINT_LAYER)
                except Exception as ex:
                    self.log(f"[layer] {self.POINT_NAME}{w[0]}: {ex}")
        new = [w for w in want if w[0] not in self._note_points]
        names = f"{self.POINT_NAME}1-{self.POINT_NAME}{len(want)}"
        extra = (f". WARNING: the part also contains {others} older {self.POINT_NAME} point(s) at another position. "
                 "Delete them if they are no longer used") if others else ""
        if not new:
            return f"{names} are already in the part (layer {POINT_LAYER}), no new points were created" + extra
        # Sheet açıkken oluşturulan nesne modele değil sheet'e gider: kısa süre model görünümüne geç
        on_sheet, count = self.on_drawing(), 0
        try:
            if on_sheet:
                self.ufs.Draw.SetDisplayState(1)
            for i, q in new:
                pt = self.workPart.Points.CreatePoint(NXOpen.Point3d(*q))
                pt.SetVisibility(NXOpen.SmartObject.VisibilityOption.Visible)     # yeni nokta görünmez gelir
                pt.SetName(f"{self.POINT_NAME}{i}")
                self.to_layer(pt, POINT_LAYER)
                self._note_points[i] = pt
                count += 1
            text = f"{count} point(s) created on the model, names {names} (layer {pt.Layer})" + extra
        except Exception as ex:
            text = f"WARNING: only {count} of {len(new)} model points could be created: {ex}"
        if on_sheet:
            self.show_sheet()
        return text

    def table_axes(self):
        # Tablonun CSYS'si: (orijin, (X, Y, Z))
        auto = getattr(self, "_auto_csys", None)
        if auto:
            return tuple(auto["p"]), [d for _, d in auto["axes"]]
        origin, orientation = self.get_csys()
        e = orientation.Element
        return self._v(origin), [(e.Xx, e.Xy, e.Xz), (e.Yx, e.Yy, e.Yz), (e.Zx, e.Zy, e.Zz)]

    def tube_extents(self, rows, origin, axes, scale):
        # Tüpün model uzayındaki ortası ve görünümde kaplayacağı yer (P numaraları dahil, mm)
        od = (self.info_of_rows(rows) or {}).get("od") or 25.0
        rel = [self._sub(self._v(r["abs"]), origin) for r in rows]
        spans = [(min(self._dot(q, a) for q in rel), max(self._dot(q, a) for q in rel)) for a in axes]
        center = origin
        for (low, high), a in zip(spans, axes):
            center = self._add(center, self._mul(a, (low + high) / 2))
        k = scale[0] / scale[1]
        return center, tuple((high - low + od) * k + 2 * AUTO_BORDER for low, high in spans[:2])

    def table_block(self, lw, rows, rules, table_size):
        # Tablo ve altındaki notun kapladığı yer (mm). Not boyu yaklaşık hesaplanır.
        lines, _ = self.table_note_lines(rows, rules)
        plain = [re.sub(r"<C[\d.]*>", "", t) for t in lines]
        width = max([0.85 * TABLE_NOTE_SIZE * len(t) for t in plain] + [45.0 * table_size[1]])
        height = self.table_height(lw, self._last_tabnote, table_size[0]) + TABLE_NOTE_GAP + \
            1.8 * TABLE_NOTE_SIZE * len(lines)
        return width, height

    def table_block_guess(self, rows, rules):
        # Tablo oluşturulmadan önce tablo + not için ayrılan yer (mm); gerçeğinden biraz büyük
        lines, _ = self.table_note_lines(rows, rules)
        plain = [re.sub(r"<C[\d.]*>", "", t) for t in lines]
        return (max([0.85 * TABLE_NOTE_SIZE * len(t) for t in plain] + [45.0 * 5]),
                10.0 * (len(rows) + 3) + TABLE_NOTE_GAP + 1.8 * TABLE_NOTE_SIZE * len(lines))

    @staticmethod
    def place_side_by_side(w, h, block, size):
        # Tablo görünümün sağında, üst kenarları hizalı. Görünüm sheet'in ortasında, yer yoksa sola kayar.
        # Dönüş: (görünümün ortası, tablonun sol üst köşesi) veya None (yan yana sığmıyor)
        m, half = AUTO_MARGIN, size[0] / 2
        if size[0] + AUTO_NEAR + block[0] > w - 2 * m or max(size[1], block[1]) > h - 2 * m:
            return None
        need = half + AUTO_NEAR + block[0]                # görünümün ortasından tablonun dış kenarına
        top = max(h / 2 + size[1] / 2, m + block[1])
        x = min(w / 2, w - m - need)                      # gerekirse görünüm sola kayar
        return (x, h / 2), (x + half + AUTO_NEAR, top)

    @staticmethod
    def view_place(w, h, block, size):
        # Görünümün ortası: sheet'in ortası; tabloya değiyorsa tablonun sağı, o da olmazsa altı.
        # Dönüş: ((x, y), sığdı mı)
        m = AUTO_MARGIN
        right, below = m + block[0] + AUTO_GAP, h - m - block[1] - AUTO_GAP
        wide, high = size[0] <= w - 2 * m, size[1] <= h - 2 * m
        if wide and high and (w / 2 - size[0] / 2 >= right or h / 2 + size[1] / 2 <= below):
            return (w / 2, h / 2), True
        if high and size[0] <= w - m - right:
            return ((right + w - m) / 2, h / 2), True
        if wide and size[1] <= below - m:
            return (w / 2, (m + below) / 2), True
        return (w / 2, h / 2), False

    def no_room_text(self, w, h, block, size, scale):
        fits = next((f"{name} ({a} x {b} in)" for name, a, b in SHEET_SIZES
                     if self.view_place(a * 25.4, b * 25.4, block, size)[1]), None)
        return (f"WARNING: The tube view and the table do not fit on this sheet at scale {scale[0]:g}:{scale[1]:g}. "
                f"View: {size[0]:.0f} x {size[1]:.0f} mm, sheet: {w:.0f} x {h:.0f} mm. " +
                (f"Smallest sheet that fits: {fits}." if fits else "No standard sheet is large enough, use a smaller "
                                                                  "scale."))

    def add_base_view(self, origin, axes, normal, point, scale):
        part = self.workPart
        builder = part.DraftingViews.CreateBaseViewBuilder(NXOpen.Drawings.BaseView.Null)
        try:
            builder.Style.ViewStyleBase.Part = part       # drawing part: oklar da görünümde çıksın
            views = list(part.ModelingViews)
            builder.SelectModelView.SelectedView = next((v for v in views if str(v.Name).upper() == "TOP"), views[0])
            direction = lambda d: part.Directions.CreateDirection(
                NXOpen.Point3d(*origin), NXOpen.Vector3d(*d), NXOpen.SmartObject.UpdateOption.AfterModeling)
            builder.Style.ViewStyleOrientation.Ovt.NormalDirection = direction(self._mul(axes[2], normal))
            builder.Style.ViewStyleOrientation.Ovt.XDirection = direction(axes[0])
            builder.Scale.Numerator, builder.Scale.Denominator = scale
            builder.Placement.Placement.SetValue(NXOpen.TaggedObject.Null, part.Views.WorkView,
                                                 NXOpen.Point3d(point[0], point[1], 0.0))
            return builder.Commit()
        finally:
            builder.Destroy()

    def view_state(self, view, origin, axes, center, limit):
        # Görünümü ölçer: "ok", "flipped" (Y aşağı), "unit" (konum inç alınmış) veya "other"
        self.__dict__.get("_unit_factor", {}).pop(view.Tag, None)
        at = lambda q: self.model_to_drawing(view, NXOpen.Point3d(*q))
        o, c = at(origin), at(center)
        ends = [at(self._add(origin, self._mul(a, 100.0))) for a in axes[:2]]
        (xx, xy), (yx, yy) = [(q.X - o.X, q.Y - o.Y) for q in ends]
        size = math.hypot(xx, xy)
        if size == 0 or xx < 0.99 * size or abs(yx) > 0.02 * size or abs(yy) < 0.99 * size:
            return "other"
        if yy < 0:
            return "flipped"
        return "unit" if max(abs(c.X), abs(c.Y)) > 5 * limit else "ok"

    def create_tube_view(self, lw, origin, axes, center, point, scale, limit):
        # Görünümü ekler ve yönünü kontrol eder. NX normal yönü veya konumu beklenenden farklı
        # yorumlarsa geri alıp düzelterek bir kez daha ekler.
        normal, unit, tried = 1, 1.0, set()
        while True:
            mark = self.theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "Tube View")
            view = self.add_base_view(origin, axes, normal, (point[0] * unit, point[1] * unit), scale)
            state = self.view_state(view, origin, axes, center, limit)
            if state not in ("flipped", "unit") or state in tried:
                break
            tried.add(state)
            self.theSession.UndoToMark(mark, None)
            if state == "flipped":
                normal = -normal
            else:
                unit = 1 / 25.4
        if state != "ok":
            try:
                m = NXOpen.Matrix3x3()
                (m.Xx, m.Xy, m.Xz), (m.Yx, m.Yy, m.Yz), (m.Zx, m.Zy, m.Zz) = axes
                view.Orient(m)
                state = self.view_state(view, origin, axes, center, limit)
            except Exception as ex:
                lw.WriteLine(f"View orientation correction failed: {ex}")
        self._view_text = f"{view.Name} created, scale {scale[0]:g}:{scale[1]:g}, XY plane of the CSYS faces you, " \
                          "X points to the right"
        if state != "ok":
            self._view_text = f"WARNING: {view.Name} was created but is NOT oriented to the CSYS (check: {state}). " \
                              "Edit the view with Orient View Tool: Normal Direction = Z, X Direction = X of the CSYS"
        return view

    def widen_view_frame(self, lw, view, origin, center, size):
        # NX çerçeveyi boruya göre çizer, CSYS'nin Y ve Z harfleri kesilir: çerçeveyi genişlet.
        # Dönüş: (çerçeve, okların kapladığı yer), ikisi de (x0, y0, x1, y1) mm
        o, c = [self.model_to_drawing(view, NXOpen.Point3d(*q)) for q in (origin, center)]
        # Okların ekrandaki boyu sabittir; sheet'in tamamı görünürken yaklaşık bu kadar yer kaplar
        arrows = (o.X - 8.0, o.Y - 8.0, o.X + 45.0, o.Y + 52.0)
        boxes = [(c.X - size[0] / 2, c.Y - size[1] / 2, c.X + size[0] / 2, c.Y + size[1] / 2),
                 (arrows[0] - 7.0, arrows[1] - 7.0, arrows[2], arrows[3])]
        join = lambda bs: (min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs))
        try:
            b = [float(v) for v in self.ufs.Draw.AskViewBorders(view.Tag)]
            k = self.map_unit_factor(view)              # UF çizim birimi (inç sheet'te inç) → mm
            for unit in (k, 1.0):
                x0, x1 = sorted((b[0] * unit, b[2] * unit))
                y0, y1 = sorted((b[1] * unit, b[3] * unit))
                if x0 - 1 <= c.X <= x1 + 1 and y0 - 1 <= c.Y <= y1 + 1:
                    break
            else:
                raise Exception("frame units not recognized")
            frame = join(boxes + [(x0 - 5.0, y0 - 5.0, x1 + 5.0, y1 + 5.0)])
            self.ufs.Draw.DefineViewManualRect(view.Tag, [v / unit for v in frame])
            return frame, arrows
        except Exception as ex:
            lw.WriteLine("WARNING: The view frame could not be widened, the letters of the X, Y, Z arrows may be "
                         f"cut off: {ex}")
            return join(boxes), arrows

    def tube_band(self, view, rows, scale):
        # Borunun sheet üzerinde kapladığı yer: [(x, y, yarı kalınlık)], yaklaşık 2 mm aralıklı
        k = scale[0] / scale[1]
        half = ((self.info_of_rows(rows) or {}).get("od") or 12.0) / 2
        thick = half                                    # fitting tarafı daha kalın olabilir
        for body in self.selected_fittings():
            try:
                thick = max([thick] + [c["r"] for c in self.fitting_data(body)[0]])
            except Exception:
                pass
        line = []                                       # (nokta, buraya gelen parçanın yarı kalınlığı)
        for i, r in enumerate(rows):
            pts = [self._v(r["abs"])]
            if r.get("kind") == "kose" and r.get("seg"):
                pts = list(self._arc_samples(r["seg"], 12))
                if line and self._dist(line[-1][0], pts[0]) > self._dist(line[-1][0], pts[-1]):
                    pts.reverse()
            fit = r.get("kind") == "fit" or (i and rows[i - 1].get("kind") == "fit")
            line += [(q, thick if fit else half) for q in pts]
        flat = [(self.model_to_drawing(view, NXOpen.Point3d(*q)), t * k) for q, t in line]
        band = []
        for (a, _), (b, t) in zip(flat, flat[1:]):
            n = max(1, int(math.hypot(b.X - a.X, b.Y - a.Y) / 2.0))
            band += [(a.X + (b.X - a.X) * j / n, a.Y + (b.Y - a.Y) * j / n, t) for j in range(n + 1)]
        return band

    @staticmethod
    def clear_labels(points, texts, size, tube, blocked, limits):
        # P numaralarını borunun, okların, tablonun, çerçevenin ve birbirinin dışına yerleştirir.
        # tube: tube_band() çıktısı; blocked: boş kalacak dikdörtgenler; limits: sheet.
        # Yazı, noktadan çıkan çizginin ucunda (diz) yatay kısa bir çizgiden sonra başlar.
        stub = 7.0
        overlap = lambda a, b: a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]
        inside = lambda x, y, b: b[0] < x < b[2] and b[1] < y < b[3]
        def cross(p, q, r, t):                          # iki doğru parçası kesişiyor mu
            side = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            return side(p, q, r) * side(p, q, t) < 0 and side(r, t, p) * side(r, t, q) < 0
        placed, leaders, result = [], [], []
        for (px, py), text in zip(points, texts):
            w, h = len(text) * size * 0.75 / 2 + 1.5, size / 2 + 1.5
            near = [q for q in tube if abs(q[0] - px) < 130 and abs(q[1] - py) < 130]
            own = max([q[2] for q in near if math.hypot(q[0] - px, q[1] - py) < 4] or [0.0])
            best = None
            for step in range(16):
                dist = own + 9.0 + 4.0 * step
                for n in range(24):
                    a = math.radians(15 * n)
                    kx, ky = px + dist * math.cos(a), py + dist * math.sin(a)
                    way = 1 if math.cos(a) > -1e-9 else -1
                    cx = kx + way * (stub + w)
                    box = (min(kx, cx - w), ky - h, max(kx, cx + w), ky + h)
                    if box[0] < limits[0] or box[1] < limits[1] or box[2] > limits[2] or box[3] > limits[3] \
                            or any(overlap(box, b) for b in blocked + placed) \
                            or any(inside(x, y, (box[0] - 2, box[1] - 2, box[2] + 2, box[3] + 2)) for x, y in points) \
                            or any(inside(x, y, (box[0] - t - 1.5, box[1] - t - 1.5, box[2] + t + 1.5, box[3] + t + 1.5))
                                   for x, y, t in near) \
                            or any(cross((px, py), (kx, ky), *g) for g in leaders):
                        continue
                    way_pts = [(px + (kx - px) * j / 10, py + (ky - py) * j / 10) for j in range(1, 11)]
                    if any(inside(x, y, b) for x, y in way_pts for b in placed):
                        continue
                    # kısa çizgi iyi; boru içinden veya okların üstünden geçen kısım ve düz açılar kötü
                    in_tube = sum(1 for x, y in way_pts if any(math.hypot(x - q[0], y - q[1]) < q[2] for q in near))
                    in_arrow = sum(1 for x, y in way_pts if blocked and inside(x, y, blocked[0]))
                    tilt = abs(n % 6 - 3)                # 0 = 45 derece, 3 = yatay veya dikey
                    cost = dist * (1 + 0.05 * in_tube + 0.05 * in_arrow) + 2.0 * tilt
                    # yazı başka bir noktaya kendi noktasından yakınsa karıştırılır
                    mine = math.hypot(cx - px, ky - py)
                    if any(0.5 < math.hypot(x - px, y - py) and math.hypot(cx - x, ky - y) < mine for x, y in points):
                        cost += 10.0
                    if best is None or cost < best[0]:
                        best = (cost, cx, ky, box, ((px, py), (kx, ky)))
            if best is None:                            # yer yok: çarpışmaya bakmadan sağ üste
                kx, ky = px + own + 15.0, py + own + 15.0
                best = (0, kx + stub + w, ky, (kx, ky - h, kx + stub + 2 * w, ky + h), ((px, py), (kx, ky)))
            b = best[3]
            placed.append((b[0] - 2, b[1] - 2, b[2] + 2, b[3] + 2))
            leaders.append(best[4])
            result.append((best[1], best[2]))
        return result

    # ---- v1.36 seçim yapılmadıysa tüpü ve fittingleri bulma ----
    def assembly_bodies(self, load=False):
        # Çalışma part'ı ve bileşenlerindeki görünür gövdeler: [(gövde, prototip gövde, parça adı)]
        # load: tam yüklenmemiş part'ları önce tam yükle
        found, seen = [], set()
        self._unread_parts, self._newly_loaded = [], False
        def add(body, proto, name):
            if body is None or body.Tag in seen or getattr(body, "IsBlanked", False) \
                    or not getattr(proto, "IsSolidBody", True):
                return
            seen.add(body.Tag)
            found.append((body, proto, name))
        for b in self.workPart.Bodies:
            add(b, b, "this part")
        root = self.workPart.ComponentAssembly.RootComponent
        stack = list(root.GetChildren()) if root is not None else []
        count = 0
        while stack:
            comp = stack.pop(0)
            count += 1
            self.say(None, f", component {count}")
            if getattr(comp, "IsSuppressed", False) or getattr(comp, "IsBlanked", False):
                continue
            stack += list(comp.GetChildren())
            try:
                part = comp.Prototype
                if load and not part.IsFullyLoaded:
                    part.LoadThisPartFully()
                    self._newly_loaded = True
                bodies = list(part.Bodies)
            except Exception as ex:
                self.log(f"[auto] {comp.DisplayName} could not be read (not loaded?): {ex}")
                self._unread_parts.append(f"{comp.DisplayName}: the part could not be read (not loaded?)")
                continue
            for b in bodies:
                add(comp.FindOccurrence(b), b, comp.DisplayName)
        return found

    def is_far(self, body, points, limit):
        # Gövdenin kutusu (absolute eksenlerde) bütün noktalardan limit'ten uzak mı? Kenarları tek tek
        # okumadan hızlı eleme. Kutu gövdenin kendi köşesini içermiyorsa (birim veya eksen farkı)
        # ya da okunamıyorsa False: gövde eskisi gibi tam okunur
        try:
            b = [float(x) for x in self.ufs.ModlGeneral.AskBoundingBox(body.Tag)]
            gap = lambda p: sum(max(b[i] - p[i], 0.0, p[i] - b[i + 3]) ** 2 for i in range(3)) ** 0.5
            corners = [self._v(v) for e in list(body.GetEdges())[:3] for v in e.GetVertices()]
            size = max(b[i + 3] - b[i] for i in range(3))
            if len(corners) < 2 or size <= 0 or any(gap(c) > 0.5 for c in corners):
                return False
            return all(gap(self._v(p)) > limit + 1.0 for p in points)
        except Exception:
            return False

    def fittings_at_ends(self, chain, ends, bodies, tube, od, bore):
        # Tüpün iki ucundaki gövdeler. Dönüş: (değenler, biraz uzaktakiler, kullanılmayanların sebepleri)
        hits, loose, reasons = [{"start": [], "end": []} for _ in range(3)]
        limit = 1.5 * od + 5.0
        for body, _, part_name in bodies:
            if body.Tag == tube.Tag:
                continue
            if self.is_far(body, ends.values(), limit):
                continue
            why, verts = "", []
            for e in body.GetEdges():                   # uzaktaki gövdelerin dairelerini okuma
                try:
                    verts += [self._v(v) for v in e.GetVertices()]
                except Exception as ex:
                    why = str(ex)
            if not verts:                               # tam daire kenarda köşe olmayabilir: daireleri oku
                verts = [a["c"] for a in self.fitting_data(body)[0]]
            if not verts:
                for side in ends:
                    reasons[side].append(f"{part_name}: its edges could not be read {why}".strip())
                continue
            far, near = min((min(self._dist(v, p) for v in verts), side) for side, p in ends.items())
            if far > limit:
                continue
            data = self.fitting_data(body)
            if not data[0]:
                reasons[near].append(f"{part_name}: no circular edge" + (f" ({data[3]})" if data[3] else ""))
                continue
            side, gap, pts = self.ports_of_fitting(chain, data, bore)
            if not pts:
                reasons[side or near].append(f"{part_name}: no port found" +
                                             (f" ({'; '.join(self._port_notes[0][:3])})" if self._port_notes[0] else ""))
            elif gap is None:
                reasons[near].append(f"{part_name}: not on the axis of the tube end")
            elif gap <= self.WELD_GAP:
                hits[side].append((body, part_name))
            elif gap <= max(5.0, od / 2):
                loose[side].append((gap, body, part_name))
            else:
                reasons[side].append(f"{part_name}: {self.fmt(gap)} mm away from the tube end")
        return hits, loose, reasons

    ORDER_HELP = ("\nSelect the tubes in 'Tube Body' in the order of the point numbers: first the tube with P1, "
                  "then the tubes of one branch, then the tubes of the other branch.")

    def weld_tree(self, read, ends, by_user):
        # Dallı hat veya boruları kullanıcının sırayla seçtiği hat. e["same"]: aynı yerde buluşan diğer uçlar.
        # Dönüş: (hat, Listing satırları). Hattaki her boru: zinciri P1'den uzağa doğru, "parent": bağlı olduğu
        # önceki borunun sırası (ilkinde None), "kids": devamındaki boru sayısı, "end_fit": serbest uçtaki fitting
        names = lambda ks: ", ".join(read[k]["name"] for k in ks)
        other = lambda e: next(f for f in ends if f["tube"] == e["tube"] and f is not e)
        length = lambda k: sum(g["len"] for g in read[k]["chain"])
        free = [e for e in ends if not e["same"]]
        lines = []
        if by_user:
            root = [e for e in free if e["tube"] == 0]
            if not root:
                raise Exception(f"P1 must be at a free end, but both ends of the first selected tube ({names([0])}) are "
                                "connected to other tubes." + self.ORDER_HELP)
            root, order = root[0], list(range(len(read)))
            self._free_ends = [tuple(root["p"])]          # P1 ilk seçilen boruda; yalnız yönler değişebilir
            lines.append(f"P1 side: the first selected tube ({names([0])}); numbering order selected by the user")
        else:
            if not free:
                raise Exception(f"The tubes form a closed line: {names(range(len(read)))}. P1 cannot be chosen.")
            self.end_of_choice([e["p"] for e in free])
            root, order, text = self.weld_order(read, ends, free, other, length)
            lines.append(text)
        self._end_used = tuple(root["p"])
        # Boruları sırayla bağla
        entry, line, place = {root["tube"]: root}, [], {}
        for n, k in enumerate(order):
            if n:
                links = [e for e in ends if e["tube"] == k and any(f["tube"] in place for f in e["same"])]
                if not links:
                    raise Exception(f"{names([k])} is not connected to the tubes before it ({names(order[:n])})." +
                                    self.ORDER_HELP)
                if len(links) > 1:
                    raise Exception(f"The tubes form a closed line at {names([k])}. This is not supported.")
                entry[k] = links[0]
            e = entry[k]
            t, out = read[k], other(e)
            before = [f["tube"] for f in e["same"] if f["tube"] in place and entry[f["tube"]] is not f]
            t["parent"] = place[before[0]] if n and before else None
            if n and not before:                         # yalnız P1 ucuna bağlı: P1 orada serbest uç olamaz
                raise Exception(f"{names([k])} is not connected to the far end of a tube before it." + self.ORDER_HELP)
            if e["side"] == "end":
                t["chain"] = [self._flip(g) for g in reversed(t["chain"])]
            t["kids"] = len({f["tube"] for f in out["same"]})
            t["joint"] = out["fit"][1] if out["fit"] and t["kids"] else None
            t["joint_body"] = out["fit"][0] if out["fit"] and t["kids"] else None
            t["end_fit"] = out["fit"][0] if out["fit"] and not t["kids"] else None
            t["ends"] = (e, out)
            place[k] = n
            line.append(t)
        return line, lines

    def weld_order(self, read, ends, free, other, length):
        # Boru sırasını program bulur: tek dallanma, belli bir ortak boru ve farklı boyda kollar gerekir.
        # Dönüş: (P1 ucu, boru sırası, Listing satırı)
        def leg(e):                                      # dallanmadaki uçtan serbest uca: (borular, serbest uç)
            tubes = []
            while e["tube"] not in tubes:
                tubes.append(e["tube"])
                out = other(e)
                if not out["same"]:
                    return tubes, out
                e = out["same"][0]
            raise Exception("The tubes form a closed line. This is not supported.")
        forks = []
        for e in ends:
            if len(e["same"]) > 1 and not any(e in f for f in forks):
                forks.append([e] + e["same"])
        at = lambda f: f[0]["fit"][1] if f[0]["fit"] else self.fmt_pt(f[0]["p"])
        if len(forks) > 1:
            raise Exception("The line branches at more than one place: " + ", ".join(at(f) for f in forks) +
                            ". The program cannot choose the numbering order." + self.ORDER_HELP)
        fork = forks[0]
        legs = []
        for e in fork:
            tubes, end = leg(e)
            g = read[e["tube"]]["chain"]
            away = self._unit(g[0]["t0"] if e["side"] == "start" else self._mul(g[-1]["t1"], -1.0))
            first = self.first_straights(read[end["tube"]]["chain"])[0 if end["side"] == "start" else 1]
            legs.append({"tubes": tubes, "end": end, "away": away, "first": first, "len": sum(map(length, tubes))})
        origin, choice = self.get_csys()[0], self.__dict__.get("_choice")
        if choice:
            stem = min(legs, key=lambda x: self._dist(x["end"]["p"], choice["p"]))
            why = "selected by the user with 'Next CSYS'"
        elif origin is not None and not self.__dict__.get("_csys_unsure"):
            o = self._v(origin)
            stem = min(legs, key=lambda x: self._dist(x["end"]["p"], o))
            why = "the free end nearest to the selected CSYS"
        else:
            # Ortak boru: diğerlerine en ters duran kol (Y'nin gövdesi, T'nin düz hattı)
            for x in legs:
                x["turn"] = sum(math.degrees(math.acos(max(-1.0, min(1.0, self._dot(x["away"], y["away"])))))
                                for y in legs if y is not x)
            top = max(x["turn"] for x in legs)
            best = sorted((x for x in legs if x["turn"] > top - 10.0), key=lambda x: -x["first"])
            if len(best) > 1 and best[0]["first"] - best[1]["first"] < 0.5:
                raise Exception(f"The line branches at {at(fork)}. The tube with P1 is not clear: " +
                                " and ".join(read[x["tubes"][0]]["name"] for x in best) + " are equal candidates." +
                                self.ORDER_HELP)
            stem = best[0]
            why = "the common tube" if len(best) == 1 else "the longer first straight on the straight-through line"
        arms = sorted((x for x in legs if x is not stem), key=lambda x: -x["len"])
        for a, b in zip(arms, arms[1:]):
            if a["len"] - b["len"] < 1.0:
                raise Exception(f"The line branches at {at(fork)} and the branches have the same length "
                                f"({self.fmt(a['len'])} mm and {self.fmt(b['len'])} mm). The program cannot choose which "
                                "one is numbered first." + self.ORDER_HELP)
        order = stem["tubes"][::-1] + [k for x in arms for k in x["tubes"]]
        text = f"P1 side: {why} ({read[order[0]]['name']}). Numbering order: " + \
            ", ".join(read[k]["name"] for k in order) + " (longer branch first)"
        return stem["end"], order, text

    def find_weld_line(self, bodies, tubes, by_user=False):
        # Birden fazla tüp: ara fittinglerle uç uca bağlı tek bir hat mı?
        # Hat self._found["line"]'a yazılır: [{"tube", "name", "chain" (hat yönünde), "cand", "joint"}]
        # joint: bu tüpten sonraki ara fittingin adı (doğrudan kaynakta None). Dönüş: Listing satırları
        names = ", ".join(t[2] for t in tubes)
        help_text = "\nFor the table of a single tube, select it in 'Tube Body'."
        tags = {t[0].Tag for t in tubes}
        user = self.selected_fittings()
        pool = [(b, None, f"Fitting {k}") for k, b in enumerate(user, 1)] if user else \
            [x for x in bodies if x[0].Tag not in tags]
        read, lines, ends = [], [f"Welded assembly: {len(tubes)} tubes found: {names}"], []
        for i, (body, _, name) in enumerate(tubes):
            self._found = {"tube": body, "fittings": []}
            try:
                chain = self.chain_segments(self.segments_for(self.source_curves()[0]))
            except Exception as ex:
                raise Exception(f"{len(tubes)} tubes were found: {names}.\n{name} could not be read: {ex}" + help_text)
            cand = self._faz3_sel
            od, inner, _ = self.tube_diameters(chain, cand)
            od = od or 25.0
            points = {"start": chain[0]["p0"], "end": chain[-1]["p1"]}
            hits, loose, reasons = self.fittings_at_ends(chain, points, pool, body, od, (inner or 0.8 * od) / 2)
            read.append({"tube": body, "name": name, "chain": chain, "cand": cand})
            for side in ("start", "end"):
                ends.append({"tube": i, "side": side, "p": points[side], "hits": hits[side] or
                             ([loose[side][0][1:]] if len(loose[side]) == 1 else []),
                             "gap": loose[side][0][0] if not hits[side] and len(loose[side]) == 1 else 0.0,
                             "reasons": reasons[side]})
        self._found = None
        # Aynı uca değen birden çok parça: iki tüpü bağlayan seçilir
        users = {}
        for e in ends:
            for body, _ in e["hits"]:
                users.setdefault(body.Tag, set()).add((e["tube"], e["side"]))
        for e in ends:
            if len(e["hits"]) > 1:
                joining = [h for h in e["hits"] if len(users[h[0].Tag]) > 1]
                if len(joining) != 1:
                    raise Exception(f"More than one part touches the tube end at {self.fmt_pt(e['p'])}: " +
                                    ", ".join(n for _, n in e["hits"]) + ".\nSelect all the fittings of the "
                                    "assembly in 'Fitting Bodies'." + help_text)
                e["hits"] = joining
            e["fit"] = e["hits"][0] if e["hits"] else None
        # Bağlantılar: aynı fittinge kaynaklı veya doğrudan uç uca duran tüp uçları
        # Dönüş: aynı yerde buluşan diğer tüp uçları. Birden fazlaysa hat dallanıyor
        def joined(e):
            return [f for f in ends if f is not e and
                    ((e["fit"] and f["fit"] and e["fit"][0].Tag == f["fit"][0].Tag) or
                     (f["tube"] != e["tube"] and self._dist(e["p"], f["p"]) <= self.WELD_GAP))]
        for e in ends:
            e["same"] = joined(e)
            e["next"] = e["same"][0] if e["same"] else None
        if by_user or any(len(e["same"]) > 1 for e in ends):
            return self.found_tree(read, ends, by_user, lines, help_text)
        other = lambda e: next(f for f in ends if f["tube"] == e["tube"] and f is not e)
        free = [e for e in ends if e["next"] is None]
        if not free:
            raise Exception(f"The tubes form a closed line: {names}. P1 cannot be chosen." + help_text)
        line, e = [], free[0]
        first = e
        while e is not None:
            t, out = read[e["tube"]], other(e)
            if e["side"] == "end":                       # hat yönünde çevir
                t["chain"] = [self._flip(g) for g in reversed(t["chain"])]
            line.append(t)
            last, e = out, out["next"]
            t["joint"] = (out["fit"][1] if out["fit"] else None) if e is not None else None
            t["joint_body"] = out["fit"][0] if e is not None and out["fit"] else None
            if e is not None and max(out["gap"], e["gap"]) > 0:
                lines.append(f"WARNING: fitting {t['joint']} was used although it is "
                             f"{self.fmt(max(out['gap'], e['gap']))} mm away from a tube end. Check it.")
        if len(line) < len(tubes):
            alone = ", ".join(t["name"] for t in read if t not in line)
            raise Exception(f"{len(tubes)} tubes were found, but they are not all connected.\nConnected: " +
                            ", ".join(t["name"] for t in line) + f"\nNot connected: {alone}" + help_text)
        for e, where in ((first, "first"), (last, "last")):
            if e["fit"]:
                lines.append(f"Found automatically: fitting {e['fit'][1]} ({where} end of the line)")
                if e["gap"]:
                    lines.append(f"WARNING: fitting {e['fit'][1]} is {self.fmt(e['gap'])} mm away from the tube end. Check it.")
            else:
                lines.append(f"WARNING: No fitting was found at the tube end {self.fmt_pt(e['p'])}. "
                             "The tube end itself is used there.")
                lines += ["   Not used: " + t for t in e["reasons"] + getattr(self, "_unread_parts", [])]
        # weld_tree ile aynı alanlar: hat tek sıra
        for i, t in enumerate(line):
            t["parent"], t["kids"] = (i - 1 if i else None), int(i < len(line) - 1)
            t["end_fit"] = last["fit"][0] if last["fit"] and not t["kids"] else None
        fits = [b for b in [first["fit"] and first["fit"][0]] + [t["joint_body"] for t in line] +
                [last["fit"] and last["fit"][0]] if b]
        self._found = {"tube": line[0]["tube"], "fittings": fits, "line": line,
                       "outer": [f["fit"][0] if f["fit"] else None for f in (first, last)]}
        return lines

    def found_tree(self, read, ends, by_user, lines, help_text):
        # find_weld_line'ın devamı: dallı veya sırası elle verilmiş hat. Dönüş: Listing satırları
        self._tree_args = (read, ends, by_user, list(lines), help_text)   # "Next CSYS" her uç için yeniden çağırır
        read, lines = [dict(t) for t in read], list(lines)
        count = {k for e in ends if e["same"] for k in (e["tube"],)}
        alone = [t["name"] for k, t in enumerate(read) if k not in count]
        if alone:
            raise Exception(f"Not connected to the other tubes: {', '.join(alone)}" + help_text)
        line, more = self.weld_tree(read, ends, by_user)
        if len(line) < len(read):
            raise Exception("Not connected to the other tubes: " +
                            ", ".join(t["name"] for t in read if t not in line) + help_text)
        lines += more
        for i, t in enumerate(line):
            e, out = t["ends"]
            for x, free in ((e, t["parent"] is None), (out, not t["kids"])):
                if free and x["fit"]:
                    lines.append(f"Found automatically: fitting {x['fit'][1]} (free end of {t['name']})")
                elif free:
                    lines.append(f"WARNING: No fitting was found at the tube end {self.fmt_pt(x['p'])}. "
                                 "The tube end itself is used there.")
                    lines += ["   Not used: " + r for r in x["reasons"] + getattr(self, "_unread_parts", [])]
                if x["gap"]:
                    lines.append(f"WARNING: fitting {x['fit'][1]} is {self.fmt(x['gap'])} mm away from the end of "
                                 f"{t['name']}. Check it.")
        start = line[0]["ends"][0]["fit"]
        fits = [start and start[0]] + [b for t in line for b in (t["joint_body"], t["end_fit"])]
        self._found = {"tube": line[0]["tube"], "fittings": [b for b in fits if b], "line": line, "tree": True,
                       "outer": [start[0] if start else None, None]}
        return lines

    def build_weld_rows(self, origin, orientation):
        # KAYNAK: kaynaklı takım. Hat boyunca bütün noktalar tek listede. Dönüş: (rows, rapor satırları)
        line, outer, tree = self._found["line"], list(self._found["outer"]), bool(self._found.get("tree"))
        self._start_note, notes, items, extra = None, [], [], []
        for i, t in enumerate(line):
            self._faz3_sel = t["cand"]
            pts, warns = self.path_points(t["chain"])
            fits = [b for b in (outer[0] if i == 0 else None, t["end_fit"]) if b is not None]
            found, _, fit_notes = self.ports_of_fittings(t["chain"], [], fits)
            got, fit_warns = self.merge_fit_points(t["chain"], pts, [self._v(f.Coordinates) for f in found], found, None,
                                                   [f.side for f in found])
            notes += fit_notes + ["Warning " + w for w in warns + fit_warns]
            for q in got:
                q["tube"] = i
            uc = [q for q in got if q["kind"] == "uc"]
            if i > 0:
                uc[0]["default"] = "ref"                 # ara kaynak uçları referans
            if t["kids"]:
                uc[-1]["default"] = "ref"
            before = [q for q in items if q["kind"] == "uc" and q["tube"] == t["parent"]][-1:]
            if before and self._dist(before[0]["p"], uc[0]["p"]) <= self.PATH_TOL:
                got.remove(uc[0])                        # doğrudan kaynak: ortak nokta bir kez
            items += got
            if t["joint_body"] is not None:              # ara fittingin tüplere bağlı olmayan ağızları
                od, inner, _ = self.tube_diameters(t["chain"], t["cand"])
                ports = self.ports_of_fitting(t["chain"], self.fitting_data(t["joint_body"]),
                                              (inner or 0.8 * (od or 25.0)) / 2)[2]
                skipped, rounded = self._port_notes
                a, n = t["chain"][-1]["p1"], t["chain"][-1]["t1"]
                nexts = [(x["chain"][0]["p0"], x["chain"][0]["t0"]) for x in line if x["parent"] == i]
                k = 0
                for q in sorted(ports, key=lambda q: self._dist(q, a)):
                    if any(self._dist(q, b) <= max(self.WELD_GAP, (od or 25.0) / 2) for b, _ in nexts):
                        continue                         # sonraki tüpün kaynak yüzü
                    k += 1
                    items.append({"p": tuple(q), "r": None, "kind": "fit", "default": None, "tube": i, "joint": True,
                                  "port": max(0.01, min(self.axis_offset(q, x, y) for x, y in [(a, n)] + nexts)),
                                  "obj": FittingPort(q, f"port:{t['joint_body'].Tag}:j{k}", t["joint_body"], None)})
                extra += [f"WARNING: {t['joint']}: {w} has no flat end face, the outermost circle was used. Check the point."
                          for w in dict.fromkeys(rounded)]
                if not k:
                    extra += [f"{t['joint']}: not used as a port: {w}" for w in list(dict.fromkeys(skipped))[:6]
                              if not w.startswith("tube axis")]
        # P1: seçili CSYS'nin orijinine yakın uç, yoksa ilk düz kısmı uzun olan uç
        lead = lambda seq: seq[:next(k for k, q in enumerate(seq) if q["kind"] == "uc") + 1]
        starts = [q["p"] for seq in ([lead(items)] if tree else [lead(items), lead(items[::-1])]) for q in (seq[:-1] or seq)]
        if not self.csys_fits(origin, starts):
            origin = orientation = None
        if tree:                                         # sıra weld_tree'de belirlendi
            back, o = False, self._v(origin) if origin is not None else None
        elif origin is not None:
            o = self._v(origin)
            near = lambda seq: min(self._dist(q["p"], o) for q in lead(seq))
            back = near(items[::-1]) < near(items)
        else:
            a, b = self.first_straights(line[0]["chain"])[0], self.first_straights(line[-1]["chain"])[1]
            back = b > a + 0.5
            self._start_note = f"P1 side: the end with the longer first straight ({self.fmt(max(a, b))} mm, " \
                f"other end {self.fmt(min(a, b))} mm)" if abs(a - b) >= 0.5 else \
                f"P1 side: both first straights are equal ({self.fmt(a)} mm). Check that this is the correct end."
            ends = [line[0]["chain"][0]["p0"], line[-1]["chain"][-1]["p1"]]
            k = self.end_of_choice(ends)
            if k is not None:
                back, self._start_note = k == 1, self.CHOICE_NOTE
            self._end_used = tuple(ends[int(back)])
        self._table_reversed = back
        if back:
            items.reverse()
            joints = [(t["joint"], t["joint_body"]) for t in line[:-1]][::-1] + [(None, None)]
            line.reverse()
            for i, t in enumerate(line):
                t["chain"] = [self._flip(g) for g in reversed(t["chain"])]
                t["joint"], t["joint_body"] = joints[i]
                t["end_fit"] = outer[0] if i == len(line) - 1 else None
                t["parent"], t["kids"] = (i - 1 if i else None), int(i < len(line) - 1)
            for q in items:
                q["tube"] = len(line) - 1 - q["tube"] - (1 if q.get("joint") else 0)
            outer.reverse()
            self._found["outer"], self._found["tube"] = outer, line[0]["tube"]
        head = lead(items)[:-1]
        if head:
            k = min(range(len(head)), key=lambda k: self._dist(head[k]["p"], o)) if origin is not None else \
                next((k for k, q in enumerate(head) if q.get("port") is None), 0)
            items.insert(0, items.pop(k))
        used = [k for k, q in enumerate(items) if k == 0 or (q.get("port") is None and not q.get("side"))]
        # P1 tüp ekseninde değilse yönler tüpün ucundan (ilk "uc") hesaplanır
        first = next(k for k, q in enumerate(items) if q["kind"] == "uc")
        start = (items[first]["p"], first + 1) if items[0].get("port") else None
        origin, orientation = self.use_auto_csys(origin, orientation, [items[k]["p"] for k in used],
                                                 [k + 1 for k in used], start)
        rows = []
        for q in items:
            abs_pt = NXOpen.Point3d(*q["p"])
            loc = self.transform_point(abs_pt, origin, orientation) if origin is not None else abs_pt
            rows.append({"abs": abs_pt, "local": (self.norm(loc.X), self.norm(loc.Y), self.norm(loc.Z)),
                         "radius": q["r"], "obj": q.get("obj"), "kind": q["kind"], "default": q["default"],
                         "port": q.get("port"), "seg": q.get("seg"), "side": q.get("side"), "away": q.get("away"),
                         "manual": None, "tube": q["tube"], "joint": q.get("joint", False)})
        for i, t in enumerate(line):                     # dalların son noktaları (en kısa mesafe notu)
            if tree and not t["kids"]:
                [r for r in rows if r["tube"] == i and not r["joint"]][-1]["line_end"] = True
        branches = sum(max(0, t["kids"] - 1) for t in line)
        report = [f"Welded assembly: {len(line)} tubes " + ("in one line" if not branches else "in a branched line") +
                  f" -> {len(rows)} points"]
        infos = []
        for i, t in enumerate(line):
            mine = [k for k, r in enumerate(rows, 1) if r["tube"] == i and not r["joint"]]
            mouths = [f"P{k}" for k, r in enumerate(rows, 1) if r["tube"] == i and r["joint"]]
            text = f"   Tube {i + 1}: {t['name']}, P{mine[0]}-P{mine[-1]}"
            if tree and i:
                text += f" (connected to Tube {t['parent'] + 1})"
            if t["kids"]:
                text += f"; then {'fitting ' + t['joint'] if t['joint'] else 'welded directly to the next tube'}" + \
                    (f", {t['kids']} branches" if t["kids"] > 1 else "")
                text += f" (opening {', '.join(mouths)})" if mouths else ""
            report.append(text)
            notes += [n for n in (t["cand"].get("note"), self.check_tube_ends(t["chain"], rows, t["cand"])) if n]
            info = self.tube_info(self.tube_rows(rows, i, t["chain"]), t["chain"], t["cand"])
            for b in info["bends"]:
                b["point"] = [k for k in mine if rows[k - 1]["kind"] == "kose"][info["bends"].index(b)]
            infos.append(dict(info, name=f"Tube {i + 1}: {t['name']}"))
        self._tube_info = dict(infos[0], od=max((i["od"] or 0.0 for i in infos)) or None, tubes=infos)
        if self._start_note:
            report.append(self._start_note)
        report.append("Automatic reference (tube ends welded to a fitting): " +
                      ", ".join(f"P{k}" for k, r in enumerate(rows, 1) if r["default"] == "ref"))
        self._source_notes = notes + extra
        if self._auto_csys and self._auto_csys["start"]:
            self._source_notes.append("P1 is not on the tube axis: the origin is P1, the automatic +X is parallel to the "
                                      f"tube (P{self._auto_csys['start']} to P{self._auto_csys['a']}).")
        self._faz3_sel = line[0]["cand"]
        return rows, report + self._source_notes

    def tube_rows(self, rows, i, chain):
        # Bir tüpün satırları; ortak kaynak noktası bir önceki tüpte duruyorsa başa eklenir
        mine = [r for r in rows if r["tube"] == i]
        if not any(r["kind"] == "uc" and self._dist(self._v(r["abs"]), chain[0]["p0"]) <= self.PATH_TOL for r in mine):
            k = next((r for r in rows if r["kind"] == "uc" and
                      self._dist(self._v(r["abs"]), chain[0]["p0"]) <= self.PATH_TOL), None)
            mine = ([k] if k else []) + mine
        elif not any(r["kind"] == "uc" and self._dist(self._v(r["abs"]), chain[-1]["p1"]) <= self.PATH_TOL for r in mine):
            k = next((r for r in rows if r["kind"] == "uc" and
                      self._dist(self._v(r["abs"]), chain[-1]["p1"]) <= self.PATH_TOL), None)
            mine += [k] if k else []
        return mine

    def find_tube_and_fittings(self):
        # Kullanıcının boş bıraktıklarını bulur; sonuç self._found'da durur. Dönüş: Listing satırları.
        # Kararsız kalırsa tahmin etmez, seçim ister.
        self._found = None
        tube, name, chosen = self.selected_tube_body(), None, bool(self.selected_fittings())
        if tube is None and (self.selected_path_curves() or self.get_ordered_points()):
            return []                                   # Faz 1 veya 2 ile çalışılıyor
        order = self.selected_tubes()
        if len(order) > 1:                              # kaynaklı takım, numara sırasını kullanıcı verdi
            bodies = self.assembly_bodies(load=True)
            known = {x[0].Tag: x for x in bodies}
            tubes = [known.get(b.Tag, (b, b, f"Selected tube {k}")) for k, b in enumerate(order, 1)]
            return self.find_weld_line(bodies, tubes, True)
        if tube is not None and (chosen or self.get_ordered_points()):
            return []                                   # hepsini kullanıcı seçmiş
        # Tüp aranacaksa part'lar baştan tam yüklenir: kısmen yüklü part'ta Tube feature'ı görünmez
        full = tube is None
        bodies = self.assembly_bodies(load=full)
        if tube is None:
            is_tube = lambda x: any(self._is_tube_feature(f) for f in x[1].GetFeatures())
            tubes = [x for x in bodies if is_tube(x)]
            if not tubes:
                raise Exception("No body with a Tube feature was found in this part. Select the tube in 'Tube Body'.")
            if len(tubes) > 1:
                return self.find_weld_line(bodies, tubes)
            tube, name = tubes[0][0], tubes[0][2]
        self._found = {"tube": tube, "fittings": []}
        if chosen:                                      # fittingleri kullanıcı seçmiş
            return [f"Found automatically: tube {name}"]
        chain = self.chain_segments(self.segments_for(self.source_curves()[0]))
        od, inner, _ = self.tube_diameters(chain, self._faz3_sel)
        od = od or 25.0
        bore = (inner or 0.8 * od) / 2
        ends = {"start": chain[0]["p0"], "end": chain[-1]["p1"]}
        hits, loose, reasons = self.fittings_at_ends(chain, ends, bodies, tube, od, bore)
        if not all(hits.values()) and not full:         # kısmen yüklü part'ta kenarlar eksik olabilir
            bodies = self.assembly_bodies(load=True)
            if self._newly_loaded:                      # yeni yüklenen yoksa sonuç aynı çıkar
                self._fitting_cache = {}
                hits, loose, reasons = self.fittings_at_ends(chain, ends, bodies, tube, od, bore)
        lines = [f"Found automatically: tube {name}"] if name else []
        first = (getattr(self, "auto_start", None) or {}).get("side") or self.longer_side(chain)[0]
        if self.__dict__.get("_choice"):
            first = min(ends, key=lambda x: self._dist(ends[x], self._choice["p"]))
        for side in ("start", "end"):
            where = "P1 side" if side == first else "last point side"
            if len(hits[side]) > 1:
                raise Exception(f"More than one part touches the tube end at {self.fmt_pt(ends[side])}: " +
                                ", ".join(n for _, n in hits[side]) + ".\nSelect the fittings in 'Fitting Bodies'.")
            if hits[side]:
                self._found["fittings"].append(hits[side][0][0])
                lines.append(f"Found automatically: fitting {hits[side][0][1]} ({where})")
            elif len(loose[side]) == 1:
                gap, body, part_name = loose[side][0]
                self._found["fittings"].append(body)
                lines.append(f"WARNING: fitting {part_name} ({where}) was used although it is {self.fmt(gap)} mm away "
                             "from the tube end. Check it.")
            else:
                lines.append(f"WARNING: No fitting was found at the tube end {self.fmt_pt(ends[side])} ({where}). "
                             "The tube end itself is used there. If there is a fitting, select it in 'Fitting Bodies'.")
                near = reasons[side] + [f"{n}: {self.fmt(g)} mm away from the tube end" for g, _, n in loose[side]]
                lines += ["   Not used: " + t for t in near + getattr(self, "_unread_parts", [])]
        return lines

    def part_datums(self):
        # Çalışma part'ındaki datum plane ve axis'ler: {tag: nesne}
        try:
            return {d.Tag: d for d in self.workPart.Datums}
        except Exception:
            return {}

    def move_datums(self, before, everything):
        # Datum'ları DATUM_LAYER'a alır. everything=False: yalnız program çalışırken oluşanlar.
        # Dönüş: Listing satırları
        moved, failed = [], []
        for tag, d in self.part_datums().items():
            name = "datum"
            try:
                old = d.Layer
                name = f"{type(d).__name__} {getattr(d, 'Name', '') or ''}".strip()
                if old == DATUM_LAYER or (tag in before and not everything):
                    continue
                self.to_layer(d, DATUM_LAYER)
                moved.append(f"{name} (was on layer {old})")
            except Exception as ex:
                failed.append(f"{name}: {ex}")
        lines = [f"Datum planes      : {len(moved)} moved to layer {DATUM_LAYER}: " + ", ".join(moved)] if moved else []
        if failed:
            lines.append(f"WARNING: Not moved to layer {DATUM_LAYER}: " + ", ".join(failed))
        return lines

    def to_layer(self, obj, layer):
        # Nesneyi layer'a taşır (Format > Move to Layer); taşınamazsa hata
        if obj.Layer == layer:
            return
        try:
            self.workPart.Layers.MoveDisplayableObjects(layer, [obj])
        except Exception:
            pass                                         # aşağıda doğrudan atanır
        if obj.Layer != layer:
            obj.Layer = layer
        if obj.Layer != layer:
            raise Exception(f"it is still on layer {obj.Layer}")

    def set_view_layers(self, view, hide):
        # Bu görünümde nokta ve ok layer'ları görünür; hide: datum layer'ı gizli
        # (Format > Layer Visible in View). Dönüş: Listing satırı
        shown = (POINT_LAYER, CSYS_LAYER)
        try:
            layers, state = self.workPart.Layers, NXOpen.Layer.State
            for n in shown:                              # part'ta kapalı layer görünümde de çıkmaz
                if layers.GetState(n) == state.Hidden:
                    layers.SetState(n, state.Visible)
            info = [NXOpen.Layer.StateInfo(n, state.Visible) for n in shown]
            if hide:
                info.append(NXOpen.Layer.StateInfo(DATUM_LAYER, state.Hidden))
            layers.SetObjectsVisibilityOnLayer(view, info, True)
            return f"Layers in view    : {POINT_LAYER} (points) and {CSYS_LAYER} (X, Y, Z arrows) visible" + \
                   (f", {DATUM_LAYER} (datums) hidden" if hide else "") + f" in {view.Name}"
        except Exception as ex:
            return f"WARNING: The layer visibility of {view.Name} could not be set: {ex}. Check layers " \
                   f"{POINT_LAYER}, {DATUM_LAYER} and {CSYS_LAYER} in Layer Visible in View"

    def set_smooth_edges(self, view):
        # View Settings > Smooth Edges. Olmayan isim sessizce atanmasın diye önce varlığına bakılır.
        try:
            style = view.Style.SmoothEdges
            for name, value in (("SmoothEdge", True),
                                ("SmoothEdgeFont", NXOpen.Preferences.Font.Solid),
                                ("SmoothEdgeWidth", getattr(NXOpen.Preferences.Width, SMOOTH_EDGE_WIDTH)),
                                ("SmoothEdgeEndGaps", False), ("SmoothEdgeTolerance", False)):
                if not hasattr(style, name):
                    raise Exception(f"{name} not found")
                setattr(style, name, value)
            view.Commit()
            return "Smooth edges      : on, solid, 0,25 mm, no end gaps"
        except Exception as ex:
            return f"WARNING: Smooth Edges of {view.Name} could not be set: {ex}. " \
                   "Set them in the view settings (Smooth Edges)"

    def body_faces(self, body, only=None):
        # Gövdenin düz olmayan yüzeyleri ve dairesel kenarları:
        # [(yüzey, [(merkez, normal, yarıçap)])]; only: yalnız bu yüzey türü
        comp = body.OwningComponent if getattr(body, "IsOccurrence", False) else None
        faces, seen = [], {}
        for f in body.GetFaces():
            if f.SolidFaceType == NXOpen.Face.FaceType.Planar or (only is not None and f.SolidFaceType != only):
                continue
            circles = []
            for e in f.GetEdges():
                if e.Tag not in seen:                    # kenar iki yüzeyde ortak, bir kez oku
                    try:
                        seen[e.Tag] = self.edge_circle(e, comp)
                    except Exception:
                        seen[e.Tag] = None
                if seen[e.Tag] is not None:
                    circles.append(seen[e.Tag][:3])
            if circles:
                faces.append((f, circles))
        return faces

    def axis_offset(self, q, c, n):
        # q noktasının (c, n) doğrusuna uzaklığı
        d = self._sub(q, c)
        return self._len(self._sub(d, self._mul(n, self._dot(d, n))))

    def cylinders(self, body, outer):
        # Silindir yüzeyler: [{"face", "ring", "c", "n", "ends"}]; ends: iki uçtaki daire merkezleri
        # outer: yalnız en büyük yarıçaptakiler (tüpün dış yüzeyi)
        faces = self.body_faces(body, NXOpen.Face.FaceType.Cylindrical)
        big = max((c[2] for _, cs in faces for c in cs), default=0.0)
        found = []
        for f, cs in faces:
            c, n, r = cs[0]
            if outer and abs(r - big) > 0.02:
                continue
            by_t = sorted(cs, key=lambda d: self._dot(d[0], n))
            found.append({"face": f, "ring": cs[0], "c": c, "n": n, "ends": (by_t[0][0], by_t[-1][0])})
        return found

    def bend_faces(self, body):
        # Tüpün büküm yüzeyleri (dış): silindir olmayan, iki ucunda dış çapta daire olanlar
        # Dönüş: [(yüzey, uçtaki daire)]
        faces = self.body_faces(body)
        big = max((c[2] for _, cs in faces for c in cs), default=0.0)
        found = []
        for f, cs in faces:
            rings = [c for c in cs if abs(c[2] - big) <= 0.02]
            if f.SolidFaceType != NXOpen.Face.FaceType.Cylindrical and \
                    any(self._dist(rings[0][0], c[0]) > 0.01 for c in rings[1:]):
                found.append((f, rings[0]))
        return found

    def straight_lines(self, pts):
        # Sıralı P noktalarından düz kısımlar; aynı doğrudaki ardışık noktalar birleşir (P1-P2-P3)
        lines = []
        for a, b in zip(pts, pts[1:]):
            if self._dist(a, b) < 0.01:
                continue
            if lines and all(self.axis_offset(q, a, self._unit(self._sub(b, a))) <= 0.1 for q in lines[-1]):
                lines[-1] = (lines[-1][0], b)
            else:
                lines.append((a, b))
        return lines

    def centerline_items(self, body, fittings, rows, axes, scale):
        # Dönüş: [(silindir, [ends[0] ve ends[1] tarafındaki uzatma, mm])], çizgisi olmayan düz kısım sayısı
        pts = [self._v(r["abs"]) for r in rows if not r.get("joint")]      # ara fitting ağzı hattın dışında
        k = scale[0] / scale[1]
        flat = lambda a, b: k * math.hypot(*(self._dot(self._sub(a, b), ax) for ax in axes[:2]))   # görünümde uzunluk
        length = lambda cyl: self._dist(*cyl["ends"])

        def item(cyl, a, b):
            # a, b: çizginin geçmesi gereken uç noktalar. Yüzeyin içinde kalan uca yalnız pay eklenir
            n, (e0, e1) = cyl["n"], cyl["ends"]
            lo, hi = sorted((a, b), key=lambda q: self._dot(q, n))
            need = [flat(lo, e0) if self._dot(lo, n) < self._dot(e0, n) else 0.0,
                    flat(hi, e1) if self._dot(hi, n) > self._dot(e1, n) else 0.0]
            return cyl, [round(d + CENTERLINE_PAST, 2) for d in need]

        items, used, missing = [], [], 0
        ends = [self._v(r["abs"]) for r in rows if r.get("kind") == "fit"]
        tube = self.cylinders(body, True)
        for a, b in self.straight_lines(pts):
            n = self._unit(self._sub(b, a))
            lo, hi = self._dot(a, n), self._dot(b, n)
            fits = [c for c in tube if all(self.axis_offset(e, a, n) <= 0.1 and
                                           lo - 0.1 <= self._dot(e, n) <= hi + 0.1 for e in c["ends"])]
            if fits:
                used.append((a, n))
                if abs(self._dot(n, axes[2])) <= 0.999:           # eksen bize bakmıyorsa
                    items.append(item(max(fits, key=length), a, b))
            elif not any(self._dist(q, p) < 0.01 for q in ends for p in (a, b)):
                missing += 1                                      # P1-P2 dirsekte düz kısım değildir, sayılmaz
        on_fit = [self._v(r["abs"]) for r in rows if r.get("kind") in ("fit", "uc")]
        for fitting in fittings:
            best = []                                             # tüp çizgisinde olmayan eksenler
            for c in self.cylinders(fitting, False):
                n = c["n"]
                mine = [q for q in on_fit if self.axis_offset(q, c["c"], n) <= 0.1]
                if not mine or abs(self._dot(n, axes[2])) > 0.999 or \
                        any(abs(self._dot(n, m)) > 0.9999 and self.axis_offset(q, c["c"], n) <= 0.1 for q, m in used):
                    continue
                near = min(mine, key=lambda q: min(self._dist(q, e) for e in c["ends"]))
                old = next((x for x in best if abs(self._dot(x[0]["n"], n)) > 0.9999
                            and self.axis_offset(x[0]["c"], c["c"], n) <= 0.1), None)
                if old is None:
                    best.append([c, near])
                elif length(c) > length(old[0]):
                    old[:] = [c, near]
            items += [item(c, q, q) for c, q in best]
        return items, missing

    def add_centerline(self, view, face, ring, c1, c2):
        # c1, c2: iki uçtaki uzatma. Dönüş: atılan çizgi
        # Yüzey üzerindeki nokta: uçtaki dairenin çevresinden
        mark = self.theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "3D Centerline")
        builder = self.workPart.Annotations.Centerlines.CreateCenterline3dBuilder(NXOpen.Annotations.Centerline3d.Null)
        try:
            for name, value in CENTERLINE.items():
                setattr(builder.Settings, name, value)
            try:
                builder.Settings.Color = self.workPart.Colors.Find(CENTERLINE_COLOR)
                builder.Settings.Width = getattr(NXOpen.Annotations.CenterlineSettingsBuilder.CenterlineThickness,
                                                 CENTERLINE_WIDTH)
            except Exception as ex:
                self.log(f"[centerline] color or width could not be set, the NX default is used: {ex}")
            builder.Settings.Extension = max(c1, c2)
            c, n, r = ring
            side = min(((1, 0, 0), (0, 1, 0), (0, 0, 1)), key=lambda a: abs(self._dot(a, n)))
            u = self._unit(self._sub(side, self._mul(n, self._dot(side, n))))
            builder.Face.Add(face, view, NXOpen.Point3d(*self._add(c, self._mul(u, r))))
            if c1 != c2:
                builder.Settings.IndividualDistance = True
                builder.AddExtension(1, max(c1, c2))
                builder.SetIndividualExtensions(1, c1, c2)
            line = builder.Commit()
            builder.Destroy()
            return line
        except Exception:
            try:
                builder.Destroy()
            except Exception:
                pass
            self.theSession.UndoToMark(mark, None)
            raise

    def centerline_state(self, view, line, ends, want):
        # Atılan çizgiyi ölçer: "ok", "swapped" (uzatmalar ters uçta) veya None (ölçülemedi)
        # ends: silindirin iki ucu (model); want: bu uçlardaki uzatma, sheet üzerinde mm
        try:
            parts = self.workPart.Annotations.CreateComponentData(line).GetLineComponents()
            pts = [(q.X, q.Y) for part in parts for q in (part.StartPoint, part.EndPoint)]
            e0, e1 = [self.model_to_drawing(view, NXOpen.Point3d(*e)) for e in ends]
            d = (e1.X - e0.X, e1.Y - e0.Y)
            face = math.hypot(*d)
            d = (d[0] / face, d[1] / face)
        except Exception as ex:
            self.log(f"[centerline] the line could not be measured: {ex}")
            return None
        for k in (1.0, 25.4, 1 / 25.4):                  # noktalar mm veya inç gelebilir
            t = [(x * k - e0.X) * d[0] + (y * k - e0.Y) * d[1] for x, y in pts]
            got = (-min(t), max(t) - face)               # ölçülen uzatmalar
            for state, w in (("ok", want), ("swapped", want[::-1])):
                if all(abs(g - x) <= 1.0 for g, x in zip(got, w)):
                    return state
        t = [(x - e0.X) * d[0] + (y - e0.Y) * d[1] for x, y in pts]
        self.log(f"[centerline] measured extensions {-min(t):.2f} / {max(t) - face:.2f}, "
                 f"expected {want[0]:.2f} / {want[1]:.2f}")
        return None

    def place_centerline(self, view, cyl, want):
        # Dönüş: True = iki uç ayrı ayrı doğru, False = iki uçta aynı uzatma kullanıldı
        if abs(want[0] - want[1]) < 0.5:
            self.add_centerline(view, cyl["face"], cyl["ring"], max(want), max(want))
            return True
        first = want[::-1] if self.__dict__.get("_centerline_swap") else want     # bir öncekinde doğru çıkan sıra
        try:
            for c1, c2 in (first, first[::-1]):
                mark = self.theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "Centerline Check")
                line = self.add_centerline(view, cyl["face"], cyl["ring"], c1, c2)
                state = self.centerline_state(view, line, cyl["ends"], want)
                if state == "ok":
                    self._centerline_swap = [c1, c2] != list(want)
                    return True
                self.theSession.UndoToMark(mark, None)
                if state is None:
                    break
        except Exception as ex:
            self.log(f"[centerline] individual extensions failed: {ex}")
        self.add_centerline(view, cyl["face"], cyl["ring"], max(want), max(want))
        return False

    def add_centerlines(self, view, rows, axes, scale):
        # Tüp ve fitting eksenlerine 3D Centerline. Dönüş: Listing satırları
        body = self.selected_tube_body()
        if body is None:
            return ["Centerlines       : not created, a tube body (Phase 3) is needed"]
        line = (self.__dict__.get("_found") or {}).get("line")
        if line:                                         # kaynaklı takım: her tüp kendi noktalarıyla
            outer, items, missing, tubes = self._found["outer"], [], 0, [t["tube"] for t in line]
            for i, t in enumerate(line):
                fits = [b for b in (outer[0] if i == 0 else None, t["end_fit"], t["joint_body"]) if b is not None]
                up = line[t["parent"]] if i else None    # dallanan fittingin bu kola bakan ekseni
                if up and up["kids"] > 1 and up["joint_body"] is not None and \
                        abs(self._dot(self._unit(up["chain"][-1]["t1"]), self._unit(t["chain"][0]["t0"]))) < 0.9999:
                    fits.append(up["joint_body"])
                got, miss = self.centerline_items(t["tube"], fits, self.tube_rows(rows, i, t["chain"]), axes, scale)
                items, missing = items + got, missing + miss
        else:
            tubes = [body]
            items, missing = self.centerline_items(body, self.selected_fittings(), rows, axes, scale)
        count, same, errors = 0, 0, []
        faces = [f for b in tubes for f in self.bend_faces(b)] if CENTERLINE_BENDS else []
        total = len(items) + len(faces)
        for k, (cyl, want) in enumerate(items, 1):
            self.say(None, f" {k} of {total}")
            try:
                same += not self.place_centerline(view, cyl, want)
                count += 1
            except Exception as ex:
                errors.append(str(ex))
        bends = 0
        for k, (face, ring) in enumerate(faces, len(items) + 1):
            self.say(None, f" {k} of {total}")
            try:
                self.add_centerline(view, face, ring, 0.0, 0.0)
                bends += 1
            except Exception as ex:
                errors.append(f"bend: {ex}")
        lines = [f"Centerlines       : {count} straight, extended past the P points; {bends} bend(s)"] \
            if count or bends else []
        if same:
            lines.append(f"WARNING: {same} centerline(s) could not be checked, the longer extension was used at both ends")
        if missing:
            lines.append(f"WARNING: {missing} straight section(s) without a cylindrical tube face, no centerline there")
        if errors:
            lines.append(f"WARNING: {len(errors)} 3D centerline(s) could not be created: {errors[0]}")
        return lines

    def create_drawing(self, lw, rows, rules):
        # Dönüş: (görünüm, tablo ölçüsü)
        w, h, scale = self.sheet_layout()
        origin, axes = self.table_axes()
        before = self.sheet_view_names()
        if before:
            lw.WriteLine("WARNING: The sheet already had views (" + ", ".join(before) +
                         "). The new view may overlap them.")
        center, size = self.tube_extents(rows, origin, axes, scale)
        near = self.place_side_by_side(w, h, self.table_block_guess(rows, rules), size)
        point, (left, top) = near or (None, (AUTO_MARGIN, h - AUTO_MARGIN))      # olmazsa tablo sol üstte
        self._auto_origin = NXOpen.Point3d(left, top, 0.0)
        self.say("table")
        self.quiet(True)
        try:
            table_size = self.create_coordinate_table(lw, rows, rules)
        finally:
            self._auto_origin = None
            self.quiet(False)
        block = self.table_block(lw, rows, rules, table_size)
        self.lap("table")
        if near is None:
            point, fits = self.view_place(w, h, block, size)
            if not fits:
                lw.WriteLine(self.no_room_text(w, h, block, size, scale))
        self.say("view")
        view = self.create_tube_view(lw, origin, axes, center, point, scale, max(w, h))
        self._view_lines = self.sheet_line() + [self.set_smooth_edges(view)]
        self.lap("view")
        frame, arrows = self.widen_view_frame(lw, view, origin, center, size)
        x0, y0, x1, y1 = frame
        blocked = [arrows, (left, top - block[1], left + block[0], top),
                   (x0 - 1, y0, x0 + 1, y1), (x1 - 1, y0, x1 + 1, y1), (x0, y0 - 1, x1, y0 + 1), (x0, y1 - 1, x1, y1 + 1)]
        tube = self.tube_band(view, rows, scale)
        self.say("point numbers")
        self.quiet(True)
        self.place_point_notes(lw, rows, view, lambda points, texts: self.clear_labels(
            points, texts, NOTE_TEXT_SIZE, tube, blocked, (5.0, 5.0, w - 5.0, h - 5.0)))
        self.lap("numbers")
        self.say("centerlines")
        try:
            self._view_lines += self.add_centerlines(view, rows, axes, scale)
        except Exception as ex:
            self._view_lines.append(f"WARNING: 3D centerlines could not be created: {ex}")
        self.quiet(False)
        self.lap("centerlines")
        self._csys_saved = self.save_auto_csys()
        return view, table_size

    def print_transformed_points_table(self, selected_points, origin, orientation, auto=False):
        # Faz 1 giriş noktası (apply_cb buradan çağırır)
        rows = self.build_rows_from_points(selected_points, origin, orientation)
        if self._csys_missing:
            raise Exception(self.csys_help())
        return self.create_outputs(rows, None, auto)

    def lap(self, name=None):
        # Süre ölçümü: bir önceki lap'ten bu yana geçen süreyi "name" adımına yazar.
        # name=None: yalnız sayacı sıfırlar (kullanıcıyı beklerken geçen süre sayılmasın)
        now = time.perf_counter()
        laps = self.__dict__.setdefault("_laps", [])
        if name is not None and self.__dict__.get("_lap_at") is not None:
            laps.append((name, now - self._lap_at))
        self._lap_at = now

    def quiet(self, on):
        # Ekran çizimini kapatır (True) / açar (False). Sheet-model geçişi sırasında açık olmalı.
        # Hız içindir; komut çalışmazsa eskisi gibi devam edilir
        if on == self.__dict__.get("_quiet", False) or (on and not QUIET_DISPLAY):
            return
        try:
            C = NXOpen.UF.UFConstants
            self.ufs.Disp.SetDisplay(C.UF_DISP_SUPPRESS_DISPLAY if on else C.UF_DISP_UNSUPPRESS_DISPLAY)
            self._quiet = on
            if on:
                self._redraw = True
        except Exception as ex:
            self.log(f"[display] {ex}")

    def redraw(self):
        # Ekranı yeniden açar ve kapalıyken değişenleri bir kez çizer
        self.quiet(False)
        if self.__dict__.pop("_redraw", False):
            try:
                self.ufs.Disp.RegenerateDisplay()
            except Exception as ex:
                self.log(f"[display] {ex}")

    STEPS_AUTO = ("searching the tube and fittings", "reading the tube", "model points", "table", "view",
                  "point numbers", "centerlines", "finishing")
    STEPS_MANUAL = ("reading the tube", "model points", "point numbers", "table", "finishing")

    def say(self, step, detail=""):
        # Kullanıcı NX'i takıldı sanmasın: mesaj satırına çalışılan adımı yazar. Yalnız Apply sırasında
        # çalışır; mesaj yazılamazsa iş etkilenmez
        steps = self.__dict__.get("_steps")
        if not steps:
            return
        step = step or self.__dict__.get("_step")
        now = time.perf_counter()
        if step == self.__dict__.get("_step") and now - self.__dict__.get("_said_at", 0.0) < 0.2:
            return                                       # aynı adımın ayrıntısı en çok saniyede 5 kez
        self._step, self._said_at = step, now
        where = f"step {steps.index(step) + 1} of {len(steps)}: {step}" if step in steps else str(step)
        self.show_status(f"tube_c is working, please wait - {where}{detail}")

    def say_end(self, ok):
        # Adım mesajını kaldırır, sonucu yazar
        if not self.__dict__.get("_steps"):
            return
        self._steps = self._step = None
        total = f"{sum(t for _, t in self.__dict__.get('_laps') or []):.1f}".replace(".", ",")
        self.show_status("", f"tube_c: finished in {total} s" if ok else "tube_c: stopped, nothing was created")

    def show_status(self, prompt, status=None):
        try:
            self.ufs.Ui.SetPrompt(prompt)
            self.ufs.Ui.SetStatus(prompt if status is None else status)
        except Exception as ex:
            if not self.__dict__.get("_status_failed"):
                self._status_failed = True
                self.log(f"[status] {ex}")

    def time_line(self):
        laps = self.__dict__.get("_laps") or []
        one = lambda v: f"{v:.1f}".replace(".", ",")
        return "Time              : " + " | ".join(f"{n} {one(t)} s" for n, t in laps) + \
               f" | total {one(sum(t for _, t in laps))} s"

    def create_outputs(self, rows, report=None, auto=False):
        # ÇIKTI: tüm çıktıları tek undo noktası altında üretir.
        # Dönüş: 0 = tamam, 1 = hata (NX, OK'te dialog'u açık tutsun)
        done = [self._v(r["abs"]) for r in rows]
        if auto and done == getattr(self, "_auto_done", None):
            # Apply'dan sonra OK: aynı resim üst üste ikinci kez oluşmasın
            if self.__dict__.get("_steps"):
                self._steps = None
                self.show_status("")
            if not getattr(self, "_closing", False):
                self.theUI.NXMessageBox.Show("Tube Drawing", NXOpen.NXMessageBox.DialogType.Information,
                                             "The drawing of this tube has just been created. Nothing was created "
                                             "again.\nTo create it again, close the dialog and undo it (Ctrl+Z) first.")
            return 0
        self.lap("read tube")
        undo_all = self.theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "Tube Point Coordinate Table")
        self.clear_highlight()
        self._csys_saved = self._view_text = self._points_text = None
        try:
            self.show_sheet()
            if self.unresolved_text(rows):
                raise Exception(self.unresolved_text(rows))
            rules = self.get_point_rules(rows)
            self.check_point_numbers(rules, len(rows))
            lw = self.theSession.ListingWindow
            lw.Open()
            lw.WriteLine(f"tube_c {VERSION}")
            for line in list(report or []) + self.position_warnings(rows):
                lw.WriteLine(line)
            self.write_point_listing(lw, rows, rules)
            info = self.info_of_rows(rows)
            if info:
                self.write_tube_info(lw, info)

            # Numaralardan önce: P notları bu noktalara bağlanır
            self.lap("sheet and listing")
            self.say("model points")
            self._points_text = self.save_model_points(rows)
            self.lap("model points")
            self._loose_notes, self._view_lines = [], []
            datums = self.part_datums()
            if auto:
                notes_on = True
                note_view, table_size = self.create_drawing(lw, rows, rules)
            else:
                notes_on = self.toggle_value(self.noteToggle, self.toggle0.Value)
                self.say("point numbers")
                self.quiet(True)
                note_view = self.place_point_notes(lw, rows) if notes_on else None
                self.lap("numbers")
                table_size = None
                if self.toggle0.Value == True:
                    self.say("table")
                    table_size = self.create_coordinate_table(lw, rows, rules)
                    self.quiet(False)
                    self.lap("table")
                    self._csys_saved = self.save_auto_csys()

            self.say("finishing")
            self._view_lines += self.move_datums(datums, auto)
            self.redraw()

            # Özet: her nokta yalnızca geçerli olan biçimde görünsün
            kinds = {i: self.point_kind(i, rules, r.get("default"))[0] for i, r in enumerate(rows, 1)}
            auto_r = {i for i, r in enumerate(rows, 1) if r.get("radius") is not None
                      and rules["radius"].get(i, (r["radius"],))[0] == r["radius"]}
            summary_rules = dict(rules, ref={i for i, k in kinds.items() if k == "ref"},
                                 plain={i for i, k in kinds.items() if k == "plain"},
                                 tol={i: t for i, t in rules["tol"].items() if kinds.get(i) == "tol"},
                                 radius={i: v for i, v in rules["radius"].items() if i not in auto_r},
                                 auto_radius=auto_r)
            hidden = (rules["ref"] & (rules["plain"] | set(rules["tol"]))) | (rules["plain"] & set(rules["tol"]))
            if hidden:
                lw.WriteLine("Note: " + self.points_text(hidden) + " written in more than one field. "
                             "Priority: Reference > No tolerance > Custom tolerance.")
            self.write_summary(lw, len(rows), notes_on, note_view, summary_rules, table_size)
            self.lap("other")
            lw.WriteLine(self.time_line())
            self.say_end(True)
            if auto:
                self._auto_done = done

        except Exception as ex:
            # Yarım kalan numara/tabloyu sil: işlem başlamadan önceki hale dön
            undo_msg = "All changes were undone."
            self.quiet(False)
            try:
                self.theSession.UndoToMark(undo_all, None)
            except Exception:
                undo_msg = "Automatic undo failed. Use Ctrl+Z to undo."
            self.redraw()
            self.say_end(False)
            self.theUI.NXMessageBox.Show("Block Styler", NXOpen.NXMessageBox.DialogType.Error,
                                         str(ex) + "\n\n" + undo_msg)
            return 1
        return 0

    def write_point_listing(self, lw, rows, rules):
        # Sütunlar LISTING_SEPARATOR ile ayrılır (varsayılan TAB): satırlar kopyalanıp
        # Excel'e yapıştırılınca her değer kendi hücresine düşer.
        sep = LISTING_SEPARATOR
        lw.WriteLine("Point coordinates relative to the CSYS (in order):")
        lw.WriteLine(sep.join(["Point", "X", "Y", "Z", "R"]))
        lw.WriteLine("-" * 45)
        for index, r in enumerate(rows, start=1):
            x, y, z = r["local"]
            lw.WriteLine(sep.join([f"P{index}", self.fmt(x), self.fmt(y), self.fmt(z),
                                   self.radius_text(index, rules, r["radius"])]))
        if rows:
            lw.WriteLine("-" * 45)
            ends = self.line_ends(rows)
            for i in ends:
                (x1, y1, z1), (x2, y2, z2) = rows[0]["local"], rows[i - 1]["local"]
                end_to_end = ((x2 - x1) ** 2 + (y2 - y1) ** 2 + (z2 - z1) ** 2) ** 0.5
                name = f"End to End P1-P{i}= " if len(ends) > 1 else "End to End= "
                lw.WriteLine("{:<5}{:<10.2f}".format(name, end_to_end).replace(".", ","))

    def place_point_notes(self, lw, rows, view=None, layout=None):
        # Noktalara P1, P2... numaralarını yazar; kullanılan view'u döndürür
        note_offset = self.double_value(self.noteOffset, 8.0)
        if view is None:
            view_name = self.noteView.Value.strip() if self.noteView is not None else ""
            view = self.get_drafting_view(view_name or None)
        lw.WriteLine("-" * 45)
        lw.WriteLine("View used for point numbers: " + view.Name + self.view_scale_text(view))
        lw.WriteLine("Views on the sheet: " + ", ".join(self.sheet_view_names()))
        k = self.map_unit_factor(view)
        if k != 1.0:
            lw.WriteLine(f"Unit correction applied: x{k:g} (inch -> mm)")
        # Tüm numaraların yerini önceden hesapla: birbirine ve noktalara binmesin
        draw_pts = [self.model_to_drawing(view, r["abs"]) for r in rows]
        points, texts = [(d.X, d.Y) for d in draw_pts], [f"P{i}" for i in range(1, len(rows) + 1)]
        places = layout(points, texts) if layout else self.layout_labels(points, texts, NOTE_TEXT_SIZE, note_offset)
        # Notlar noktalara bağlanmadan önce nokta layer'ı görünümde açık olmalı
        self.__dict__.setdefault("_view_lines", []).append(self.set_view_layers(view, layout is not None))
        try:
            view.Update()                                # yeni noktalar görünümde tanınsın
        except Exception as ex:
            self.log(f"[note] view could not be updated: {ex}")
        for index, r in enumerate(rows, start=1):
            # Not için MUTLAK koordinat kullanılır; CSYS dönüşümü sadece tablo için
            self.point_note(index, r["abs"], view, note_offset, note_offset, places[index - 1])
        return view

    def create_coordinate_table(self, lw, rows, rules):
        # Tablo düzeni (satır, sütun), 0'dan başlar:
        #   satır 0: başlık, satır 1: sütun adları, satır 2..: noktalar
        #   sütun 0: Nokta, 1: X, 2: Y, 3: Z, 4: R (sadece 5 sütunda)
        n_rows = len(rows) + 2
        has_radius = bool(rules["radius"]) or any(r["radius"] is not None for r in rows)
        n_cols = 4 if (n_rows <= 4 and not has_radius) else 5

        mark = self.theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "Tabular Note")
        builder = self.workPart.Annotations.TableSections.CreateTableSectionBuilder(NXOpen.Annotations.TableSection.Null)
        builder.Style.TableCellStyle.TextAlignment = NXOpen.Annotations.TableCellStyleBuilder.TextAlignmentType.MidCenter
        # Hücreler yazıya göre sığsın (wrap yok)
        try:
            fit_type = NXOpen.Annotations.TableCellStyleBuilder.FitMethodType
            builder.Style.TableCellStyle.SetFitMethods([getattr(fit_type, n) for n in TABLE_FIT_METHODS])
        except Exception as fit_ex:
            lw.WriteLine("Warning: cell fit setting could not be applied: " + str(fit_ex))
        try:
            self.set_zero_display(builder.Style.TableCellStyle)
        except Exception:
            pass                             # hücre bazında aşağıda tekrar ayarlanır
        builder.NumberOfRows = n_rows
        builder.NumberOfColumns = n_cols
        builder.Origin.Origin.SetValue(NXOpen.TaggedObject.Null, NXOpen.View.Null, self.get_table_origin())
        section = builder.Commit()
        self.theSession.SetUndoMarkName(mark, "Tabular Note")
        self.theSession.SetUndoMarkVisibility(mark, None, NXOpen.Session.MarkVisibility.Visible)
        builder.Destroy()

        self.theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "Edit Cell")
        # Az önce oluşturulan tabloyu doğrudan al (ENTITY numarası tahmini yok)
        table, tabnote = self.get_table_of_section(section)
        self._last_tabnote = tabnote

        self.set_cell(table, tabnote, 0, 0, TABLE_TITLE)
        # Başlık satırını tüm sütunlar boyunca birleştir (olmazsa tablo yine çizilir)
        if not self.merge_cells(tabnote, 0, 0, 0, n_cols - 1):
            lw.WriteLine("Warning: title cells could not be merged.")
        for col, title in enumerate(["NOKTA / \npoint", "X", "Y", "Z", "R"][:n_cols]):
            self.set_cell(table, tabnote, 1, col, title)

        for index, r in enumerate(rows, start=1):
            x, y, z = r["local"]
            row = index + 1  # P1 → satır 2
            self.set_cell(table, tabnote, row, 0, f"P{index}")
            self.set_cell(table, tabnote, row, 1, self.cell_text(index, x, rules, r.get("default")))
            self.set_cell(table, tabnote, row, 2, self.cell_text(index, y, rules, r.get("default")))
            self.set_cell(table, tabnote, row, 3, self.cell_text(index, z, rules, r.get("default")))
            if n_cols == 5:
                self.set_cell(table, tabnote, row, 4, self.radius_text(index, rules, r["radius"]))

        # Tablo yazıldıktan sonra her hücreye Fit Methods uygula (journal yöntemi)
        self._zero_error = None
        failed = self.apply_fit_methods(tabnote, n_rows, n_cols)
        if self._zero_error:
            # Ayar değiştirilemedi: sıfırı sayı değil yazı olarak yaz (<C1> = aynı boy, görünmez)
            lw.WriteLine(f"Warning: Zero Display could not be set ({self._zero_error}). Zeros were written as text.")
            for index, r in enumerate(rows, start=1):
                for col, value in enumerate(r["local"], start=1):
                    text = self.cell_text(index, value, rules, r.get("default"))
                    if text == self.fmt(0):
                        self.set_cell(table, tabnote, index + 1, col, f"<C1>{text}<C>")
        if failed:
            lw.WriteLine(f"Warning: cell fit setting could not be applied to {failed} cells.")
        self.create_table_note(lw, rows, rules, tabnote, n_rows)
        return (n_rows, n_cols)

    # ---- v1.29 tablonun altındaki koordinat notu ----
    def find_planes(self, rows, rules):
        # Koordinat düzlemlerini tanımlayan noktaları bulur.
        # P1 orijinde olmalı. a, b: P1 ile aynı koordinat düzleminde ve P1 ile aynı doğruda
        # olmayan iki nokta; biri (line) bir eksenin üzerinde olmalı ki 2. düzlem kesinleşsin.
        # Dönüş: {"a","b","line","p1","p2","p3"} veya None
        tol = 0.011                                # tablo 2 basamağa yuvarlı
        zero = lambda v: abs(v) <= tol
        if not rows or not all(zero(v) for v in rows[0]["local"]):
            return None
        planes = {0: "YZ", 1: "XZ", 2: "XY"}       # normal ekseni → düzlem adı
        index = range(2, len(rows) + 1)
        # Önce büküm köşeleri, sonra referans olmayan noktalar, en son hepsi
        for group in ([i for i in index if rows[i - 1].get("kind") == "kose"],
                      [i for i in index if self.point_kind(i, rules, rows[i - 1].get("default"))[0] != "ref"],
                      list(index)):
            for x, a in enumerate(group):
                for b in group[x + 1:]:
                    pa, pb = rows[a - 1]["local"], rows[b - 1]["local"]
                    size = self._len(pa) * self._len(pb)
                    cross = (pa[1] * pb[2] - pa[2] * pb[1], pa[2] * pb[0] - pa[0] * pb[2], pa[0] * pb[1] - pa[1] * pb[0])
                    if size == 0 or self._len(cross) < 0.02 * size:
                        continue                    # P1 ile (neredeyse) aynı doğruda
                    normal = next((k for k in range(3) if zero(pa[k]) and zero(pb[k])), None)
                    if normal is None:
                        continue
                    for n, p in ((a, pa), (b, pb)):
                        axis = [k for k in range(3) if not zero(p[k])]
                        if len(axis) == 1:
                            other = 3 - normal - axis[0]
                            return {"a": a, "b": b, "line": n, "p1": planes[normal],
                                    "p2": planes[axis[0]], "p3": planes[other]}
        return None

    @staticmethod
    def line_ends(rows):
        # P1'den en kısa mesafesi yazılacak noktalar: dallı hatta her dalın sonu, yoksa son nokta
        return [i for i, r in enumerate(rows, 1) if r.get("line_end")] or [len(rows)]

    def table_note_lines(self, rows, rules):
        # Notun satırları (NX biçim kodlarıyla). Dönüş: (satırlar, düzlem bilgisi veya None)
        mark = lambda i: f"<C{TABLE_NOTE_POINT_SCALE:g}>P{i}<C>"
        k = 25.4 if self.part_is_inch(self.__dict__.get("workPart")) else 1.0
        lines = []
        for i in self.line_ends(rows):
            dist = self._dist(self._v(rows[0]["abs"]), self._v(rows[i - 1]["abs"])) * k
            values = {"first": mark(1), "last": mark(i), "dist": self.fmt(dist)}
            lines += ([""] if lines else []) + [t.format(**values) for t in TABLE_NOTE_DISTANCE]
        found = self.find_planes(rows, rules)
        if found:
            values.update({k: mark(v) if isinstance(v, int) else v for k, v in found.items()})
            lines += [""] + [t.format(**values) for t in TABLE_NOTE_PLANES]
        return [t or " " for t in lines], found

    def table_height(self, lw, tabnote, n_rows):
        # Tablonun sheet üzerindeki yüksekliği (mm)
        try:
            self.ufs.Tabnot.Update(tabnote)
        except Exception:
            pass
        try:
            total = sum(float(self.ufs.Tabnot.AskRowHeight(self.ufs.Tabnot.AskNthRow(tabnote, r)))
                        for r in range(n_rows))
            if total > 0:
                return total * 25.4 if total / n_rows < 1.5 else total   # inç gelmişse mm'ye çevir
        except Exception as ex:
            lw.WriteLine(f"Warning: table height could not be read, note position is approximate: {ex}")
        return n_rows * 12.0

    def create_table_note(self, lw, rows, rules, tabnote, n_rows):
        # Not eklenemezse tablo yine kalır; sebep Listing'e yazılır
        builder = None
        try:
            lines, found = self.table_note_lines(rows, rules)
            top = self.get_table_origin()
            y = top.Y - self.table_height(lw, tabnote, n_rows) - TABLE_NOTE_GAP
            builder = self.workPart.Annotations.CreateDraftingNoteBuilder(NXOpen.Annotations.SimpleDraftingAid.Null)
            builder.VerticalText = False
            builder.Text.TextBlock.SetText(lines)
            builder.Style.LetteringStyle.GeneralTextSize = TABLE_NOTE_SIZE
            builder.Origin.Anchor = NXOpen.Annotations.OriginBuilder.AlignmentPosition.TopLeft
            builder.Origin.Origin.SetValue(NXOpen.TaggedObject.Null, NXOpen.View.Null,
                                           NXOpen.Point3d(top.X, y, 0.0))
            builder.Origin.SetInferRelativeToGeometry(False)
            builder.Commit()
            if found:
                lw.WriteLine(f"Coordinate note: {found['p1']} plane from P1, P{found['a']}, P{found['b']}; "
                             f"{found['p2']} plane perpendicular to line P1-P{found['line']}")
            else:
                lw.WriteLine("WARNING: Coordinate planes were NOT written in the note. P1 must be at the CSYS origin, "
                             "one point must be on an axis and another in the same coordinate plane.")
        except Exception as ex:
            lw.WriteLine(f"WARNING: The coordinate note could not be created: {ex}")
        finally:
            if builder is not None:
                builder.Destroy()

    def transform_point(self, point, origin, orientation):
        # Noktayı koordinat sistemine göre dönüştür
        translated_point = NXOpen.Point3d(
            point.X - origin.X,
            point.Y - origin.Y,
            point.Z - origin.Z
        )

        # Dönüşüm matrisini uygula
        transformed_point = NXOpen.Point3d(
            orientation.Element.Xx * translated_point.X + orientation.Element.Xy * translated_point.Y + orientation.Element.Xz * translated_point.Z,
            orientation.Element.Yx * translated_point.X + orientation.Element.Yy * translated_point.Y + orientation.Element.Yz * translated_point.Z,
            orientation.Element.Zx * translated_point.X + orientation.Element.Zy * translated_point.Y + orientation.Element.Zz * translated_point.Z
        )

        return transformed_point

    def GetBlockProperties(self, blockID):
        try:
            return self.theDialog.GetBlockProperties(blockID)
        except Exception as ex:
            # ---- Enter your exception handling code here -----
            self.theUI.NXMessageBox.Show("Block Styler", NXOpen.NXMessageBox.DialogType.Error, str(ex))

        return None

def main():
    theDeep_test = None
    try:
        theDeep_test = Deep_test()
        # The following method shows the dialog immediately
        theDeep_test.Show()
    except Exception as ex:
        # ---- Enter your exception handling code here -----
        NXOpen.UI.GetUI().NXMessageBox.Show("Block Styler", NXOpen.NXMessageBox.DialogType.Error, str(ex))
    finally:
        if theDeep_test != None:
            theDeep_test.Dispose()
            theDeep_test = None

def GetUnloadOption(arg):
    # NX bu kodu iş bitince hemen hafızadan atsın. Böylece dosyada yapılan
    # değişiklikler, NX'i yeniden başlatmadan bir sonraki çalıştırmada geçerli olur.
    return NXOpen.Session.LibraryUnloadOption.Immediately

if __name__ == '__main__':
    main()
