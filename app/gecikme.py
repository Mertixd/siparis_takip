"""Gecikme kuralı: bir siparişin kargoya yetişip yetişmeyeceğini hesaplar.

Bu dosya veritabanını ve web sayfasını bilmez, yalnızca tarihlerle çalışır.
Kuralı tek yerde tutmak hem test etmeyi hem değiştirmeyi kolaylaştırır.
"""

from datetime import date, timedelta

GECIKTI = "gecikti"
YAKLASIYOR = "yaklasiyor"
ZAMANI_VAR = "zamani_var"
KARGOLANDI = "kargolandi"

# Son güne bu kadar gün veya daha az kaldıysa sipariş sarı görünür.
UYARI_GUNU = 1


def son_kargo_gunu(siparis_tarihi: date, kargo_suresi_gun: int) -> date:
    return siparis_tarihi + timedelta(days=kargo_suresi_gun)


def risk(son_gun: date, kargo_tarihi: date | None, bugun: date) -> str:
    if kargo_tarihi is not None:
        return KARGOLANDI
    kalan = (son_gun - bugun).days
    if kalan < 0:
        return GECIKTI
    if kalan <= UYARI_GUNU:
        return YAKLASIYOR
    return ZAMANI_VAR


def zamaninda_orani(kargolananlar: list[tuple[date, date]]) -> int | None:
    """(son kargo günü, kargolandığı gün) çiftlerinden yüzde hesaplar."""
    if not kargolananlar:
        return None
    zamaninda = sum(1 for son_gun, kargo_gunu in kargolananlar if kargo_gunu <= son_gun)
    return round(100 * zamaninda / len(kargolananlar))


def ozet_cumlesi(bugun_son: int, geciken: int) -> str:
    if not bugun_son and not geciken:
        return "Bugün son günü olan ya da geciken sipariş yok."
    bas = (
        f"Bugün kargolanması gereken {bugun_son} sipariş var"
        if bugun_son
        else "Bugün son günü olan sipariş yok"
    )
    son = f"{geciken} sipariş gecikti" if geciken else "geciken yok"
    return f"{bas}, {son}."
