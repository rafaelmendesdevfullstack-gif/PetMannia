from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..crud import pet as crud
from .. import schemas, database, models

router = APIRouter(
    prefix="/pets",
    tags=["Pets"]
)

# Dependência simulada de autenticação (simplificação)
# Em um projeto real, esta função faria a checagem do token JWT e permissões.
def get_current_user_stub():
    # Retorna um usuário fictício ou levanta HTTPException se não autenticado
    return {"email": "user@petmannia.com", "cargo": "Atendente"}

@router.post("/", response_model=schemas.PetResponse, status_code=status.HTTP_201_CREATED)
def create_pet(
    pet: schemas.PetCreate, 
    db: Session = Depends(database.get_session),
    current_user: dict = Depends(get_current_user_stub) # Proteção
):
    """Cria um novo registro de animal (pet)."""
    return crud.create_pet(db=db, pet=pet)

@router.get("/", response_model=List[schemas.PetResponse])
def read_pets(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(database.get_session),
    current_user: dict = Depends(get_current_user_stub) # Proteção
):
    """Lista todos os animais cadastrados."""
    pets = crud.get_pets(db, skip=skip, limit=limit)
    return pets

@router.get("/{pet_id}", response_model=schemas.PetResponse)
def read_pet(
    pet_id: int, 
    db: Session = Depends(database.get_session),
    current_user: dict = Depends(get_current_user_stub) # Proteção
):
    """Obtém detalhes de um animal específico por ID."""
    db_pet = crud.get_pet(db, pet_id=pet_id)
    if db_pet is None:
        raise HTTPException(status_code=404, detail="Animal não encontrado")
    return db_pet

@router.put("/{pet_id}", response_model=schemas.PetResponse)
def update_pet(
    pet_id: int, 
    pet: schemas.PetUpdate, 
    db: Session = Depends(database.get_session),
    current_user: dict = Depends(get_current_user_stub) # Proteção
):
    """Atualiza um registro de animal existente."""
    db_pet = crud.update_pet(db, pet_id=pet_id, pet=pet)
    if db_pet is None:
        raise HTTPException(status_code=404, detail="Animal não encontrado")
    return db_pet

@router.delete("/{pet_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_pet(
    pet_id: int, 
    db: Session = Depends(database.get_session),
    current_user: dict = Depends(get_current_user_stub) # Proteção
):
    """Deleta um registro de animal por ID."""
    db_pet = crud.delete_pet(db, pet_id=pet_id)
    if db_pet is None:
        raise HTTPException(status_code=404, detail="Animal não encontrado")
    return