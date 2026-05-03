
import paramiko

def real_native_startup():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Configurando Entorno Nativo Real ---")

        # 1. Instalar pip3 si falta
        ssh.exec_command("apt-get update && apt-get install -y python3-pip")
        
        # 2. Instalar uvicorn y dependencias de forma global
        print("Instalando dependencias...")
        deps = "uvicorn fastapi sqlalchemy psycopg2-binary alembic python-dotenv passlib[bcrypt] python-jose[cryptography] python-multipart bcrypt"
        stdin, stdout, stderr = ssh.exec_command(f"python3 -m pip install {deps} --break-system-packages")
        stdout.channel.recv_exit_status()

        # 3. Ejecutar Alembic
        print("Ejecutando migraciones...")
        al_cmd = "cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && python3 -m alembic upgrade head"
        ssh.exec_command(al_cmd)

        # 4. Arrancar Backend
        print("Arrancando Backend...")
        ssh.exec_command("pkill -9 -f uvicorn")
        cmd_backend = "cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && nohup python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 > /root/backend_stable.log 2>&1 &"
        ssh.exec_command(cmd_backend)

        # 5. Arrancar n8n
        print("Arrancando n8n...")
        ssh.exec_command("pkill -9 -f n8n")
        ssh.exec_command("nohup n8n start > /root/n8n_stable.log 2>&1 &")

        import time
        time.sleep(10)
        
        # 6. Verificar
        print("\n--- Verificación ---")
        stdin, stdout, stderr = ssh.exec_command("ps -ef | grep -E 'uvicorn|n8n' | grep -v grep")
        print(f"Procesos:\n{stdout.read().decode()}")
        
        stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost:8000/api/health")
        print(f"Health API: {stdout.read().decode().strip()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    real_native_startup()
