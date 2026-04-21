from __future__ import annotations

from abc import ABC
from typing import Any

from app.core.config import AppConfig
from app.core.http import request_json


class ProviderBase(ABC):
    provider_name: str = "base"

    def __init__(self, config: AppConfig) -> None:
        self.config = config

    async def get_json(
        self,
        method: str,
        url: str,
        *,
        params: dict[str, Any] | None = None,
        json: Any | None = None,
        headers: dict[str, str] | None = None,
    ) -> Any:
        return await request_json(
            self.provider_name,
            method,
            url,
            timeout_seconds=self.config.provider_timeout_seconds,
            params=params,
            json=json,
            headers=headers,
        )

