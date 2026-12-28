"""Uydurma örnek siparişler. Hiçbiri gerçek bir kişiye veya şirkete ait değildir.

Tarihler "bugünden kaç gün önce" diye tutulur. Böylece örnekler ne zaman
yüklenirse yüklensin ekranda hep geciken, yaklaşan ve zamanında giden sipariş olur.
"""

from datetime import timedelta

# müşteri, ürün, tutar, pazaryeri, durum, kaç gün önce sipariş verildi, kaç gün önce kargolandı
SIPARISLER = [
    ("Ayşe K.", "Seramik kupa, 2'li", 389.90, "Trendyol", "hazirlaniyor", 4, None),
    ("Mehmet T.", "Ahşap kesme tahtası", 549.00, "Hepsiburada", "hazirlaniyor", 2, None),
    ("Emily R.", "Makrome duvar süsü", 1290.00, "Etsy", "hazirlaniyor", 3, None),
    ("Zeynep A.", "Keten masa örtüsü", 720.50, "Trendyol", "hazirlaniyor", 2, None),
    ("Burak Ş.", "Kokulu mum, lavanta", 215.00, "Hepsiburada", "hazirlaniyor", 1, None),
    ("Elif D.", "Örgü sepet", 465.00, "N11", "hazirlaniyor", 2, None),
    ("Can Ö.", "Bez çanta", 180.00, "Trendyol", "hazirlaniyor", 1, None),
    ("Laura M.", "El yapımı defter", 640.00, "Etsy", "hazirlaniyor", 0, None),
    ("Selin Y.", "Pamuklu kırlent", 310.00, "N11", "hazirlaniyor", 0, None),
    ("Hakan B.", "Bambu saksı", 275.00, "Trendyol", "kargoda", 3, 1),
    ("Derya U.", "Seramik vazo", 830.00, "Hepsiburada", "kargoda", 3, 1),
    ("Tom H.", "Deri kitap ayracı", 350.00, "Etsy", "kargoda", 4, 2),
    ("Merve Ç.", "Ahşap çerçeve", 295.00, "N11", "kargoda", 5, 3),
    ("Oğuz P.", "Cam sürahi", 410.00, "Trendyol", "teslim_edildi", 6, 5),
    ("Nazlı E.", "Dokuma kilim, küçük", 1850.00, "Etsy", "teslim_edildi", 8, 4),
    ("Kerem G.", "Mutfak önlüğü", 260.00, "Hepsiburada", "teslim_edildi", 6, 5),
    ("Sarah W.", "Seramik tabak, 4'lü", 1420.00, "Etsy", "teslim_edildi", 8, 6),
    ("Pelin S.", "Peçete halkası, 6'lı", 340.00, "Trendyol", "iade", 7, 6),
]


def satirlar(bugun):
    for musteri, urun, tutar, pazaryeri, durum, siparis_once, kargo_once in SIPARISLER:
        yield {
            "musteri": musteri,
            "urun": urun,
            "tutar": tutar,
            "pazaryeri": pazaryeri,
            "durum": durum,
            "siparis_tarihi": bugun - timedelta(days=siparis_once),
            "kargo_tarihi": None if kargo_once is None else bugun - timedelta(days=kargo_once),
        }
