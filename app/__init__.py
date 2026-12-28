"""Sipariş Takip: geciken siparişi gecikmeden önce gösteren küçük bir web uygulaması."""

import os
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from flask import Flask, abort, redirect, render_template, request, url_for

from app import gecikme, ornek_veri, siparis, veritabani

FILTRELER = ("pazaryeri", "durum", "risk")


def istanbulda_bugun():
    # Sunucunun saati farklı bir ülkeye ayarlı olabilir, "bugün" Türkiye'ye göre belirlenir.
    return datetime.now(ZoneInfo("Europe/Istanbul")).date()


def create_app(ayarlar=None):
    app = Flask(__name__)
    # Veritabanı adresi şifre içerir, bu yüzden koda yazılmaz, dışarıdan okunur.
    app.config["DATABASE_URL"] = os.environ.get("DATABASE_URL", "")
    app.config["BUGUN"] = istanbulda_bugun
    app.config["MAX_CONTENT_LENGTH"] = 16 * 1024
    app.config.update(ayarlar or {})

    app.add_template_filter(para)
    app.add_template_filter(tarih)
    app.add_template_filter(sure_yazisi)

    @app.get("/")
    def liste():
        return sayfa()

    @app.post("/siparisler")
    def ekle():
        veri, hatalar = siparis.formu_kontrol_et(
            request.form, veritabani.pazaryerleri(), app.config["BUGUN"]()
        )
        if hatalar:
            return sayfa(hatalar=hatalar, form=request.form), 400
        veri["pazaryeri_id"] = veritabani.pazaryeri_id(veri.pop("pazaryeri"))
        veritabani.siparis_ekle(**veri)
        return redirect(url_for("liste"))

    @app.post("/siparisler/<int:no>/durum")
    def durum_degistir(no):
        eski = veritabani.siparis_durumu(no)
        if eski is None:
            abort(404)
        yeni = request.form.get("durum", "")
        if yeni not in siparis.GECISLER[eski]:
            return sayfa(hatalar=["Bu durum değişikliği yapılamaz."]), 400
        veritabani.durumu_degistir(no, eski, yeni, app.config["BUGUN"]())
        return redirect(url_for("liste", **secili_filtreler()))

    @app.get("/saglik")
    def saglik():
        """İzleme aracı bu adrese bakar: 200 her şey yolunda, 503 veritabanı yok."""
        if veritabani.calisiyor_mu():
            return {"durum": "calisiyor"}
        return {"durum": "veritabanina ulasilamiyor"}, 503

    @app.cli.command("hazirla")
    def hazirla():
        """Tabloları kurar, hiç sipariş yoksa örnekleri ekler."""
        veritabani.semayi_kur()
        if not veritabani.siparisler():
            ornekleri_yukle(app.config["BUGUN"]())

    @app.cli.command("veri-sifirla")
    def veri_sifirla():
        """Bütün siparişleri siler ve örnek verileri yeniden yükler."""
        veritabani.siparisleri_sil()
        ornekleri_yukle(app.config["BUGUN"]())

    def sayfa(hatalar=(), form=None):
        bugun = app.config["BUGUN"]()
        hepsi = [gecikme_ekle(s, bugun) for s in veritabani.siparisler()]
        secili = secili_filtreler()
        gorunen = [s for s in hepsi if all(s[alan] == deger for alan, deger in secili.items())]
        gorunen.sort(key=aciliyet)
        return render_template(
            "index.html",
            siparisler=gorunen,
            toplam=len(hepsi),
            ozet=ozet(hepsi, bugun),
            secili=secili,
            pazaryerleri=veritabani.pazaryerleri(),
            durumlar=siparis.DURUMLAR,
            gecisler=siparis.GECISLER,
            hatalar=hatalar,
            form=form or {"siparis_tarihi": bugun.isoformat()},
            bugun=bugun,
        )

    return app


def ornekleri_yukle(bugun):
    for satir in ornek_veri.satirlar(bugun):
        satir["pazaryeri_id"] = veritabani.pazaryeri_id(satir.pop("pazaryeri"))
        veritabani.siparis_ekle(**satir)


def secili_filtreler():
    return {alan: request.args[alan] for alan in FILTRELER if request.args.get(alan)}


def gecikme_ekle(s, bugun):
    son_gun = gecikme.son_kargo_gunu(s["siparis_tarihi"], s["kargo_suresi_gun"])
    # Kargolandıysa kargo gününe, kargolanmadıysa bugüne göre kaç gün kaldığı
    kalan = (son_gun - (s["kargo_tarihi"] or bugun)).days
    return s | {
        "son_gun": son_gun,
        "risk": gecikme.risk(son_gun, s["kargo_tarihi"], bugun),
        "kalan": kalan,
    }


def aciliyet(s):
    """Önce bekleyenler, son günü en yakın olan en üstte. Sonra yeni kargolananlar."""
    if s["kargo_tarihi"] is None:
        return (0, s["son_gun"].toordinal(), s["id"])
    return (1, -s["kargo_tarihi"].toordinal(), s["id"])


def ozet(hepsi, bugun):
    bekleyen = [s for s in hepsi if s["kargo_tarihi"] is None]
    geciken = sum(1 for s in bekleyen if s["risk"] == gecikme.GECIKTI)
    bugun_son = sum(1 for s in bekleyen if s["son_gun"] == bugun)
    hafta_basi = bugun - timedelta(days=6)
    son_yedi_gun = [
        (s["son_gun"], s["kargo_tarihi"])
        for s in hepsi
        if s["kargo_tarihi"] and s["kargo_tarihi"] >= hafta_basi
    ]
    return {
        "cumle": gecikme.ozet_cumlesi(bugun_son, geciken),
        "bugun_gelen": sum(1 for s in hepsi if s["siparis_tarihi"] == bugun),
        "bekleyen": len(bekleyen),
        "geciken": geciken,
        "oran": gecikme.zamaninda_orani(son_yedi_gun),
        "kargolanan": len(son_yedi_gun),
    }


def para(tutar):
    """1250.5 → 1.250,50 TL"""
    return f"{tutar:,.2f}".translate(str.maketrans(",.", ".,")) + " TL"


def tarih(gun):
    return gun.strftime("%d.%m.%Y")


def sure_yazisi(s):
    kalan = s["kalan"]
    if s["kargo_tarihi"]:
        return "Zamanında kargolandı" if kalan >= 0 else f"{-kalan} gün geç kargolandı"
    if kalan < 0:
        return f"{-kalan} gün gecikti"
    return "Bugün son gün" if kalan == 0 else f"{kalan} gün kaldı"
