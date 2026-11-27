# Example: the existing applications, found by their name (the blocks left out of the page)
data "okta_app_saml" "expenses" {
  label = "expenses"
}

data "okta_app_saml" "bi" {
  label = "bi"
}

data "okta_app_saml" "warehouse" {
  label = "warehouse"
}
