import streamlit as st
import requests
from datetime import datetime

API_URL = "http://backend:8000/agendamentos"

st.title('✏️ Editar Agendamento - Banho & Tosa')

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


def get_ag(aid):
    try:
        r = requests.get(f"{API_URL}/{aid}")
        r.raise_for_status()
        return r.json()
    except Exception as e:
        st.error(f'Erro ao buscar agendamento: {e}')
        return None


query = st.query_params
ag_id = None
if 'id' in query and query['id']:
    try:
        ag_id = int(query['id'][0])
    except:
        ag_id = None
if 'edit_ag_id' in st.session_state:
    ag_id = st.session_state['edit_ag_id']

if not ag_id:
    st.info('Nenhum agendamento selecionado para edição.')
else:
    ag = get_ag(ag_id)
    if ag:
        with st.form('ag_edit'):
            pet_id = st.number_input('ID do Animal', value=ag.get('pet_id',0))
            tipo = st.selectbox('Tipo', ['banho_tosa','consulta'], index=0 if ag.get('tipo')=='banho_tosa' else 1)
            dt_val = datetime.fromisoformat(ag.get('datetime')) if ag.get('datetime') else datetime.now()
            date = st.date_input('Data', value=dt_val.date())
            time = st.time_input('Hora', value=dt_val.time())
            c1, c2 = st.columns(2)
            salvar = c1.form_submit_button('Salvar')
            voltar = c2.form_submit_button('Voltar')
            if salvar:
                dt = datetime.combine(date, time)
                payload = {'pet_id': int(pet_id), 'tipo': tipo, 'datetime': dt.isoformat(), 'vet': ag.get('vet')}
                try:
                    r = requests.put(f"{API_URL}/{ag_id}", json=payload)
                    r.raise_for_status()
                    st.success('Agendamento atualizado')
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
