output "site" {
  description = "Uygulama yayınlanınca açılacak adres"
  value       = "https://siparis-${replace(aws_instance.sunucu.public_ip, ".", "-")}.sslip.io"
}

output "github_rolu" {
  description = "GitHub'da AWS_ROL değişkenine yazılacak değer"
  value       = aws_iam_role.github.arn
}
