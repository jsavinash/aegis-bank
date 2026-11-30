pluginManagement { includeBuild("../../build-logic") }
rootProject.name = "micro-services"
includeBuild("../../platforms")
include("payments", "api-gateway", "accounts", "cards", "billpay", "lending", "wealth", "insights", "credit", "security", "business", "treasury", "openbanking", "notifications", "documents", "rewards", "insurance", "kids", "privatebanking", "sustainability", "digitalassets", "merchant", "wallets", "inclusion", "specialty", "superapp", "emerging")
