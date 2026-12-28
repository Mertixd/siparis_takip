"""Sipariş kuralları: durumlar, izin verilen geçişler ve form kontrolü."""

from datetime import date
from decimal import Decimal, InvalidOperation

DURUMLAR = {
    "hazirlaniyor": "Hazırlanıyor",
    "kargoda": "Kargoda",
    "teslim_edildi": "Teslim edildi",
    "iade": "İade",
}

# Bir sipariş hangi durumdan hangisine geçebilir?
GECISLER = {
    "hazirlaniyor": ["kargoda"],
    "kargoda": ["teslim_edildi", "iade"],
    "teslim_edildi": ["iade"],
    "iade": [],
}

EN_YUKSEK_TUTAR = Decimal("999999.99")


def _metin(form, alan, etiket, en_fazla, hatalar):
    deger = " ".join(form.get(alan, "").replace("\x00", "").split())
    if not deger:
        hatalar.append(f"{etiket} boş olamaz.")
    elif len(deger) > en_fazla:
        hatalar.append(f"{etiket} en fazla {en_fazla} karakter olabilir.")
    return deger


def _tutar(yazi, hatalar):
    """Türkçe yazımı kabul eder: 1.250,50 veya 1250,50."""
    yazi = yazi.strip()
    if "," in yazi:
        yazi = yazi.replace(".", "").replace(",", ".")
    try:
        tutar = Decimal(yazi)
    except InvalidOperation:
        tutar = None
    if tutar is None or not tutar.is_finite() or tutar != round(tutar, 2):
        hatalar.append("Tutarı 249,90 gibi yazın.")
    elif not 0 < tutar <= EN_YUKSEK_TUTAR:
        hatalar.append("Tutar 0 ile 999.999,99 arasında olmalı.")
    return tutar


def _tarih(yazi, bugun, hatalar):
    try:
        tarih = date.fromisoformat(yazi)
    except ValueError:
        hatalar.append("Sipariş tarihini seçin.")
        return None
    if tarih > bugun:
        hatalar.append("Sipariş tarihi gelecekte olamaz.")
    return tarih


def formu_kontrol_et(form, pazaryerleri, bugun):
    """(temiz veri, hata listesi) döndürür. Hata listesi boşsa veri kaydedilebilir."""
    hatalar = []
    veri = {
        "musteri": _metin(form, "musteri", "Müşteri adı", 80, hatalar),
        "urun": _metin(form, "urun", "Ürün", 120, hatalar),
        "tutar": _tutar(form.get("tutar", ""), hatalar),
        "pazaryeri": form.get("pazaryeri", ""),
        "siparis_tarihi": _tarih(form.get("siparis_tarihi", ""), bugun, hatalar),
    }
    if veri["pazaryeri"] not in pazaryerleri:
        hatalar.append("Pazaryerini listeden seçin.")
    return veri, hatalar
