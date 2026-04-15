import re

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, field_validator

from .sheets import registrar_presenca

app = FastAPI()

CPF_PATTERN = re.compile(r"^\d{3}\.\d{3}\.\d{3}-\d{2}$")
HORARIO_PATTERN = re.compile(r"^\d{2}:\d{2}$")

# Habilita CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Em produção: defina seu domínio
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class RegistroRequest(BaseModel):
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


@app.post("/registrar")
def registrar(dados: RegistroRequest):
    try:
        resultado = registrar_presenca(dados.model_dump())
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Erro interno ao registrar presença.",
        )

    if resultado.get("erro"):
        raise HTTPException(
            status_code=resultado["status"],
            detail=resultado["mensagem"],
        )

    return {"resultado": resultado["mensagem"]}
