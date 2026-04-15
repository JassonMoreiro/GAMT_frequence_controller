import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, field_validator

from .sheets import registrar_presenca

app = FastAPI()

ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:8001").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


class RegistroRequest(BaseModel):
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


@app.post("/registrar")
async def registrar(req: RegistroRequest):
    resultado = registrar_presenca(req.model_dump())
    return {"resultado": resultado}
