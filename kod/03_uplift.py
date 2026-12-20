# -*- coding: utf-8 -*-
"""Uplift modelleri, Qini degerlendirmesi ve heterojenligin sinanmasi.

Kullanım:  python -P kod/03_uplift.py
Çıktı:     cikti/uplift.json, cikti/skor_*.pkl

SORU
  Ortalama etki pozitif: e-posta ziyareti %10,6'dan %18,3'e çıkarıyor. Ama bu
  "herkese gönder" demek değil. İş sorusu şu: KİME göndermeli? Yanıt verme
  olasılığı yüksek müşteri ile e-postadan ETKİLENEN müşteri aynı kişi değildir.

DÖRT YAKLAŞIM
  yanit      : yalnızca tedavi grubunda p(y=1|x). İşletmelerin fiilen kullandığı
               "alması muhtemel olanı hedefle" kuralı. Uplift değil, taban.
  s_ogrenici : tek model, tedavi bir özellik; uplift = p(y|x,t=1) − p(y|x,t=0)
  t_ogrenici : tedavi ve kontrol için ayrı iki model, farkları
  sinif_don. : Lai dönüşümü; z = 1 ise (y=1,t=1) veya (y=0,t=0),
               uplift = 2·p(z=1) − 1. Kollar eşit büyüklükte olduğu için geçerli.

ÖLÇÜM: QINI
  Test kümesi tahmini uplift'e göre büyükten küçüğe sıralanır. İlk k kişide:
      Qini(k) = Y_T(k) − Y_C(k) · N_T(k)/N_C(k)
  yani tedavi edilenlerden gelen sonuç, aynı büyüklükteki kontrol grubunun
  getireceği sonuç çıkarılarak. Rastgele sıralama düz bir doğru verir; modelin
  değeri eğrinin o doğrunun ne kadar üstünde kaldığıdır.

ASIL SINAMA: BU HETEROJENLİK GERÇEK Mİ?
  Güzel görünen bir Qini eğrisi tek başına kanıt değildir. 64 000 satır ve yüzde
  puanın altında bir dönüşüm etkisiyle kişi düzeyinde uplift tahminleri son derece
  gürültülüdür; model pekâlâ gürültüye uyuyor olabilir.
  Sınama: tahminlerin SIRASI rastgele karıştırılır (tedavi ve sonuç olduğu gibi
  kalır), Qini yeniden hesaplanır, bu 2 000 kez tekrarlanır. Böylece "bu veride
  rastgele bir sıralama ne kadar iyi görünür" dağılımı çıkar. Modelin değeri bu
  dağılımın içinde kalıyorsa, bulduğu heterojenlik gürültüdür.
  Boş dağılım yalnızca t ve y'ye bağlı olduğundan hedef başına bir kez hesaplanıp
  DÖRT MODELİN HEPSİ ona karşı sınanıyor. Önce "en iyi" model test kümesine
  bakılarak seçilip sonra aynı kümede sınanırsa p değeri iyimser çıkar; bu yüzden
  birincil model ÖNCEDEN t_ogrenici olarak belirlendi, diğerleri ikincil.
  Ayrıca test kümesi yeniden örneklenerek (bootstrap) güven aralığı veriliyor.
"""
import json, pathlib

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier

KOK = pathlib.Path(__file__).resolve().parent.parent
CIKTI = KOK / "cikti"
HZ = json.load(open(CIKTI / "hazirlik.json", encoding="utf-8"))

OZELLIK = HZ["ozellikler"]
KAT_IDX = [OZELLIK.index(c) for c in ("zip_code", "channel")]
TOHUM = 42
PERM = 2000
BOOT = 1000

BIRINCIL_MODEL = "t_ogrenici"      # onceden belirlendi, test sonucuna bakilarak degil

AYAR = dict(max_iter=200, learning_rate=0.06, max_leaf_nodes=15,
            min_samples_leaf=80, l2_regularization=1.0,
            categorical_features=KAT_IDX, random_state=TOHUM)


# ---------------------------------------------------------------- modeller
def model_yanit(eg, te, hedef):
    """Taban: yalnizca tedavi grubunda p(y=1|x). Uplift degil, yanit olasiligi."""
    t = eg[eg.t == 1]
    m = HistGradientBoostingClassifier(**AYAR).fit(t[OZELLIK], t[hedef])
    return m.predict_proba(te[OZELLIK])[:, 1]


