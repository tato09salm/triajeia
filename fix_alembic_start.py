
import paramiko

def fix_alembic_and_start():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Reparación Nativa Directa ---")

        # 1. Ejecutar Alembic usando el ejecutable directo del paquete
        print("\nEjecutando Alembic...")
        alembic_cmd = "cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && python3 -m alembic.config upgrade head"
        stdin, stdout, stderr = ssh.exec_command(alembic_cmd)
        print(f"Alembic out: {stdout.read().decode()}")
        print(f"Alembic err: {stderr.read().decode()}")

        # 2. Iniciar Backend (Asegurando puerto 8000 libre)
        print("\nReiniciando Backend...")
        ssh.exec_command("pkill -9 -f uvicorn")
        # Usamos python3 -m uvicorn para asegurar que use el módulo instalado
        backend_cmd = "cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && nohup python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 > /root/backend_native.log 2>&1 &"
        ssh.exec_command(backend_cmd)

        # 3. Iniciar n8n
        print("\nReiniciando n8n...")
        ssh.exec_command("pkill -9 -f n8n")
        n8n_cmd = "nohup n8n start > /root/n8n_native.log 2>&1 &"
        ssh.exec_command(n8n_cmd)

        # 4. Verificación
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
    fix_alembic_and_start()
