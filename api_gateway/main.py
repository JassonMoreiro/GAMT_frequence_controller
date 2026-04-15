import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, field_validator
import requests

app = FastAPI()

ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:8001").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

PRESENCE_SERVICE_URL = os.getenv("PRESENCE_SERVICE_URL", "http://localhost:8003")


class PresencaRequest(BaseModel):
    cpf: str
    horario: str
    local: str = ""

    @field_validator("cpf")
    @classmethod
    def validate_cpf(cls, v: str) -> str:
        digits = v.replace(".", "").replace("-", "")
        if not digits.isdigit() or len(digits) != 11:
            raise ValueError("CPF must contain exactly 11 digits")
        return v


@app.get("/ping")
def ping():
    return {"message": "API Gateway funcionando!"}


@app.post("/registrar-presenca")
def registrar_presenca(dados: PresencaRequest):
    response = requests.post(
        f"{PRESENCE_SERVICE_URL}/registrar",
        json=dados.model_dump(),
    )
    return response.json()
