import streamlit as st

st.set_page_config(page_title="PetMannia - Home", page_icon="🏠")

st.title("🏠 Home - PetMannia")

st.markdown("""
Bem-vindo ao PetMannia. Use o menu lateral para navegar entre as telas:

- Cadastro de Animal
- Editar Animal
- Cadastrar Veterinário
- Agendar Banho & Tosa
- Agendar Consulta

As páginas gravam agendamentos localmente em `frontend/data/` para demonstração.
""")
