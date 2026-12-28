"""Uygulamanın testleri: gerçek PostgreSQL'e bağlanır, sayfaları tarayıcı gibi ister.

Örnek ayarlarda Trendyol'un kargo süresi 2, Etsy'nin 3 gündür. "Bugün" 10 Ocak 2027.
"""

from datetime import date

import pytest

from app import create_app, ornek_veri, veritabani

FORM = {
    "musteri": "Yeni Müşteri",
    "urun": "Ahşap tepsi",
    "tutar": "249,90",
    "pazaryeri": "Etsy",
    "siparis_tarihi": "2027-01-10",
}


def siparis(app, no):
    with app.app_context():
        return next(s for s in veritabani.siparisler() if s["id"] == no)


def govde(cevap):
    return cevap.get_data(as_text=True)


# --- Liste ve gecikme ---


def test_liste_siparisi_gosterir(client, ekle):
    ekle(musteri="Ayşe K.", urun="Keten masa örtüsü", tutar=1250.5)
    sayfa = govde(client.get("/"))
    assert "Ayşe K." in sayfa
    assert "Keten masa örtüsü" in sayfa
    assert "1.250,50 TL" in sayfa


def test_geciken_siparis_kac_gun_geciktigini_gosterir(client, ekle):
    ekle(tarih=date(2027, 1, 6))  # son gün 8 Ocak
    assert "2 gün gecikti" in govde(client.get("/"))


def test_ozet_bugunun_isini_soyler(client, ekle):
    ekle(tarih=date(2027, 1, 6))  # gecikti
    ekle(tarih=date(2027, 1, 8))  # son günü bugün
    ekle(tarih=date(2027, 1, 10))  # zamanı var
    assert "Bugün kargolanması gereken 1 sipariş var, 1 sipariş gecikti." in govde(client.get("/"))


def test_zamaninda_kargo_orani_yalniz_son_yedi_gunu_sayar(client, ekle):
    ekle(tarih=date(2027, 1, 5), durum="kargoda", kargo_tarihi=date(2027, 1, 6))  # zamanında
    ekle(tarih=date(2027, 1, 5), durum="kargoda", kargo_tarihi=date(2027, 1, 9))  # geç
    ekle(tarih=date(2026, 12, 1), durum="kargoda", kargo_tarihi=date(2026, 12, 20))  # eski
    assert "%50" in govde(client.get("/"))


def test_en_acil_siparis_en_ustte(client, ekle):
    ekle(musteri="Sonraki", tarih=date(2027, 1, 10))
    ekle(musteri="Geciken", tarih=date(2027, 1, 5))
    sayfa = govde(client.get("/"))
    assert sayfa.index("Geciken") < sayfa.index("Sonraki")


# --- Filtre ---


def test_pazaryerine_gore_filtre(client, ekle):
    ekle(musteri="Etsyden", pazaryeri="Etsy")
    ekle(musteri="Trendyoldan", pazaryeri="Trendyol")
    sayfa = govde(client.get("/?pazaryeri=Etsy"))
    assert "Etsyden" in sayfa
    assert "Trendyoldan" not in sayfa


def test_duruma_gore_filtre(client, ekle):
    ekle(musteri="Bekleyen")
    ekle(musteri="Yoldaki", durum="kargoda", kargo_tarihi=date(2027, 1, 10))
    sayfa = govde(client.get("/?durum=kargoda"))
    assert "Yoldaki" in sayfa
    assert "Bekleyen" not in sayfa


def test_yalniz_gecikenler_filtresi(client, ekle):
    ekle(musteri="Geciken", tarih=date(2027, 1, 5))
    ekle(musteri="Rahat", tarih=date(2027, 1, 10))
    sayfa = govde(client.get("/?risk=gecikti"))
    assert "Geciken" in sayfa
    assert "Rahat" not in sayfa


# --- Sipariş ekleme ---


def test_yeni_siparis_kaydedilir(app, client):
    assert client.post("/siparisler", data=FORM).status_code == 302
    with app.app_context():
        (kayit,) = veritabani.siparisler()
    assert (kayit["musteri"], kayit["pazaryeri"], str(kayit["tutar"])) == (
        "Yeni Müşteri",
        "Etsy",
        "249.90",
    )


