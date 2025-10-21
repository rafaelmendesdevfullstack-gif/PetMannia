from typing import Optional
from sqlmodel import Field, SQLModel
from datetime import datetime

# ==================================
# Modelos de Dados (DB Tables)
# ==================================

# -----------------
# Animal (Pet)
# -----------------

class Pet(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    nome: str = Field(index=True)
    especie: str
    raca: Optional[str] = None
    porte: str
    idade: int
    nome_dono: str
    telefone_dono: str
    data_cadastro: datetime = Field(default_factory=datetime.utcnow)

    # Nota: Em um projeto real, 'dono' seria uma FK para uma tabela 'Dono',
    # e 'Atendimento' seria outra tabela com FK para 'Pet'.
    # Simplificamos aqui para manter o CRUD focado em 'Animal'.