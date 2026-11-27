import subprocess


# Good: the rule runs with the other tests and breaks the CI
def test_architecture_contracts_are_kept():
    result = subprocess.run(
        ["lint-imports"], capture_output=True, text=True, check=False
    )
    assert result.returncode == 0, result.stdout
