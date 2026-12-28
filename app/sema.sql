-- Pazaryerleri ve her birinin kargoya verme süresi.
-- Süreler örnek değerdir, gerçek pazaryeri kurallarını göstermez.
CREATE TABLE IF NOT EXISTS pazaryerleri (
    id               integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    ad               text    NOT NULL UNIQUE,
    kargo_suresi_gun integer NOT NULL CHECK (kargo_suresi_gun > 0)
);

INSERT INTO pazaryerleri (ad, kargo_suresi_gun)
VALUES ('Etsy', 3), ('Hepsiburada', 1), ('N11', 3), ('Trendyol', 2)
ON CONFLICT (ad) DO NOTHING;

CREATE TABLE IF NOT EXISTS siparisler (
    id             integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    musteri        text          NOT NULL,
    urun           text          NOT NULL,
    tutar          numeric(10,2) NOT NULL CHECK (tutar > 0),
    pazaryeri_id   integer       NOT NULL REFERENCES pazaryerleri (id),
    durum          text          NOT NULL DEFAULT 'hazirlaniyor'
                   CHECK (durum IN ('hazirlaniyor', 'kargoda', 'teslim_edildi', 'iade')),
    siparis_tarihi date          NOT NULL,
    kargo_tarihi   date,
    -- Hazırlanan siparişin kargo tarihi olmaz, diğerlerinin olmak zorundadır.
    CHECK ((durum = 'hazirlaniyor') = (kargo_tarihi IS NULL))
);