def model_s(eg, te, hedef):
    X = eg[OZELLIK].copy(); X["t"] = eg.t.values
    m = HistGradientBoostingClassifier(
        **{**AYAR, "categorical_features": KAT_IDX}).fit(X, eg[hedef])
    X1 = te[OZELLIK].copy(); X1["t"] = 1
    X0 = te[OZELLIK].copy(); X0["t"] = 0
    return m.predict_proba(X1)[:, 1] - m.predict_proba(X0)[:, 1]


def model_t(eg, te, hedef):
    a = eg[eg.t == 1]; b = eg[eg.t == 0]
    m1 = HistGradientBoostingClassifier(**AYAR).fit(a[OZELLIK], a[hedef])
    m0 = HistGradientBoostingClassifier(**AYAR).fit(b[OZELLIK], b[hedef])
    return m1.predict_proba(te[OZELLIK])[:, 1] - m0.predict_proba(te[OZELLIK])[:, 1]


def model_donusum(eg, te, hedef):
    z = ((eg[hedef] == 1) & (eg.t == 1)) | ((eg[hedef] == 0) & (eg.t == 0))
    m = HistGradientBoostingClassifier(**AYAR).fit(eg[OZELLIK], z.astype(int))
    return 2 * m.predict_proba(te[OZELLIK])[:, 1] - 1


MODELLER = {"yanit": model_yanit, "s_ogrenici": model_s,
            "t_ogrenici": model_t, "sinif_donusumu": model_donusum}


# ---------------------------------------------------------------- qini
def qini_egrisi(skor, t, y):
    """Sirali Qini egrisi ve rastgele dogrunun ustunde kalan normalize alan."""
    sira = np.argsort(-skor, kind="stable")
    t_, y_ = t[sira], y[sira]
    nt = np.cumsum(t_)
    nc = np.cumsum(1 - t_)
    yt = np.cumsum(y_ * t_)
    yc = np.cumsum(y_ * (1 - t_))
    with np.errstate(divide="ignore", invalid="ignore"):
        oran = np.where(nc > 0, nt / np.maximum(nc, 1), 0.0)
    egri = yt - yc * oran
    n = len(skor)
    son = egri[-1]
    rastgele = son * np.arange(1, n + 1) / n
    # alan farki, kisi basina normalize
    alan = float((egri - rastgele).sum() / n)
    return egri, rastgele, alan, float(son)


def ust_k_uplift(skor, t, y, k_pay):
    """En yuksek k_pay dilimindeki gercek uplift (tedavi orani - kontrol orani)."""
    k = int(len(skor) * k_pay)
    sira = np.argsort(-skor, kind="stable")[:k]
    t_, y_ = t[sira], y[sira]
    if t_.sum() == 0 or (1 - t_).sum() == 0:
        return float("nan")
    return float(y_[t_ == 1].mean() - y_[t_ == 0].mean())


