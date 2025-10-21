import streamlit as st
import requests
from datetime import datetime

API_URL = "http://backend:8000/agendamentos"

st.title('✏️ Editar Agendamento - Consulta')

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


def get_agendamento(aid):
    try:
        r = requests.get(f"{API_URL}/{aid}")
        if r.status_code == 200:
            return r.json()
    except:
        return None


def update_agendamento(aid, payload):
    try:
        r = requests.put(f"{API_URL}/{aid}", json=payload)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        st.error(f'Erro ao atualizar: {e}')
        return None


# Lê id da query params
aid = None
try:
    params = st.query_params
    if 'id' in params and params.get('id'):
        try:
            aid = int(params['id'][0])
        except Exception:
            aid = None
except Exception:
    pass

if not aid:
    st.info('Nenhum ID informado. Abra esta página passando ?id=<AGENDAMENTO_ID>')
else:
    ag = get_agendamento(aid)
    if not ag:
        st.error('Agendamento não encontrado')
    else:
        st.write(f"Editando Agendamento ID {aid}")
        with st.form('edit_consulta'):
            pet_id = st.text_input('ID do Animal', value=str(ag.get('pet_id','')))
            vet = st.text_input('Veterinário (id)', value=str(ag.get('vet','')))
            date = st.date_input('Data', value=datetime.fromisoformat(ag.get('datetime')).date())
            time = st.time_input('Hora', value=datetime.fromisoformat(ag.get('datetime')).time())
            enviado = st.form_submit_button('Salvar alterações')
            if enviado:
                dt = datetime.combine(date, time)
                payload = {'pet_id': int(pet_id), 'vet': int(vet) if vet not in (None,'') else None, 'tipo': ag.get('tipo'), 'datetime': dt.isoformat()}
                updated = update_agendamento(aid, payload)
                if updated:
                    st.success('Agendamento atualizado')
                    safe_rerun()
