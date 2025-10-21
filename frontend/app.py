import streamlit as st

st.set_page_config(
    page_title="PetMannia - Dashboard",
    page_icon="🐾",
    layout="wide"
)

st.title("🐾 Bem-vindo ao PetMannia - Sistema de Gerenciamento")

st.markdown("""
Este é o painel de controle do PetShop PetMannia, construído com Streamlit para o Frontend, FastAPI para o Backend e PostgreSQL como banco de dados.
""")

st.subheader("Funcionalidades Principais:")

st.info("Acesse o **'Cadastro de Animal'** na barra lateral para começar o CRUD.")

st.markdown("---")
st.write("Status do Sistema:")
st.code("Backend (FastAPI) em: http://backend:8000\nBanco de Dados (PostgreSQL) em: http://db:5432")