import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).parent


# Example: a copy of the service in a temporary folder, to add a violation to it
def copy_service(tmp_path: Path, source: Path) -> Path:
    shutil.copytree(source / "orders", tmp_path / "orders")
    shutil.copy(source / "pyproject.toml", tmp_path / "pyproject.toml")
    return tmp_path


# Example: add an import line at the top of a module
def add_import(service: Path, module: str, line: str) -> None:
    path = service / module
    path.write_text(line + "\n" + path.read_text())


# Example: run import-linter in the service folder
def lint(service: Path) -> subprocess.CompletedProcess:
    return subprocess.run(["lint-imports", "--no-cache"], cwd=service, capture_output=True, text=True, check=False)


# Good: the rule really breaks when the domain imports the infrastructure
def test_domain_importing_infrastructure_breaks_the_rule(tmp_path):
    service = copy_service(tmp_path, HERE)
    forbidden = "from orders.infrastructure.sql_order_repository import SqlOrderRepository"
    add_import(service, "orders/domain/order.py", forbidden)
    result = lint(service)
    assert result.returncode != 0
    assert "orders.domain.order -> orders.infrastructure.sql_order_repository" in result.stdout


# Good: the rule breaks when the domain imports a technical library
def test_domain_importing_sqlalchemy_breaks_the_rule(tmp_path):
    service = copy_service(tmp_path, HERE)
    add_import(service, "orders/domain/order.py", "import sqlalchemy")
    result = lint(service)
    assert result.returncode != 0
    assert "orders.domain.order -> sqlalchemy" in result.stdout


# Good: the rule breaks when a layer imports a layer above it
def test_application_importing_http_breaks_the_layers(tmp_path):
    service = copy_service(tmp_path, HERE)
    add_import(service, "orders/application/confirm_order.py", "from orders.http.routes import post_confirm")
    result = lint(service)
    assert result.returncode != 0
    assert "orders.application.confirm_order -> orders.http.routes" in result.stdout


# Good: the frozen violations pass, a new violation breaks the CI
def test_baseline_tolerates_listed_violations_only(tmp_path):
    legacy = copy_service(tmp_path, HERE / "legacy")
    assert lint(legacy).returncode == 0, lint(legacy).stdout

    add_import(legacy, "orders/domain/invoice.py", "import sqlalchemy")
    result = lint(legacy)
    assert result.returncode != 0
    assert "orders.domain.invoice -> sqlalchemy" in result.stdout
