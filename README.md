# Uplift Modelleme: Etki Ortalamada Var, Herkeste Yok

64 000 müşteriyle yapılmış **üç kollu rastgeleleştirilmiş e-posta deneyinde** hedeflemenin
ne zaman işe yaradığını ölçen vaka çalışması. Ana çıktı tek dosyalık, çevrimdışı çalışan
**[`rapor.html`](rapor.html)**.

| | |
|---|---|
| **Veri** | [MineThatData E-Mail Analytics and Data Mining Challenge](https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html) — Kevin Hillstrom, 2008 |
| **Tasarım** | Rastgeleleştirilmiş kontrollü deney · erkek e-postası / kadın e-postası / e-posta yok |
| **Kapsam** | 64 000 müşteri · 3 kol · 7 özellik · 2 haftalık izleme |
| **Çıktı** | `rapor.html` — ~79 KB, 11 bölüm, 8 gömülü SVG, 6 tablo, Türkçe, mobil uyumlu |
| **Araçlar** | Python · pandas · numpy · scipy · scikit-learn · elle yazılmış SVG |

<!-- ozet -->
## Özet

| | |
|---|---|
| **Sorun** | Bir kampanyanın ortalamada işe yaradığını bilmek, kime gönderileceğini bilmek değildir. Etki herkese eşit dağılmışsa hedefleme bir şey kazandırmaz. İki e-posta kampanyasında hedeflenecek bir fark olup olmadığını ayrı ayrı ölçmek. |
| **Yaklaşım** | Rastgeleleştirilmiş deneyde dört yöntemi ayrı eğitim ve test bölünmesinde Qini ile değerlendirdim. Sonra tahminlerin sırasını 2.000 kez rastgele karıştırıp modeli şansın üretebildiği dağılıma karşı sınadım. Birincil modeli test sonucuna bakmadan belirledim. |
| **Bulgu** | İki e-posta da ziyareti artırıyor (erkek ürünleri +7,7 puan, kadın ürünleri +4,5 puan). Hedeflenebilir fark yalnızca kadın ürünleri e-postasında gösterilebiliyor (p < 0,0005, dört yöntemde de). Erkek ürünleri e-postasında üç uplift modeli de rastgele sıralamayı geçemiyor. Dönüşümde iki kolda da fark bulunamıyor. |
| **Önerilen aksiyon** | Kadın ürünleri e-postasını tahmini etkisi yüksek yarıya göndermek: toplam etkinin %79'u korunuyor, gönderi başına etki +4,52 puandan +7,15 puana çıkıyor. Erkek ürünleri e-postasında hedefleme altyapısına yatırım yapmamak. Dönüşüm hedeflemesi için daha büyük bir deney kurmak. |

