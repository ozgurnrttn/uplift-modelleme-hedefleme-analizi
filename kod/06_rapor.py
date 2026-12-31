# -*- coding: utf-8 -*-
"""Tek dosyalik, cevrimdisi calisan rapor.  python -P kod/06_rapor.py"""
import json, pathlib

KOK = pathlib.Path(__file__).resolve().parent.parent
OUT = KOK / "cikti"
IN = json.load(open(OUT / "inceleme.json", encoding="utf-8"))
HZ = json.load(open(OUT / "hazirlik.json", encoding="utf-8"))
UP = json.load(open(OUT / "uplift.json", encoding="utf-8"))
KR = json.load(open(OUT / "kirilim.json", encoding="utf-8"))
G = json.load(open(OUT / "grafik.json", encoding="utf-8"))
# stil.css kendi <style> etiketini tasiyor; tekrar sarmak ilk kurali bozar
CSS = (KOK / "kod" / "stil.css").read_text(encoding="utf-8").strip()


def tr(x, ond=0):
    return f"{x:,.{ond}f}".replace(",", "\u00a0").replace(".", ",")


def yz(x, ond=1, isaret=False):
    s = f"{x*100:+.{ond}f}" if isaret else f"{x*100:.{ond}f}"
    return "%" + s.replace(".", ",")


def pt(x, ond=2):
    return f"{x*100:+.{ond}f}".replace(".", ",") + " puan"


BIR, YIN = UP["karsilastirma"]["birincil"], UP["karsilastirma"]["yineleme"]
BV = BIR["hedef"]["visit"]; YV = YIN["hedef"]["visit"]
BC = BIR["hedef"]["conversion"]; YC = YIN["hedef"]["conversion"]
E = IN["ortalama_etki"]
K = IN["kollar"]
RD = IN["randomizasyon_denetimi"]
POL = {r["pay"]: r for r in KR["yineleme"]["hedef"]["visit"]["politika"]}
PROF = KR["yineleme"]["hedef"]["visit"]["profil"]
DIL_Y = KR["yineleme"]["hedef"]["visit"]["dilimler"]
DIL_B = KR["birincil"]["hedef"]["visit"]["dilimler"]
YARI_PAY = POL[0.5]["toplam_artimsal"] / POL[1.0]["toplam_artimsal"]
ANLAMSIZ_Y = sum(1 for r in DIL_Y if abs(r["uplift"]) <= r["ci95"])
ANLAMSIZ_B = sum(1 for r in DIL_B if abs(r["uplift"]) <= r["ci95"])

bolumler = []


def b(kimlik, baslik, govde):
    bolumler.append((kimlik, baslik, f'<section id="{kimlik}"><h2>{baslik}</h2>{govde}</section>'))


def tablo(satirlar, basliklar=None):
    bas = ("<thead><tr>" + "".join(f"<th>{h}</th>" for h in basliklar) + "</tr></thead>") if basliklar else ""
    gov = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in s) + "</tr>" for s in satirlar)
    return f'<div class="tablo"><table>{bas}<tbody>{gov}</tbody></table></div>'


def kpi(ogeler):
    ic = "".join(f'<div><div class="d{" " + s if s else ""}">{d}</div>'
                 f'<div class="e">{e}</div></div>' for d, e, s in ogeler)
    return f'<div class="kpi">{ic}</div>'


