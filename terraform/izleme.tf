# İzleme: uygulama kayıtları, "site ayakta mı" ölçümü ve e-posta uyarısı.

resource "aws_cloudwatch_log_group" "uygulama" {
  name              = "/${local.ad}"
  retention_in_days = 7
}

resource "aws_sns_topic" "uyari" {
  name = "${local.ad}-uyari"
}

# AWS bu adrese bir onay e-postası yollar. Onaylanmadan uyarı gelmez.
resource "aws_sns_topic_subscription" "eposta" {
  topic_arn = aws_sns_topic.uyari.arn
  protocol  = "email"
  endpoint  = var.eposta
}

# Sunucu her dakika siteyi dener ve 1 (açık) ya da 0 (kapalı) yollar.
# Sunucu tamamen çökerse ölçüm de gelmez. Bu yüzden eksik ölçüm de arıza sayılır.
resource "aws_cloudwatch_metric_alarm" "site_coktu" {
  alarm_name          = "${local.ad}-site-coktu"
  alarm_description   = "Site 3 dakikadir acilmiyor. Ilk bakilacak yer: CloudWatch kayitlari /${local.ad}"
  namespace           = "SiparisTakip"
  metric_name         = "SiteAyakta"
  statistic           = "Maximum"
  period              = 60
  evaluation_periods  = 3
  comparison_operator = "LessThanThreshold"
  threshold           = 1
  treat_missing_data  = "breaching"
  alarm_actions       = [aws_sns_topic.uyari.arn]
  ok_actions          = [aws_sns_topic.uyari.arn]
}
