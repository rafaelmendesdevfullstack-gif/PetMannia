from typing import Optional
from sqlmodel import SQLModel, Field
from datetime import datetime

class Veterinario(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    nome: str
    crm: Optional[str] = None
    telefone: Optional[str] = None

class Agendamento(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    pet_id: int
    tipo: str
    datetime: datetime
    vet: Optional[int] = None
