"""Print the offboarding plan of grace, from her line of the application inventory."""

from offboarding_plan import AppAccount, plan

# Exemple : les comptes de grace, tels que l'inventaire les décrit
GRACE_ACCOUNTS = [
    AppAccount("suite", has_sso=True, has_scim=True, sole_owner=False),
    AppAccount("tickets", has_sso=True, has_scim=True, sole_owner=False),
    AppAccount("bi", has_sso=True, has_scim=False, sole_owner=False),
    AppAccount("sondages", has_sso=False, has_scim=False, sole_owner=True),
]

if __name__ == "__main__":
    for task in plan("grace@acme.example", "ada@acme.example", GRACE_ACCOUNTS, legal_hold=False):
        print(f"{task.when:<10}{task.action}")
