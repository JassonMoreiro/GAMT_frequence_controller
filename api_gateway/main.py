import re

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, field_validator
import requests

app = FastAPI()

origins = ["*"]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["*"])

CPF_PATTERN = re.compile(r"^\d{3}\.\d{3}\.\d{3}-\d{2}$")
HORARIO_PATTERN = re.compile(r"^\d{2}:\d{2}$")

PRESENCE_SERVICE_URL = "http://localhost:8003/registrar"


class PresencaRequest(BaseModel):
    cpf: str
    horario: str
    local: str | None = None

    @field_validator("cpf")
    @classmethod
    def validate_cpf(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("CPF é obrigatório.")
        if not CPF_PATTERN.match(v):
            raise ValueError(
                "CPF deve estar no formato 000.000.000-00."
            )
        return v

    @field_validator("horario")
    @classmethod
    def validate_horario(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Horário é obrigatório.")
        if not HORARIO_PATTERN.match(v):
            raise ValueError(
                "Horário deve estar no formato HH:MM."
            )
        return v


@app.get("/ping")
def ping():
    return {"message": "API Gateway funcionando!"}


@app.post("/registrar-presenca")
def registrar_presenca(dados: PresencaRequest):
    try:
        response = requests.post(
            PRESENCE_SERVICE_URL,
            json=dados.model_dump(),
            timeout=10,
        )
    except requests.ConnectionError:
        raise HTTPException(
            status_code=502,
            detail="Serviço de presença indisponível.",
        )
    except requests.Timeout:
        raise HTTPException(
            status_code=504,
            detail="Serviço de presença não respondeu a tempo.",
        )

    if response.status_code >= 500:
        raise HTTPException(
            status_code=502,
            detail="Erro interno no serviço de presença.",
        )

    try:
        body = response.json()
    except ValueError:
        raise HTTPException(
            status_code=502,
            detail="Resposta inválida do serviço de presença.",
        )

    return body