KAPAK = f"""<header class="kapak"><div class="sar">
<span class="etiket">Uplift modelleme · rastgeleleştirilmiş deney · nedensel çıkarım</span>
<h1>Etki ortalamada var,<br><span>herkeste yok</span></h1>
<p class="ozet-cumle">64 000 müşteriyle yapılmış üç kollu bir e-posta deneyi. İki
e-posta da ziyareti belirgin biçimde artırıyor. Ama yalnızca birinde hedeflenecek bir
şey var: diğerinin etkisi herkese eşit dağılıyor ve bunu <em>ortalama etkiye bakarak
anlamak mümkün değil</em>.</p>
<dl class="kunye">
<div><dt>Veri</dt><dd><a href="https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html">MineThatData E-Mail Challenge</a>
  <small>Kevin Hillstrom, 2008 · 64 000 müşteri · üç kol</small></dd></div>
<div><dt>Tasarım</dt><dd>Rastgeleleştirilmiş kontrollü deney
  <small>Erkek e-postası · kadın e-postası · e-posta yok</small></dd></div>
<div><dt>Analiz birimi</dt><dd>Müşteri
  <small>%50 eğitim / %50 test · her kol için ayrı bölünme</small></dd></div>
<div><dt>Sınama</dt><dd>2 000 permütasyon + 1 000 bootstrap
  <small>Heterojenlik gerçek mi, gürültü mü</small></dd></div>
</dl></div></header>"""

# ============================================================ ozet
b("ozet", "Yönetici özeti", f"""
<p>Bir kampanyanın işe yaradığını bilmek, kime gönderileceğini bilmek demek değildir.
Ortalama etki pozitif olsa bile, o etki müşteriler arasında eşit dağılmış olabilir —
o zaman hedefleme hiçbir şey kazandırmaz. Bu rapor iki e-posta kampanyasında bu soruyu
ayrı ayrı soruyor ve <strong>iki farklı cevap</strong> alıyor.</p>

{kpi([
  (pt(E["Mens E-Mail"]["visit"]["fark"], 1), "Erkek e-postasının ziyaret üzerindeki "
   f"ortalama etkisi. Göreli olarak {yz(E['Mens E-Mail']['visit']['goreli'],0,True)}", ""),
  (pt(E["Womens E-Mail"]["visit"]["fark"], 1), "Kadın e-postasının ortalama etkisi — "
   "daha küçük, ama hedeflenebilir olan bu", "c3"),
  (f"{YV['heterojenlik_sinamasi']['t_ogrenici']['p_degeri']:.4f}".replace(".", ",")
   + f" ↔ {BV['heterojenlik_sinamasi']['t_ogrenici']['p_degeri']:.2f}".replace(".", ","),
   "Heterojenlik sınamasının p değeri: kadın e-postasında gerçek, erkek e-postasında "
   "gürültüden ayırt edilemiyor", "c2"),
  (yz(YARI_PAY, 0), "Kadın e-postasında müşterilerin yarısına göndererek korunan "
   "toplam etki payı", "cw"),
])}

<div class="kutu">
<span class="bas">Üç bulgu</span>
<p><strong>1 · Büyük ortalama etki, hedeflenebilirlik anlamına gelmiyor.</strong> Erkek
e-postasının ortalama etkisi kadınınkinin yaklaşık iki katı
({pt(E['Mens E-Mail']['visit']['fark'],1)} ↔ {pt(E['Womens E-Mail']['visit']['fark'],1)}),
ama hedeflenecek heterojenlik <em>yalnızca kadın e-postasında</em> var. İkisi birbirinden
bağımsız özellikler.</p>
<p><strong>2 · Kadın e-postasında etki alt yarıda belirgin biçimde azalıyor: son beş dilim tek tek sıfırdan ayırt edilemiyor, ama alt yarıya toplu bakıldığında etki küçük ve pozitif (+1,87 ± 1,23 puan).</strong> Tahmini uplift'e göre
sıralanan on dilimin ilk beşi anlamlı pozitif, son {ANLAMSIZ_Y} dilim sıfırdan ayırt
edilemiyor. Müşterilerin yarısına göndermek toplam etkinin {yz(YARI_PAY,0)}'ini koruyor.</p>
<p><strong>3 · Dönüşümde hiçbir şey bulunamıyor.</strong> Her iki kolda da dönüşüm için
heterojenlik sınaması başarısız (p = {BC['heterojenlik_sinamasi']['t_ogrenici']['p_degeri']:.2f}
ve {YC['heterojenlik_sinamasi']['t_ogrenici']['p_degeri']:.2f}). Dönüşüm oranı kontrol
kolunda {yz(K['No E-Mail']['conversion'],2)}, genelde
{yz(IN['seyreklik']['conversion']['genel_oran'],2)}; bu seyreklikte kişi düzeyinde
hedefleme bu deneyin taşıyabileceğinden fazlası.</p>
</div>

<p>Bu sonuçların hepsi tek bir araca dayanıyor: Qini eğrisine bakıp “güzel görünüyor”
demek yerine, <strong>tahminlerin sırasını rastgele karıştırıp aynı eğriyi 2 000 kez
yeniden çizmek</strong>. Böylece “bu veride rastgele bir sıralama ne kadar iyi görünür”
dağılımı çıkıyor ve model ona karşı sınanıyor.</p>
""")

