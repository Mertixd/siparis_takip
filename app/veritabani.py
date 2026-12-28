"""Veritabanı işlemleri. Bütün SQL komutları bu dosyadadır.

Değerler SQL metnine eklenmez, %s ile ayrı gönderilir. Böylece bir ziyaretçi
forma SQL yazsa bile komut olarak çalışmaz (SQL injection koruması).
"""

from pathlib import Path

import psycopg
from flask import current_app
from psycopg.rows import dict_row


def baglan():
    return psycopg.connect(
        current_app.config["DATABASE_URL"], row_factory=dict_row, connect_timeout=3
    )


def calisiyor_mu() -> bool:
    try:
        with baglan() as bag:
            bag.execute("SELECT 1")
        return True
    except psycopg.OperationalError:
        return False


def semayi_kur():
    with baglan() as bag:
        bag.execute(Path(__file__).with_name("sema.sql").read_text(encoding="utf-8"))


def pazaryerleri() -> list[str]:
    with baglan() as bag:
        return [s["ad"] for s in bag.execute("SELECT ad FROM pazaryerleri ORDER BY ad")]


def pazaryeri_id(ad: str) -> int | None:
    with baglan() as bag:
        satir = bag.execute("SELECT id FROM pazaryerleri WHERE ad = %s", (ad,)).fetchone()
    return satir["id"] if satir else None


def siparisler() -> list[dict]:
    with baglan() as bag:
        return bag.execute(
            """
            SELECT s.id, s.musteri, s.urun, s.tutar, s.durum, s.siparis_tarihi, s.kargo_tarihi,
                   p.ad AS pazaryeri, p.kargo_suresi_gun
            FROM siparisler s
            JOIN pazaryerleri p ON p.id = s.pazaryeri_id
            ORDER BY s.id
            """
        ).fetchall()


def siparis_durumu(no: int) -> str | None:
    with baglan() as bag:
        satir = bag.execute("SELECT durum FROM siparisler WHERE id = %s", (no,)).fetchone()
    return satir["durum"] if satir else None


def siparis_ekle(
    musteri, urun, tutar, pazaryeri_id, siparis_tarihi, durum="hazirlaniyor", kargo_tarihi=None
) -> int:
    with baglan() as bag:
        return bag.execute(
            """
            INSERT INTO siparisler
                (musteri, urun, tutar, pazaryeri_id, siparis_tarihi, durum, kargo_tarihi)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING id
            """,
            (musteri, urun, tutar, pazaryeri_id, siparis_tarihi, durum, kargo_tarihi),
        ).fetchone()["id"]


def durumu_degistir(no: int, eski: str, yeni: str, bugun):
    """Kargo tarihi yalnızca bir kez, sipariş ilk kargoya verildiğinde yazılır."""
    with baglan() as bag:
        bag.execute(
            """
            UPDATE siparisler
            SET durum = %s, kargo_tarihi = COALESCE(kargo_tarihi, %s)
            WHERE id = %s AND durum = %s
            """,
            (yeni, bugun, no, eski),
        )


def siparisleri_sil():
    with baglan() as bag:
        bag.execute("TRUNCATE siparisler RESTART IDENTITY")
