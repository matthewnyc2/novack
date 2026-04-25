from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass, field

from core.types import MarketData, ProviderDescriptor, ProviderResult

ProviderHandler = Callable[..., ProviderResult | Iterable[MarketData]]


class BusRegistrationError(ValueError):
    """Raised when a module attempts an invalid bus registration."""


@dataclass(slots=True)
class ProviderRegistry:
    descriptors: dict[str, ProviderDescriptor] = field(default_factory=dict)
    handlers: dict[str, ProviderHandler] = field(default_factory=dict)

    def register_provider(self, descriptor: ProviderDescriptor, handler: ProviderHandler) -> None:
        name = descriptor.name.strip().lower()
        if not name:
            raise BusRegistrationError("provider name is required")
        if name in self.descriptors:
            raise BusRegistrationError(f"provider already registered: {name}")
        self.descriptors[name] = descriptor
        self.handlers[name] = handler

    def provider_names(self) -> tuple[str, ...]:
        return tuple(sorted(self.descriptors))

    def get_descriptor(self, name: str) -> ProviderDescriptor:
        return self.descriptors[name.strip().lower()]

    def run(self, name: str, **kwargs: object) -> ProviderResult:
        normalized = name.strip().lower()
        handler = self.handlers[normalized]
        result = handler(**kwargs)
        if isinstance(result, ProviderResult):
            return result
        return ProviderResult(provider=normalized, records=tuple(result))


@dataclass(slots=True)
class Bus:
    providers: ProviderRegistry = field(default_factory=ProviderRegistry)


def create_bus() -> Bus:
    return Bus()
