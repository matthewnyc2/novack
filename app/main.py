from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api import api_router
from app.core.config import get_config
from app.core.http import ProviderHTTPError, ProviderServiceError, provider_error_payload

config = get_config()

app = FastAPI(title="NOVACK Backend", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.cors_allow_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


@app.exception_handler(ProviderServiceError)
@app.exception_handler(ProviderHTTPError)
async def provider_service_error_handler(
    request: Request, exc: ProviderHTTPError
) -> JSONResponse:
    payload = provider_error_payload(exc)
    return JSONResponse(status_code=exc.response.status_code, content=payload)
