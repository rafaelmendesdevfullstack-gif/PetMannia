import streamlit as st
import requests
import pandas as pd
from datetime import datetime

API_URL = "http://backend:8000/pets"

st.title("✏️ Editar Animal")

def safe_rerun():
    try:
        if hasattr(st, 'experimental_rerun'):
            st.experimental_rerun()
            return
    except Exception:
        pass
    except Exception:
        try:
            params = st.query_params
            params['_reload'] = [str(datetime.utcnow().timestamp())]
            st.experimental_set_query_params(**params)
        except Exception:
            pass


def get_all_pets():
    try:
        r = requests.get(API_URL)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        st.error(f'Erro ao buscar pets: {e}')
        return []


pets = get_all_pets()

# Suporta receber ID via query params ou session_state
query = st.query_params
pref_id = None
if 'id' in query and query['id']:
    try:
        pref_id = int(query['id'][0])
    except:
        pref_id = None
if 'edit_pet_id' in st.session_state:
    pref_id = st.session_state['edit_pet_id']

if not pets:
    st.info("Nenhum animal disponível para edição.")
else:
    df = pd.DataFrame(pets)
    ids = df['id'].tolist()
    if pref_id and pref_id in ids:
        selected = pref_id
    else:
        selected = st.selectbox('Selecione ID', ids)

    pet = df[df['id']==selected].iloc[0]
    with st.form('edit_form'):
        nome = st.text_input('Nome', value=pet['nome'])
        especie = st.selectbox('Espécie', ["Cachorro", "Gato", "Pássaro", "Roedor", "Outro"], index=["Cachorro", "Gato", "Pássaro", "Roedor", "Outro"].index(pet['especie']))
        raca = st.text_input('Raça', value=pet.get('raca',''))
        porte = st.selectbox('Porte', ["Pequeno","Médio","Grande"], index=["Pequeno","Médio","Grande"].index(pet['porte']))
        idade = st.number_input('Idade', value=int(pet['idade']))
        nome_dono = st.text_input('Nome do Dono', value=pet['nome_dono'])
        telefone = st.text_input('Telefone', value=pet['telefone_dono'])

        col1, col2 = st.columns(2)
        save = col1.form_submit_button('Salvar Alterações')
        delete = col2.form_submit_button('Excluir Animal')

        if save:
            payload = {
                'nome': nome,
                'especie': especie,
                'raca': raca,
                'porte': porte,
                'idade': idade,
                'nome_dono': nome_dono,
                'telefone_dono': telefone
            }
            resp = requests.put(f"{API_URL}/{selected}", json=payload)
            if resp.ok:
                st.success('Atualizado com sucesso')
                safe_rerun()
            else:
                st.error(f'Erro: {resp.text}')

        if delete:
            resp = requests.delete(f"{API_URL}/{selected}")
            if resp.status_code == 204:
                st.success('Animal excluído')
                safe_rerun()
            else:
                st.error(f'Erro ao excluir: {resp.text}')
