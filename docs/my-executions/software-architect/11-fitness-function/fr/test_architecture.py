import subprocess


# Bien : la règle tourne avec les autres tests et casse la CI
def test_architecture_contracts_are_kept():
    result = subprocess.run(
        ["lint-imports"], capture_output=True, text=True, check=False
    )
    assert result.returncode == 0, result.stdout
