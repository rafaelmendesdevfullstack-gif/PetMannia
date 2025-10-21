from typing import List
from sqlmodel import Session, select
from ..models_agenda import Agendamento

def create_agendamento(session: Session, ag: Agendamento) -> Agendamento:
    session.add(ag)
    session.commit()
    session.refresh(ag)
    return ag

def get_agendamentos(session: Session) -> List[Agendamento]:
    return session.exec(select(Agendamento)).all()

def find_conflict(session: Session, dt) -> bool:
    stmt = select(Agendamento).where(Agendamento.datetime == dt)
    return session.exec(stmt).first() is not None

def get_agendamento(session: Session, ag_id: int) -> Agendamento | None:
    return session.get(Agendamento, ag_id)

def update_agendamento(session: Session, ag_id: int, data: dict) -> Agendamento | None:
    ag = session.get(Agendamento, ag_id)
    if not ag:
        return None
    for k, v in data.items():
        setattr(ag, k, v)
    session.add(ag)
    session.commit()
    session.refresh(ag)
    return ag

def delete_agendamento(session: Session, ag_id: int) -> bool:
    ag = session.get(Agendamento, ag_id)
    if not ag:
        return False
    session.delete(ag)
    session.commit()
    return True
