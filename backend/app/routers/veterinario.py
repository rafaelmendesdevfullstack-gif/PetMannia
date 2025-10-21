from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session
from .. import database
from ..crud.veterinario import create_vet, get_vets
from ..schemas_agenda import VeterinarioCreate, VeterinarioRead
from ..models_agenda import Veterinario
from ..crud.veterinario import get_vet, update_vet, delete_vet

router = APIRouter(prefix="/veterinarios", tags=["Veterinarios"])

@router.post("/", response_model=VeterinarioRead)
def post_vet(vet: VeterinarioCreate, db: Session = Depends(database.get_session)):
    model = Veterinario(nome=vet.nome, crm=vet.crm, telefone=vet.telefone)
    return create_vet(db, model)

@router.get("/", response_model=list[VeterinarioRead])
def list_vets(db: Session = Depends(database.get_session)):
    return get_vets(db)


@router.get("/{vet_id}", response_model=VeterinarioRead)
def get_vet_by_id(vet_id: int, db: Session = Depends(database.get_session)):
    v = get_vet(db, vet_id)
    if not v:
        raise HTTPException(status_code=404, detail="Veterinário não encontrado")
    return v


@router.put("/{vet_id}", response_model=VeterinarioRead)
def put_vet(vet_id: int, vet: VeterinarioCreate, db: Session = Depends(database.get_session)):
    updated = update_vet(db, vet_id, vet.dict())
    if not updated:
        raise HTTPException(status_code=404, detail="Veterinário não encontrado")
    return updated


@router.delete("/{vet_id}")
def del_vet(vet_id: int, db: Session = Depends(database.get_session)):
    ok = delete_vet(db, vet_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Veterinário não encontrado")
    return {"ok": True}
