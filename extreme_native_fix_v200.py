
import paramiko

def extreme_native_fix_v200():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Reparación Nativa Crítica v200 ---")

        # 1. Limpieza absoluta
        ssh.exec_command("pkill -9 -f uvicorn")
        ssh.exec_command("pkill -9 -f python")
        ssh.exec_command("pkill -9 -f n8n")
        
        # 2. Instalar todo en el python3 del sistema de forma garantizada
        print("Asegurando binarios en el sistema...")
        ssh.exec_command("apt-get update && apt-get install -y python3-pip")
        ssh.exec_command("python3 -m pip install uvicorn alembic fastapi sqlalchemy psycopg2-binary python-dotenv passlib[bcrypt] python-jose[cryptography] python-multipart bcrypt --break-system-packages")
        
        # 3. Iniciar Backend con el módulo de python3 directamente (evita fallos de PATH)
        print("Iniciando Backend nativo...")
        cmd_backend = "cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && nohup python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 > /root/backend_native.log 2>&1 &"
        ssh.exec_command(cmd_backend)

        # 4. Iniciar n8n
        print("Iniciando n8n nativo...")
        ssh.exec_command("nohup n8n start > /root/n8n_native.log 2>&1 &")

        import time
        time.sleep(15)
        
        # 5. Verificación
        print("\n--- Verificación Final ---")
        stdin, stdout, stderr = ssh.exec_command("ps -ef | grep -E 'uvicorn|n8n' | grep -v grep")
        print(f"Procesos:\n{stdout.read().decode()}")
        
        stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost:8000/api/health")
        print(f"Respuesta API: {stdout.read().decode().strip()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    extreme_native_fix_v200()
