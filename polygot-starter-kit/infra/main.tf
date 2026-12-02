terraform {
  required_version = ">= 1.6"

  # OSS-first, cloud-agnostic. No paid managed services are required.
  # The only unavoidable paid dependency is compute (any cloud VM or on-prem).
  required_providers {
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 2.0"
    }
    helm = {
      source  = "hashicorp/helm"
      version = "~> 2.0"
    }
  }
}

# Self-hosted Kubernetes (k3s/k8s) is the default target.
provider "kubernetes" {
  config_path = "~/.kube/config"
}

provider "helm" {
  kubernetes {
    config_path = "~/.kube/config"
  }
}

# Optional paid managed Kubernetes (unavoidable only if self-hosting is not viable):
# provider "aws" { region = "us-east-1" }   # EKS
# provider "google" { project = "..." }      # GKE
resource "kubernetes_namespace" "aegis" {
  metadata {
    name = var.namespace
  }
}

resource "helm_release" "aegis" {
  name       = "aegis"
  namespace  = kubernetes_namespace.aegis.metadata[0].name
  chart      = "${path.module}/helm/aegis"
  depends_on = [kubernetes_namespace.aegis]

  values = [
    yamlencode({
      environment = var.environment
      image = {
        repository = "aegis/aegis"
        tag        = var.image_tag
      }
    })
  ]
}
