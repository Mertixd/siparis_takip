#!/bin/bash
# Her dakika siteyi dışarıdaki bir ziyaretçi gibi dener, sonucu CloudWatch'a yollar.
set -uo pipefail
cd /opt/siparis || exit 1

ayar() { sed -n "s/^$1=//p" .env; }

ayakta=0
curl -fsS --max-time 10 --output /dev/null "https://$(ayar SITE_ADRESI)/saglik" && ayakta=1

aws cloudwatch put-metric-data --region "$(ayar BOLGE)" \
  --namespace SiparisTakip --metric-name SiteAyakta --value "$ayakta"
