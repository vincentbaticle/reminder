# Bien : une seule table des équipes, relue en merge request
locals {
  teams = {
    "team-core" = { apps = ["expenses", "bi"] }
    "team-data" = { apps = ["expenses", "bi", "warehouse"] }
  }
  app_ids = {
    expenses  = data.okta_app_saml.expenses.id
    bi        = data.okta_app_saml.bi.id
    warehouse = data.okta_app_saml.warehouse.id
  }
  assignments = merge([
    for team, cfg in local.teams : {
      for app in cfg.apps : "${team}/${app}" => { team = team, app = app }
    }
  ]...)
}

# Bien : un groupe par équipe, protégé contre la destruction
resource "okta_group" "team" {
  for_each    = local.teams
  name        = each.key
  description = "Membres de ${each.key}, calculé depuis le SIRH"

  lifecycle {
    prevent_destroy = true
  }
}

# Bien : l'appartenance vient d'une règle sur l'attribut du SIRH, pas d'une liste
resource "okta_group_rule" "team" {
  for_each          = local.teams
  name              = "${each.key}-from-hris"
  status            = "ACTIVE"
  group_assignments = [okta_group.team[each.key].id]
  expression_type   = "urn:okta:expression:1.0"
  expression_value  = "user.department==\"${each.key}\""
}

# Bien : les applications sont affectées aux groupes, jamais aux personnes
resource "okta_app_group_assignment" "team" {
  for_each = local.assignments
  app_id   = local.app_ids[each.value.app]
  group_id = okta_group.team[each.value.team].id
}
