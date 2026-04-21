from __future__ import annotations

from contextlib import asynccontextmanager
from typing import Any, AsyncIterator

import httpx
from pydantic import BaseModel

from app.models import ProviderErrorResponse


class ProviderHTTPError(Exception):
    def __init__(self, response: ProviderErrorResponse) -> None:
        self.response = response
        super().__init__(response.detail)


class ProviderServiceError(ProviderHTTPError):
    pass


def _coerce_response_detail(response: httpx.Response) -> str:
    text = response.text.strip()
    if text:
        return text[:500]
    return "Provider returned an error response."


@asynccontextmanager
async def get_async_client(timeout_seconds: float) -> AsyncIterator[httpx.AsyncClient]:
    timeout = httpx.Timeout(
        timeout_seconds,
        connect=timeout_seconds,
        read=timeout_seconds,
        write=timeout_seconds,
        pool=timeout_seconds,
    )
    async with httpx.AsyncClient(timeout=timeout) as client:
        yield client


async def request_json(
    provider: str,
    method: str,
    url: str,
    *,
    timeout_seconds: float,
    params: dict[str, Any] | None = None,
    json: Any | None = None,
    headers: dict[str, str] | None = None,
) -> Any:
    async with get_async_client(timeout_seconds) as client:
        try:
            response = await client.request(
                method,
                url,
                params=params,
                json=json,
                headers=headers,
            )
            response.raise_for_status()
            try:
                return response.json()
            except ValueError as exc:
                raise ProviderServiceError(
                    ProviderErrorResponse(
                        provider=provider,
                        error="invalid_json",
                        detail=(
                            "Provider returned a non-JSON response for a successful request."
                        ),
                        status_code=502,
                    )
                ) from exc
        except httpx.TimeoutException as exc:
            raise ProviderServiceError(
                ProviderErrorResponse(
                    provider=provider,
                    error="timeout",
                    detail=f"Request to {url} timed out after {timeout_seconds} seconds.",
                    status_code=504,
                )
            ) from exc
        except httpx.HTTPStatusError as exc:
            status_code = exc.response.status_code
            detail = _coerce_response_detail(exc.response)
            raise ProviderServiceError(
                ProviderErrorResponse(
                    provider=provider,
                    error="http_status_error",
                    detail=detail,
                    status_code=status_code,
                )
            ) from exc
        except httpx.RequestError as exc:
            raise ProviderServiceError(
                ProviderErrorResponse(
                    provider=provider,
                    error="request_error",
                    detail=str(exc),
                    status_code=502,
                )
            ) from exc


def provider_error_payload(error: ProviderHTTPError) -> dict[str, Any]:
    response = error.response
    if isinstance(response, BaseModel):
        return response.model_dump(mode="json")
    return response
