output "namespace" {
  value = kubernetes_namespace.aegis.metadata[0].name
}

output "helm_release" {
  value = helm_release.aegis.name
}