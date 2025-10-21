from typing import List
from sqlmodel import Session, select
from ..models_agenda import Veterinario

def create_vet(session: Session, vet: Veterinario) -> Veterinario:
    session.add(vet)
    session.commit()
    session.refresh(vet)
    return vet

def get_vets(session: Session) -> List[Veterinario]:
    return session.exec(select(Veterinario)).all()

def get_vet(session: Session, vet_id: int) -> Veterinario | None:
    return session.get(Veterinario, vet_id)

def update_vet(session: Session, vet_id: int, data: dict) -> Veterinario | None:
    vet = session.get(Veterinario, vet_id)
    if not vet:
        return None
    for k, v in data.items():
        setattr(vet, k, v)
    session.add(vet)
    session.commit()
    session.refresh(vet)
    return vet

def delete_vet(session: Session, vet_id: int) -> bool:
    vet = session.get(Veterinario, vet_id)
    if not vet:
        return False
    session.delete(vet)
    session.commit()
    return True
