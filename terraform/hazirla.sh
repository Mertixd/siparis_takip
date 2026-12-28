#!/bin/bash
# AWS CloudShell'de Terraform'u hazırlar. AWS'de hiçbir şey kurmaz.
set -euo pipefail
cd "$(dirname "$0")"

SURUM=1.17.3
DEPO=Mertixd/siparis_takip

if ! "$HOME/.local/bin/terraform" version 2>/dev/null | grep -q "v$SURUM"; then
  echo "Terraform $SURUM indiriliyor..."
  gecici=$(mktemp -d)
  adres="https://releases.hashicorp.com/terraform/$SURUM"
  dosya="terraform_${SURUM}_linux_amd64.zip"
  curl -fsS --retry 3 -o "$gecici/$dosya" "$adres/$dosya"
  curl -fsS --retry 3 -o "$gecici/toplam" "$adres/terraform_${SURUM}_SHA256SUMS"
  # İndirilen dosya bozuk veya değiştirilmişse burada durur.
  (cd "$gecici" && grep " $dosya\$" toplam | sha256sum --check --quiet)
  mkdir -p "$HOME/.local/bin"
  unzip -qo "$gecici/$dosya" terraform -d "$HOME/.local/bin"
  rm -r "$gecici"
fi

# CloudShell'in kalıcı alanı 1 GB. Büyük eklentiler geçici alana konur.
mkdir -p /tmp/siparis-terraform
ln -sfn /tmp/siparis-terraform .terraform

if [ ! -f terraform.tfvars ]; then
  read -rp "Uyarı e-postaları hangi adrese gelsin? " eposta
  bilgi=$(curl -fsS --retry 3 "https://api.github.com/repos/$DEPO")
  if aws iam list-open-id-connect-providers --output text | grep -q token.actions.githubusercontent.com; then
    kimlik=true
  else
    kimlik=false
  fi
  cat > terraform.tfvars <<SON
eposta             = "$eposta"
depo_sahibi_no     = $(jq -e .owner.id <<<"$bilgi")
depo_no            = $(jq -e .id <<<"$bilgi")
github_kimligi_var = $kimlik
SON
fi

"$HOME/.local/bin/terraform" init -input=false
"$HOME/.local/bin/terraform" validate
echo
echo "Hazır. Ne kurulacağını görmek için: terraform plan"
