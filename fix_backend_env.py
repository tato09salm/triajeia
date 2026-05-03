
import paramiko

def fix_backend_env():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Reparación de Entorno y Backend ---")

        # 1. Crear un script wrapper que cargue el entorno correctamente
        wrapper_script = """#!/bin/bash
export PATH=$PATH:/usr/local/bin
cd /root/triaje-clinico/backend
# Matar procesos uvicorn existentes
pkill -9 -f uvicorn
# Cargar variables del .env (filtrando comentarios y líneas vacías)
set -a
source <(grep -v '^#' .env | sed 's/\\r$//')
set +a
# Ejecutar uvicorn
/usr/local/bin/python3.11 -m uvicorn main:app --host 0.0.0.0 --port 8000 > /root/backend_final.log 2>&1
"""
        ssh.exec_command(f"echo '{wrapper_script}' > /root/run_backend.sh")
        ssh.exec_command("chmod +x /root/run_backend.sh")
        
        # 2. Ejecutar el wrapper en segundo plano usando nohup
        ssh.exec_command("nohup /root/run_backend.sh > /dev/null 2>&1 &")
        print("Script wrapper ejecutado.")

        # 3. Esperar y verificar
        import time
        time.sleep(10)
        
        stdin, stdout, stderr = ssh.exec_command("curl -s http://127.0.0.1:8000/health")
        print(f"Health Check: {stdout.read().decode().strip()}")
        
        stdin, stdout, stderr = ssh.exec_command("tail -n 20 /root/backend_final.log")
        print(f"Logs:\n{stdout.read().decode()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    fix_backend_env()
