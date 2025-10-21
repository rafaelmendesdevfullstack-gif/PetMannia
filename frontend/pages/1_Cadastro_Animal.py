import streamlit as st
import requests
import pandas as pd
from st_aggrid import AgGrid, GridOptionsBuilder, GridUpdateMode, JsCode
import os
from datetime import datetime

# URL base da API do FastAPI (nome do serviço no docker-compose)
API_URL = "http://backend:8000/pets"

st.set_page_config(page_title="Cadastro de Animal", page_icon="🐶")

# Lê query params para permitir navegação por link (ex: ?id=5 ou ?delete_id=5)
try:
    params = st.query_params
    if 'id' in params and params.get('id'):
        try:
            st.session_state['editing_pet_id'] = int(params['id'][0])
        except Exception:
            pass
    if 'delete_id' in params and params.get('delete_id'):
        try:
            st.session_state['pending_delete_id'] = int(params['delete_id'][0])
        except Exception:
            pass
except Exception:
    pass

# Inicializa chave de session_state usada para forçar reload
if "_reload" not in st.session_state:
    st.session_state["_reload"] = 0

st.title("🐶 Cadastro e Gerenciamento de Animais")

# Função para obter todos os animais
def get_all_pets():
    try:
        response = requests.get(API_URL)
        response.raise_for_status() # Levanta um erro para códigos HTTP ruins
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Erro ao conectar com a API: {e}")
        return []

# Função para criar um novo animal
def create_new_pet(data):
    try:
        response = requests.post(API_URL, json=data)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Erro ao criar animal: {response.text if response is not None else e}")
        return None


# Função segura para recarregar a página no Streamlit
def safe_rerun():
    # st.experimental_rerun foi removido/alterado em versões recentes.
    # Tentamos usar se disponível, senão atualizamos um parâmetro de query
    # para forçar uma atualização visual.
    try:
        if hasattr(st, "experimental_rerun"):
            st.experimental_rerun()
            return
    except Exception:
        pass

    # Fallback: togglar um parametro de query para forçar rerender
    # Fallback: togglar o valor em session_state para forçar rerender
    try:
        st.session_state["_reload"] = (st.session_state.get("_reload", 0) or 0) + 1
    except Exception:
            try:
                params = st.query_params
                params['_reload'] = [str(datetime.utcnow().timestamp())]
                st.experimental_set_query_params(**params)
            except Exception:
                pass


# Função para atualizar a listagem local e controlar edição inline
def start_edit_pet(pet_id):
    st.session_state['editing_pet_id'] = pet_id

def stop_edit_pet():
    if 'editing_pet_id' in st.session_state:
        del st.session_state['editing_pet_id']

# Função para deletar um animal
def delete_pet_by_id(pet_id):
    try:
        response = requests.delete(f"{API_URL}/{pet_id}")
        response.raise_for_status()
        return response.status_code == 204
    except requests.exceptions.RequestException as e:
        st.error(f"Erro ao deletar animal: {response.text if response is not None else e}")
        return False

# Função para atualizar um animal
def update_pet_by_id(pet_id, data):
    try:
        response = requests.put(f"{API_URL}/{pet_id}", json=data)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Erro ao atualizar animal: {response.text if response is not None else e}")
        return None

# ==================================
# Interface
# ==================================

