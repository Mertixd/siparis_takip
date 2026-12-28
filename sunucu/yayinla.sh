#!/bin/bash
# Verilen sürümü yayına alır. Yeni sürüm açılmazsa bir öncekine geri döner.
# Kullanım: yayinla.sh <40 haneli git kayıt numarası>
set -euo pipefail
export HOME=/root
cd /opt/siparis

yeni=${1:-}
[[ $yeni =~ ^[0-9a-f]{40}$ ]] || { echo "Sürüm numarası geçersiz."; exit 2; }

# Sunucu yeni açıldıysa kurulumun bitmesini bekle (en çok 10 dakika).
for _ in $(seq 120); do [ -f .hazir ] && break; sleep 5; done
[ -f .hazir ] || { echo "Sunucu kurulumu bitmemiş. /var/log/cloud-init-output.log dosyasına bakın."; exit 1; }

# Aynı anda iki yayın yapılmasın.
exec 9> /run/siparis-yayin.lock
flock 9

ayar() { sed -n "s/^$1=//p" .env; }

surumu_ac() {
  sed -i "s/^ETIKET=.*/ETIKET=$1/" .env &&
    docker compose up --detach --wait --wait-timeout 240
}

eski=$(ayar ETIKET)
imaj=$(ayar IMAJ)
aws ecr get-login-password --region "$(ayar BOLGE)" |
  docker login --username AWS --password-stdin "${imaj%%/*}" 2> /dev/null

if surumu_ac "$yeni"; then
  docker image prune --all --force > /dev/null
  echo "Yayında: $yeni"
  exit 0
fi

echo "Yeni sürüm açılmadı. Son kayıtlar:"
docker compose logs --tail 30 web || true
if [ -n "$eski" ] && [ "$eski" != "$yeni" ]; then
  echo "Önceki sürüme dönülüyor: $eski"
  surumu_ac "$eski"
fi
exit 1
