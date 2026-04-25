from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from typing import Literal

from core.bus import Bus

ProviderHealthStatus = Literal["ready", "degraded", "unavailable", "unknown"]


@dataclass(frozen=True, slots=True)
class ProviderHealth:
    provider: str
    status: ProviderHealthStatus
    capabilities: tuple[str, ...]
    checked_at: datetime
    last_success: datetime | None = None
    last_error: str | None = None
    detail: str = ""
    metadata: dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> dict[str, object]:
        payload = asdict(self)
        payload["checked_at"] = self.checked_at.isoformat()
        payload["last_success"] = self.last_success.isoformat() if self.last_success else None
        payload["capabilities"] = list(self.capabilities)
        return payload


def provider_health_from_registry(bus: Bus, provider_name: str) -> ProviderHealth:
    name = provider_name.strip().lower()
    checked_at = datetime.now(UTC)
    if name not in bus.providers.descriptors:
        return ProviderHealth(
            provider=name,
            status="unknown",
            capabilities=(),
            checked_at=checked_at,
            last_error="provider is not registered",
            detail="Provider is not present in the registry.",
        )

    descriptor = bus.providers.get_descriptor(name)
    capabilities = tuple(capability.value for capability in descriptor.capabilities)
    return ProviderHealth(
        provider=name,
        status="ready",
        capabilities=capabilities,
        checked_at=checked_at,
        detail="Provider is registered. Live fetch health is not tracked yet.",
        metadata={"version": descriptor.version},
    )


def source_health_report(bus: Bus) -> tuple[ProviderHealth, ...]:
    return tuple(provider_health_from_registry(bus, name) for name in bus.providers.provider_names())
