# tube_c revizyon geçmişi

En yeni sürüm en üstte. Her sürümün kodu GitHub'da History ile görülebilir.

## v1.64 (2026-12-31)

Çifte gösterim yok: her noktanın asıl numarası tek görünüştedir. Ana görünüşte kapalı veya üst üste
olan nokta orada parantezli, "(P8)", ek görünüşte "P8" yazılır. Ek görünüşte tekrar eden diğer noktalar
(yalnız arası kısalmış olanlar) orada parantezlidir. Ek görünüş oluşmazsa ana görünüşteki numaralar normal kalır.

## v1.63 (2026-12-31)

Ek görünüşler artık ana görünüşten üretilir (Projected View, add_projected_view): ana görünüşe bağlı ve
hizalıdır, ölçeği ondan alır. v1.62'de ayrı bir görünüş olarak ekleniyordu. Yönü NX belirler, program
ölçüp kontrol eder; dik izdüşüm değilse görünüşü geri alır ve sebebini yazar.

## v1.62 (2026-12-31)

Ek görünüşler resme otomatik eklenir. Ana görünüşte gözükmeyen, üst üste gelen veya kısalan nokta
varsa ana görünüşün altına (yer yoksa soluna, o da olmazsa üstüne) en çok iki görünüş konur
(add_extra_view, place_views). Ölçek, Smooth Edges, layer ve merkez çizgileri ana görünüşle aynı;
yalnız netleşen noktaların P numarası yazılır. Bakış yönü sheet'in izdüşüm ayarından okunur (birinci
veya üçüncü açı). Yer yoksa görünüş konmaz, Listing'e yazılır. Ek görünüşte hata olursa ana resim kalır.

## v1.61 (2026-12-31)

Görünüş kontrolü (ikinci sekme): ana görünüşte her P noktası için önü kapalı mı, başka noktayla
üst üste mi (5 mm), iki nokta arası kısalmış mı (%50) bakılır. Sonuç ve önerilen 2. ve 3. görünüş
Listing'e yazılır (view_plan, view_check_lines). Fittingin içinde kalan noktalar ayrı listelenir,
onlar kesit ister. Resme henüz ek görünüş konmaz.

## v1.60 (2026-12-30)

Revizyon geçmişi koddan çıkarıldı, bu dosyaya (tube_c_revisions.md) taşındı.
Program davranışı değişmedi.

## v1.59 (2026-12-30)

"P1 at the Other End" kaldırıldı, yerine "Next CSYS" düğmesi (DLX: nextCsys, csysOption).
Olası koordinat düzlemleri modelde numaralı geçici oklarla gösterilir: her serbest uç
için iki tane (Y ve Z ters). Her basışta sıradaki seçilir, Apply seçili olanı kullanır.
Düğmeye basılmazsa düzlemi eskisi gibi program seçer.

## v1.58 (2026-12-30)

Dallı hatta tablo altı not ve Listing, en kısa mesafeyi P1'den her dalın son
noktasına ayrı ayrı yazar (line_ends).

## v1.57 (2026-12-30)

Dallı (Y, T) kaynaklı takım. Hat bir ağaç olarak okunur (weld_tree): önce ortak
boru, sonra uzun kol, sonra diğer kol; numaralar kesintisiz devam eder.

- Kollar eşitse, ortak boru belli değilse veya birden fazla dallanma varsa
  program tahmin etmez: borular "Tube Body"de numara sırasıyla seçilir.
- "Tube Body" çoklu seçim oldu (DLX). Birden fazla boru yalnız ikinci sekmede.

## v1.56 (2026-12-30)

"Sheet and Views" sekmesine "P1 at the Other End" (DLX: otherEnd). Açıkken otomatik
resimde P1 ve koordinat düzlemi, programın seçeceği ucun karşısındaki uca konur
(tek boru ve kaynaklı takım). Dialog her açılışta kapalı gelir.

## v1.55 (2026-12-30)

Apply çalışırken NX'in mesaj satırında (prompt ve status alanı) hangi adımda
olduğu yazar: "tube_c is working, please wait - step 4 of 8: table" (say, say_end;
UF Ui.SetPrompt / SetStatus). Bitince süre, hata olursa "stopped" yazılır.

## v1.54 (2026-12-30)

Süre ölçümü: Listing'in sonunda "Time" satırı, Apply'daki her adım kaç
saniye sürdü (lap). Yavaş kısmı bulmak için.
Hızlandırma (sonuç aynı kalmalı):

- Tablo, P numaraları ve merkez çizgileri yazılırken ekran çizilmez, sonunda
  bir kez yenilenir (quiet; UF Disp.SetDisplay). Sorun olursa QUIET_DISPLAY = False.
- Fitting ararken tüp uçlarından uzak gövdelerin kenarları okunmaz (is_far).
- Part'lar bir Apply içinde ikinci kez boşuna taranmaz.

## v1.53 (2026-12-30)

