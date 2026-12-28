# Sipariş Takip'in AWS altyapısı. Sunucu elle değil, bu dosyalarla kurulur ve silinir.

terraform {
  required_version = ">= 1.9"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "6.75.0"
    }
  }
}

provider "aws" {
  region = var.bolge

  # Her parçaya aynı etiket: faturada ve listelerde projeyi ayırt etmek için.
  default_tags {
    tags = { Proje = local.ad }
  }
}

locals {
  ad = "siparis-takip"
}

# --- Ağ: AWS'nin hazır verdiği ağı kullanıyoruz ---

data "aws_vpc" "hazir" {
  default = true
}

data "aws_subnets" "hazir" {
  filter {
    name   = "vpc-id"
    values = [data.aws_vpc.hazir.id]
  }
  filter {
    name   = "default-for-az"
    values = ["true"]
  }
}

# Dışarıdan yalnızca web trafiği girebilir. SSH kapısı (22) hiç açılmaz.
resource "aws_security_group" "web" {
  name        = "${local.ad}-web"
  description = "Yalnizca http ve https"
  vpc_id      = data.aws_vpc.hazir.id
}

resource "aws_vpc_security_group_ingress_rule" "web" {
  for_each = { http = 80, https = 443 }

  security_group_id = aws_security_group.web.id
  description       = each.key
  cidr_ipv4         = "0.0.0.0/0"
  ip_protocol       = "tcp"
  from_port         = each.value
  to_port           = each.value
}

resource "aws_vpc_security_group_egress_rule" "hepsi" {
  security_group_id = aws_security_group.web.id
  cidr_ipv4         = "0.0.0.0/0"
  ip_protocol       = "-1"
}

# --- Docker paketlerinin deposu (ECR) ---

resource "aws_ecr_repository" "uygulama" {
  name                 = local.ad
  image_tag_mutability = "IMMUTABLE"
  force_delete         = true

  image_scanning_configuration {
    scan_on_push = true
  }
}

# Depo büyüyüp masraf çıkarmasın diye yalnızca son 5 sürüm tutulur.
resource "aws_ecr_lifecycle_policy" "son_bes" {
  repository = aws_ecr_repository.uygulama.name
  policy = jsonencode({
    rules = [{
      rulePriority = 1
      description  = "Son 5 surum"
      selection    = { tagStatus = "any", countType = "imageCountMoreThan", countNumber = 5 }
      action       = { type = "expire" }
    }]
  })
}

# --- Gece yedeklerinin yeri (S3) ---

resource "aws_s3_bucket" "yedek" {
  bucket_prefix = "${local.ad}-yedek-"
  force_destroy = true
}

resource "aws_s3_bucket_public_access_block" "yedek" {
  bucket                  = aws_s3_bucket.yedek.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_lifecycle_configuration" "yedek" {
  bucket = aws_s3_bucket.yedek.id

  rule {
    id     = "yedi-gun-sonra-sil"
    status = "Enabled"
    filter {}
    expiration {
      days = 7
    }
  }
}

# --- Sunucu (EC2) ---

data "aws_ssm_parameter" "amazon_linux" {
  name = "/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64"
}

locals {
  # Sunucu ilk açılışta bu dosyaları yazar, sonra kur.sh çalışır.
  sunucu_dosyalari = {
    for ad in ["compose.yaml", "Caddyfile", "kur.sh", "yayinla.sh", "nabiz.sh", "gece.sh"] :
    "/opt/siparis/${ad}" => file("${path.module}/../sunucu/${ad}")
  }
  zamanlayicilar = {
    for ad in ["siparis-nabiz.service", "siparis-nabiz.timer", "siparis-gece.service", "siparis-gece.timer"] :
    "/etc/systemd/system/${ad}" => file("${path.module}/../sunucu/${ad}")
  }
  ayarlar = {
    "/opt/siparis/ayarlar.env" = <<-AYAR
      BOLGE=${var.bolge}
      IMAJ=${aws_ecr_repository.uygulama.repository_url}
      EPOSTA=${var.eposta}
      YEDEK_KOVASI=${aws_s3_bucket.yedek.bucket}
    AYAR
  }

  ilk_acilis = "#cloud-config\n${yamlencode({
    write_files = [
      for yol, icerik in merge(local.sunucu_dosyalari, local.zamanlayicilar, local.ayarlar) : {
        path        = yol
        permissions = endswith(yol, ".sh") ? "0755" : "0644"
        content     = icerik
      }
    ]
    runcmd = [["/opt/siparis/kur.sh"]]
  })}"
}

resource "aws_instance" "sunucu" {
  ami                         = data.aws_ssm_parameter.amazon_linux.insecure_value
  instance_type               = "t3.micro"
  subnet_id                   = sort(data.aws_subnets.hazir.ids)[0]
  vpc_security_group_ids      = [aws_security_group.web.id]
  iam_instance_profile        = aws_iam_instance_profile.sunucu.name
  associate_public_ip_address = true

  user_data_base64            = base64gzip(local.ilk_acilis)
  user_data_replace_on_change = true

  # İşlemci sınırı aşılırsa ek ücret yazılmaz, sunucu yavaşlar.
  credit_specification {
    cpu_credits = "standard"
  }

  # Sunucunun yetkilerine kutuların içinden ulaşılamaz.
  metadata_options {
    http_tokens                 = "required"
    http_put_response_hop_limit = 1
  }

  # Sunucu silinince diski de silinir.
  root_block_device {
    volume_type           = "gp3"
    volume_size           = 10
    encrypted             = true
    delete_on_termination = true
  }

  tags = { Name = local.ad }

  lifecycle {
    ignore_changes = [ami]
  }

  # Sunucu açılır açılmaz bu izinlere ihtiyaç duyar.
  depends_on = [aws_iam_role_policy.sunucu, aws_iam_role_policy_attachment.ssm]
}