@pytest.mark.parametrize(
    ("alan", "deger"),
    [
        ("musteri", "   "),
        ("musteri", "a" * 81),
        ("urun", ""),
        ("tutar", "abc"),
        ("tutar", "-5"),
        ("tutar", "0,001"),
        ("tutar", "NaN"),
        ("tutar", "99999999"),
        ("pazaryeri", "Olmayan"),
        ("siparis_tarihi", "dün"),
        ("siparis_tarihi", "2027-01-11"),
    ],
)
def test_hatali_siparis_kaydedilmez(app, client, alan, deger):
    cevap = client.post("/siparisler", data=FORM | {alan: deger})
    assert cevap.status_code == 400
    with app.app_context():
        assert veritabani.siparisler() == []


def test_hatali_formda_yazilanlar_kaybolmaz(client):
    assert "Ahşap tepsi" in govde(client.post("/siparisler", data=FORM | {"tutar": "abc"}))


def test_siparisteki_html_calistirilmaz(client, ekle):
    ekle(musteri="<script>alert(1)</script>")
    assert "<script>alert(1)" not in govde(client.get("/"))


# --- Durum değiştirme ---


def test_kargoya_verilince_kargo_tarihi_yazilir(app, client, ekle):
    no = ekle()
    client.post(f"/siparisler/{no}/durum", data={"durum": "kargoda"})
    kayit = siparis(app, no)
    assert (kayit["durum"], kayit["kargo_tarihi"]) == ("kargoda", date(2027, 1, 10))


def test_teslim_edilince_kargo_tarihi_degismez(app, client, ekle):
    no = ekle(tarih=date(2027, 1, 5), durum="kargoda", kargo_tarihi=date(2027, 1, 6))
    client.post(f"/siparisler/{no}/durum", data={"durum": "teslim_edildi"})
    kayit = siparis(app, no)
    assert (kayit["durum"], kayit["kargo_tarihi"]) == ("teslim_edildi", date(2027, 1, 6))


def test_izin_verilmeyen_durum_gecisi_reddedilir(app, client, ekle):
    no = ekle()
    cevap = client.post(f"/siparisler/{no}/durum", data={"durum": "teslim_edildi"})
    assert cevap.status_code == 400
    assert siparis(app, no)["durum"] == "hazirlaniyor"


def test_olmayan_siparis_404_doner(client):
    assert client.post("/siparisler/999999/durum", data={"durum": "kargoda"}).status_code == 404


def test_durum_degisince_filtre_korunur(client, ekle):
    no = ekle(pazaryeri="Etsy")
    cevap = client.post(f"/siparisler/{no}/durum?pazaryeri=Etsy", data={"durum": "kargoda"})
    assert cevap.location == "/?pazaryeri=Etsy"


# --- Sağlık kontrolü ve örnek veri ---


def test_saglik_kontrolu_veritabani_calisirken_200(client):
    assert client.get("/saglik").status_code == 200


def test_saglik_kontrolu_veritabani_yokken_503():
    app = create_app({"DATABASE_URL": "postgresql://yok@127.0.0.1:1/yok"})
    assert app.test_client().get("/saglik").status_code == 503


def test_sifirlama_ziyaretci_kaydini_siler_ornekleri_getirir(app, ekle):
    ekle(musteri="Ziyaretçi")
    app.test_cli_runner().invoke(args=["veri-sifirla"])
    with app.app_context():
        kayitlar = veritabani.siparisler()
    assert len(kayitlar) == len(ornek_veri.SIPARISLER)
    assert "Ziyaretçi" not in [k["musteri"] for k in kayitlar]


def test_hazirla_komutu_var_olan_kayitlara_dokunmaz(app, ekle):
    ekle(musteri="Ziyaretçi")
    app.test_cli_runner().invoke(args=["hazirla"])
    with app.app_context():
        assert [k["musteri"] for k in veritabani.siparisler()] == ["Ziyaretçi"]
