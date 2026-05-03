
import paramiko

def extreme_native_fix():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Reparación Nativa Extrema (TECHNICAL.md) ---")

        # 1. Asegurar dependencias de Python
        print("\n1. Instalando Alembic y Uvicorn en el sistema...")
        ssh.exec_command("python3 -m pip install alembic uvicorn fastapi sqlalchemy psycopg2-binary passlib[bcrypt] python-jose[cryptography] python-multipart python-dotenv bcrypt --break-system-packages")

        # 2. Ejecutar Alembic (Forma correcta de llamar al binario)
        print("\n2. Ejecutando Alembic upgrade head...")
        stdin, stdout, stderr = ssh.exec_command("cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && /usr/local/bin/alembic upgrade head || alembic upgrade head")
        print(f"Alembic Out: {stdout.read().decode()}")
        print(f"Alembic Err: {stderr.read().decode()}")

        # 3. Arrancar Backend
        print("\n3. Arrancando Backend...")
        ssh.exec_command("pkill -9 -f uvicorn")
        backend_cmd = "cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && nohup python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 > /root/backend_native.log 2>&1 &"
        ssh.exec_command(backend_cmd)

        # 4. Arrancar n8n
        print("\n4. Arrancando n8n...")
        ssh.exec_command("pkill -9 -f n8n")
        n8n_cmd = "nohup n8n start > /root/n8n_native.log 2>&1 &"
        ssh.exec_command(n8n_cmd)

        # 5. Verificación final
        import time
        time.sleep(15)
        print("\n--- Verificación Final ---")
        stdin, stdout, stderr = ssh.exec_command("ps -ef | grep -E 'uvicorn|n8n' | grep -v grep")
        print(f"Procesos:\n{stdout.read().decode()}")
        
        stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost:8000/api/health")
        print(f"Health API: {stdout.read().decode().strip()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    extreme_native_fix()
