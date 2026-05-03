
import paramiko

def final_native_startup():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Configurando Entorno Nativo Final ---")

        # 1. Asegurar instalación en /usr/local/bin de root
        print("Instalando paquetes críticos...")
        ssh.exec_command("export PATH=$PATH:/usr/local/bin && python3 -m pip install uvicorn alembic fastapi sqlalchemy psycopg2-binary python-dotenv --break-system-packages")

        # 2. Iniciar Backend usando el módulo de python (evita problemas de path del binario)
        print("Iniciando Backend...")
        ssh.exec_command("pkill -9 -f uvicorn")
        # TECHNICAL.md pide puerto 8000
        cmd = "cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && nohup python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 > /root/backend_final.log 2>&1 &"
        ssh.exec_command(cmd)

        # 3. Iniciar n8n
        print("Iniciando n8n...")
        ssh.exec_command("pkill -9 -f n8n")
        ssh.exec_command("nohup n8n start > /root/n8n_final.log 2>&1 &")

        import time
        time.sleep(10)
        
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
    final_native_startup()
