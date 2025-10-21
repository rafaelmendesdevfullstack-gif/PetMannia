import os
from sqlalchemy import create_engine
from sqlmodel import SQLModel, Session
from dotenv import load_dotenv

load_dotenv()

# Carrega a URL do banco do arquivo .env
DATABASE_URL = os.getenv("DB_URL")

engine = create_engine(DATABASE_URL, echo=True)

# Importa modelos adicionais para garantir que suas tabelas sejam criadas
from . import models_agenda

# Função para criar o banco de dados e as tabelas
def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

# Dependência para obter a sessão do banco usando sqlmodel.Session
def get_session():
    with Session(engine) as session:
        yield session

# Garante que a função create_db_and_tables seja chamada uma vez na inicialização
# No ambiente de produção, usaríamos migrações (Alembic)
# Mas para este CRUD simples, a criação direta é suficiente.
create_db_and_tables()