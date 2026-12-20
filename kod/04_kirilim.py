# -*- coding: utf-8 -*-
"""Uplift dilimlerinin profili ve hedefleme politikasinin degeri.

Kullanım:  python -P kod/04_kirilim.py
Çıktı:     cikti/kirilim.json
"""
import json, pathlib

import numpy as np
import pandas as pd

KOK = pathlib.Path(__file__).resolve().parent.parent
CIKTI = KOK / "cikti"
HZ = json.load(open(CIKTI / "hazirlik.json", encoding="utf-8"))
KOD = HZ["kategorik_kodlar"]


def dilim_uplift(skor, t, y, n_dilim=10):
    """Tahmini uplift'e gore dilimlerde GERCEK uplift."""
    sira = np.argsort(-skor, kind="stable")
    parca = np.array_split(sira, n_dilim)
    out = []
    for i, idx in enumerate(parca):
        tt, yy = t[idx], y[idx]
        if tt.sum() == 0 or (1 - tt).sum() == 0:
            continue
        f = yy[tt == 1].mean() - yy[tt == 0].mean()
        se = np.sqrt(yy[tt == 1].var(ddof=1) / max(tt.sum(), 1)
                     + yy[tt == 0].var(ddof=1) / max((1 - tt).sum(), 1))
        out.append({"dilim": i + 1, "n": int(len(idx)),
                    "uplift": round(float(f), 5), "ci95": round(float(1.96 * se), 5),
                    "tedavi_oran": round(float(yy[tt == 1].mean()), 5),
                    "kontrol_oran": round(float(yy[tt == 0].mean()), 5)})
    return out


def politika(skor, t, y):
    """En yuksek k% hedeflenirse: kisi basina artimsal sonuc ve toplam."""
    n = len(skor)
    sira = np.argsort(-skor, kind="stable")
    out = []
    for pay in (.1, .2, .3, .4, .5, .6, .7, .8, .9, 1.0):
        k = int(n * pay)
        idx = sira[:k]
        tt, yy = t[idx], y[idx]
        if tt.sum() == 0 or (1 - tt).sum() == 0:
            continue
        birim = yy[tt == 1].mean() - yy[tt == 0].mean()
        out.append({"pay": pay, "n": int(k),
                    "birim_uplift": round(float(birim), 5),
                    "toplam_artimsal": round(float(birim * k), 1)})
    return out


