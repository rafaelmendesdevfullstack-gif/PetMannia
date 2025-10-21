import streamlit as st
import requests
from datetime import datetime
import pandas as pd
from st_aggrid import AgGrid, GridOptionsBuilder, GridUpdateMode, JsCode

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

API_URL = "http://backend:8000/agendamentos"

st.title('🛁 Agendar Banho & Tosa')

# Lê query params para permitir navegação por link (ex: ?id=5 ou ?delete_id=5)
    try:
        params = st.query_params
        if 'id' in params and params.get('id'):
            try:
                st.session_state['editing_ag_id'] = int(params['id'][0])
            except Exception:
                pass
        if 'delete_id' in params and params.get('delete_id'):
            try:
                st.session_state['pending_delete_ag_id'] = int(params['delete_id'][0])
            except Exception:
                pass
    except Exception:
        pass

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
        st.error(f'Erro ao criar agendamento: {e}')
        return None

def delete_agendamento(aid):
    try:
        r = requests.delete(f"{API_URL}/{aid}")
        return r.status_code == 204
    except:
        return False

with st.form('agendamento_bt'):
    pet_id = st.text_input('ID do Animal')
    date = st.date_input('Data')
    time = st.time_input('Hora')
    enviado = st.form_submit_button('Agendar')
    if enviado:
        dt = datetime.combine(date, time)
        payload = {'pet_id': int(pet_id), 'tipo': 'banho_tosa', 'datetime': dt.isoformat()}
        created = create_agendamento(payload)
        if created:
            st.success('Agendamento cadastrado')
            safe_rerun()

# Lista
ags = get_agendamentos()
st.subheader('Agendamentos de Banho & Tosa')
if not ags:
    st.info('Nenhum agendamento encontrado')
else:
    df = pd.DataFrame(ags)
    display_df = df[['id','pet_id','tipo','datetime']].rename(columns={'id':'ID','pet_id':'Pet ID','tipo':'Tipo','datetime':'Data/Hora'})

    # coluna de ações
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
    gb.configure_column('Ações', cellRenderer=js, resizable=True, width=150, pinned='right')
    gb.configure_selection(selection_mode='single', use_checkbox=True)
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

    # Se foi passado delete_id por query param, mostrar confirmação abaixo da grade
    # deprecated: pending_delete via query params kept for compatibility but not shown by default
    if 'pending_delete_ag_id' in st.session_state:
        aid = st.session_state['pending_delete_ag_id']
        st.warning(f"Confirmar exclusão do agendamento ID {aid}?")
        dc1, dc2 = st.columns(2)
        if dc1.button('Confirmar Exclusão'):
            if delete_agendamento(int(aid)):
                st.success('Agendamento excluído')
                try:
                    st.experimental_set_query_params()
                except Exception:
                    pass
                del st.session_state['pending_delete_ag_id']
                safe_rerun()
        if dc2.button('Cancelar'):
            try:
                st.experimental_set_query_params()
            except Exception:
                pass
            del st.session_state['pending_delete_ag_id']
            safe_rerun()
