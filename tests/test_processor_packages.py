from __future__ import annotations

import importlib


def test_processor_package_shells_import_without_side_effects() -> None:
    for module_name in ("processors", "processors.patterns", "processors.signals"):
        module = importlib.import_module(module_name)

        assert module is not None
