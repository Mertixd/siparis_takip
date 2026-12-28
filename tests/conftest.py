"""Testlerin ortak hazırlığı: boş bir test veritabanı ve sabit bir "bugün"."""

import os
from datetime import date

import pytest

from app import create_app, veritabani

BUGUN = date(2027, 1, 10)


@pytest.fixture
def app():
    # Testler tabloları sildiği için ayrı bir veritabanı adresi zorunlu.
    adres = os.environ.get("TEST_DATABASE_URL")
    if not adres:
        pytest.fail("TEST_DATABASE_URL tanımlı değil. README'deki test komutunu kullanın.")
    app = create_app({"DATABASE_URL": adres, "BUGUN": lambda: BUGUN, "TESTING": True})
    with app.app_context():
        veritabani.semayi_kur()
        veritabani.siparisleri_sil()
    return app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def ekle(app):
    """Kısa yoldan sipariş ekler ve numarasını döndürür."""

    def _ekle(musteri="Deneme M.", pazaryeri="Trendyol", tarih=BUGUN, **diger):
        with app.app_context():
            return veritabani.siparis_ekle(
                musteri=musteri,
                urun=diger.get("urun", "Seramik kupa"),
                tutar=diger.get("tutar", 100),
                pazaryeri_id=veritabani.pazaryeri_id(pazaryeri),
                siparis_tarihi=tarih,
                durum=diger.get("durum", "hazirlaniyor"),
                kargo_tarihi=diger.get("kargo_tarihi"),
            )

    return _ekle
