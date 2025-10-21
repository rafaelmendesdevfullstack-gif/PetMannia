from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session
from .. import database
from ..crud.agendamento import create_agendamento, get_agendamentos, find_conflict
from ..schemas_agenda import AgendamentoCreate, AgendamentoRead
from ..models_agenda import Agendamento
from datetime import datetime
from ..crud.agendamento import get_agendamento, update_agendamento, delete_agendamento

router = APIRouter(prefix="/agendamentos", tags=["Agendamentos"])

@router.post("/", response_model=AgendamentoRead)
def post_agendamento(ag: AgendamentoCreate, db: Session = Depends(database.get_session)):
    # verificar conflito
    if find_conflict(db, ag.datetime):
        raise HTTPException(status_code=400, detail="Conflito de horário")
    model = Agendamento(pet_id=ag.pet_id, tipo=ag.tipo, datetime=ag.datetime, vet=ag.vet)
    return create_agendamento(db, model)

@router.get("/", response_model=list[AgendamentoRead])
def list_agendamentos(db: Session = Depends(database.get_session)):
    return get_agendamentos(db)


@router.get("/{ag_id}", response_model=AgendamentoRead)
def get_ag_by_id(ag_id: int, db: Session = Depends(database.get_session)):
    ag = get_agendamento(db, ag_id)
    if not ag:
        raise HTTPException(status_code=404, detail="Agendamento não encontrado")
    return ag


@router.put("/{ag_id}", response_model=AgendamentoRead)
def put_ag(ag_id: int, ag: AgendamentoCreate, db: Session = Depends(database.get_session)):
    updated = update_agendamento(db, ag_id, ag.dict())
    if not updated:
        raise HTTPException(status_code=404, detail="Agendamento não encontrado")
    return updated


@router.delete("/{ag_id}")
def del_ag(ag_id: int, db: Session = Depends(database.get_session)):
    ok = delete_agendamento(db, ag_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Agendamento não encontrado")
    return {"ok": True}
