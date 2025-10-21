from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import pet
from .routers import veterinario
from .routers import agendamento

app = FastAPI(
    title="PetMannia API",
    description="API de CRUD e Gerenciamento para PetShop.",
    version="1.0.0",
)

# Habilita CORS para o frontend (Streamlit) e para desenvolvimento local
origins = [
    "http://localhost:8501",
    "http://0.0.0.0:8501",
    "http://127.0.0.1:8501",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inclui os roteadores da aplicação
app.include_router(pet.router)
app.include_router(veterinario.router)
app.include_router(agendamento.router)

@app.get("/")
def read_root():
    return {"message": "API PetMannia rodando com FastAPI e PostgreSQL!"}