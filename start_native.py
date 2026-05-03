
import paramiko

def start_native_services():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Iniciando Servicios Nativos (Sin Docker) ---")

        # 1. Limpiar cualquier contenedor de Docker para liberar puertos
        print("\n1. Deteniendo contenedores Docker...")
        ssh.exec_command("docker stop $(docker ps -aq) || true")
        ssh.exec_command("docker rm $(docker ps -aq) || true")

        # 2. Ejecutar migraciones de Alembic
        print("\n2. Ejecutando migraciones de Alembic...")
        alembic_cmd = "cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && /usr/local/bin/python3.11 -m alembic upgrade head"
        stdin, stdout, stderr = ssh.exec_command(alembic_cmd)
        print(f"Alembic stdout: {stdout.read().decode()}")
        print(f"Alembic stderr: {stderr.read().decode()}")

        # 3. Iniciar Backend Nativo
        print("\n3. Iniciando Backend con Uvicorn...")
        ssh.exec_command("pkill -9 -f uvicorn")
        # Siguiendo TECHNICAL.md: uvicorn main:app --host 0.0.0.0 --port 8000
        backend_cmd = "cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && nohup /usr/local/bin/python3.11 -m uvicorn main:app --host 0.0.0.0 --port 8000 > /root/backend_native.log 2>&1 &"
        ssh.exec_command(backend_cmd)
        print("Backend iniciado.")

        # 4. Iniciar n8n Nativo
        print("\n4. Verificando/Iniciando n8n...")
        # Siguiendo TECHNICAL.md: npm install -g n8n (ya debería estar, lo encendemos)
        ssh.exec_command("pkill -9 -f n8n")
        n8n_cmd = "nohup n8n start > /root/n8n_native.log 2>&1 &"
        ssh.exec_command(n8n_cmd)
        print("n8n iniciado.")

        # 5. Verificación final
        import time
        time.sleep(10)
        print("\n--- Estado Final ---")
        stdin, stdout, stderr = ssh.exec_command("ps -ef | grep -E 'uvicorn|n8n' | grep -v grep")
        print(f"Procesos activos:\n{stdout.read().decode()}")
        
        stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost:8000/api/health")
        print(f"Health Check API: {stdout.read().decode().strip()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    start_native_services()
