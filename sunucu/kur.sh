#!/bin/bash
# Sunucu ilk açıldığında bir kez çalışır: Docker'ı ve ayarları hazırlar.
set -euo pipefail
cd /opt/siparis

COMPOSE=v5.8.1

dnf install -y docker
systemctl enable --now docker

eklenti=/usr/local/lib/docker/cli-plugins
mkdir -p "$eklenti"
adres="https://github.com/docker/compose/releases/download/$COMPOSE/docker-compose-linux-x86_64"
(
  cd "$(mktemp -d)"
  curl -fsSL --retry 5 --retry-all-errors -O "$adres" -O "$adres.sha256"
  sha256sum --check docker-compose-linux-x86_64.sha256
  install -m 0755 docker-compose-linux-x86_64 "$eklenti/docker-compose"
)

# 1 GB bellek dar gelirse diskten destek alınır.
dd if=/dev/zero of=/swapfile bs=1M count=1024 status=none
chmod 600 /swapfile
mkswap /swapfile
swapon /swapfile
echo "/swapfile none swap sw 0 0" >> /etc/fstab

# Sunucunun IP adresinden ücretsiz bir site adı: 1.2.3.4 -> siparis-1-2-3-4.sslip.io
jeton=$(curl -fsS -X PUT -H "X-aws-ec2-metadata-token-ttl-seconds: 60" http://169.254.169.254/latest/api/token)
ip=$(curl -fsS -H "X-aws-ec2-metadata-token: $jeton" http://169.254.169.254/latest/meta-data/public-ipv4)

# Veritabanı şifresi burada üretilir. GitHub'da da Terraform kayıtlarında da yer almaz.
umask 077
{
  cat ayarlar.env
  echo "SITE_ADRESI=siparis-${ip//./-}.sslip.io"
  echo "POSTGRES_PASSWORD=$(openssl rand -hex 24)"
  echo "ETIKET="
} > .env

systemctl daemon-reload
systemctl enable --now siparis-nabiz.timer siparis-gece.timer
touch .hazir