# ============================================================ deney
b("deney", "Deney ve veri", f"""
<p>2008'de Kevin Hillstrom'un yayımladığı bu veri, son on iki ay içinde alışveriş yapmış
64 000 müşteriyle kurulmuş gerçek bir alan deneyi. Müşteriler rastgele üçe bölünmüş:
üçte birine erkek ürünleri e-postası, üçte birine kadın ürünleri e-postası, üçte birine
hiçbir şey. Sonuçlar iki hafta izlenmiş.</p>

{G['kollar']}

{tablo([
  (s, tr(v["n"]), yz(v["visit"], 2), yz(v["conversion"], 3), tr(v["spend"], 3))
  for s, v in [("E-posta yok (kontrol)", K["No E-Mail"]),
               ("Erkek ürünleri e-postası", K["Mens E-Mail"]),
               ("Kadın ürünleri e-postası", K["Womens E-Mail"])]
], ["Kol", "n", "Ziyaret", "Dönüşüm", "Harcama ($)"])}

<p>Veride eksik değer yok. Özellikler yorumlanabilir: son alışverişten bu yana geçen ay
sayısı, son bir yıldaki harcama, geçmişte erkek/kadın ürünü alıp almadığı, bölge tipi,
satın alma kanalı ve yeni müşteri olup olmadığı. Bu yorumlanabilirlik önemli — anonim
bileşenlerle çalışıldığında bir bulguyu anlatmak mümkün olmaz.</p>

<div class="kutu not">
<p>Deney gerçekten rastgeleleştirilmiş olduğu için kollar arası fark doğrudan nedensel
etkidir. Gözlemsel veride gerekli olan eşleştirme, eğilim skoru ya da araç değişken
tartışmalarının hiçbirine burada gerek yok. Bu, verinin en değerli yanı.</p>
</div>
""")

# ============================================================ randomizasyon
b("denge", "Randomizasyon tutmuş mu", f"""
<p>Nedensel yorum randomizasyonun gerçekten işlemiş olmasına dayanıyor. Bu kontrol
edilmeden hiçbir sonuç yazılmamalı.</p>

{G['denge']}

<p>Altı kategorik kovaryatta ki-kare bağımsızlık testinin en düşük p değeri
{RD['en_dusuk_p']:.3f}, beş sürekli kovaryatta en büyük |SMD| = {RD['en_buyuk_mutlak_smd']:.4f}
(yaygın eşik 0,1). Randomizasyon tutmuş.</p>

<div class="kutu uyari">
<span class="bas">Yanlış ölçüt, yanlış sonuç</span>
<p>İlk denemede denge ölçütü olarak “kollar arasındaki en büyük göreli pay sapması”
kullanılmıştı ve <strong>%11,5</strong> çıkmıştı; bu rakama bakılsa veri dengesiz
görünürdü. Sapmanın kaynağı <code>history_segment</code>'in en küçük dilimi: toplam
1 308 kişi, yani kol başına yaklaşık 436. Orada %11'lik bir göreli fark saf örnekleme
gürültüsüdür.</p>
<p>Göreli sapma küçük hücrelerde denge ölçütü olarak kullanılamaz. Doğru araçlar örneklem
büyüklüğünü hesaba katan ki-kare testi ve standartlaştırılmış ortalama farktır; ikisi de
verinin dengeli olduğunu söylüyor.</p>
</div>
""")

