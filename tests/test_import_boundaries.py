from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RULES = {
    "providers": ("processors", "storage", "interfaces"),
    "processors": ("providers",),
    "storage": ("providers",),
}


def _imports(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    found: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            found.add(node.module.split(".")[0])
    return found


def _python_files(package: str) -> list[Path]:
    package_path = ROOT / package
    if not package_path.exists():
        return []
    return [path for path in package_path.rglob("*.py") if "__pycache__" not in path.parts]


def test_modules_do_not_import_forbidden_layers():
    violations: list[str] = []
    for package, forbidden_roots in RULES.items():
        for path in _python_files(package):
            imported_roots = _imports(path)
            for forbidden in forbidden_roots:
                if forbidden in imported_roots:
                    rel = path.relative_to(ROOT)
                    violations.append(f"{rel} imports forbidden layer {forbidden}")

    assert violations == []


def _python_files(package: str) -> list[Path]:
    package_path = ROOT / package
    if not package_path.exists():
        return []
    return [path for path in package_path.rglob("*.py") if "__pycache__" not in path.parts]


def test_modules_do_not_import_forbidden_layers():
    violations: list[str] = []
    for package, forbidden_roots in RULES.items():
        for path in _python_files(package):
            imported_roots = _imports(path)
            for forbidden in forbidden_roots:
                if forbidden in imported_roots:
                    rel = path.relative_to(ROOT)
                    violations.append(f"{rel} imports forbidden layer {forbidden}")

    assert violations == []


def _python_files(package: str) -> list[Path]:
    package_path = ROOT / package
    if not package_path.exists():
        return []
    return [path for path in package_path.rglob("*.py") if "__pycache__" not in path.parts]


def test_modules_do_not_import_forbidden_layers():
    violations: list[str] = []
    for package, forbidden_roots in RULES.items():
        for path in _python_files(package):
            imported_roots = _imports(path)
            for forbidden in forbidden_roots:
                if forbidden in imported_roots:
                    rel = path.relative_to(ROOT)
                    violations.append(f"{rel} imports forbidden layer {forbidden}")

    assert violations == []
