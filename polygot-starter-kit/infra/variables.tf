variable "namespace" {
  description = "Kubernetes namespace for the Aegis AI plane"
  type        = string
  default     = "aegis"
}

variable "environment" {
  description = "Deployment environment (dev/staging/prod)"
  type        = string
  default     = "dev"
}

variable "image_tag" {
  description = "Container image tag"
  type        = string
  default     = "local"
}