def main() -> None:
    panel = pd.read_pickle(CIKTI / "panel.pkl")
    kir = {}

    for ad in ("birincil", "yineleme"):
        te = pd.read_pickle(CIKTI / f"test_{ad}.pkl")
        blok = {"kol": HZ["bolunme"][ad]["kol"], "hedef": {}}
        for hedef in ("visit", "conversion"):
            s = pd.read_pickle(CIKTI / f"skor_{ad}_{hedef}.pkl")
            skor, t, y = s.skor.values, s.t.values.astype(int), s.y.values
            h = {"dilimler": dilim_uplift(skor, t, y),
                 "politika": politika(skor, t, y)}

            # ust/alt %20'nin kovaryat profili
            sira = np.argsort(-skor, kind="stable")
            k = int(len(skor) * .2)
            ust, alt = te.iloc[sira[:k]], te.iloc[sira[-k:]]
            prof = {}
            for c in ["recency", "history", "mens", "womens", "newbie"]:
                prof[c] = {"ust_%20": round(float(ust[c].mean()), 3),
                           "alt_%20": round(float(alt[c].mean()), 3),
                           "fark_orani": round(float(ust[c].mean() / max(alt[c].mean(), 1e-9)), 3)}
            for c in ["zip_code", "channel"]:
                prof[c] = {
                    "ust_%20": {KOD[c][i]: round(float((ust[c] == i).mean()), 3)
                                for i in range(len(KOD[c]))},
                    "alt_%20": {KOD[c][i]: round(float((alt[c] == i).mean()), 3)
                                for i in range(len(KOD[c]))}}
            h["profil"] = prof
            blok["hedef"][hedef] = h
        kir[ad] = blok

    # --- ham kesitler: kovaryata gore gercek uplift (model yok, dogrudan deney)
    ham = {}
    kon = panel[panel.segment == "No E-Mail"]
    for kol in ("Mens E-Mail", "Womens E-Mail"):
        g = panel[panel.segment == kol]
        kesit = {}
        for c, bantlar in (("recency", [(1, 3), (4, 6), (7, 9), (10, 12)]),
                           ("history", None), ("newbie", None),
                           ("channel", None), ("zip_code", None)):
            if c == "recency":
                satir = []
                for a, b in bantlar:
                    gt = g[(g.recency >= a) & (g.recency <= b)]
                    gc = kon[(kon.recency >= a) & (kon.recency <= b)]
                    f = gt.visit.mean() - gc.visit.mean()
                    se = np.sqrt(gt.visit.var(ddof=1)/len(gt) + gc.visit.var(ddof=1)/len(gc))
                    satir.append({"band": f"{a}-{b} ay", "n": int(len(gt) + len(gc)),
                                  "uplift": round(float(f), 5),
                                  "ci95": round(float(1.96 * se), 5)})
                kesit[c] = satir
            elif c == "history":
                q = panel.history.quantile([0, .25, .5, .75, 1.0]).values
                satir = []
                for i in range(4):
                    gt = g[(g.history >= q[i]) & (g.history <= q[i+1])]
                    gc = kon[(kon.history >= q[i]) & (kon.history <= q[i+1])]
                    f = gt.visit.mean() - gc.visit.mean()
                    se = np.sqrt(gt.visit.var(ddof=1)/len(gt) + gc.visit.var(ddof=1)/len(gc))
                    satir.append({"band": f"{q[i]:.0f}–{q[i+1]:.0f} $", "n": int(len(gt)+len(gc)),
                                  "uplift": round(float(f), 5),
                                  "ci95": round(float(1.96 * se), 5)})
                kesit[c] = satir
            else:
                satir = []
                deg = sorted(panel[c].unique())
                for v in deg:
                    gt = g[g[c] == v]; gc = kon[kon[c] == v]
                    f = gt.visit.mean() - gc.visit.mean()
                    se = np.sqrt(gt.visit.var(ddof=1)/len(gt) + gc.visit.var(ddof=1)/len(gc))
                    etiket = KOD[c][v] if c in KOD else str(v)
                    satir.append({"band": etiket, "n": int(len(gt)+len(gc)),
                                  "uplift": round(float(f), 5),
                                  "ci95": round(float(1.96 * se), 5)})
                kesit[c] = satir
        ham[kol] = kesit
    kir["ham_kesitler"] = ham

    (CIKTI / "kirilim.json").write_text(
        json.dumps(kir, ensure_ascii=False, indent=2), encoding="utf-8")

    for ad in ("birincil", "yineleme"):
        b = kir[ad]
        d = b["hedef"]["visit"]["dilimler"]
        print(f"\n=== {ad} ({b['kol']}) — visit, dilimlere gore gercek uplift")
        for r in d:
            yildiz = "*" if abs(r["uplift"]) > r["ci95"] else " "
            print(f"   dilim {r['dilim']:2d}: {r['uplift']:+.4f} ±{r['ci95']:.4f} {yildiz}")
        p = b["hedef"]["visit"]["politika"]
        print(f"   politika: ust %30 birim {[x for x in p if x['pay']==.3][0]['birim_uplift']:+.4f}"
              f" | herkes {[x for x in p if x['pay']==1.0][0]['birim_uplift']:+.4f}")

    print("\n=== ham kesit (model yok): Womens E-Mail, recency")
    for r in ham["Womens E-Mail"]["recency"]:
        print(f"   {r['band']:8s} uplift {r['uplift']:+.4f} ±{r['ci95']:.4f} (n={r['n']:,})")
    print("=== ham kesit: Mens E-Mail, recency")
    for r in ham["Mens E-Mail"]["recency"]:
        print(f"   {r['band']:8s} uplift {r['uplift']:+.4f} ±{r['ci95']:.4f} (n={r['n']:,})")


if __name__ == "__main__":
    main()
