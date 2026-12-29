# Sipariş Takip

**Türkçe** | [English](README.en.md)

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

**Araçlar:** Python (Flask), PostgreSQL, Docker, GitHub Actions, Terraform, AWS (EC2, ECR, S3, CloudWatch, IAM), Caddy

## AWS'de nasıl yayınlanıyor?

![Mimari: kod GitHub Actions'tan geçip AWS'deki sunucuya ulaşır](docs/mimari.png)

1. `main` dalına kod gelir, GitHub Actions testleri çalıştırır.
2. Testler geçerse Docker paketi AWS'nin paket deposuna (ECR) yüklenir.
3. Sunucu yeni paketi indirip açar. Yeni sürüm açılmazsa kendiliğinden bir öncekine döner.

![Testler, Docker denemesi ve sunucuya yayın adımları yeşil](docs/yayin.png)

Görüntü 29 Aralık 2026'daki yayından. Masraf çıkarmamak için sunucu sürekli açık tutulmuyor, bu yüzden görüntüdeki adres kapalı olabilir.

| Yer | İşi |
| --- | --- |
| `terraform/main.tf` | Sunucu (EC2), güvenlik ayarları, paket deposu (ECR), yedek alanı (S3) |
| `terraform/izinler.tf` | Sunucunun ve GitHub'ın AWS'de neye izni olduğu |
| `terraform/izleme.tf` | Kayıtlar, site çökünce e-posta gönderen alarm (CloudWatch) |
| `sunucu/` | Sunucuda çalışan dosyalar: kurulum, yayın, nabız kontrolü, gece yedeği |

### Site çökerse nasıl anlaşılır?

Sunucu her dakika siteyi dışarıdaki bir ziyaretçi gibi dener ve sonucu CloudWatch'a yollar. Site 3 dakika açılmazsa alarm çalar ve e-posta gider. Aşağıda uygulama yüklenmeden önce alarm kırmızı, site açılınca yeşil:

![CloudWatch alarmı: site kapalıyken kırmızı, açılınca yeşil](docs/alarm.png)

### Güvenlik ve masraf

- **Anahtar saklanmaz:** GitHub, AWS'ye OIDC ile kısa süreli izin alarak bağlanır. Sunucuda SSH kapısı kapalıdır.
- **Masraf:** Sunucu sürekli açık tutulmaz. Gerektiğinde kurulur, iş bitince silinir.

### Kurma ve silme (AWS CloudShell)

```
git clone https://github.com/Mertixd/siparis_takip.git
cd siparis_takip/terraform
bash hazirla.sh
terraform plan
terraform apply
```

Sonra GitHub'da **Settings > Secrets and variables > Actions > Variables** altına iki değişken eklenir: `AWS_ROL` (`terraform apply` sonunda yazan `github_rolu` değeri) ve `YAYIN` (`acik`). Actions sayfasından "Testler" çalıştırılınca site yayına çıkar.

Her şeyi silmek için `YAYIN` değişkeni `kapali` yapılır ve `terraform destroy` çalıştırılır.

Terraform'un durum dosyası CloudShell'de durur. Tek kişilik bu proje için yeterli, ekip olsaydı S3'te tutulurdu.

## Notlar

- Bütün siparişler uydurma. Kargo süreleri de örnek, pazaryerlerinin gerçek kurallarını göstermez.
- Önceki sürüme dönme ve gece yedeği yazıldı, AWS'de henüz canlı denenmedi.
- Kod yapay zekâ (Claude) yardımıyla yazıldı.
