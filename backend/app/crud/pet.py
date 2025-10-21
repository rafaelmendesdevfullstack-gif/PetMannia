from typing import List, Optional
from sqlalchemy.orm import Session
from sqlmodel import select
from ..models import Pet
from ..schemas import PetCreate, PetUpdate

# ==================================
# Funções CRUD (Animal)
# ==================================

def create_pet(db: Session, pet: PetCreate) -> Pet:
    db_pet = Pet.model_validate(pet)
    db.add(db_pet)
    db.commit()
    db.refresh(db_pet)
    return db_pet

def get_pet(db: Session, pet_id: int) -> Optional[Pet]:
    statement = select(Pet).where(Pet.id == pet_id)
    return db.exec(statement).first()

def get_pets(db: Session, skip: int = 0, limit: int = 100) -> List[Pet]:
    statement = select(Pet).offset(skip).limit(limit)
    return db.exec(statement).all()

def update_pet(db: Session, pet_id: int, pet: PetUpdate) -> Optional[Pet]:
    db_pet = get_pet(db, pet_id)
    if not db_pet:
        return None
    
    pet_data = pet.model_dump(exclude_unset=True)
    for key, value in pet_data.items():
        setattr(db_pet, key, value)
    
    db.add(db_pet)
    db.commit()
    db.refresh(db_pet)
    return db_pet

def delete_pet(db: Session, pet_id: int) -> Optional[Pet]:
    db_pet = get_pet(db, pet_id)
    if db_pet:
        db.delete(db_pet)
        db.commit()
    return db_pet