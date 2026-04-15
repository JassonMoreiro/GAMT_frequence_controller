import os

from fastapi import FastAPI, HTTPException
import pyotp

app = FastAPI()

SECRET = os.getenv("TOTP_SECRET")
if not SECRET:
    SECRET = pyotp.random_base32()
    import warnings
    warnings.warn(
        "TOTP_SECRET not set — using a random secret. "
        "Set the TOTP_SECRET environment variable for production.",
        stacklevel=1,
    )

ADMIN_TOKEN = os.getenv("ADMIN_TOKEN", "")


@app.get("/generate-secret")
def generate_secret(token: str = ""):
    if not ADMIN_TOKEN or token != ADMIN_TOKEN:
        raise HTTPException(status_code=403, detail="Forbidden")
    return {"secret": SECRET}


@app.get("/verify")
def verify(code: str):
    totp = pyotp.TOTP(SECRET)
    return {"valid": totp.verify(code)}
