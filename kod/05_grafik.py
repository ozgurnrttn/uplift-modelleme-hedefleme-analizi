# -*- coding: utf-8 -*-
"""Cevrimdisi calisan gomulu SVG grafikler.  python -P kod/05_grafik.py"""
import json, pathlib

import numpy as np

OUT = pathlib.Path(__file__).resolve().parent.parent / "cikti"
IN = json.load(open(OUT / "inceleme.json", encoding="utf-8"))
HZ = json.load(open(OUT / "hazirlik.json", encoding="utf-8"))
UP = json.load(open(OUT / "uplift.json", encoding="utf-8"))
KR = json.load(open(OUT / "kirilim.json", encoding="utf-8"))

AC = "var(--ch-a,#8b5cf6)"; AC2 = "var(--ch-b,#22d3ee)"; AC3 = "var(--ch-c,#f472b6)"
WARN = "var(--ch-w,#fbbf24)"; YES = "var(--ch-g,#34d399)"; GRID = "var(--ch-grid,#2a2738)"
TXT = "var(--ch-tx,#b2bed6)"; TXT2 = "var(--ch-tx2,#8793ad)"; NOTR = "#4b5878"
W = 730


def svg(w, h, ic, aria):
    return (f'<svg class="grafik" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="{aria}" '
            f'xmlns="http://www.w3.org/2000/svg" font-family="Inter, system-ui, sans-serif">{ic}</svg>')


def yazi(x, y, t, boy=10, renk=None, hiza="start", kalin=False):
    a = ' font-weight="600"' if kalin else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{boy}" fill="{renk or TXT2}" '
            f'text-anchor="{hiza}"{a}>{t}</text>')


def izgara(x0, x1, y0, y1, n, enb, enk=0, bicim="{:.0f}", birim=""):
    p = []
    for i in range(n + 1):
        v = enk + (enb - enk) * i / n
        y = y1 - (y1 - y0) * i / n
        p.append(f'<line x1="{x0}" y1="{y:.1f}" x2="{x1}" y2="{y:.1f}" stroke="{GRID}" stroke-width="1"/>')
        p.append(yazi(x0 - 6, y + 3.2, bicim.format(v).replace(".", ",") + birim, 9, TXT2, "end"))
    return "".join(p)


def kutu(x, y, w, h, renk, rx=3, op=None):
    o = f' opacity="{op}"' if op is not None else ""
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(w,0.1):.1f}" '
            f'height="{max(h,0.1):.1f}" rx="{rx}" fill="{renk}"{o}/>')


def cizgi(pts, renk, kal=2, kesik=None):
    d = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    k = f' stroke-dasharray="{kesik}"' if kesik else ""
    return (f'<polyline points="{d}" fill="none" stroke="{renk}" stroke-width="{kal}" '
            f'stroke-linejoin="round" stroke-linecap="round"{k}/>')


def hata_cubugu(x, y_alt, y_ust, renk, g=3.5):
    return (f'<line x1="{x:.1f}" y1="{y_alt:.1f}" x2="{x:.1f}" y2="{y_ust:.1f}" '
            f'stroke="{renk}" stroke-width="1.5"/>'
            f'<line x1="{x-g:.1f}" y1="{y_alt:.1f}" x2="{x+g:.1f}" y2="{y_alt:.1f}" stroke="{renk}" stroke-width="1.5"/>'
            f'<line x1="{x-g:.1f}" y1="{y_ust:.1f}" x2="{x+g:.1f}" y2="{y_ust:.1f}" stroke="{renk}" stroke-width="1.5"/>')


def lejant(ogeler, x, y, bosluk=150):
    return "".join(kutu(x + i * bosluk, y - 9, 11, 11, r, 2.5)
                   + yazi(x + i * bosluk + 16, y, a, 10, TXT)
                   for i, (a, r) in enumerate(ogeler))


G = {}
E = IN["ortalama_etki"]
BIR = UP["karsilastirma"]["birincil"]
YIN = UP["karsilastirma"]["yineleme"]


