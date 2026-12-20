# -*- coding: utf-8 -*-
"""Özellik matrisi ve eğitim/test bölünmesi.

Kullanım:  python -P kod/02_hazirla.py veri
Çıktı:     cikti/panel.pkl, cikti/hazirlik.json

KARARLAR

1) BİRİNCİL KARŞILAŞTIRMA: erkek e-postası vs kontrol
   Üç kollu deneyde erkek e-postası her üç sonuçta da en güçlü etkiyi veriyor.
   Birincil analiz bu kol üzerinde kuruluyor; kadın e-postası aynı boru hattından
   bağımsız bir YİNELEME olarak geçiriliyor. Bir yöntem iki ayrı deneyde aynı
   şeyi söylüyorsa, bulgu tek bir veri bölünmesinin şansı değildir.

2) HEDEF: ziyaret (visit) birincil, dönüşüm (conversion) ikincil
   Dönüşüm iş açısından asıl sonuç ama taban oranı %0,57. Kişi düzeyinde etki
   tahmini bu seyreklikte çok gürültülü olur. İkisi de raporlanıyor; aradaki
   fark raporun ana konusu.

3) history_segment DIŞARIDA
   `history`'nin kutulanmış hâli; ikisini birden vermek bilgi eklemez.
   Süreklisi tutuluyor.

4) BÖLÜNME: %50 eğitim / %50 test, kol × sonuç üzerinden tabakalı
   Uplift değerlendirmesi test kümesinde hem tedavi hem kontrol gerektirir;
   tabakalama her iki kolun ve seyrek sonucun iki tarafta da temsilini güvenceye
   alır. Tohum 42.
"""
import sys, json, pathlib

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

KOK = pathlib.Path(__file__).resolve().parent.parent
CIKTI = KOK / "cikti"

KONTROL = "No E-Mail"
BIRINCIL = "Mens E-Mail"
YINELEME = "Womens E-Mail"
TOHUM = 42
TEST_PAY = 0.5

SAYISAL = ["recency", "history", "mens", "womens", "newbie"]
KATEGORIK = ["zip_code", "channel"]
OZELLIK = SAYISAL + KATEGORIK


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit("kullanim: python -P kod/02_hazirla.py <veri_klasoru>")
    veri = pathlib.Path(sys.argv[1]).resolve()
    d = pd.read_csv(veri / "hillstrom.csv")

    # kategorikleri sirali kodla (HistGradientBoosting categorical_features ile kullanir)
    kodlar = {}
    for c in KATEGORIK:
        kat = sorted(d[c].unique())
        kodlar[c] = kat
        d[c] = pd.Categorical(d[c], categories=kat).codes

    d["tedavi"] = np.where(d.segment == KONTROL, 0, 1)
    d.to_pickle(CIKTI / "panel.pkl")

    # --- iki karsilastirma icin ayri bolunmeler
    bolunme = {}
    for ad, kol in (("birincil", BIRINCIL), ("yineleme", YINELEME)):
        alt = d[d.segment.isin([kol, KONTROL])].copy()
        alt["t"] = (alt.segment == kol).astype(int)
        tabaka = alt.t.astype(str) + "_" + alt.visit.astype(str)
        eg, te = train_test_split(alt, test_size=TEST_PAY, random_state=TOHUM,
                                  stratify=tabaka)
        eg.to_pickle(CIKTI / f"egitim_{ad}.pkl")
        te.to_pickle(CIKTI / f"test_{ad}.pkl")
        bolunme[ad] = {
            "kol": kol, "n": int(len(alt)),
            "egitim": int(len(eg)), "test": int(len(te)),
            "egitim_tedavi_pay": round(float(eg.t.mean()), 4),
            "test_tedavi_pay": round(float(te.t.mean()), 4),
            "egitim_visit": round(float(eg.visit.mean()), 5),
            "test_visit": round(float(te.visit.mean()), 5),
            "test_tedavi_n": int(te.t.sum()), "test_kontrol_n": int((1 - te.t).sum()),
        }

    ozet = {
        "ozellikler": OZELLIK,
        "kategorik_kodlar": kodlar,
        "disarida_birakilan": {"history_segment": "history'nin kutulanmis hali, bilgi eklemiyor",
                               "spend": "sonuc degiskeni, ozellik degil"},
        "birincil_kol": BIRINCIL, "yineleme_kol": YINELEME, "kontrol": KONTROL,
        "hedefler": {"birincil": "visit", "ikincil": "conversion"},
        "tohum": TOHUM, "test_pay": TEST_PAY,
        "bolunme": bolunme,
    }
    (CIKTI / "hazirlik.json").write_text(
        json.dumps(ozet, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"ozellik: {len(OZELLIK)} ({', '.join(OZELLIK)})")
    for ad, v in bolunme.items():
        print(f"\n{ad} ({v['kol']} vs {KONTROL}): n={v['n']:,}")
        print(f"   egitim {v['egitim']:,} | test {v['test']:,} "
              f"(tedavi {v['test_tedavi_n']:,} / kontrol {v['test_kontrol_n']:,})")
        print(f"   test tedavi payi %{v['test_tedavi_pay']*100:.2f}, "
              f"test ziyaret orani %{v['test_visit']*100:.2f}")


if __name__ == "__main__":
    main()
