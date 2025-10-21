import streamlit as st
import requests
from datetime import datetime
import pandas as pd
from st_aggrid import AgGrid, GridOptionsBuilder, GridUpdateMode, JsCode

API_URL = "http://backend:8000/agendamentos"
VET_API = "http://backend:8000/veterinarios"

st.title('🩺 Agendar Consulta')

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


def get_vets():
    try:
        r = requests.get(VET_API)
        r.raise_for_status()
        return r.json()
    except:
        return []


def get_agendamentos():
    try:
        r = requests.get(API_URL)
        r.raise_for_status()
        return r.json()
    except:
        return []


def create_agendamento(payload):
    try:
        r = requests.post(API_URL, json=payload)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        st.error(f'Erro: {e}')
        return None


def delete_agendamento(aid):
    try:
        r = requests.delete(f"{API_URL}/{aid}")
        return r.status_code == 204
    except:
        return False


vets = get_vets()
vet_options = {v['id']: v['nome'] for v in vets}

with st.form('agendamento_consulta'):
    pet_id = st.text_input('ID do Animal')
    vet_sel = st.selectbox('Veterinário', options=[''] + [f"{k} - {v}" for k,v in [(k,v) for k,v in vet_options.items()] ])
    date = st.date_input('Data')
    time = st.time_input('Hora')
    enviado = st.form_submit_button('Agendar Consulta')
    if enviado:
        dt = datetime.combine(date, time)
        vet_id = None
        if vet_sel:
            vet_id = int(vet_sel.split(' - ')[0])
        payload = {'pet_id': int(pet_id), 'vet': vet_id if vet_id is not None else None, 'tipo': 'consulta', 'datetime': dt.isoformat()}
        created = create_agendamento(payload)
        if created:
            st.success('Consulta agendada')
            safe_rerun()


# Lista de agendamentos - AgGrid com ações
ags = get_agendamentos()
st.subheader('Agendamentos de Consulta')
if not ags:
    st.info('Nenhum agendamento encontrado')
else:
    df = pd.DataFrame(ags)
    display_df = df[['id','pet_id','vet','tipo','datetime']].rename(columns={'id':'ID','pet_id':'Pet ID','vet':'Veterinário','tipo':'Tipo','datetime':'Data/Hora'})
    display_df['Ações'] = ''

    gb = GridOptionsBuilder.from_dataframe(display_df)
    gb.configure_default_column(editable=False, resizable=True, sortable=True, filter=True)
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
            if(!confirm('Deseja realmente excluir o agendamento ID ' + ${params.data.ID} + '?')) return false;
            fetch('http://backend:8000/agendamentos/' + ${params.data.ID}, { method: 'DELETE' })
              .then(resp => {
                 if(resp.status === 204 || resp.ok){
                    try{ params.api.applyTransaction({remove:[params.node.data]}); }catch(e){}
                    showToast('Agendamento excluído', true);
                 } else { showToast('Falha ao excluir (status ' + resp.status + ')', false); }
              })
              .catch(e => { showToast('Erro ao excluir', false); });
            return false;
        })();" style='color:white; background:crimson; padding:4px 8px; border-radius:4px; text-decoration:none;' title='Excluir este registro'>🗑️ Excluir</a>`;
        return edit + del;
    }
    """)
    gb.configure_column('Ações', cellRenderer=js, resizable=True, width=160, pinned='right')
    gb.configure_pagination(paginationAutoPageSize=False, paginationPageSize=10)
    grid_options = gb.build()

    grid_response = AgGrid(
        display_df,
        gridOptions=grid_options,
        update_mode=GridUpdateMode.NO_UPDATE,
        fit_columns_on_grid_load=True,
        height=300,
        allow_unsafe_jscode=True
    )

