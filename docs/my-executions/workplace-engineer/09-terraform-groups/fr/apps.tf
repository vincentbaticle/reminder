# Exemple : les applications existantes, retrouvées par leur nom (les blocs omis dans la page)
data "okta_app_saml" "expenses" {
  label = "expenses"
}

data "okta_app_saml" "bi" {
  label = "bi"
}

data "okta_app_saml" "warehouse" {
  label = "warehouse"
}