Ayrıntılı anlatım: [ozgurnurettinozturk.com/projeler/uplift-modelleme-hedefleme-analizi](https://ozgurnurettinozturk.com/projeler/uplift-modelleme-hedefleme-analizi)
<!-- /ozet -->

## Rapor ne yapıyor

1. **Randomizasyon tutmuş mu?** Ki-kare ve SMD ile denetleniyor; nedensel yorumun dayanağı bu.
2. **Etki var mı?** Üç sonuç, iki kol, güven aralıklarıyla.
3. **Hedeflenebilir mi?** Dört uplift yöntemi, Qini, ve asıl soru: bulunan heterojenlik gerçek mi?

## Öne çıkan bulgular

**Büyük ortalama etki, hedeflenebilirlik anlamına gelmiyor.** Erkek e-postasının ziyaret
üzerindeki ortalama etkisi kadınınkinin yaklaşık iki katı (+7,7 puana karşı +4,5 puan).
Buna rağmen hedeflenecek heterojenlik yalnızca kadın e-postasında var. "Hangi kampanyada
hedefleme yatırımı yapalım" sorusu ortalama etkiye bakılarak yanıtlansaydı, yanlış kampanya
seçilirdi.

| | Erkek e-postası | Kadın e-postası |
|---|---|---|
| En yüksek %30 | +8,65 puan | **+8,01 puan** |
| Herkes | +7,66 puan | +4,52 puan |
| En düşük %30 | +7,77 puan | **+1,50 puan** |
| Heterojenlik p (T-öğrenici) | 0,43 | **0,0000** |

**Kadın e-postasında etki alt yarıda belirgin biçimde azalıyor: son beş dilim tek tek sıfırdan ayırt edilemiyor, ama alt yarıya toplu bakıldığında etki küçük ve pozitif (+1,87 ± 1,23 puan).** On dilimin ilk beşi anlamlı pozitif, son
beşi sıfırdan ayırt edilemiyor. Müşterilerin yarısına göndermek toplam etkinin **%79'unu**
koruyor.

**Model doğru cevabı veriden buluyor.** En yüksek uplift dilimindeki müşterilerin %97'si
geçmişte kadın ürünü almış; en düşük dilimde bu oran %13. Sonradan bakınca aşikâr, ve
güvenilir olmasının sebebi bu.

**Dönüşümde hiçbir şey bulunamıyor.** Her iki kolda da sınama başarısız (p = 0,51 ve 0,12).
Dönüşüm oranı kontrol kolunda %0,57; bu seyreklikte kişi düzeyinde hedefleme bu deneyin
taşıyabileceğinden fazlası. Buradaki sonuç bir model değil, bir sınır.

## Yöntemsel katkı: Qini eğrisine bakmak yetmez

Uplift çalışmalarında alışılmış pratik bir Qini eğrisi çizip rastgele doğrunun üstünde
olduğunu göstermektir. Ama kişi düzeyinde uplift tahminleri çok gürültülüdür ve yeterince
esnek bir model test kümesinde iyi görünebilir.

Bu çalışmada tedavi ve sonuç sabit tutulup **tahminlerin sırası 2 000 kez rastgele
karıştırıldı**. Böylece "bu veride rastgele bir sıralama ne kadar iyi görünür" dağılımı
çıktı. Rastgele sıralamalar bu veride 23 düzeyinde Qini alanı üretebiliyor; erkek
e-postasında modelin ürettiği 2,5 bu dağılımın tam ortasında kalıyor.

Boş dağılım yalnızca tedavi ve sonuca bağlı olduğundan dört modelin hepsi aynı dağılıma
karşı sınandı. Birincil model önceden T-öğrenici olarak belirlendi; "en iyi" model test
sonucuna bakılarak seçilip aynı kümede sınansaydı p değeri iyimser çıkardı.

## Bir ölçüt hatası ve düzeltilmesi

Randomizasyon denetimi ilk denemede "kollar arasındaki en büyük göreli pay sapması" ile
yapıldı ve **%11,5** çıktı; bu rakama bakılsa veri dengesiz görünürdü. Sapmanın kaynağı
`history_segment`'in en küçük dilimi: toplam 1 308 kişi, kol başına yaklaşık 436. Orada
%11'lik fark saf örnekleme gürültüsü.

Göreli sapma küçük hücrelerde denge ölçütü olamaz. Örneklem büyüklüğünü hesaba katan
araçlarla (ki-kare, SMD) bakıldığında veri dengeli: en düşük p = 0,358, en büyük
|SMD| = 0,0086.

## Ölçülemeyenler

- **Tek kampanya, tek dönem, 2008.** Hangi tarafın hedeflenebilir olacağı başka bir
  kampanya için buradan bilinemez — raporun savı zaten bu.
- **İzleme penceresi iki hafta.** Müşteri yorgunluğu ve listeden çıkma gibi hedeflemenin
  asıl maliyetleri bu veride hiç ölçülmüyor.
- **"Heterojenlik yok" ile "bulunamadı" aynı şey değil.** Erkek e-postası için varılan
  sonuç, bu örneklem ve bu yedi özellikle ayırt edilebilir bir heterojenlik olmadığıdır.
- **On altı sınama yapıldı** (4 model × 2 kol × 2 sonuç). Kadın/ziyaret sonucu her türlü
  çoklu karşılaştırma düzeltmesinden sağ çıkıyor; erkek kolunda anlamlı görünen tek sonuç
  (yanıt tabanı, p = 0,0095) çıkmıyor ve keşifsel gözlem olarak not edildi.
- **Harcama modellenmedi.** Dönüşümde bile heterojenlik bulunamazken harcamada
  bulunamayacağı açıktı; ortalama etkisi raporlandı.

## Dizin

| Yol | İçerik |
|---|---|
| `kod/01_incele.py` | Profil ve randomizasyon denetimi (ki-kare + SMD) |
| `kod/02_hazirla.py` | Özellikler, iki ayrı karşılaştırma, eğitim/test bölünmesi |
| `kod/03_uplift.py` | Dört model, Qini, permütasyon sınaması, bootstrap |
| `kod/04_kirilim.py` | Dilim profilleri, politika eğrisi, ham kesitler |
| `kod/05_grafik.py` | 8 grafiği elle yazılmış SVG olarak üretir |
| `kod/06_rapor.py` | `rapor.html`'i kurar; her rakam çıktı dosyalarından okunur |
| `cikti/*.json` | Toplulaştırılmış sonuçlar (depoda) |
| `veri/`, `cikti/*.pkl` | Ham veri ve ara çıktılar (depoda **değil**) |

## Çalıştırma

```bash
pip install -r requirements.txt

# veri/ klasorune hillstrom.csv indirilir:
#   http://www.minethatdata.com/Kevin_Hillstrom_MineThatData_E-MailAnalytics_DataMiningChallenge_2008.03.20.csv

python -P kod/01_incele.py veri
python -P kod/02_hazirla.py veri
python -P kod/03_uplift.py
python -P kod/04_kirilim.py
python -P kod/05_grafik.py
python -P kod/06_rapor.py
```

Betikler `-P` ile çalıştırılır ve veri yolu argüman olarak geçilir; indirilen dosyalar
hiçbir zaman içe aktarma yoluna girmez. Tohum 42; sonuçlar yeniden üretilebilir.

## Veri

Veri seti Kevin Hillstrom tarafından 2008'de MineThatData blogunda kamuya açık olarak
yayımlandı. Ham veri bu depoda yeniden dağıtılmaz; yalnızca toplulaştırılmış sonuçlar
paylaşılır. Rapordaki bütün rakamlar projenin kendi çıktı dosyalarından okunur, metne
elle yazılmaz.