Dialog model ekranındayken açıldıysa (CSYS'yi modelde seçmek için) Apply
"No drawing sheet is open" deyip duruyordu. Artık sheet'i program açar:
part'ta tek sheet varsa onu, birden fazlaysa görünümü olmayan tek sheet'i
(pick_sheet). Kararsızsa sheet adlarını yazıp durur.

- P1 tüp ekseninde değilse (dirsek, yandan ağızlı fitting) otomatik CSYS
  eğik çıkıyordu (X, P1'den ilk büküme). Artık orijin yine P1, ama yönler
  tüpün ucundan hesaplanır: X tüpün ilk düz kısmına paralel.

## v1.52 (2026-12-30)

Kaynaklı takımda ara fittingin (T vb.) açıktaki ağızları da tabloya girer:
iki kaynak ucunun arasına, kendi P numarasıyla. Ağız eksenine merkez
çizgisi atılır. Bulunamayan ağzın sebebi Listing'e yazılır.

## v1.51 (2026-12-30)

Kullanıcı Absolute CSYS veya WCS seçtiyse ve P1 onun orijininde değilse
Apply'da sorulur: "Use the selected CSYS?" Yes: tablo ona göre, No:
otomatik. Eskiden sessizce otomatiğe dönülüyordu (yalnız sağ tıkla
zorlanabiliyordu, ikinci sekmede yolu yoktu). Hiç dokunulmadıysa sorulmaz.

## v1.50 (2026-12-30)

Kaynaklı takım tablosu (ikinci sekme, hiçbir şey seçilmeden Apply):

- Birden fazla tüp varsa ve ara fittinglerle uç uca bağlılarsa bütün
  hat tek tabloda, tek koordinat düzleminde (find_weld_line,
  build_weld_rows). Tek tüp seçilirse eskisi gibi o tüpün tablosu.
- Noktalar hat boyunca: uç fittingin ağzı, tüp uçları, bükümler, ara
  kaynak uçları (referans). P1 kuralı hattın iki ucuna uygulanır.
- Dallanma (T), kapalı hat veya bağlı olmayan tüp varsa durur, yazar.
- TUBE INFO ve merkez çizgileri her tüp için ayrı. Excel düğmesi (ilk
  sekme) şimdilik yalnız seçili tek tüp için.

## v1.49 (2026-12-29)

Tüpe dik/açılı ağızlı fittingler (kullanıcının çizimi: üstü kapalı, yandan
iki ağız) için port bulma genişledi:

- Tüpe paralel olmayan ağızda alt sınır tüp iç çapının 0,6'sı yerine
  0,3'ü (SIDE_RATIO). Tüpe paralel deliklerde 0,6 aynen kaldı.
- Ucu düz halka olmayan ağız (konik, yuvarlak, pahlı) en dıştaki
  daireden bulunur, UYARI yazılır.
- Kendi halka yüzü olan ağız, yanındaki daha büyük ağız yüzünden elenmez.
- Port sayılmayan eksenler sebebiyle Listing'e yazılır.

## v1.48 (2026-12-29)

Tablo altı notun uzun satırları kullanıcının düzeltmesine göre ikiye
bölündü (kenara taşıyordu). Metin aynı, yalnız satır sonları değişti.

## v1.47 (2026-12-29)

- Bükümlere de merkez çizgisi (yay), uzatmasız. CENTERLINE_BENDS = False
  yapılırsa atılmaz.
- Read Tables her dolu hücreyi adresiyle yazar: "R3C2 = ...".
  Resimde kullanılacak hücreler bu adresle ve başlığıyla seçilecek.
- Otomatik resimde tablo ve not görünümün hemen yanında (AUTO_NEAR):
  sağında. Yan yana sığmazsa eskisi gibi sol üstte.

## v1.46 (2026-12-29)

Merkez çizgisinin iki ucu ayrı uzatılıyor (Set Extension Individually):
her uç kendi P noktasını CENTERLINE_PAST kadar geçer.

- NX'te C1'in hangi uç olduğu yüzeye göre değişebilir. Çizgi atılınca
  uçları ölçülür, ters geldiyse C1 ve C2 değiştirilip yeniden atılır.
- Ölçülemezse iki uçta uzun olan uzatma kullanılır (v1.45), UYARI.

## v1.45 (2026-12-29)

Otomatik 3D Centerline (ikinci sekme, eklenen görünümde):

- Her düz kısma bir çizgi. Uzatma, iki uçtaki P noktasını
  CENTERLINE_PAST kadar geçecek şekilde hesaplanır; komşu çizgiler
  P noktalarında kesişir. Düz fittingin ekseni de bu çizginin içinde.
- Dirsek ağzı gibi başka eksenlere ayrı çizgi. Cıvata delikleri hariç.
- Çizgi ayarları kullanıcının NX journal'ından (CENTERLINE).
- Atılamazsa resim yine oluşur, Listing'de UYARI.

## v1.44 (2026-12-29)

Resimdeki tabloları okuma: ikinci sekmede "Read Tables" düğmesi
(DLX: readTables).

- READ_TABLES'taki tablolar adına göre bulunur; adı yoksa ilk
  iki satırında bu yazı olan tabloya bakılır. Hücreler, sol üst köşe
  ve ölçü Listing'e yazılır. Hiçbir şey değiştirilmez.
- Resimdeki diğer tablolar da kısaca listelenir.
- Sheet satırı kısaldı: "SHT01 (1/1)" (kutuya sığmıyordu).

## v1.43 (2026-12-28)

"Sheet and Views" sekmesinde sheet bilgisi (salt okunur):

- DLX'e sheetName, sheetSize, sheetScale (String) eklendi.
- Size, sheet'in dış ölçüsünden bulunur: D, E, J1, J2, J3
  (SHEET_SIZES). Listede yoksa "not a standard size".
- Açılışta ve her Apply'dan sonra yenilenir, Listing'e de yazılır.
- read_sheet: antet ve not yerleri de bu bilgiden bulunacak.

## v1.42 (2026-12-28)

Layer'lar ayrıldı (iki sekmede de):

- P noktaları 61, datum plane/axis 71 (eskiden 61), TABLE_CSYS 81.
- Part'ta önceden varsa onlar da bu layer'lara taşınır.
- Görünümde 61 ve 81 görünür, 71 gizli. 61 veya 81 part'ta
  kapalıysa görünür yapılır (yoksa nokta ve oklar çıkmaz).

## v1.41 (2026-12-28)

Drawing part'ında önceden duran datum plane/axis'ler de 61. layer'a
alınır (ikinci sekme). Eskiden yalnız yeni oluşanlar taşınıyordu,
part'taki datum plane görünümde kalıyordu (NX'te görüldü).

- Taşınanların adı ve eski layer'ı Listing'e yazılır.

## v1.40 (2026-12-28)

Otomatik eklenen görünümün ayarları:

- Program çalışırken oluşan datum plane/axis'ler 61. layer'a alınır,
  61. layer bu görünümde gizlenir (diğer görünümler ve model aynı).
  X, Y, Z okları ve P noktaları 61'de olmadığı için görünür kalır.
- Smooth Edges: açık, düz çizgi, 0,25 mm; Show End Gaps ve Override
  Angle Tolerance kapalı. Renk NX'in varsayılanı.
- Ayarlanamayan olursa resim yine oluşur, Listing'de UYARI.

## v1.39 (2026-12-28)

P noktaları her zaman modele eklenir (modelPoints toggle'ı kaldırıldı):

- P1, P2... numaraları bu noktalara bağlanır (leader'ın ucu Point
  nesnesidir). Bağlanamayan numara eskisi gibi konumla atılır, UYARI.
Seçimsiz çalışmada fitting bulunamayıp tüpün ucu P1 oluyordu:

- Bir uçta fitting çıkmazsa part'lar tam yüklenip yeniden bakılır
  (kısmen yüklü part'ta kenarlar okunamaz, eskiden sessizce atlanıyordu).
- Tek aday kaynak boşluğundan (1 mm) biraz uzaktaysa UYARI ile kullanılır.
- Yine bulunamazsa yakındaki parçalar ve sebepleri Listing'e yazılır.

## v1.38 (2026-12-28)

P noktaları model üzerinde (DLX'e isteğe bağlı modelPoints toggle'ı):

- Toggle açıkken her P noktasına part'ta gerçek Point oluşturulur.
  Adları TABLE_P1, TABLE_P2... İki sekmede de çalışır.
- Aynı yerde aynı adlı nokta varsa yenisi eklenmez; başka yerde
  kalmış eski TABLE_P noktaları varsa UYARI (silinmez).
- DLX'te toggle yoksa hiçbir şey değişmez.

## v1.37 (2026-12-27)

P1 hangi uçta: elle seçim yoksa, tüpün ucundan ilk büküme kadar olan
düz kısmı UZUN olan uç P1 olur (eskiden yolun ilk çizilen ucuydu).

- İki uzunluk da Listing'e yazılır. Eşitse yolun ilk çizilen ucu.
- Öncelik: sağ tık "use this point as P1" > ilk seçilen nokta/fitting
  > uzun olan uç. CSYS elle seçildiyse P1 yine onun orijinidir.

## v1.36 (2026-12-27)

Otomatik resim (ikinci sekme):

- Hiç seçim yapılmadıysa tüp ve iki ucuna kaynaklı fittingler part'ta
  aranıp bulunur. Birden fazla aday varsa durur, seçim ister.
- P numaraları borunun, okların, tablonun ve birbirinin dışına konur.
- Görünüm çerçevesi genişletilir: Y ve Z harfleri kesiliyordu.

## v1.35 (2026-12-27)

Otomatik resim (ikinci sekme, tek Apply):

- Tablo + not (sol üst), boru görünümü, P numaraları ve X, Y, Z
  okları birlikte oluşturulur. İlk sekme elle çalışmak için aynen
  duruyor; tolerans alanları iki sekmede de geçerli.
- Görünüm CSYS'ye göre yönlenir: Z bize bakar, X sağa (boru
  doğrultusu), Y yukarı. Yön oluştuktan sonra ölçülerek kontrol edilir.
- Ölçek sheet'in ölçeğidir. Görünüm tabloya değmeyecek yere konur;
  sığmazsa Listing'e hangi sheet boyunun yeteceği yazılır.
- Sheet'te hiç görünüm yoksa tüp seçilebilsin diye model gösterilir,
  Apply'da ve kapanışta sheet'e dönülür.

## v1.34 (2026-12-26)

Boş CSYS alanı ve X, Y, Z okları:

- CSYS seçilmeyince tablo absolute koordinatlarla geliyordu:
  NX, boş alandan da bir CSYS (absolute) veriyor, araç bunu
  "seçildi" sanıyordu. Artık boş sayılır, CSYS hesaplanır.
- Absolute CSYS veya WCS elle seçilirse sadece P1 orijinindeyse
  kullanılır. Yine de kullanmak için listede sağ tık:
  "CSYS: use the selected CSYS".
- Seçili CSYS'den otomatiğe dönmek için sağ tık:
  "CSYS: calculate automatically".
- Otomatik CSYS, tabloyla birlikte part'a TABLE_CSYS adıyla
  kaydedilir (WCS > Save gibi). Görünümlerde X, Y, Z okları çıkar.
  Aynısı varsa yenisi eklenmez. CSYS elle seçildiyse eklenmez.

## v1.33 (2026-12-26)

Otomatik CSYS ve tabloda sıfır gösterimi:

- Specify CSYS boşsa CSYS hesaplanır (Modeling'e geçmek, datum
  plane ve WCS gerekmez): orijin P1, +X P1'den ilk büküme (tüpe
  doğru), XY düzlemi P1 ve ilk iki büküm noktası, Z buna dik.
- P1 tarafı: ilk seçilen nokta/fitting. Listede sağ tıkla P1
  değiştirilir veya Z ters çevrilir.
- Eksenler ekranda geçici X, Y, Z çizgileriyle gösterilir.
- CSYS elle seçilirse eskisi gibi o kullanılır.
- coord_system0 isteğe bağlı oldu (StepStatus = Optional);
  dialog Tube Body alanı etkin açılır.
- P1 hücrelerinde "0,00" yerine "-" görünüyordu: NX tablo ayarı
  (Zero Display = Dash). Hücreler Zero olarak ayarlanır.

## v1.32 (2026-12-26)

Fitting kenarları okunamıyordu (NX'te görülen mesaj: "no
circular edge found (7 edges could not be read)").

- Python'da fonksiyon ufs.ModlGeneral.AskCurveProps; kod
  ufs.Modl'de arıyordu.
- Olmazsa ufs.Eval.AskArc ile okunur.
- NX kenarı part koordinatında veya başka birimde verirse
  kenarın köşesiyle karşılaştırılıp düzeltilir.
- Okunamazsa mesajda NX'in verdiği sebep yazar.

## v1.31 (2026-12-25)

Fitting gövdesinden port bulma (DLX'e fittingBodies eklenir):

- Fitting/flanş gövdesi seçilir; port = akış ekseninin en
  dıştaki düz yüzü kestiği nokta. Kaynak yüzü tüpün ucudur.
- Cıvata delikleri ve köşe yuvarlatmaları elenir.
- Yanlış gelen nokta sağ tıkla çıkarılır (Remove from list);
  elle nokta seçmek aynen çalışır, aynı yerdeyse bir kez yazılır.
- Port bulunamazsa veya fitting tüp ucuna değmiyorsa UYARI.

## v1.30 (2026-12-25)

Sekmeli dialog (DLX'te tabControl, tabTable, tabSheet):

- Apply/OK yalnızca açık olan sekmenin işini yapar.
- "Sheet and Views" sekmesi henüz boş: mesaj verir, hiçbir
  şey oluşturmaz.
- DLX'te tabControl yoksa program eskisi gibi çalışır.
NX'te test edildi.

## v1.29 (2026-12-25)

Tablonun altına koordinat notu (tabloyla birlikte her zaman):

- P1 ile son nokta arası en kısa mesafe.
- Koordinat düzlemi tanımları. Düzlem adları ve noktalar
  tablodaki koordinatlardan bulunur (elle kopyalanan notta
  XY yerine XZ yazıyordu).
- Metin 5 mm, P numaraları 1,5 ölçek.
- Uygun üç nokta yoksa tanım yazılmaz, Listing'de UYARI.
NX'te test edildi.

## v1.28 (2026-12-25)

TUBE INFO: dış çap, iç çap ve et kalınlığının yanında inç
karşılığı parantez içinde: 25,40 (1,000 in). Excel'de yan
hücrede; mm değeri sayı olarak kalır.

## v1.27 (2026-12-25)

Noktanın neye bağlı olduğu listeden seçilir (DLX değişmedi):

- Fitting/port satırına sağ tık: tüp başı, tüp sonu, tüpün
  yanı (boss/kol) veya otomatik.
- Yeri otomatik bulunamayan nokta artık listeyi boşaltmaz:
  Type sütununda "?" görünür. Bağlantısı seçilmeden Apply
  ve Excel çalışmaz (F2).
- Tüpün yanındaki noktalar path boyunca yerine göre sıralanır
  (Type: On tube).
- Gövde veya path değişince seçilen bağlantılar silinir.

## v1.26 (2026-12-25)

Faz 3 kapanış geliştirmeleri (DLX değişmedi):

- Gövdede birden fazla Tube varsa CSYS'ye ve seçilen noktalara
  en yakın olan kullanılır, UYARI yazılır (eskiden ilki
  sessizce kullanılıyordu).
- Tüp ucu kontrolü: gövdenin ucu path ucundan farklıysa
  (kesilmiş/uzatılmış) UYARI.
- TUBE INFO: çap, et kalınlığı, büküm açıları, düz boylar,
  açınım boyu. Listing ve Excel'de; çizimdeki tablo aynı.
- Listenin en sağında Type sütunu (Port, Fitting, Path end,
  Corner). Tolerans sütununun adı "Tol." oldu.
- Faz 2/3'te aynı uçtaki fitting/port noktaları sağ tıkla
  yer değiştirir; bükümlerin sırası kilitli.

## v1.25 (2026-12-25)

Faz 3'te listeden satır seçince nokta ekranda görünür. (Path
eğrileri tüp part'ının içinde ve gizli olduğu için onların
vurgusu görünmüyordu.) İki yol birlikte kullanılır:

- Gövdenin büküm yüzeyi / uç kenarı vurgulanır.
- Noktaya geçici daire, büküme geçici yay çizilir. Resme
  kaydedilmez; başka satır seçince veya F5 ile silinir.
NX'te test edildi (vurgu ve çatallı fitting).

## v1.24 (2026-12-25)

Çatallı fitting (iki hat birleşip tüpe giriyor): eksende
olmayan port noktaları F2 hatası vermez (NX'te görülen hata:
"off the centerline by 37,50 mm").

- Tüpün noktaya en yakın yeri path ucuysa port kabul edilir;
  başta ve sonda, birden fazla port olabilir.
- Sıra: CSYS orijinindeki nokta P1, sonra diğer portlar,
  sonra path ucu. Sonda: path ucu, yakın port, uzak port.
- Listing'de "Fitting port" satırı, Excel'de ayrı tür adı.
- Tüpün yan tarafındaki noktalar yine F2 hatası verir.

## v1.23 (2026-12-24)

Elle yazılan alanlarda özel kodlar (DLX değişmedi):

- ALL, FIRST, LAST; Faz 2 ve 3'te FIT, END (path ucu),
  CORNER; hariç tutmak için "!" (ör. "ALL !1").
- Aralıkta da kullanılır: "3-LAST".
- Radius: "ALL=REF" otomatik R'yi parantez içine alır,
  "ALL=±1" sadece toleransını değiştirir.
- Aynı alanda numara, koddan önceliklidir (yazım sırası fark etmez).
- Reference alanında "!END" otomatik referansı kapatır.
- Özette her nokta sadece geçerli olan biçimde görünür;
  iki alana birden yazılmışsa not düşülür.

## v1.22 (2026-12-24)

Kullanıcının gördüğü bütün metinler İngilizce: mesajlar, Listing,
önizleme listesi, sağ tık menüsü ve Excel. Alan adları
İngilizce DLX etiketleriyle aynı (blok ID'leri değişmedi).
Kod açıklamaları ve revizyon notları Türkçe kaldı.
Çizimdeki tablo başlıkları değişmedi (Türkçe / İngilizce).

## v1.21 (2026-12-24)

Hatalı girişlerde uyarı (DLX değişmedi):

- Tabloda olmayan nokta numarası (11 noktada "15") Apply ve
  Excel'de hata verir; ters aralık ("9-3") kabul edilmez.
- Negatif tolerans kabul edilmez.
- Özel Tolerans'ta boşluklu yazım çalışır ("11 = 0,5").
- Tüp part'ının birimi (inç/mm) çizimden farklıysa eğri ölçüsü
  gövdenin uçlarıyla karşılaştırılır, gerekirse çevrilir.
- Çıktı sırasında hata olursa NX'e hata kodu döner (OK'te
  dialog kapanmasın diye).
- P1, CSYS orijininde değilse listing'de UYARI.
- 180° ve üstü bükümde hata (köşe noktası tanımsız).
- Excel dosya adı her seferinde farklı (saniye + sıra no).

## v1.20 (2026-12-24)

Faz 3 NX'te Apply ile test edildi (v1.19.2): 11 nokta, R'ler
ve referanslar Faz 2 ile aynı.

- [faz3] teşhis satırları normal çıktıdan kaldırıldı; hata
  olursa mesajın içinde yine yazılır.
- Özette otomatik R'ler görünür: "P3-P9 (otomatik)"
  (eskiden "yok" yazıyordu).
- Kullanım kılavuzu Faz 1, 2 ve 3'e göre güncellendi.

## v1.19.3 (2026-12-24)

Faz 3'te tüp part'ı her liste yenilemesinde değil, gövde
seçildiğinde bir kez okunur. (NX'in "Expression Conversions"
mesajı her gövde seçiminde yine çıkabilir; hata değildir.)

## v1.19.2 (2026-12-24)

Faz 3 M1 hatası (Tube feature bulunamadı) için: component
part'ı kısmen yüklüyse tam yüklenir; feature adından
tanınmazsa TubeBuilder ile açılabilen feature Tube sayılır;
hata mesajına [faz3] teşhis bilgisi eklenir.
NX'te test edildi: önizleme listesi Faz 2 ile aynı (11 nokta).

## v1.19.1 (2026-12-24)

Hem gövde hem path eğrileri seçiliyse listing'de açık bir
UYARI: gövde kullanıldı, path eğrileri yok sayıldı.

## v1.19 (2026-12-24)

FAZ 3: Tube gövdesine tıklayarak tablo.

- Yeni seçim alanı tubeBody (DLX'e eklenir; sadece gövde).
- Gövde → Tube feature → path eğrileri (gizli olsalar da).
  Path 3 yolla aranır: TubeBuilder.PathSection,
  feature.GetSections, üst feature'lar (sketch).
- Assembly'de: eğrilerin occurrence'ı kullanılır, yoksa
  component konumuyla assembly koordinatlarına çevrilir.
- Sonrası Faz 2 ile aynı (zincir, köşe, R, fitting, tablo).
- Öncelik: Faz 3 (gövde) > Faz 2 (eğriler) > Faz 1 (noktalar).
- Teşhis: listing'e [faz3] satırları yazılır.

## v1.18.1 (2026-12-24)

[path] teşhis satırları kaldırıldı (Section Builder okuma
NX'te doğrulandı). Hata mesajları yerinde duruyor.
Önizleme uyarısı (seçim yarımken M3/M4) aynı mesaj için
bir kez yazılır.
Kullanılmayan calculate_radius_from_tangent_lines (Faz 2 R'yi
yaydan okuyor) ve teşhis değişkenleri kaldırıldı.

## v1.18 (2026-12-24)

"Noktaları Seç" alanının seçim filtresi dialog açılırken
koddan Point yapılır (DLX'te bu ayar görünmüyordu).
Ayarlanamazsa listing'e [filtre] uyarısı yazılır.
Excel'de Aç ve Point filtresi NX'te test edildi, çalışıyor.

## v1.17.1 (2026-12-24)

Excel sadece "Excel'de Aç" düğmesiyle açılır; excelToggle
kodu kaldırıldı (DLX'e eklenmedi).

## v1.17 (2026-12-24)

Excel doğrudan açılıyor, otomatik kaydedilmiyor:

- Dosya Windows'un geçici klasörüne (%TEMP%\tube_c) yazılıp
  Excel'de açılır; saklamak için Excel'den Farklı Kaydet.
- Yeni düğme excelButton ("Excel'de Aç"): Apply'a basmadan,
  tablo oluşturmadan listedeki değerlerle Excel'i açar.
- excelToggle artık Apply'da Excel'i açar (kaydetmez).

## v1.16.1 (2026-12-24)

Listing'deki koordinat listesi sütunları TAB ile ayrılıyor
(LISTING_SEPARATOR): kopyala-yapıştır ile Excel'de her değer
ayrı hücreye düşer. Nokta sütunu "P1, P2..." yazıyor.

## v1.16 (2026-12-24)

Excel'e aktarma (yeni toggle: excelToggle).

- Ek kütüphane gerektirmeyen .xlsx: Nokta, nokta türü, biçim,
  X/Y/Z (sayı), tolerans, R, R toleransı ve tablodaki metinler.
- Dosya: <part adı>_koordinat_<tarih_saat>.xlsx; part'ın
  klasörüne, yazılamıyorsa (Teamcenter) Belgeler\tube_c'ye.
- Yol listing'e ve özete yazılır. Excel yazılamazsa tablo
  yine oluşur, sadece uyarı verilir.

## v1.15.1 (2026-12-24)

Faz 2'de listeden tıklanan satır ekranda gösterilir:
köşe → o bükümün yayı, path ucu → ilk/son doğru, fitting →
seçilen point. Modele point eklenmez. Özette Faz 2 için
sıralama "path boyunca" yazılır.

## v1.15 (2026-12-24)

FAZ 2 (2. adım): Fitting noktaları aynı tabloda.

- Faz 2'de "Noktaları Seç" alanındaki noktalar fitting
  (flanş yüzü) noktası sayılır, merkez hattına iz düşürülüp
  tüp boyunca doğru sıraya yerleştirilir (path uzantısı dahil).
- Merkez hattına 0,01 mm'den uzaksa uyarı, 1 mm'den uzaksa
  hata (F2). Path ucuyla çakışan nokta bir kez yazılır.
- Dışında fitting noktası olan path ucu (fitting'in boruya
  kaynaklandığı yer) otomatik REFERANS. Dialog alanları
  (Referans/Toleranssız/Özel Tolerans) her zaman önceliklidir.
- P1 = CSYS orijinine yakın uç (fitting noktaları dahil).
NX'te test edildi: 11 satır elle hazırlanan tabloyla aynı.

## v1.14.2 (2026-12-24)

Teşhis: Section Builder'da eğriler okunamıyordu ("Nokta veya
path eğrisi seçin" hatası). Seçim üç farklı yolla okunmaya
çalışılıyor; blok türü, okunan eğri sayısı ve türleri
listing'e [path] satırlarıyla yazılıyor.

## v1.14.1 (2026-12-24)

pathCurves alanı Section Builder bloğu da olabilir
(Curve Rule: Tangent Curves ile tek tıkla tüm path).
Seçim Section olarak gelirse eğrileri çıkarılır; aynı eğri
iki kez sayılmaz.

## v1.14 (2026-12-24)

FAZ 2 (1. adım): Tube path eğrilerinden tablo.

- Yeni seçim alanı pathCurves (DLX): doğru ve yaylar.
- Eğriler uç uca zincirlenir; kopukluk, dallanma, spline,
  kısa eğri, teğet olmayan yay kural numarasıyla (M2–M7)
  bildirilir.
- Her yay için köşe noktası (teğetlerin kesişimi) ve R
  otomatik; uçlar P1 ve son nokta. P1 = CSYS orijinine
  yakın uç (N1).
- Listing'e zincir raporu yazılır. Eğri seçilmemişse
  Faz 1 aynen çalışır. FIT_ noktaları v1.15'te.
DLX: "Noktaları Seç" artık zorunlu değil (Faz 2'de nokta
seçmeden OK/Apply açık olsun); hiçbir şey seçilmezse uyarı.

## v1.13 (2026-12-23)

Kod düzeni (Faz 2 ve Faz 3 hazırlığı). Davranış aynı.
Kod üç katmana ayrıldı: KAYNAK → NOKTA LİSTESİ → ÇIKTI.

- build_rows_from_points: seçilen pointlerden nokta listesi
- create_outputs: listing, numaralar, tablo, özet
- write_point_listing / place_point_notes /
  create_coordinate_table: her çıktı ayrı fonksiyon
- İki kez tekrarlanan döngüler ve kullanılmayan eski
  hesaplar kaldırıldı; önizleme listesi de aynı nokta
  listesini kullanıyor.
- R sütunu otomatik değeri de destekliyor (Faz 2 için);
  elle girilen değer her zaman önceliklidir.

## v1.12 (2026-12-23)

Listeden tıklanan nokta, nokta seçme adımı açıkken de ayırt
edilir: diğer noktaların ekran vurgusu kaldırılır (seçim
listesine dokunulmaz). [liste] teşhis satırları kaldırıldı
(sadece hata mesajları kaldı). DLX: liste başlığı
"Seçilen Noktalar (sağ tık: sırayı düzenle)".
NX'te test edildi, düzgün çalışıyor.

## v1.11.4 (2026-12-23)

Sağ tık menüsü ve Yukarı/Aşağı taşıma NX'te test edildi,
çalışıyor. Liste sütun başlıklarına tıklayınca yapılan
sıralama kapatıldı (liste hep P1, P2... sırasında kalır).

## v1.11.3 (2026-12-23)

Sağ tık menüsü gösterilmeden kapanıyordu (menu.Dispose
kaldırıldı). Yedek yol: DLX'e eklenirse btnUp, btnDown,
btnStart, btnRemove, btnReset düğmeleri listede seçili
satıra aynı işlemleri uygular.

## v1.11.2 (2026-12-23)

GetUnloadOption eklendi (Immediately): NX eski kodu hafızada
tutup yeni dosya yerine onu çalıştırıyordu. Artık her
çalıştırmada dosyanın güncel hali kullanılır.

## v1.11.1 (2026-12-23)

Teşhis: liste olaylarının (tıklama, sağ tık) bağlanıp
bağlanmadığı ve çağrılıp çağrılmadığı listing penceresine
yazılıyor (v1.11'de vurgulama/menü çalışmadı, hata da yoktu).

## v1.11 (2026-12-23)

Nokta listesi:

- Satıra tıklayınca nokta ekranda vurgulanır (çoklu seçim de).
- Sağ tık menüsü: Yukarı taşı, Aşağı taşı, Buradan başlat,
  Listeden çıkar, Sırayı sıfırla. Elle yapılan sıra tablo ve
  numaralarda da kullanılır.
Numara çakışması: her numara için noktanın çevresinde 8 yön
denenir, başka numaralara ve noktalara binmeyen yer seçilir.
Leader, yazının noktaya bakan tarafından çıkar.

## v1.10.1 (2026-12-23)

Tablodaki X, Y, Z sütun başlıklarından tolerans kaldırıldı
(eski: "X ±1,50" → yeni: "X"). Tolerans hücrelerde yazmaya devam ediyor.

## v1.10 (2026-12-23)

Yeni kullanıcı için bilgilendirme:

- DLX: tüm alanlara açıklama (tooltip), seçim bloğuna ve
  dialog'a durum satırı mesajı (cue), "Toleranssız Noktalar"
  varsayılanı 1.
- Listing penceresinin sonunda ÖZET bölümü (nokta sayısı,
  sıralama, numaralar, tablo, tolerans/referans/radius).

## v1.9.4 (2026-12-23)

Nokta notlarının leader ucu ok yerine dolu nokta (dot).
NOTE_ARROWHEAD ile değiştirilebilir.

## v1.9.3 (2026-12-23)

Tablo başlığı: "KOORDINAT TABLOSU / Coordinate Table"
(eski: "... TEMEL ÖLÇÜ / ... Basic Dimensions"). TABLE_TITLE.

## v1.9.2 (2026-12-23)

Dialog'daki sürüm etiketi bir önceki sürümü gösteriyordu
(NX "Retain Value" eski değeri geri yüklüyordu). Etiket artık
dialogShown_cb'de de yazılıyor; DLX'te string0 için
Retain Value kapatıldı.

## v1.9.1 (2026-12-23)

Fit Methods ayrıca tablo yazıldıktan sonra her hücreye
journal'daki yöntemle (CreateTableEditSettingsBuilder)
uygulanıyor; ayar kesin oturuyor.

## v1.9 (2026-12-23)

Tablo hücrelerine Fit Methods uygulanıyor (journal'dan):
AutoSizeRow + AutoSizeText → yazı alt satıra kaymadan
hücreye sığar. TABLE_FIT_METHODS ile değiştirilebilir.

## v1.8 (2026-12-23)

R sütunu elle giriliyor (yeni String bloğu: radiusValues):
"4-9=50,8±1,5; 12=38; 14=(25)". Listelenmeyen noktalar "-".
Tolerans yazılmazsa genel tolerans, ±0 → toleranssız,
parantez → referans. Listede ve listing'de R görünüyor.
(Otomatik radius hesabı kullanılmıyor.)

## v1.7 (2026-12-23)

Nokta notları "P1, P2..." yazıyor, yazı yüksekliği 10 → 5 mm
(NOTE_TEXT_SIZE). Tablonun başlık satırı tüm sütunlar boyunca
birleştiriliyor (merge). Teşhis satırları kaldırıldı.

## v1.6.2 (2026-12-23)

Numara birikme sorunu çözüldü: MapModelToDrawing sonucu
inç olarak dönüyordu (160 mm → 6,30). Birim otomatik
ölçülüp gerekirse x25,4 ile mm'ye çevriliyor.

## v1.6.1 (2026-12-23)

Teşhis: listing penceresine her noktanın mutlak koordinatı
ve sheet'te hesaplanan yeri yazılıyor (numara birikme sorunu).

## v1.6 (2026-12-23)

Dosya adları: tube_c.py / tube_c.dlx (eski: Deep_test_short).
Nokta bazında hücre biçimi (3 yeni String bloğu):

- refPoints  : referans noktalar  → (160,03)
- plainPoints: toleranssız noktalar → 160,03
- tolOverrides: özel tolerans → "11=0,5" → 160,03 ± 0,50
- Diğer tüm noktalar genel toleransla → 160,03 ± 1,50
Listeye "Tip" sütunu eklendi.
noteView (String): numaraların konacağı view adı (boş = ilk
view). Listing penceresi kullanılan view'u ve ölçeğini,
sheet'teki tüm view adlarını yazar.

## v1.5 (2026-12-22)

Sağlamlık:

- Tablo hücreleri artık "ENTITY 218 ..." numarası tahminiyle
  değil, oluşturulan tablonun satır/sütun numarasıyla bulunuyor
  (ufs.Tabnot). Çizimde başka tablolar olsa da doğru hücre.
- Tüm işlem tek undo noktasına bağlı; hata olursa numaralar
  ve tablo otomatik geri alınıyor, tek hata mesajı çıkıyor.
- point_note hatayı yutmuyor, üste iletiyor.

## v1.4.2 (2026-12-22)

"operation ... during construction or destruction of the tree"
hatası düzeltildi: Tree List sütunları initialize_cb yerine
dialogShown_cb'de ekleniyor. Satır ekleme iki yolla deneniyor.

## v1.4.1 (2026-12-22)

pointList hatası düzeltildi: "Second parameter is invalid,
found NoneType". InsertNode'a None yerine Node.Null veriliyor.
Liste hata verirse kapanıyor, ana iş durmuyor.
pointList artık List Box bloğu da olabilir (aynı API adı).

## v1.4 (2026-12-22)

Dialog geliştirmeleri (yeni DLX blokları gerekir, yoksa
kod eski davranışla çalışır):

- pointList (Tree List): seçilen noktaların önizlemesi
- autoSortToggle: ilk noktadan başlayıp en yakına göre sıralama
- noteToggle: numaralar tablodan ayrı açılıp kapanır
- tablePoint: tablo konumu seçilebilir (sabit -300,-20 yerine)
- tolerance / noteOffset: tolerans ve numara ofseti dialog'dan
- Nokta olmayan seçimler otomatik atlanır
- string0 sürüm etiketi koddan doluyor (VERSION)
- update_cb'deki "block == block ==" hatası giderildi

## v1.3 (2026-12-22)

DLX dosya yolu artık elle yazılmıyor: .py dosyasının
bulunduğu klasörde DLX_NAME adlı dosyayı kendisi bulur.
Dosya adı sabit: Deep_test_short.py (sürüm adı yok).

## v1.2 (2026-12-22)

Kullanılmayan point_note2 fonksiyonu silindi.
(İçindeki kullanılmayan yorum/string bloğu da gitti.)

## v1.1 (2026-12-22)

point_note: not konumu düzeltildi.

- Nota CSYS'ye dönüştürülmüş değil, mutlak koordinat gidiyor.
- Yeni get_drafting_view(): açık sheet'teki view'u bulur.
- Yeni model_to_drawing(): 3D model noktasını sheet'e çevirir
  (ufs.View.MapModelToDrawing).
- Sabit leader noktaları (100,100,100)/(10,0,0) kaldırıldı.
- print_transformed_points_table: point_note çağrısı güncellendi.
NX'te test edildi, düzgün çalışıyor.

## v1.0 (2026-12-14)

Görsellerden aktarılan orijinal kod (563 satır).
DLX yolu yer tutucu ile değiştirildi.
