"""Gecikme kuralının testleri. Veritabanı gerekmez."""

from datetime import date

import pytest

from app import gecikme

BUGUN = date(2027, 1, 10)


def test_son_kargo_gunu_siparis_tarihine_sure_eklenerek_bulunur():
    assert gecikme.son_kargo_gunu(date(2027, 1, 30), 3) == date(2027, 2, 2)


@pytest.mark.parametrize(
    ("son_gun", "beklenen"),
    [
        (date(2027, 1, 9), gecikme.GECIKTI),
        (date(2027, 1, 10), gecikme.YAKLASIYOR),
        (date(2027, 1, 11), gecikme.YAKLASIYOR),
        (date(2027, 1, 12), gecikme.ZAMANI_VAR),
    ],
)
def test_bekleyen_siparisin_riski_kalan_gune_gore_belirlenir(son_gun, beklenen):
    assert gecikme.risk(son_gun, kargo_tarihi=None, bugun=BUGUN) == beklenen


def test_kargolanan_siparis_artik_risk_tasimaz():
    assert gecikme.risk(date(2027, 1, 1), date(2027, 1, 5), BUGUN) == gecikme.KARGOLANDI


def test_zamaninda_kargo_orani_yuzde_olarak_hesaplanir():
    # (son kargo günü, kargolandığı gün): ilk ikisi zamanında, üçüncüsü bir gün geç
    kargolananlar = [
        (date(2027, 1, 8), date(2027, 1, 7)),
        (date(2027, 1, 8), date(2027, 1, 8)),
        (date(2027, 1, 8), date(2027, 1, 9)),
    ]
    assert gecikme.zamaninda_orani(kargolananlar) == 67


def test_hic_kargo_yoksa_oran_hesaplanmaz():
    assert gecikme.zamaninda_orani([]) is None


@pytest.mark.parametrize(
    ("bugun_son", "geciken", "beklenen"),
    [
        (3, 2, "Bugün kargolanması gereken 3 sipariş var, 2 sipariş gecikti."),
        (3, 0, "Bugün kargolanması gereken 3 sipariş var, geciken yok."),
        (0, 2, "Bugün son günü olan sipariş yok, 2 sipariş gecikti."),
        (0, 0, "Bugün son günü olan ya da geciken sipariş yok."),
    ],
)
def test_ozet_cumlesi(bugun_son, geciken, beklenen):
    assert gecikme.ozet_cumlesi(bugun_son, geciken) == beklenen
