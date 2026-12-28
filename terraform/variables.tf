variable "bolge" {
  description = "AWS bölgesi. eu-central-1, Frankfurt."
  type        = string
  default     = "eu-central-1"
}

variable "eposta" {
  description = "Site çökünce haber verilecek e-posta. terraform.tfvars dosyasına yazılır, GitHub'a gitmez."
  type        = string

  validation {
    condition     = can(regex("^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$", var.eposta))
    error_message = "Geçerli bir e-posta adresi yazın."
  }
}

variable "depo" {
  description = "Yayın yapmasına izin verilen GitHub deposu."
  type        = string
  default     = "Mertixd/siparis_takip"
}

variable "depo_sahibi_no" {
  description = "GitHub'ın depo sahibine verdiği değişmez numara."
  type        = number
}

variable "depo_no" {
  description = "GitHub'ın depoya verdiği değişmez numara."
  type        = number
}

variable "github_kimligi_var" {
  description = "AWS hesabında GitHub kimlik sağlayıcısı önceden kurulmuşsa true."
  type        = bool
  default     = false
}