# -----------------
# Aba de Cadastro
# -----------------
with st.expander("➕ Cadastrar Novo Animal", expanded=False):
    with st.form("cadastro_form", clear_on_submit=True):
        st.subheader("Dados do Animal")
        col1, col2 = st.columns(2)
        
        with col1:
            nome = st.text_input("Nome do Animal*", max_chars=100)
            especie = st.selectbox("Espécie*", ["Cachorro", "Gato", "Pássaro", "Roedor", "Outro"])
            porte = st.selectbox("Porte*", ["Pequeno", "Médio", "Grande"])
        
        with col2:
            raca = st.text_input("Raça", max_chars=100)
            idade = st.number_input("Idade (anos)", min_value=0, max_value=30, value=1)
        
        st.subheader("Dados do Dono")
        col3, col4 = st.columns(2)
        with col3:
            nome_dono = st.text_input("Nome do Dono(a)*", max_chars=100)
        with col4:
            telefone_dono = st.text_input("Telefone do Dono(a)* (Ex: 5511999999999)", max_chars=15)
        
        submitted = st.form_submit_button("Cadastrar")
        
        if submitted:
            # Validação básica
            if not all([nome, especie, porte, nome_dono, telefone_dono]):
                st.error("Por favor, preencha todos os campos obrigatórios (*).")
            else:
                pet_data = {
                    "nome": nome,
                    "especie": especie,
                    "raca": raca,
                    "porte": porte,
                    "idade": idade,
                    "nome_dono": nome_dono,
                    "telefone_dono": telefone_dono
                }
                new_pet = create_new_pet(pet_data)
                if new_pet:
                    st.success(f"Animal '{new_pet['nome']}' cadastrado com sucesso! ID: {new_pet['id']}")
                    safe_rerun() # Recarrega para mostrar na listagem

# -----------------
# Lista de registros e operações por linha
# -----------------
st.subheader("📋 Animais Cadastrados")

pets = get_all_pets()

if not pets:
    st.info("Nenhum animal cadastrado ainda. Use a seção acima para começar.")
