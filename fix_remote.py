path = '/root/triaje-clinico/backend/app/api/routes.py'
lines = open(path).readlines()
lines[48] = '        query = query.filter(Patient.full_name.ilike(f"%{q}%") | Patient.dni.ilike(f"%{q}%"))\n'
with open(path, 'w') as f: f.writelines(lines)
