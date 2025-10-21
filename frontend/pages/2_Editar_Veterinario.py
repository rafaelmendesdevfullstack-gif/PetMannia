import streamlit as st
import requests
from datetime import datetime

API_URL = "http://backend:8000/veterinarios"

st.title('✏️ Editar Veterinário')

def safe_rerun():
    try:
        if hasattr(st, 'experimental_rerun'):
            st.experimental_rerun()
            return
    except Exception:
        pass
    try:
        st.session_state['_reload'] = (st.session_state.get('_reload', 0) or 0) + 1
    except Exception:
        try:
            params = st.query_params
            params['_reload'] = [str(datetime.utcnow().timestamp())]
            st.experimental_set_query_params(**params)
        except Exception:
            pass


def get_vet(vet_id):
    try:
        r = requests.get(f"{API_URL}/{vet_id}")
        r.raise_for_status()
        return r.json()
    except Exception as e:
        st.error(f'Erro ao buscar veterinário: {e}')
        return None


query = st.query_params
vet_id = None
if 'id' in query and query['id']:
    try:
        vet_id = int(query['id'][0])
    except:
        vet_id = None
if 'edit_vet_id' in st.session_state:
    vet_id = st.session_state['edit_vet_id']

if not vet_id:
    st.info('Nenhum veterinário selecionado para edição.')
else:
    vet = get_vet(vet_id)
    if vet:
        with st.form('vet_edit'):
            nome = st.text_input('Nome', value=vet.get('nome',''))
            crm = st.text_input('CRM', value=vet.get('crm',''))
            telefone = st.text_input('Telefone', value=vet.get('telefone',''))
            c1, c2 = st.columns(2)
            salvar = c1.form_submit_button('Salvar')
            voltar = c2.form_submit_button('Voltar')
            if salvar:
                try:
                    r = requests.put(f"{API_URL}/{vet_id}", json={'nome': nome, 'crm': crm, 'telefone': telefone})
                    r.raise_for_status()
                    st.success('Veterinário atualizado')
                    # volta para cadastro
                    try:
                        st.experimental_set_query_params()
                    except Exception:
                        pass
                    safe_rerun()
                except Exception as e:
                    st.error(f'Erro ao atualizar: {e}')
            if voltar:
                try:
                    st.experimental_set_query_params()
                except Exception:
                    pass
                safe_rerun()