# ======================================================== 1) uc kol
def g_kollar():
    k = IN["kollar"]
    hedefler = [("visit", "Ziyaret", 1, "%{:.1f}"), ("conversion", "Dönüşüm", 1, "%{:.2f}"),
                ("spend", "Harcama ($)", 0, "{:.2f}")]
    p = []
    gx = [52, 280, 508]
    for gi, (h, ad, yuz, bic) in enumerate(hedefler):
        x0 = gx[gi]; x1 = x0 + 180; y0, y1 = 48, 212
        deg = [(s, k[s][h]) for s in ["No E-Mail", "Mens E-Mail", "Womens E-Mail"]]
        enb = max(v for _, v in deg) * 1.3
        p.append(yazi(x0, 32, ad, 11, TXT, "start", True))
        bw = (x1 - x0) / 3
        for i, (s, v) in enumerate(deg):
            hh = (y1 - y0) * v / enb
            renk = NOTR if s == "No E-Mail" else (AC if "Mens" in s else AC3)
            p.append(kutu(x0 + i * bw + bw * .16, y1 - hh, bw * .68, hh, renk, 3))
            et = bic.format(v * 100 if yuz else v).replace(".", ",")
            p.append(yazi(x0 + i * bw + bw / 2, y1 - hh - 6, et, 9.5, renk, "middle", True))
            p.append(yazi(x0 + i * bw + bw / 2, y1 + 14,
                          ["Yok", "Erkek", "Kadın"][i], 9, TXT2, "middle"))
        p.append(f'<line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="{GRID}" stroke-width="1"/>')
    p.append(lejant([("e-posta yok (kontrol)", NOTR), ("erkek ürünleri e-postası", AC),
                     ("kadın ürünleri e-postası", AC3)], 52, 252, 225))
    p.append(yazi(52, 276, "Üç kol da 21 300 civarında müşteri. Altı etkinin altısı da "
                           "istatistiksel olarak anlamlı.", 9.5, TXT2))
    return svg(W, 290, "".join(p), "Üç deney kolunda ziyaret, dönüşüm ve harcama")


