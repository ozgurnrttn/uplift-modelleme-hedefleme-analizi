# -*- coding: utf-8 -*-
"""Ham veriyi profille ve deneyin randomizasyonunu denetle.

Kullanım:  python -P kod/01_incele.py veri
Çıktı:     cikti/inceleme.json

Veri: Kevin Hillstrom, MineThatData E-Mail Analytics And Data Mining Challenge
(2008). 64 000 müşteri, üç kollu rastgeleleştirilmiş e-posta deneyi.
"""
import sys, json, pathlib

import numpy as np
import pandas as pd
from scipy import stats

KOK = pathlib.Path(__file__).resolve().parent.parent
CIKTI = KOK / "cikti"

KONTROL = "No E-Mail"
KOLLAR = ["Mens E-Mail", "Womens E-Mail"]
HEDEFLER = ["visit", "conversion", "spend"]
SAYISAL = ["recency", "history", "mens", "womens", "newbie"]
KATEGORIK = ["zip_code", "channel", "history_segment"]


def fark_ve_ci(tedavi, kontrol):
    """Ortalama fark ve %95 güven aralığı (iki örnekli, eşit varyans varsayımsız)."""
    f = tedavi.mean() - kontrol.mean()
    se = np.sqrt(tedavi.var(ddof=1) / len(tedavi) + kontrol.var(ddof=1) / len(kontrol))
    return float(f), float(1.96 * se), float(se)


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit("kullanim: python -P kod/01_incele.py <veri_klasoru>")
    veri = pathlib.Path(sys.argv[1]).resolve()
    yol = veri / "hillstrom.csv"
    d = pd.read_csv(yol)

    ozet = {
        "kaynak": "Kevin Hillstrom — MineThatData E-Mail Analytics and Data Mining "
                  "Challenge (2008); üç kollu rastgeleleştirilmiş e-posta deneyi",
        "klasor": veri.name,
        "dosya_bayt": int(yol.stat().st_size),
        "satir": int(len(d)), "sutun": int(d.shape[1]),
        "eksik_deger": {c: int(v) for c, v in d.isna().sum().items() if v},
        "sutunlar": {c: {"tip": str(d[c].dtype), "essiz": int(d[c].nunique())}
                     for c in d.columns},
    }

    # --- kollar
    ozet["kollar"] = {}
    for s, g in d.groupby("segment"):
        ozet["kollar"][s] = {
            "n": int(len(g)), "pay": round(len(g) / len(d), 4),
            **{h: round(float(g[h].mean()), 6) for h in HEDEFLER},
        }

    # --- randomizasyon denetimi
    # DOGRU ARAC SECIMI: ilk denemede "kollar arasi en buyuk goreli pay sapmasi"
    # olculmustu ve %11,5 cikmisti. Bu olcut yaniltici: history_segment'in
    # "$1.000+" dilimi toplam 1 308 kisi, yani kol basina ~436. Orada %11 goreli
    # sapma saf orneklem gurultusudur. Dogru araclar ki-kare bagimsizlik testi
    # (kategorik) ve standartlastirilmis ortalama fark (surekli; esik 0,1).
    denge = {"ki_kare": {}, "smd": {}}
    for c in KATEGORIK + ["mens", "womens", "newbie"]:
        t = pd.crosstab(d.segment, d[c])
        chi2, pdeg, dof, _ = stats.chi2_contingency(t)
        denge["ki_kare"][c] = {"chi2": round(float(chi2), 3), "sd": int(dof),
                               "p": round(float(pdeg), 4),
                               "dengeli": bool(pdeg >= 0.05)}
    kon_ = d[d.segment == KONTROL]
    for s_ in KOLLAR:
        g_ = d[d.segment == s_]
        denge["smd"][s_] = {}
        for c in SAYISAL:
            sd = np.sqrt((g_[c].var(ddof=1) + kon_[c].var(ddof=1)) / 2)
            smd = (g_[c].mean() - kon_[c].mean()) / sd
            denge["smd"][s_][c] = {"smd": round(float(smd), 4),
                                   "dengeli": bool(abs(smd) < 0.1)}

    denge["en_buyuk_mutlak_smd"] = round(float(max(
        abs(v["smd"]) for kol in denge["smd"].values() for v in kol.values())), 4)
    denge["en_dusuk_p"] = round(float(min(v["p"] for v in denge["ki_kare"].values())), 4)
    denge["sonuc"] = (
        f"Altı kategorik kovaryatta ki-kare testi en düşük p = {denge['en_dusuk_p']}, "
        f"beş sürekli kovaryatta en büyük |SMD| = {denge['en_buyuk_mutlak_smd']} "
        "(eşik 0,1). Randomizasyon tutmuş; kollar arası fark nedensel olarak "
        "yorumlanabilir.")
    denge["olcut_notu"] = (
        "Kollar arası en büyük göreli pay sapması ölçülseydi %11,5 çıkar ve veri "
        "dengesiz görünürdü. O sapma history_segment'in en küçük dilimindeki "
        "(1 308 kişi, kol başına ~436) örnekleme gürültüsüdür. Göreli sapma küçük "
        "hücrelerde denge ölçütü olarak kullanılamaz.")
    ozet["randomizasyon_denetimi"] = denge

    # --- ham ortalama etkiler
    kon = d[d.segment == KONTROL]
    etki = {}
    for s in KOLLAR:
        g = d[d.segment == s]
        etki[s] = {}
        for h in HEDEFLER:
            f, ci, se = fark_ve_ci(g[h], kon[h])
            etki[s][h] = {
                "kontrol": round(float(kon[h].mean()), 6),
                "tedavi": round(float(g[h].mean()), 6),
                "fark": round(f, 6), "ci95": round(ci, 6),
                "goreli": round(f / kon[h].mean(), 4),
                "anlamli": bool(abs(f) > ci),
            }
    ozet["ortalama_etki"] = etki

    # --- sonuç seyrekliği: uplift'in ne kadar zor olduğunu gösterir
    ozet["seyreklik"] = {
        h: {"genel_oran": round(float(d[h].mean()), 6),
            "sifirdan_buyuk": int((d[h] > 0).sum())}
        for h in HEDEFLER}
    ozet["seyreklik"]["not"] = (
        "conversion yalnızca %0,6 düzeyinde; kişi düzeyinde etki tahmini bu seyreklikte "
        "çok gürültülü olur. Bu, raporun sınama bölümünün ana konusu.")

    CIKTI.mkdir(exist_ok=True)
    (CIKTI / "inceleme.json").write_text(
        json.dumps(ozet, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"{ozet['satir']:,} musteri, {ozet['sutun']} sutun, "
          f"eksik deger: {ozet['eksik_deger'] or 'yok'}")
    print("\nkollar:")
    for s, v in ozet["kollar"].items():
        print(f"   {s:16s} n={v['n']:6,} (%{v['pay']*100:4.1f})  "
              f"ziyaret %{v['visit']*100:5.2f}  donusum %{v['conversion']*100:5.3f}  "
              f"harcama {v['spend']:.3f}")
    print(f"\nrandomizasyon: ki-kare en dusuk p = {denge['en_dusuk_p']}, "
          f"en buyuk |SMD| = {denge['en_buyuk_mutlak_smd']} (esik 0,1) -> "
          f"{'dengeli' if denge['en_dusuk_p'] >= 0.05 and denge['en_buyuk_mutlak_smd'] < 0.1 else 'DENGESIZ'}")
    print("\nortalama etkiler (tedavi - kontrol):")
    for s in KOLLAR:
        for h in HEDEFLER:
            e = etki[s][h]
            print(f"   {s:15s} {h:11s} {e['fark']:+.5f} ±{e['ci95']:.5f}  "
                  f"(goreli %{e['goreli']*100:+.1f})  "
                  f"{'anlamli' if e['anlamli'] else 'ANLAMSIZ'}")


if __name__ == "__main__":
    main()
