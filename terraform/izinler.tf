# Kim ne yapabilir? Herkese yalnızca işi için gereken izin verilir.

data "aws_caller_identity" "ben" {}

# --- Sunucunun izinleri ---

resource "aws_iam_role" "sunucu" {
  name = "${local.ad}-sunucu"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Action    = "sts:AssumeRole"
      Principal = { Service = "ec2.amazonaws.com" }
    }]
  })
}

resource "aws_iam_instance_profile" "sunucu" {
  name = "${local.ad}-sunucu"
  role = aws_iam_role.sunucu.name
}

# SSH yerine Session Manager: anahtar dosyası ve açık kapı gerekmez.
resource "aws_iam_role_policy_attachment" "ssm" {
  role       = aws_iam_role.sunucu.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
}

resource "aws_iam_role_policy" "sunucu" {
  name = "calisma-izinleri"
  role = aws_iam_role.sunucu.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid      = "EcrGiris"
        Effect   = "Allow"
        Action   = "ecr:GetAuthorizationToken"
        Resource = "*"
      },
      {
        Sid      = "PaketIndir"
        Effect   = "Allow"
        Action   = ["ecr:BatchGetImage", "ecr:GetDownloadUrlForLayer", "ecr:BatchCheckLayerAvailability"]
        Resource = aws_ecr_repository.uygulama.arn
      },
      {
        Sid      = "LogYaz"
        Effect   = "Allow"
        Action   = ["logs:CreateLogStream", "logs:PutLogEvents"]
        Resource = "${aws_cloudwatch_log_group.uygulama.arn}:*"
      },
      {
        Sid       = "NabizGonder"
        Effect    = "Allow"
        Action    = "cloudwatch:PutMetricData"
        Resource  = "*"
        Condition = { StringEquals = { "cloudwatch:namespace" = "SiparisTakip" } }
      },
      {
        Sid      = "YedekYaz"
        Effect   = "Allow"
        Action   = "s3:PutObject"
        Resource = "${aws_s3_bucket.yedek.arn}/*"
      },
    ]
  })
}

# --- GitHub Actions'ın izinleri ---
# GitHub'da AWS anahtarı saklanmaz. GitHub her çalışmada kimliğini kanıtlar (OIDC),
# AWS de ona kısa süreli bir izin verir.

resource "aws_iam_openid_connect_provider" "github" {
  count = var.github_kimligi_var ? 0 : 1

  url            = "https://token.actions.githubusercontent.com"
  client_id_list = ["sts.amazonaws.com"]
}

locals {
  github_kimligi = "arn:aws:iam::${data.aws_caller_identity.ben.account_id}:oidc-provider/token.actions.githubusercontent.com"

  depo_sahibi = split("/", var.depo)[0]
  depo_adi    = split("/", var.depo)[1]
}

resource "aws_iam_role" "github" {
  name = "${local.ad}-github"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Action    = "sts:AssumeRoleWithWebIdentity"
      Principal = { Federated = local.github_kimligi }
      Condition = {
        StringEquals = {
          "token.actions.githubusercontent.com:aud" = "sts.amazonaws.com"
          # Yalnızca bu deponun main dalı. 15 Temmuz 2026'dan sonra açılan depolarda
          # GitHub kimliğe değişmez numaraları da ekliyor.
          "token.actions.githubusercontent.com:sub" = join("", [
            "repo:${local.depo_sahibi}@${var.depo_sahibi_no}",
            "/${local.depo_adi}@${var.depo_no}:ref:refs/heads/main",
          ])
        }
      }
    }]
  })

  depends_on = [aws_iam_openid_connect_provider.github]
}

resource "aws_iam_role_policy" "github" {
  name = "yayin-izinleri"
  role = aws_iam_role.github.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid      = "EcrGirisVeSunucuyuBul"
        Effect   = "Allow"
        Action   = ["ecr:GetAuthorizationToken", "ec2:DescribeInstances", "ssm:GetCommandInvocation"]
        Resource = "*"
      },
      {
        Sid    = "PaketYukle"
        Effect = "Allow"
        Action = [
          "ecr:BatchCheckLayerAvailability", "ecr:BatchGetImage", "ecr:CompleteLayerUpload",
          "ecr:DescribeImages", "ecr:GetDownloadUrlForLayer", "ecr:InitiateLayerUpload",
          "ecr:PutImage", "ecr:UploadLayerPart",
        ]
        Resource = aws_ecr_repository.uygulama.arn
      },
      {
        # GitHub sunucuda istediği komutu değil, yalnızca yayın komutunu çalıştırabilir.
        Sid      = "YalnizYayinKomutu"
        Effect   = "Allow"
        Action   = "ssm:SendCommand"
        Resource = [aws_ssm_document.yayinla.arn, aws_instance.sunucu.arn]
      },
    ]
  })
}

resource "aws_ssm_document" "yayinla" {
  name            = "${local.ad}-yayinla"
  document_type   = "Command"
  document_format = "JSON"
  content = jsonencode({
    schemaVersion = "2.2"
    description   = "Verilen surumu yayina alir"
    parameters = {
      Etiket = {
        type           = "String"
        description    = "Git kayit numarasi"
        allowedPattern = "^[0-9a-f]{40}$"
      }
    }
    mainSteps = [{
      action = "aws:runShellScript"
      name   = "yayinla"
      inputs = {
        timeoutSeconds = "900"
        runCommand     = ["/opt/siparis/yayinla.sh {{ Etiket }}"]
      }
    }]
  })
}
