import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).parent


# Example: run lint-imports the way the CI runs it, at the project root
def lint_imports(project: Path) -> subprocess.CompletedProcess:
    return subprocess.run(["lint-imports", "--no-cache"], cwd=project, capture_output=True, text=True)


# Good: the current code respects the boundary, the CI passes
def test_current_code_respects_the_boundary():
    result = lint_imports(HERE)

    assert result.returncode == 0, result.stdout
    assert "1 kept, 0 broken" in result.stdout


# Good: a direct import of app.pricing.internal from app.orders fails the CI
def test_direct_import_of_internal_breaks_the_build(tmp_path):
    project = tmp_path / "project"
    shutil.copytree(HERE, project, ignore=shutil.ignore_patterns("__pycache__", ".import_linter_cache"))
    orders = project / "app" / "orders" / "__init__.py"
    orders.write_text("from app.pricing.internal import apply_grid\n" + orders.read_text(encoding="utf-8"))

    result = lint_imports(project)

    assert result.returncode == 1
    assert "0 kept, 1 broken" in result.stdout
    assert "app.orders is not allowed to import app.pricing.internal" in result.stdout


# Good: the business behaviour stays the same through the interface
def test_orders_and_billing_use_the_same_price():
    from app.billing import invoice_line
    from app.orders import order_total

    assert order_total({"book-42": 10, "pen-7": 1}) == 11750
    assert invoice_line({"book-42": 2}) == "Total: 2500 cents"