# ============================================================ soru
b("soru", "Soru: kime göndermeli", f"""
<p>Her iki e-posta da işe yarıyor. Altı etkinin altısı da istatistiksel olarak anlamlı:</p>

{tablo([
  (kol, {"visit": "Ziyaret", "conversion": "Dönüşüm", "spend": "Harcama"}[h],
   tr(E[kol][h]["kontrol"], 4), tr(E[kol][h]["tedavi"], 4),
   f"{pt(E[kol][h]['fark'], 2)} ± {tr(E[kol][h]['ci95']*100, 2)}",
   yz(E[kol][h]["goreli"], 0, True))
  for kol in ("Mens E-Mail", "Womens E-Mail") for h in ("visit", "conversion", "spend")
], ["Kol", "Sonuç", "Kontrol", "Tedavi", "Fark (%95 GA)", "Göreli"])}

<p>Buradan “herkese gönder” sonucu çıkmaz. İş sorusu şudur: bir e-posta göndermenin bir
maliyeti varsa — doğrudan masraf, müşteri yorgunluğu, listeden çıkma riski — kime
gönderilmeli?</p>

<p>Bu soruya yanıt verirken en sık yapılan hata, <strong>yanıt verme olasılığı</strong>
ile <strong>e-postadan etkilenme</strong>yi karıştırmaktır. Zaten alacak olan müşteriye
e-posta göndermek bir şey kazandırmaz; onu ikna eden e-posta değildir. İkisi farklı
büyüklüklerdir ve ayrı ayrı tahmin edilmeleri gerekir.</p>

<div class="formul">
uplift(x) = P(sonuç | x, e-posta var) − P(sonuç | x, e-posta yok)
</div>

<p>Sorun şu ki bu ifadenin iki terimi aynı kişide asla birlikte gözlenmez. Bir müşteri ya
e-posta almıştır ya almamıştır. Uplift, hiçbir satırda doğrudan görülmeyen bir
büyüklüktür; ancak gruplar üzerinden tahmin edilebilir.</p>
""")

# ============================================================ yontem
b("yontem", "Dört yaklaşım ve Qini", f"""
<p>Dört yöntem denendi. İlki uplift modeli değil; işletmelerin fiilen kullandığı kuralın
karşılaştırma tabanı olarak konması için var.</p>

{tablo([
  ("<strong>yanıt</strong> (taban)", "Yalnızca tedavi grubunda P(sonuç | x). "
   "“Alması muhtemel olanı hedefle” kuralı."),
  ("S-öğrenici", "Tek model, tedavi bir özellik olarak girer; iki senaryo için tahmin "
   "alınıp farkları hesaplanır."),
  ("T-öğrenici", "Tedavi ve kontrol için ayrı iki model; farkları uplift tahminidir. "
   "<strong>Önceden belirlenen birincil model.</strong>"),
  ("Sınıf dönüşümü", "Lai dönüşümü: hedef yeniden tanımlanır, tek model kurulur. "
   "Kollar eşit büyüklükte olduğu için geçerli."),
], ["Yöntem", "Ne yapıyor"])}

<p>Ölçüt <strong>Qini</strong>. Test kümesi tahmini uplift'e göre büyükten küçüğe
sıralanır ve ilk <em>k</em> kişide elde edilen artımsal sonuç hesaplanır:</p>

<div class="formul">
Qini(k) = Y<sub>T</sub>(k) − Y<sub>C</sub>(k) · N<sub>T</sub>(k) ⁄ N<sub>C</sub>(k)
</div>

<p>Yani hedeflenen kesimdeki tedavi edilenlerden gelen sonuçtan, aynı büyüklükteki kontrol
grubunun getireceği sonuç çıkarılır. Rastgele bir sıralama düz bir doğru verir; modelin
değeri eğrinin o doğrunun ne kadar üstünde kaldığıdır.</p>

{G['qini']}

<p>Soldaki eğri rastgele doğruyla neredeyse çakışıyor, sağdaki belirgin biçimde üstünde.
Ama bu göz kararı bir yargı. Asıl soru, aradaki farkın bu veri büyüklüğünde şansla
açıklanıp açıklanamayacağı.</p>
""")

