# Sipariş Takip

[![Testler](https://github.com/Mertixd/siparis_takip/actions/workflows/test.yml/badge.svg)](https://github.com/Mertixd/siparis_takip/actions/workflows/test.yml)

Farklı pazaryerlerinden gelen siparişleri tek ekranda toplar ve kargosu gecikecek siparişi **gecikmeden önce** gösterir.

![Sipariş Takip ekranı](docs/ekran.png)

Geç kargolanan sipariş hem pazaryeri cezası hem müşteri şikâyeti demek. Sorunun tanımı, kuralları ve ölçüsü [ihtiyaç belgesinde](docs/ihtiyac-belgesi.md).

## Bilgisayarında çalıştır

Gereken tek program [Docker Desktop](https://www.docker.com/products/docker-desktop/).

1. `.env.example` dosyasını `.env` adıyla kopyala ve içindeki şifreyi değiştir. Bu adım yalnızca ilk seferde gerekir.
2. Uygulamayı başlat:

   ```
   docker compose up --build
   ```

3. Tarayıcıda http://localhost:8000 adresini aç.

| Komut | Ne yapar? |
| --- | --- |
| `docker compose run --rm test` | Bütün testleri çalıştırır |
| `docker compose exec web flask veri-sifirla` | Örnek siparişleri ilk hâline getirir |
| `docker compose down` | Uygulamayı kapatır, veriler kalır |
| `docker compose down --volumes` | Uygulamayı kapatır, verileri de siler |

## Nasıl çalışıyor?

| Yer | İşi |
| --- | --- |
| `app/gecikme.py` | Gecikme kuralı: son kargo günü, risk, zamanında kargo oranı |
| `app/siparis.py` | Sipariş durumları ve form kontrolü |
| `app/veritabani.py`, `app/sema.sql` | PostgreSQL tabloları ve SQL komutları |
| `app/__init__.py` | Web sayfaları ve `/saglik` kontrol adresi |
| `Dockerfile`, `compose.yaml` | Uygulama ve veritabanını birlikte paketleyip başlatır |
| `.github/workflows/test.yml` | Her değişiklikte testleri çalıştırır, sonra uygulamayı Docker ile açıp dener |

**Araçlar:** Python (Flask), PostgreSQL, Docker, GitHub Actions

## Sırada ne var?

- [ ] Terraform ile AWS sunucusu
- [ ] Testten geçen sürümün kendiliğinden yayına çıkması
- [ ] CloudWatch ile izleme, S3'e gece yedeği

## Notlar

- Bütün siparişler uydurma. Kargo süreleri de örnek, pazaryerlerinin gerçek kurallarını göstermez.
- Kod yapay zekâ (Claude) yardımıyla yazıldı.