# ======================================================== 2) randomizasyon
def g_denge():
    d = IN["randomizasyon_denetimi"]
    p = [yazi(52, 26, "Randomizasyon denetimi", 11, TXT, "start", True),
         yazi(52, 46, "Sürekli kovaryatlar — standartlaştırılmış ortalama fark (SMD)", 10, TXT)]
    x0, orta, bw = 190, 420, 200
    y = 66
    p.append(f'<line x1="{orta}" y1="{y-6}" x2="{orta}" y2="{y+5*22}" stroke="{TXT2}" stroke-width="1"/>')
    for esik, lab in ((0.1, "0,1"), (-0.1, "−0,1")):
        x = orta + bw * esik
        p.append(f'<line x1="{x:.1f}" y1="{y-6}" x2="{x:.1f}" y2="{y+5*22}" '
                 f'stroke="{WARN}" stroke-width="1" stroke-dasharray="3,3"/>')
        p.append(yazi(x, y - 10, f"eşik {lab}", 8.5, WARN, "middle"))
    for i, (c, v) in enumerate(d["smd"]["Mens E-Mail"].items()):
        yy = y + i * 22
        p.append(yazi(x0 - 10, yy + 4, c, 10, TXT, "end"))
        for kol, renk, dy in (("Mens E-Mail", AC, -3), ("Womens E-Mail", AC3, 3)):
            s = d["smd"][kol][c]["smd"]
            p.append(f'<circle cx="{orta + bw*s:.1f}" cy="{yy+dy:.1f}" r="3.2" fill="{renk}"/>')
    y2 = y + 5 * 22 + 26
    p.append(yazi(52, y2, "Kategorik kovaryatlar — ki-kare bağımsızlık testi", 10, TXT))
    y2 += 20
    for i, (c, v) in enumerate(d["ki_kare"].items()):
        xx = 60 + (i % 3) * 225
        yy = y2 + (i // 3) * 22
        p.append(yazi(xx, yy, f"{c}", 9.5, TXT2))
        p.append(yazi(xx + 150, yy, f"p = {v['p']:.3f}".replace(".", ","), 9.5,
                      YES if v["dengeli"] else WARN, "start", True))
    y3 = y2 + 2 * 22 + 16
    p.append(lejant([("erkek kolu", AC), ("kadın kolu", AC3)], 60, y3, 120))
    p.append(yazi(52, y3 + 22,
                  f"En büyük |SMD| = {d['en_buyuk_mutlak_smd']:.4f}".replace(".", ",")
                  + f", en düşük p = {d['en_dusuk_p']:.3f}".replace(".", ",")
                  + ". Randomizasyon tutmuş.", 9.5, TXT2))
    return svg(W, y3 + 38, "".join(p), "Randomizasyon denge denetimi")


# ======================================================== 3) dilim uplift (ANA GRAFIK)
def g_dilim():
    p = []
    y0, y1 = 48, 228
    enb, enk = 0.135, -0.025
    for gi, (ad, blok, renk, bas) in enumerate(
            (("birincil", KR["birincil"], AC, "Erkek ürünleri e-postası"),
             ("yineleme", KR["yineleme"], AC3, "Kadın ürünleri e-postası"))):
        x0 = 52 + gi * 345; x1 = x0 + 290
        d = blok["hedef"]["visit"]["dilimler"]
        p.append(yazi(x0, 30, bas, 11, renk, "start", True))
        if gi == 0:
            p.append(izgara(x0, x1, y0, y1, 4, enb * 100, enk * 100, "{:.0f}", "%"))
        else:
            for i in range(5):
                yy = y1 - (y1 - y0) * i / 4
                p.append(f'<line x1="{x0}" y1="{yy:.1f}" x2="{x1}" y2="{yy:.1f}" stroke="{GRID}" stroke-width="1"/>')
        ysifir = y1 - (y1 - y0) * (0 - enk) / (enb - enk)
        p.append(f'<line x1="{x0}" y1="{ysifir:.1f}" x2="{x1}" y2="{ysifir:.1f}" stroke="{TXT2}" stroke-width="1.2"/>')
        bw = (x1 - x0) / len(d)
        for i, r in enumerate(d):
            v = r["uplift"]
            anl = abs(v) > r["ci95"]
            yv = y1 - (y1 - y0) * (v - enk) / (enb - enk)
            cx = x0 + i * bw + bw / 2
            p.append(kutu(x0 + i * bw + bw * .22, min(yv, ysifir), bw * .56,
                          abs(ysifir - yv), renk if anl else NOTR, 2,
                          None if anl else 0.55))
            ya = y1 - (y1 - y0) * (v - r["ci95"] - enk) / (enb - enk)
            yu = y1 - (y1 - y0) * (v + r["ci95"] - enk) / (enb - enk)
            p.append(hata_cubugu(cx, ya, yu, TXT2, 2.8))
            if i in (0, 9):
                p.append(yazi(cx, y1 + 14, str(i + 1), 9, TXT2, "middle"))
        p.append(yazi(x0, y1 + 30, "en yüksek tahmini uplift →  ←  en düşük", 9, TXT2))
    p.append(yazi(52, y1 + 54,
                  "Dikey çubuklar %95 güven aralığı. Soluk çubuklar sıfırdan ayırt edilemiyor.",
                  9.5, TXT2))
    p.append(yazi(52, y1 + 70,
                  "Erkek e-postasında dilimler düz: hedeflenecek bir şey yok. Kadın "
                  "e-postasında etki alt dilimlerde belirgin zayıflıyor.", 9.5, TXT))
    return svg(W, y1 + 84, "".join(p), "Tahmini uplift dilimlerinde gerçekleşen uplift")


# ======================================================== 4) qini egrileri
def g_qini():
    p = []
    y0, y1 = 44, 216
    for gi, (blok, renk, bas) in enumerate(
            ((BIR, AC, "Erkek ürünleri e-postası"), (YIN, AC3, "Kadın ürünleri e-postası"))):
        x0 = 56 + gi * 345; x1 = x0 + 280
        e = blok["hedef"]["visit"]["model"]["t_ogrenici"]["egri"]
        enb = max(max(r["qini"] for r in e), max(r["rastgele"] for r in e)) * 1.15
        enk = min(0, min(r["qini"] for r in e) * 1.15)
        p.append(yazi(x0, 28, bas, 11, renk, "start", True))
        if gi == 0:
            p.append(izgara(x0, x1, y0, y1, 4, enb, enk, "{:.0f}"))
        else:
            for i in range(5):
                yy = y1 - (y1 - y0) * i / 4
                p.append(f'<line x1="{x0}" y1="{yy:.1f}" x2="{x1}" y2="{yy:.1f}" stroke="{GRID}" stroke-width="1"/>')
        def yy(v): return y1 - (y1 - y0) * (v - enk) / (enb - enk)
        pts_m = [(x0 + (x1 - x0) * r["pay"], yy(r["qini"])) for r in e]
        pts_r = [(x0 + (x1 - x0) * r["pay"], yy(r["rastgele"])) for r in e]
        p.append(cizgi(pts_r, NOTR, 1.6, "5,4"))
        p.append(cizgi(pts_m, renk, 2.4))
        for i in (0, 1):
            p.append(yazi(x0 + (x1 - x0) * i, y1 + 14, f"%{i*100:.0f}", 9, TXT2, "middle"))
        p.append(yazi(x0 + (x1 - x0) / 2, y1 + 28, "hedeflenen pay", 9, TXT2, "middle"))
        a = blok["hedef"]["visit"]["heterojenlik_sinamasi"]["t_ogrenici"]
        p.append(yazi(x0, y1 + 46, f"Qini alanı {a['qini_alan']:.1f}".replace(".", ",")
                      + f"  ·  p = {a['p_degeri']:.4f}".replace(".", ","), 9.5,
                      renk if a["anlamli"] else TXT2, "start", True))
    p.append(lejant([("model sıralaması", AC), ("rastgele sıralama", NOTR)], 56, y1 + 68, 160))
    p.append(yazi(56, y1 + 90,
                  "Eğri rastgele doğrunun ne kadar üstündeyse sıralama o kadar değerli. "
                  "Solda ikisi çakışıyor.", 9.5, TXT2))
    return svg(W, y1 + 104, "".join(p), "Qini eğrileri: model sıralaması ve rastgele sıralama")


# ======================================================== 5) bos dagilim (SINAMA)
def g_bos():
    p = []
    y0, y1 = 50, 206
    for gi, (blok, renk, bas) in enumerate(
            ((BIR, AC, "Erkek ürünleri e-postası"), (YIN, AC3, "Kadın ürünleri e-postası"))):
        x0 = 56 + gi * 345; x1 = x0 + 285
        h = blok["hedef"]["visit"]
        q = h["bos_dagilim"]["yuzdelikler"]
        gozl = h["heterojenlik_sinamasi"]["t_ogrenici"]["qini_alan"]
        enk, enb = min(q[0], gozl) - 12, max(q[-1], gozl) + 12
        p.append(yazi(x0, 30, bas, 11, renk, "start", True))
        # bos dagilim yuzdeliklerinden kaba histogram
        kenar = np.linspace(enk, enb, 26)
        sayim = np.histogram(np.interp(np.linspace(0, 1, 400),
                                       np.linspace(0, 1, len(q)), q), bins=kenar)[0]
        ensay = max(sayim.max(), 1)
        bw = (x1 - x0) / (len(kenar) - 1)
        for i, c in enumerate(sayim):
            hh = (y1 - y0) * c / ensay
            p.append(kutu(x0 + i * bw, y1 - hh, bw * .9, hh, NOTR, 1.5, 0.8))
        def xx(v): return x0 + (x1 - x0) * (v - enk) / (enb - enk)
        x95 = xx(h["bos_dagilim"]["%95_ust"])
        p.append(f'<line x1="{x95:.1f}" y1="{y0-8}" x2="{x95:.1f}" y2="{y1}" '
                 f'stroke="{WARN}" stroke-width="1.4" stroke-dasharray="4,3"/>')
        p.append(yazi(x95, y0 - 12, "%95", 9, WARN, "middle", True))
        xg = xx(gozl)
        p.append(f'<line x1="{xg:.1f}" y1="{y0-8}" x2="{xg:.1f}" y2="{y1}" '
                 f'stroke="{renk}" stroke-width="2.4"/>')
        p.append(yazi(xg, y1 + 16, "model", 9.5, renk, "middle", True))
        p.append(yazi(xg, y1 + 29, f"{gozl:.1f}".replace(".", ","), 9, renk, "middle"))
        p.append(f'<line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="{GRID}" stroke-width="1"/>')
        a = h["heterojenlik_sinamasi"]["t_ogrenici"]
        p.append(yazi(x0, y1 + 50,
                      ("Model dağılımın İÇİNDE: bulduğu" if not a["anlamli"]
                       else "Model dağılımın DIŞINDA: bulduğu"), 9.5, TXT))
        p.append(yazi(x0, y1 + 64,
                      ("heterojenlik gürültüden ayırt edilemiyor." if not a["anlamli"]
                       else "heterojenlik gerçek."), 9.5,
                      TXT2 if not a["anlamli"] else renk, "start", a["anlamli"]))
    p.append(yazi(56, y1 + 88,
                  "Gri dağılım: tahminlerin sırası 2 000 kez rastgele karıştırıldığında "
                  "Qini alanının aldığı değerler.", 9.5, TXT2))
    p.append(yazi(56, y1 + 103,
                  "Yani “bu veride rastgele bir sıralama ne kadar iyi görünür”. "
                  "Model bunu geçemiyorsa bir şey bulmamıştır.", 9.5, TXT2))
    return svg(W, y1 + 117, "".join(p), "Permütasyon sınaması: boş dağılım ve model")


# ======================================================== 6) politika egrisi
def g_politika():
    pol = KR["yineleme"]["hedef"]["visit"]["politika"]
    x0, x1, y0, y1 = 56, 470, 40, 216
    top = pol[-1]["toplam_artimsal"]
    enb = top * 1.12
    p = [izgara(x0, x1, y0, y1, 4, enb, 0, "{:.0f}")]
    pts = [(x0 + (x1 - x0) * r["pay"], y1 - (y1 - y0) * r["toplam_artimsal"] / enb)
           for r in pol]
    p.append(cizgi([(x0, y1)] + pts, AC3, 2.4))
    p.append(cizgi([(x0, y1), (x1, y1 - (y1 - y0) * top / enb)], NOTR, 1.5, "5,4"))
    yari = [r for r in pol if r["pay"] == .5][0]
    xv = x0 + (x1 - x0) * .5
    yv = y1 - (y1 - y0) * yari["toplam_artimsal"] / enb
    p.append(f'<line x1="{xv:.1f}" y1="{yv:.1f}" x2="{xv:.1f}" y2="{y1}" '
             f'stroke="{WARN}" stroke-width="1.3" stroke-dasharray="3,3"/>')
    p.append(f'<circle cx="{xv:.1f}" cy="{yv:.1f}" r="4" fill="{WARN}"/>')
    for i in range(6):
        p.append(yazi(x0 + (x1 - x0) * i / 5, y1 + 15, f"%{i*20}", 9, TXT2, "middle"))
    p.append(yazi((x0 + x1) / 2, y1 + 32, "e-posta gönderilen müşteri payı", 9.5, TXT2, "middle"))
    pay = yari["toplam_artimsal"] / top
    p.append(yazi(492, 70, "Müşterilerin yarısına", 10.5, TXT))
    p.append(yazi(492, 86, "göndermek, toplam", 10.5, TXT))
    p.append(yazi(492, 108, f"etkinin %{pay*100:.0f}'ini", 16, WARN, "start", True))
    p.append(yazi(492, 126, "koruyor.", 10.5, TXT))
    p.append(yazi(492, 154, "Gönderi başına uplift", 9.5, TXT2))
    p.append(yazi(492, 170, f"%{yari['birim_uplift']*100:.2f}".replace(".", ",")
                  + f" ↔ %{pol[-1]['birim_uplift']*100:.2f}".replace(".", ","),
                  11, AC3, "start", True))
    p.append(yazi(492, 186, "(yarısı ↔ hepsi)", 9, TXT2))
    p.append(yazi(x0, y1 + 52,
                  "Kadın e-postası, ziyaret. Kesikli doğru: hedefleme yapılmasaydı "
                  "birikimin nasıl ilerleyeceği.", 9.5, TXT2))
    return svg(W, y1 + 66, "".join(p), "Hedefleme payına göre birikimli artımsal ziyaret")


# ======================================================== 7) kim bu grup
def g_profil():
    pr = KR["yineleme"]["hedef"]["visit"]["profil"]
    p = [yazi(52, 26, "Kadın e-postasında en yüksek ve en düşük uplift dilimleri kimler?",
              11, TXT, "start", True)]
    x0, bw, orta = 230, 180, 230
    y = 60
    satir = [("Geçmişte kadın ürünü aldı", pr["womens"]["ust_%20"], pr["womens"]["alt_%20"]),
             ("Geçmişte erkek ürünü aldı", pr["mens"]["ust_%20"], pr["mens"]["alt_%20"]),
             ("Yeni müşteri", pr["newbie"]["ust_%20"], pr["newbie"]["alt_%20"])]
    p.append(yazi(orta, 46, "en yüksek %20", 9.5, AC3, "start", True))
    p.append(yazi(orta + bw + 40, 46, "en düşük %20", 9.5, NOTR, "start", True))
    for i, (ad, u, a) in enumerate(satir):
        yy = y + i * 34
        p.append(yazi(x0 - 14, yy + 12, ad, 10, TXT, "end"))
        p.append(kutu(orta, yy, bw, 15, GRID, 3))
        p.append(kutu(orta, yy, bw * u, 15, AC3, 3))
        p.append(yazi(orta + bw * u + 6, yy + 12, f"%{u*100:.0f}", 9.5, AC3, "start", True))
        p.append(kutu(orta + bw + 40, yy, bw, 15, GRID, 3))
        p.append(kutu(orta + bw + 40, yy, bw * a, 15, NOTR, 3))
        p.append(yazi(orta + bw + 40 + bw * a + 6, yy + 12, f"%{a*100:.0f}", 9.5, TXT2))
    yson = y + 3 * 34 + 14
    p.append(yazi(52, yson,
                  "Model, kadın ürünleri e-postasını geçmişte kadın ürünü almış olanlara "
                  "göndermeyi öğrenmiş.", 9.5, TXT))
    p.append(yazi(52, yson + 15,
                  "Sonradan bakınca aşikâr; güvenilir olmasının sebebi de bu. "
                  "Erkek e-postasında böyle bir ayrım çıkmıyor,", 9.5, TXT2))
    p.append(yazi(52, yson + 30,
                  "çünkü orada gerçek bir heterojenlik yok.", 9.5, TXT2))
    return svg(W, yson + 44, "".join(p), "Yüksek ve düşük uplift dilimlerinin profili")


# ======================================================== 8) neden donusumde olmuyor
def g_donusum():
    p = [yazi(52, 26, "Neden dönüşümde hiçbir şey bulunamıyor", 11, TXT, "start", True)]
    sat = []
    for ad, blok, renk in (("Erkek", BIR, AC), ("Kadın", YIN, AC3)):
        for hedef, hb in blok["hedef"].items():
            a = hb["heterojenlik_sinamasi"]["t_ogrenici"]
            sat.append((f"{ad} · {'ziyaret' if hedef=='visit' else 'dönüşüm'}",
                        hb["test_ate"], a["p_degeri"], a["anlamli"], renk))
    y = 56
    p.append(yazi(230, y - 12, "ortalama etki", 9.5, TXT2, "middle"))
    p.append(yazi(400, y - 12, "heterojenlik p", 9.5, TXT2, "middle"))
    p.append(yazi(560, y - 12, "sonuç", 9.5, TXT2, "middle"))
    for i, (ad, ate, pd_, anl, renk) in enumerate(sat):
        yy = y + i * 30
        p.append(yazi(200, yy, ad, 10.5, renk, "end", True))
        p.append(yazi(230, yy, f"{ate*100:+.3f}".replace(".", ",") + " puan", 10, TXT, "middle"))
        p.append(yazi(400, yy, f"{pd_:.4f}".replace(".", ","), 10,
                      YES if anl else TXT2, "middle", anl))
        p.append(yazi(560, yy, "gerçek" if anl else "ayırt edilemiyor", 10,
                      YES if anl else TXT2, "middle"))
    y2 = y + len(sat) * 30 + 16
    taban = IN["kollar"]["No E-Mail"]["conversion"]
    p.append(yazi(52, y2,
                  f"Dönüşüm oranı kontrol kolunda %{taban*100:.2f}".replace(".", ",")
                  + f". Test kümesinde yaklaşık 21 000 kişi var; bu oranda bir sonucu "
                  "kişi düzeyinde", 9.5, TXT2))
    p.append(yazi(52, y2 + 15,
                  "ayrıştırmak için gereken örneklem çok daha büyük. Burada eksik olan "
                  "yöntem değil, veri.", 9.5, TXT2))
    return svg(W, y2 + 30, "".join(p), "Hedef ve kol bazında heterojenlik sınaması sonuçları")


G["kollar"] = g_kollar()
G["denge"] = g_denge()
G["dilim"] = g_dilim()
G["qini"] = g_qini()
G["bos"] = g_bos()
G["politika"] = g_politika()
G["profil"] = g_profil()
G["donusum"] = g_donusum()

(OUT / "grafik.json").write_text(json.dumps(G, ensure_ascii=False), encoding="utf-8")
print(f"{len(G)} grafik:", ", ".join(G))