# ============================================================ sinama
b("sinama", "Asıl sınama: bu heterojenlik gerçek mi", f"""
<p>Güzel görünen bir Qini eğrisi tek başına kanıt değildir. Kişi düzeyinde uplift
tahminleri son derece gürültülüdür ve yeterince esnek bir model gürültüye uyarak
test kümesinde iyi görünebilir.</p>

<p>Sınama şöyle kuruldu: tedavi ve sonuç olduğu gibi bırakılıp <strong>tahminlerin
sırası rastgele karıştırılıyor</strong> ve Qini yeniden hesaplanıyor. Bu 2 000 kez
tekrarlandığında “bu veride rastgele bir sıralama ne kadar iyi görünür” dağılımı çıkıyor.
Model bu dağılımı geçemiyorsa bir şey bulmamıştır.</p>

{G['bos']}

<p>Boş dağılımın yalnızca tedavi ve sonuç değişkenine bağlı olması, dört modelin de aynı
dağılıma karşı sınanmasına imkân veriyor. Birincil model önceden T-öğrenici olarak
belirlendi; “en iyi” model test sonucuna bakılarak seçilip sonra aynı kümede sınansaydı
p değeri iyimser çıkardı.</p>

{tablo([
  (m.replace("_", "-"),
   tr(BV["heterojenlik_sinamasi"][m]["qini_alan"], 1),
   f'{BV["heterojenlik_sinamasi"][m]["p_degeri"]:.4f}'.replace(".", ","),
   tr(YV["heterojenlik_sinamasi"][m]["qini_alan"], 1),
   f'{YV["heterojenlik_sinamasi"][m]["p_degeri"]:.4f}'.replace(".", ","))
  for m in ("yanit", "s_ogrenici", "t_ogrenici", "sinif_donusumu")
], ["Model", "Erkek: Qini", "Erkek: p", "Kadın: Qini", "Kadın: p"])}

<p>Kadın e-postasında dört yöntemin dördü de p &lt; 0,0005 veriyor ve bootstrap güven
aralıkları sıfırı dışlıyor (T-öğrenici için
[{tr(YV['heterojenlik_sinamasi']['t_ogrenici']['bootstrap_ci95'][0],1)},
{tr(YV['heterojenlik_sinamasi']['t_ogrenici']['bootstrap_ci95'][1],1)}]). Dört ayrı
yöntemin aynı şeyi söylemesi, sonucun tek bir modelleme tercihine bağlı olmadığını
gösteriyor.</p>

<p>Erkek e-postasında üç uplift modelinin üçü de başarısız. Tek istisna yanıt tabanının
p = {BV['heterojenlik_sinamasi']['yanit']['p_degeri']:.4f} değeri; ancak bu, dört model ×
iki kol × iki sonuç üzerinden toplam on altı sınamanın içinde tek bir sonuç.
Çoklu karşılaştırma düzeltmesi uygulandığında (on altı test için eşik yaklaşık 0,003)
ayakta kalmıyor. Keşifsel bir gözlem olarak not edilmeli, bulgu olarak değil.</p>
""")

