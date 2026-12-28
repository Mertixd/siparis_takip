#!/bin/bash
# Her gece: önce veritabanının yedeğini S3'e yollar, sonra örnek verileri geri yükler.
# Yedek alınamazsa sıfırlama yapılmaz.
set -euo pipefail
export HOME=/root
cd /opt/siparis

ayar() { sed -n "s/^$1=//p" .env; }

yedek=$(mktemp)
trap 'rm -f "$yedek"' EXIT

docker compose exec -T db pg_dump --username siparis siparis | gzip > "$yedek"
aws s3 cp --region "$(ayar BOLGE)" --only-show-errors "$yedek" \
  "s3://$(ayar YEDEK_KOVASI)/$(TZ=Europe/Istanbul date +%F).sql.gz"

docker compose exec -T web flask veri-sifirla
