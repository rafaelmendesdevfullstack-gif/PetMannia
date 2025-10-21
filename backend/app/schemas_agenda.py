from typing import Optional
from pydantic import BaseModel
from datetime import datetime

class VeterinarioCreate(BaseModel):
    nome: str
    crm: Optional[str] = None
    telefone: Optional[str] = None

class VeterinarioRead(VeterinarioCreate):
    id: int

class AgendamentoCreate(BaseModel):
    pet_id: int
    tipo: str
    datetime: datetime
    vet: Optional[int] = None

class AgendamentoRead(AgendamentoCreate):
    id: int