else:
    # Converte para DataFrame do Pandas para exibição
    pets_df = pd.DataFrame(pets)
    pets_df = pets_df[['id', 'nome', 'especie', 'raca', 'porte', 'idade', 'nome_dono', 'telefone_dono', 'data_cadastro']]
    pets_df['data_cadastro'] = pets_df['data_cadastro'].apply(lambda x: datetime.fromisoformat(x).strftime('%d/%m/%Y'))

    # Mostrar tabela usando AgGrid com seleção de linha
    display_df = pets_df.rename(columns={
        'id': 'ID', 'nome': 'Nome', 'especie': 'Espécie', 'raca': 'Raça',
        'porte': 'Porte', 'idade': 'Idade', 'nome_dono': 'Dono(a)', 'telefone_dono': 'Telefone', 'data_cadastro': 'Data Cadastro'
    })

    # adiciona coluna visual de Ações (renderizada via JS)
    display_df['Ações'] = ''

    gb = GridOptionsBuilder.from_dataframe(display_df)
    gb.configure_default_column(editable=False, resizable=True, sortable=True, filter=True)
    # JS para renderizar links Edit/Delete por linha (navega usando query params)
    js = JsCode("""
    function showToast(msg, success){
        try{
            const id = 'pm_toast_' + Math.random().toString(36).substr(2,5);
            const el = document.createElement('div');
            el.id = id;
            el.style.position='fixed'; el.style.right='20px'; el.style.top='20px'; el.style.padding='10px 14px'; el.style.borderRadius='6px'; el.style.zIndex=99999;
            el.style.background= success? 'rgba(40,167,69,0.95)' : 'rgba(220,53,69,0.95)';
            el.style.color='white'; el.innerText = msg;
            document.body.appendChild(el);
            setTimeout(function(){ try{ el.style.opacity=0; setTimeout(()=>el.remove(),400);}catch(e){} }, 2000);
        }catch(e){ }
    }
    function(params) {
        const edit = `<a href='?id=${params.data.ID}' style='margin-right:10px; text-decoration:none; padding:4px 8px; background:#e6f0ff; border-radius:4px;'>✏️ Editar</a>`;
        const del = `<a href='#' onclick="(function(){
            if(!confirm('Deseja realmente excluir o animal ID ' + ${params.data.ID} + '?')) return false;
            fetch('http://backend:8000/pets/' + ${params.data.ID}, { method: 'DELETE' })
              .then(resp => {
                 if(resp.status === 204 || resp.ok){
                    try{ params.api.applyTransaction({remove:[params.node.data]}); }catch(e){}
                    showToast('Animal excluído', true);
                 } else { showToast('Falha ao excluir (status ' + resp.status + ')', false); }
              })
              .catch(e => { showToast('Erro ao excluir', false); });
            return false;
        })();" style='color:white; background:crimson; padding:4px 8px; border-radius:4px; text-decoration:none;' title='Excluir este registro'>🗑️ Excluir</a>`;
        return edit + del;
    }
    """)
    gb.configure_column('Ações', cellRenderer=js, resizable=True, width=150, pinned='right')
    gb.configure_selection(selection_mode='single', use_checkbox=True)
    gb.configure_pagination(paginationAutoPageSize=False, paginationPageSize=10)
    grid_options = gb.build()

    grid_response = AgGrid(
        display_df,
        gridOptions=grid_options,
        update_mode=GridUpdateMode.SELECTION_CHANGED,
        fit_columns_on_grid_load=True,
        enable_enterprise_modules=False,
        height=300,
        allow_unsafe_jscode=True
    )

    # (Ações por linha agora no AgGrid) — botões laterais removidos para simplificar UI

    # Se estivermos editando um pet, mostrar o formulário inline
    if 'editing_pet_id' in st.session_state:
        edit_id = st.session_state['editing_pet_id']
        selected = next((x for x in pets if x['id'] == edit_id), None)
        if selected:
            st.markdown(f"### Editando Animal: {selected['nome']} (ID {edit_id})")
            with st.form("edicao_inline", clear_on_submit=False):
                c1, c2 = st.columns(2)
                with c1:
                    edit_nome = st.text_input("Nome do Animal", value=selected['nome'])
                    edit_especie = st.selectbox("Espécie", ["Cachorro", "Gato", "Pássaro", "Roedor", "Outro"], index=["Cachorro", "Gato", "Pássaro", "Roedor", "Outro"].index(selected['especie']))
                    edit_porte = st.selectbox("Porte", ["Pequeno", "Médio", "Grande"], index=["Pequeno", "Médio", "Grande"].index(selected['porte']))
                with c2:
                    edit_raca = st.text_input("Raça", value=selected.get('raca','') if selected.get('raca') else "")
                    edit_idade = st.number_input("Idade (anos)", min_value=0, max_value=30, value=int(selected.get('idade',0)))

                edit_nome_dono = st.text_input("Nome do Dono(a)", value=selected.get('nome_dono',''))
                edit_telefone_dono = st.text_input("Telefone do Dono(a)", value=selected.get('telefone_dono',''))

                salvar = st.form_submit_button("Salvar Alterações")
                cancelar = st.form_submit_button("Cancelar Edição")

                if salvar:
                    payload = {
                        'nome': edit_nome,
                        'especie': edit_especie,
                        'raca': edit_raca,
                        'porte': edit_porte,
                        'idade': edit_idade,
                        'nome_dono': edit_nome_dono,
                        'telefone_dono': edit_telefone_dono
                    }
                    resp = update_pet_by_id(edit_id, payload)
                    if resp:
                        st.success('Atualizado com sucesso')
                        stop_edit_pet()
                        safe_rerun()
                if cancelar:
                    stop_edit_pet()
                    safe_rerun()

    # Se foi passado delete_id por query param, mostrar confirmação abaixo da grade
    if 'pending_delete_id' in st.session_state:
        pid = st.session_state['pending_delete_id']
        st.warning(f"Confirmar exclusão do animal ID {pid}?")
        dc1, dc2 = st.columns(2)
        if dc1.button('Confirmar Exclusão'):
            if delete_pet_by_id(int(pid)):
                st.success('Animal excluído')
                # limpa query params e session_state
                try:
                    st.experimental_set_query_params()
                except Exception:
                    pass
                del st.session_state['pending_delete_id']
                safe_rerun()
        if dc2.button('Cancelar'):
            try:
                st.experimental_set_query_params()
            except Exception:
                pass
            del st.session_state['pending_delete_id']
            safe_rerun()