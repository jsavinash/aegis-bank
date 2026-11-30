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