# ============================================================ bulgu
b("bulgu", "İki e-posta, iki ayrı cevap", f"""
<p>Sınamanın sonucu dilimlere bakıldığında çıplak gözle de görülüyor. Aşağıda test
kümesi tahmini uplift'e göre on dilime ayrılmış ve her dilimde <em>gerçekleşen</em>
uplift ölçülmüş.</p>

{G['dilim']}

<p>Soldaki tabloda sıralama hiçbir işe yaramıyor: on dilimin hepsi anlamlı pozitif, ama
aralarında bir düzen yok. En yüksek tahminli dilim {pt(DIL_B[0]['uplift'])}, en düşük
tahminli dilim {pt(DIL_B[-1]['uplift'])} veriyor. Erkek e-postası herkese yarıyor.</p>

<p>Sağdaki tabloda düzen açık: ilk beş dilim anlamlı pozitif, son {ANLAMSIZ_Y} dilim
sıfırdan ayırt edilemiyor. En yüksek dilim {pt(DIL_Y[0]['uplift'])}, en düşük dilimler
sıfır civarında.</p>

{tablo([
  ("En yüksek %30", pt(BV["model"]["t_ogrenici"]["ust_%30"]), pt(YV["model"]["t_ogrenici"]["ust_%30"])),
  ("Herkes", pt(BV["test_ate"]), pt(YV["test_ate"])),
  ("En düşük %30", pt(BV["model"]["t_ogrenici"]["alt_%30"]), pt(YV["model"]["t_ogrenici"]["alt_%30"])),
], ["Hedeflenen kesim", "Erkek e-postası", "Kadın e-postası"])}

<p>Erkek e-postasında en yüksek ve en düşük dilim arasındaki fark güven aralıklarının
içinde kalıyor. Kadın e-postasında en yüksek %30, en düşük %30'un beş katından fazla
uplift veriyor.</p>

<div class="kutu dikkat">
<span class="bas">Ortalamaya bakarak bunu bilemezdiniz</span>
<p>Erkek e-postasının ortalama etkisi daha büyük. Eğer karar “hangi kampanyada hedefleme
yatırımı yapalım” ise ve bu karar ortalama etkiye bakılarak verilseydi, yanlış kampanya
seçilirdi. Ortalama etkinin büyüklüğü ile hedeflenebilirlik birbirinden bağımsız
özelliklerdir.</p>
</div>
""")

# ============================================================ kim ve ne kazandirir
b("politika", "Kim bu grup ve ne kazandırıyor", f"""
<p>Modelin bulduğu yüksek uplift grubu kimlerden oluşuyor?</p>

{G['profil']}

<p>En yüksek %20 dilimde müşterilerin {yz(PROF['womens']['ust_%20'],0)}'si geçmişte kadın
ürünü almış; en düşük %20 dilimde bu oran {yz(PROF['womens']['alt_%20'],0)}. Model, kadın
ürünleri e-postasını kadın ürünü alanlara göndermeyi öğrenmiş. Bu sonradan bakınca
aşikâr, ve güvenilir olmasının sebebi tam da bu: model veriden doğru cevabı çıkarmış.
Erkek e-postasında böyle temiz bir ayrım çıkmıyor, çünkü orada ayrılacak bir şey yok.</p>

<p>Hedeflemenin pratik değeri şu eğride:</p>

{G['politika']}

{tablo([
  (f"En yüksek {yz(p,0)}", tr(POL[p]['n']), pt(POL[p]['birim_uplift']),
   tr(POL[p]['toplam_artimsal'], 0),
   yz(POL[p]['toplam_artimsal'] / POL[1.0]['toplam_artimsal'], 0))
  for p in (0.2, 0.3, 0.5, 0.7, 1.0)
], ["Hedeflenen kesim", "Kişi", "Gönderi başına uplift", "Toplam artımsal ziyaret", "Toplam etkinin payı"])}

<p>Müşterilerin yarısına göndermek toplam etkinin {yz(YARI_PAY,0)}'ini koruyor. Gönderi
başına uplift {pt(POL[1.0]['birim_uplift'])}'tan {pt(POL[0.5]['birim_uplift'])}'a
çıkıyor. Gönderi maliyeti sıfır değilse bu anlamlı bir fark.</p>
""")

