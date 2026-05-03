
import paramiko

def fix_and_start_native():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Corrigiendo y Arrancando Servicios Nativos ---")

        # 1. Encontrar la ruta correcta de python3
        stdin, stdout, stderr = ssh.exec_command("which python3")
        py_path = stdout.read().decode().strip() or "/usr/bin/python3"
        print(f"Ruta de Python: {py_path}")

        # 2. Ejecutar migraciones (Usando el python encontrado)
        print("\nEjecutando Alembic...")
        alembic_cmd = f"cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && {py_path} -m alembic upgrade head"
        stdin, stdout, stderr = ssh.exec_command(alembic_cmd)
        print(f"Alembic stdout: {stdout.read().decode()}")
        print(f"Alembic stderr: {stderr.read().decode()}")

        # 3. Arrancar Backend Nativo
        print("\nArrancando Backend...")
        ssh.exec_command("pkill -9 -f uvicorn")
        backend_cmd = f"cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && nohup {py_path} -m uvicorn main:app --host 0.0.0.0 --port 8000 > /root/backend_native.log 2>&1 &"
        ssh.exec_command(backend_cmd)

        # 4. Arrancar n8n
        print("\nArrancando n8n...")
        ssh.exec_command("pkill -9 -f n8n")
        # Aseguramos que el path de npm esté disponible
        n8n_cmd = "export PATH=$PATH:/usr/bin:/usr/local/bin && nohup n8n start > /root/n8n_native.log 2>&1 &"
        ssh.exec_command(n8n_cmd)

        # 5. Verificación final con tiempo de espera
        import time
        print("Esperando a que los servicios estabilicen...")
        time.sleep(15)
        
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
    fix_and_start_native()
