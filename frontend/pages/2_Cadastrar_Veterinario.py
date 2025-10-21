import streamlit as st
import requests
import pandas as pd
from st_aggrid import AgGrid, GridOptionsBuilder, GridUpdateMode, JsCode
from datetime import datetime

API_URL = "http://backend:8000/veterinarios"

st.title('👩‍⚕️ Cadastrar Veterinário')

# Lê query params para permitir navegação por link (ex: ?id=5 ou ?delete_id=5)
try:
    params = st.query_params
    if 'id' in params and params.get('id'):
        try:
            st.session_state['editing_vet_id'] = int(params['id'][0])
        except Exception:
            pass
    if 'delete_id' in params and params.get('delete_id'):
        try:
            st.session_state['pending_delete_vet_id'] = int(params['delete_id'][0])
        except Exception:
            pass
except Exception:
    pass

def get_vets():
    try:
        r = requests.get(API_URL)
        r.raise_for_status()
        return r.json()
    except:
        return []

def create_vet(payload):
    try:
        r = requests.post(API_URL, json=payload)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        st.error(f'Erro ao criar: {e}')
        return None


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

def delete_vet(vet_id):
    try:
        r = requests.delete(f"{API_URL}/{vet_id}")
        return r.status_code == 204
    except:
        return False

def update_vet(vet_id, payload):
    try:
        r = requests.put(f"{API_URL}/{vet_id}", json=payload)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        st.error(f'Erro ao atualizar: {e}')
        return None


with st.form('vet_form'):
    nome = st.text_input('Nome')
    crm = st.text_input('CRM')
    telefone = st.text_input('Telefone')
    enviado = st.form_submit_button('Cadastrar')
    if enviado:
        created = create_vet({'nome': nome, 'crm': crm, 'telefone': telefone})
        if created:
            st.success('Veterinário cadastrado')
            safe_rerun()


vets = get_vets()
st.subheader('Veterinários Cadastrados')
if not vets:
    st.info('Nenhum veterinário cadastrado ainda')
else:
    df = pd.DataFrame(vets)
    display_df = df[['id','nome','crm','telefone']].rename(columns={'id':'ID','nome':'Nome','crm':'CRM','telefone':'Telefone'})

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
            if(!confirm('Deseja realmente excluir o veterinário ID ' + ${params.data.ID} + '?')) return false;
            fetch('http://backend:8000/veterinarios/' + ${params.data.ID}, { method: 'DELETE' })
              .then(resp => {
                 if(resp.status === 204 || resp.ok){
                    try{ params.api.applyTransaction({remove:[params.node.data]}); }catch(e){}
                    showToast('Veterinário excluído', true);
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
        height=300,
        allow_unsafe_jscode=True
    )

    # (Ações por linha agora no AgGrid) — botões laterais removidos para simplificar UI
    # Se foi passado delete_id por query param, mostrar confirmação abaixo da grade
    if 'pending_delete_vet_id' in st.session_state:
        vid = st.session_state['pending_delete_vet_id']
        st.warning(f"Confirmar exclusão do veterinário ID {vid}?")
        dc1, dc2 = st.columns(2)
        if dc1.button('Confirmar Exclusão'):
            if delete_vet(int(vid)):
                st.success('Veterinário excluído')
                try:
                    st.experimental_set_query_params()
                except Exception:
                    pass
                del st.session_state['pending_delete_vet_id']
                safe_rerun()
        if dc2.button('Cancelar'):
            try:
                st.experimental_set_query_params()
            except Exception:
                pass
            del st.session_state['pending_delete_vet_id']
            safe_rerun()
