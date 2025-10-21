from typing import Optional
from pydantic import BaseModel
from datetime import datetime

# ==================================
# Schemas Pydantic (Validação de Entrada/Saída)
# ==================================

# -----------------
# Pet Schemas
# -----------------

class PetBase(BaseModel):
    nome: str
    especie: str
    raca: Optional[str] = None
    porte: str
    idade: int
    nome_dono: str
    telefone_dono: str

class PetCreate(PetBase):
    pass

class PetUpdate(PetBase):
    nome: Optional[str] = None
    especie: Optional[str] = None
    porte: Optional[str] = None
    idade: Optional[int] = None
    nome_dono: Optional[str] = None
    telefone_dono: Optional[str] = None

class PetResponse(PetBase):
    id: int
    data_cadastro: datetime

    class Config:
        from_attributes = True