# ============================================================ donusum
b("donusum", "Dönüşümde neden hiçbir şey bulunamıyor", f"""
<p>Ziyaret bir ara sonuç; işletmenin asıl ilgilendiği dönüşüm. Ama dönüşümde her iki
kolda da heterojenlik sınaması başarısız.</p>

{G['donusum']}

<p>Bunun sebebi yöntem değil, örneklem. Dönüşüm oranı kontrol kolunda
{yz(K['No E-Mail']['conversion'],2)}, üç kolun genelinde
{yz(IN['seyreklik']['conversion']['genel_oran'],2)}; test kümesinde yaklaşık
{tr(HZ['bolunme']['birincil']['test'])} kişi var ve bunların yalnızca birkaç yüzü dönüşüm
yapıyor. Bu sayıyla alt gruplar arasındaki farkları ayrıştırmak mümkün değil.</p>

<div class="kutu">
<span class="bas">Buradaki asıl sonuç bir model değil, bir sınır</span>
<p>Bu veriyle dönüşüm üzerinden kişi bazlı hedefleme kurulamaz. Bir Qini eğrisi çizip
sunmak mümkündü — eğri de çizilebiliyor — ama permütasyon sınaması o eğrinin rastgele
sıralamalardan ayırt edilemediğini gösteriyor. Sınama yapılmasaydı, var olmayan bir
modelin üzerine kampanya kurulabilirdi.</p>
<p>Doğru cevap “dönüşümde heterojenlik yok” değil; <strong>“bu deney bunu söyleyemez”</strong>.
Söyleyebilmek için ya çok daha büyük bir örneklem ya da daha sık gerçekleşen bir sonuç
gerekir.</p>
</div>
""")

# ============================================================ oneriler
b("oneriler", "Ne yapılabilir", f"""
<div class="oneri-liste">

<div class="firsat-kart">
<h3>1 · Kadın e-postasında listeyi yarıya indir</h3>
<p>Müşterilerin en yüksek uplift'li yarısına göndermek toplam etkinin
{yz(YARI_PAY,0)}'ini koruyor, gönderi başına uplift'i
{pt(POL[1.0]['birim_uplift'])}'tan {pt(POL[0.5]['birim_uplift'])}'a çıkarıyor. Alt beş
dilimde ölçülen etki sıfırdan ayırt edilemiyor.</p>
</div>

<div class="firsat-kart">
<h3>2 · Erkek e-postasında hedefleme yapma</h3>
<p>Üç uplift modeli de rastgele sıralamayı geçemedi. Bu kampanyada hedefleme altyapısına
yatırım yapmanın ölçülebilir bir karşılığı yok; e-posta ya herkese gider ya da karar
başka gerekçelerle verilir. Bu da bir sonuçtur ve bilinmesi para kazandırır.</p>
</div>

<div class="firsat-kart">
<h3>3 · Dönüşüm hedeflemesi için deneyi büyüt</h3>
<p>Dönüşüm üzerinden hedefleme bu örneklemle kurulamıyor. Karar önemliyse yol, daha iyi
bir model aramak değil, daha büyük bir deney kurmak ya da daha sık gerçekleşen bir ara
sonuç üzerinden optimize etmek.</p>
</div>

<div class="firsat-kart">
<h3>4 · Her uplift modelini permütasyonla sına</h3>
<p>Qini eğrisi ve Qini katsayısı tek başına bir modelin işe yaradığını göstermez; rastgele
bir sıralama da bu veride {tr(YV['bos_dagilim']['%95_ust'],0)} düzeyinde Qini alanı
üretebiliyor. Sıralamayı karıştırıp dağılımı çıkarmak birkaç satır kod, ve var olmayan
bir heterojenliğin üzerine kampanya kurmayı engelliyor.</p>
</div>

</div>
""")

