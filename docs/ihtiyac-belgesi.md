# İhtiyaç belgesi: gecikme takibi

## Sorun

Birden fazla pazaryerinde satış yapan bir e-ticaret ekibi, siparişleri her pazaryerinin kendi panelinden takip ediyor. Her pazaryerinin kargoya verme süresi farklı. Süresi dolmak üzere olan sipariş bu yüzden gözden kaçabiliyor.

Geç kargolanan siparişin iki sonucu var:

- Pazaryeri satıcıya ceza uygulayabiliyor.
- Müşteri şikâyet ediyor.

## Kim kullanıyor?

| Kullanıcı | Sorusu |
| --- | --- |
| Siparişi hazırlayan kişi | Bugün önce hangisini kargolamalıyım? |
| Ekip sorumlusu | Kaç sipariş gecikti, bu hafta nasıl gidiyoruz? |

## Uygulama ne yapmalı?

| No | İhtiyaç | Nasıl anlaşılır? |
| --- | --- | --- |
| 1 | Bütün pazaryerlerinin siparişleri tek listede görünür | Liste dört pazaryerini birlikte gösterir |
| 2 | Her siparişin son kargo günü hesaplanır | Sipariş tarihi + pazaryerinin kargo süresi |
| 3 | Risk renkle görünür | Bugün veya yarın son gün: sarı. Son gün geçti: kırmızı |
| 4 | En acil sipariş en üstte durur | Kargo bekleyenler son güne göre sıralanır |
| 5 | Günün işi tek cümleyle yazar | Sayfanın başında bugün kargolanacak ve geciken sayısı |
| 6 | Liste pazaryerine, duruma ve gecikmeye göre daraltılır | Üç filtre birlikte çalışır |
| 7 | Siparişin durumu yalnızca doğru sırayla değişir | Hazırlanan sipariş kargolanmadan teslim edilemez |

Her maddenin karşılığı `tests` klasöründe otomatik test olarak yazılı.

## Neyi ölçüyoruz?

**Zamanında kargo oranı** = son 7 günde zamanında kargolanan sipariş ÷ son 7 günde kargolanan bütün siparişler.

Zamanında demek, siparişin son kargo gününde veya daha önce kargoya verilmesi demek. Son 7 güne bugün de dahil. Hiç kargo yoksa oran yazılmaz, çünkü %0 yanlış bir izlenim verir.

## Kapsam dışı ve varsayımlar

- Gerçek pazaryeri bağlantısı, ödeme ve üyelik yok.
- Kargo süreleri örnek değerdir, pazaryerlerinin gerçek kuralları değildir.
- Süre takvim günüyle hesaplanır. Hafta sonu ve resmî tatiller hesaba katılmaz.
- Bütün siparişler uydurmadır.
