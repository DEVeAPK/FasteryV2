import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="FasteryV2 API", version="0.2.0")

origins = [x.strip() for x in os.getenv("CORS_ORIGINS", "*").split(",") if x.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins if origins else ["*"],
    allow_credentials=False,
    allow_methods=["GET", "OPTIONS"],
    allow_headers=["*"],
)

SERVERS = [
    {"id": "germany", "name": "Germany", "country": "DE", "priority": 1},
    {"id": "spain", "name": "Spain", "country": "ES", "priority": 2},
]

@app.get("/")
def root():
    return {"service": "FasteryV2 API", "status": "ok", "version": "0.2.0"}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/servers")
def servers():
    return {"servers": SERVERS}

@app.get("/vpn/config")
def vpn_config():
    """Anonymous endpoint for the shared VLESS profile.

    Configure SHARED_VLESS_URI in the hosting provider's secret environment settings.
    The URI is delivered to the client and therefore cannot be kept secret from users.
    """
    uri = os.getenv("SHARED_VLESS_URI", "").strip()
    if not uri:
        raise HTTPException(
            status_code=503,
            detail="VPN configuration is not configured on the server yet.",
        )
    if not uri.lower().startswith("vless://"):
        raise HTTPException(status_code=500, detail="SHARED_VLESS_URI must start with vless://")
    return {
        "mode": "shared",
        "servers": SERVERS,
        "config": {"type": "vless", "uri": uri},
    }

class ClientReport(BaseModel):
    platform: str | None = None
    app_version: str | None = None

@app.post("/client/report", status_code=202)
def client_report(report: ClientReport):
    # Anonymous diagnostics only; no account or personal identifier is stored.
    return {"accepted": True}