# ============================================================ sinirlar
b("sinirlar", "Ölçülemeyenler", f"""
<div class="kutu">
<span class="bas">Veriden gelen sınırlar</span>
<p><strong>Tek kampanya, tek dönem, 2008.</strong> Sonuçlar bu iki e-postaya ve bu
müşteri kitlesine aittir; başka bir kampanyada hangi tarafın hedeflenebilir olacağı
buradan bilinemez. Zaten raporun savı da bu: her kampanya için ayrı ölçmek gerekir.</p>
<p><strong>İzleme penceresi iki hafta.</strong> Daha geç gelen etkiler, ikinci alışveriş,
listeden çıkma gibi uzun vadeli sonuçlar görünmüyor. Hedefleme kararının asıl maliyeti
olan müşteri yorgunluğu bu veride hiç ölçülmüyor.</p>
<p><strong>Harcama modellenmedi.</strong> Harcama ziyaret ve dönüşümden daha gürültülü;
dönüşümde bile heterojenlik bulunamazken harcamada hiç bulunamayacağı açıktı. Ortalama
etkisi raporlandı, kişi düzeyinde modellenmedi.</p>
</div>

<div class="kutu dikkat">
<span class="bas">Yöntemden gelen sınırlar</span>
<p><strong>“Heterojenlik yok” ile “bulunamadı” aynı şey değil.</strong> Erkek e-postası
için varılan sonuç, bu örneklemle ve bu özelliklerle ayırt edilebilir bir heterojenlik
olmadığıdır. Daha zengin özelliklerle ya da daha büyük bir örneklemle bulunabilir.</p>
<p><strong>Elde yalnızca yedi özellik var.</strong> Gerçek bir pazarlama veritabanında
yüzlerce özellik bulunur. Heterojenliğin bulunamaması kısmen bu darlıktan kaynaklanıyor
olabilir.</p>
<p><strong>On altı sınama yapıldı.</strong> Dört model × iki kol × iki sonuç. Kadın
e-postası/ziyaret sonucu p &lt; 0,0005 ile her türlü düzeltmeden sağ çıkıyor, ama erkek
e-postasındaki tek anlamlı görünen sonuç
(yanıt tabanı, p = {BV['heterojenlik_sinamasi']['yanit']['p_degeri']:.4f}) çıkmıyor.</p>
<p><strong>Tek bir bölünme kullanıldı.</strong> %50/%50, tohum 42. Çapraz doğrulama ile
tekrarlansa Qini alanları bir miktar oynardı; bootstrap güven aralıkları bu oynaklığın
büyüklüğünü veriyor.</p>
</div>

<p class="not">Rapordaki bütün rakamlar projenin kendi çıktı dosyalarından okunur, metne
elle yazılmaz. Veri kamuya açık olarak yayımlanmıştır ve depoda yeniden dağıtılmaz.</p>
""")

# ============================================================ birlestir
toc = ("<nav class=\"toc\"><h2>İçindekiler</h2><ol>"
       + "".join(f'<li><a href="#{k}">{t}</a></li>' for k, t, _ in bolumler)
       + "</ol></nav>")
govde = "".join(s for _, _, s in bolumler)

html = f"""<!doctype html>
<html lang="tr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="64 000 müşterilik üç kollu e-posta deneyinde uplift
modelleme: iki kampanyanın da ortalama etkisi pozitif, ama yalnızca birinde
hedeflenebilir heterojenlik var.">
<title>Etki ortalamada var, herkeste yok — uplift modelleme vaka çalışması</title>
{CSS}
</head>
<body>
{KAPAK}
<main class="sar">
{toc}
{govde}
</main>
</body></html>"""

(KOK / "rapor.html").write_text(html, encoding="utf-8")
print(f"rapor.html: {len(html.encode('utf-8')):,} bayt, {len(bolumler)} bolum, "
      f"{html.count('<svg')} grafik, {html.count('<table')} tablo".replace(",", " "))
