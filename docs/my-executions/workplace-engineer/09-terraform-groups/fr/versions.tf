# Bien : versions de Terraform et du fournisseur Okta figées
terraform {
  required_version = "~> 1.9.0"
  required_providers {
    okta = {
      source  = "okta/okta"
      version = "4.20.0"
    }
  }
}