def main() -> None:
    rng = np.random.default_rng(TOHUM)
    sonuc = {"ayar": {k: v for k, v in AYAR.items() if k != "categorical_features"},
             "permutasyon": PERM, "bootstrap": BOOT, "tohum": TOHUM,
             "karsilastirma": {}}

    for ad in ("birincil", "yineleme"):
        eg = pd.read_pickle(CIKTI / f"egitim_{ad}.pkl")
        te = pd.read_pickle(CIKTI / f"test_{ad}.pkl")
        t = te.t.values.astype(int)
        blok = {"kol": HZ["bolunme"][ad]["kol"], "test_n": int(len(te)), "hedef": {}}

        for hedef in ("visit", "conversion"):
            y = te[hedef].values.astype(float)
            gercek_ate = float(y[t == 1].mean() - y[t == 0].mean())
            h = {"test_ate": round(gercek_ate, 6), "model": {}}
            skorlar = {}

            for mad, fn in MODELLER.items():
                skor = fn(eg, te, hedef)
                skorlar[mad] = skor
                egri, rast, alan, son = qini_egrisi(skor, t, y)
                h["model"][mad] = {
                    "qini_alan": round(alan, 6),
                    "egri_sonu": round(son, 2),
                    "ust_%10": round(ust_k_uplift(skor, t, y, .10), 5),
                    "ust_%30": round(ust_k_uplift(skor, t, y, .30), 5),
                    "ust_%50": round(ust_k_uplift(skor, t, y, .50), 5),
                    "alt_%30": round(ust_k_uplift(-skor, t, y, .30), 5),
                }
                # egriyi grafik icin seyrelt
                adim = np.linspace(0, len(egri) - 1, 60).astype(int)
                h["model"][mad]["egri"] = [
                    {"pay": round((i + 1) / len(egri), 4),
                     "qini": round(float(egri[i]), 2),
                     "rastgele": round(float(rast[i]), 2)} for i in adim]

            # ---- heterojenlik sinamasi
            # Bos dagilim yalnizca t ve y'ye bagli: hedef basina bir kez.
            bos = np.empty(PERM)
            temel = skorlar[BIRINCIL_MODEL]
            for i in range(PERM):
                bos[i] = qini_egrisi(rng.permutation(temel), t, y)[2]
            bos_95 = float(np.quantile(bos, .95))

            n = len(te)
            boot_idx = [rng.integers(0, n, n) for _ in range(BOOT)]

            sinama = {}
            for mad in MODELLER:
                skor = skorlar[mad]
                gozlenen = h["model"][mad]["qini_alan"]
                pdeg = float((bos >= gozlenen).mean())
                bs = np.array([qini_egrisi(skor[j], t[j], y[j])[2] for j in boot_idx])
                alt, ust = float(np.quantile(bs, .025)), float(np.quantile(bs, .975))
                sinama[mad] = {
                    "qini_alan": round(gozlenen, 6),
                    "p_degeri": round(pdeg, 4),
                    "anlamli": bool(pdeg < 0.05),
                    "bootstrap_ci95": [round(alt, 6), round(ust, 6)],
                    "ci_sifiri_iceriyor": bool(alt <= 0 <= ust),
                }

            h["bos_dagilim"] = {
                "ortalama": round(float(bos.mean()), 6),
                "ss": round(float(bos.std()), 6),
                "%95_ust": round(bos_95, 6),
                "yuzdelikler": [round(float(v), 6)
                                for v in np.quantile(bos, np.linspace(0, 1, 21))],
            }
            h["heterojenlik_sinamasi"] = sinama
            h["birincil_model"] = BIRINCIL_MODEL
            h["birincil_sonuc"] = sinama[BIRINCIL_MODEL]
            h["hicbir_model_anlamli_degil"] = bool(
                not any(v["anlamli"] for v in sinama.values()))

            blok["hedef"][hedef] = h
            pd.DataFrame({"skor": skorlar[BIRINCIL_MODEL], "t": t, "y": y}).to_pickle(
                CIKTI / f"skor_{ad}_{hedef}.pkl")

        sonuc["karsilastirma"][ad] = blok

    (CIKTI / "uplift.json").write_text(
        json.dumps(sonuc, ensure_ascii=False, indent=2), encoding="utf-8")

    for ad, blok in sonuc["karsilastirma"].items():
        print(f"\n=== {ad}: {blok['kol']} (test n={blok['test_n']:,})")
        for hedef, h in blok["hedef"].items():
            print(f"  --- {hedef} (test ATE {h['test_ate']:+.5f})")
            print(f"      {'model':16s} {'Qini alan':>10s} {'ust %30':>9s} {'alt %30':>9s}")
            for m, v in h["model"].items():
                print(f"      {m:16s} {v['qini_alan']:10.4f} "
                      f"{v['ust_%30']:+9.5f} {v['alt_%30']:+9.5f}")
            print(f"      bos dagilim: ort {h['bos_dagilim']['ortalama']:.3f}, "
                  f"%95 ust {h['bos_dagilim']['%95_ust']:.3f}")
            for m, v in h["heterojenlik_sinamasi"].items():
                yil = " <- onceden belirlenen birincil" if m == BIRINCIL_MODEL else ""
                print(f"      {m:16s} p={v['p_degeri']:.4f} "
                      f"CI95 [{v['bootstrap_ci95'][0]:8.2f},{v['bootstrap_ci95'][1]:8.2f}] "
                      f"{'GERCEK' if v['anlamli'] else 'gurultu'}{yil}")


if __name__ == "__main__":
    main()
