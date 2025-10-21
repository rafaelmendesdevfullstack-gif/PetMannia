import requests
import json

BASE = 'http://backend:8000'

results = []

# 1. Criar veterinário
v = {'nome':'Test Vet','crm':'999','telefone':'000'}
r = requests.post(BASE+'/veterinarios/', json=v)
results.append(('create_vet', r.status_code, r.text))
vet_id = None
if r.ok:
    vet_id = r.json().get('id')

# 2. Criar pet
p = {'nome':'Test Pet','especie':'Cachorro','raca':'SRD','porte':'Médio','idade':3,'nome_dono':'Owner','telefone_dono':'000'}
r = requests.post(BASE+'/pets/', json=p)
results.append(('create_pet', r.status_code, r.text))
pet_id = None
if r.ok:
    pet_id = r.json().get('id')

# 3. Criar agendamento
if pet_id is not None and vet_id is not None:
    a = {'pet_id': pet_id, 'vet': vet_id, 'tipo':'banho_tosa', 'datetime':'2025-10-22T10:00:00'}
    r = requests.post(BASE+'/agendamentos/', json=a)
    results.append(('create_ag', r.status_code, r.text))
    ag_id = None
    if r.ok:
        ag_id = r.json().get('id')
else:
    results.append(('create_ag', 'skipped', 'missing pet or vet'))
    ag_id = None

# 4. Atualizar vet
if vet_id:
    r = requests.put(BASE+f'/veterinarios/{vet_id}', json={'nome':'Vet Updated','crm':'888','telefone':'111'})
    results.append(('update_vet', r.status_code, r.text))

# 5. Atualizar pet
if pet_id:
    r = requests.put(BASE+f'/pets/{pet_id}', json={'nome':'Pet Updated','especie':'Gato','raca':'SRD','porte':'Pequeno','idade':4,'nome_dono':'OwnerX','telefone_dono':'111'})
    results.append(('update_pet', r.status_code, r.text))

# 6. Atualizar agendamento
if ag_id:
    r = requests.put(BASE+f'/agendamentos/{ag_id}', json={'pet_id': pet_id, 'vet': vet_id, 'tipo':'banho_tosa', 'datetime':'2025-10-22T11:00:00'})
    results.append(('update_ag', r.status_code, r.text))

# 7. Deletar agendamento
if ag_id:
    r = requests.delete(BASE+f'/agendamentos/{ag_id}')
    results.append(('delete_ag', r.status_code, r.text))

# 8. Deletar pet
if pet_id:
    r = requests.delete(BASE+f'/pets/{pet_id}')
    results.append(('delete_pet', r.status_code, r.text))

# 9. Deletar vet
if vet_id:
    r = requests.delete(BASE+f'/veterinarios/{vet_id}')
    results.append(('delete_vet', r.status_code, r.text))

print(json.dumps(results, indent=2, ensure_ascii=False))
