
import paramiko

def fix_and_start_native_v3():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Reparación Nativa Final (Siguiendo TECHNICAL.md estrictamente) ---")

        # 1. Asegurar instalación de dependencias con el python correcto
        print("\n1. Instalando dependencias...")
        install_cmd = "python3 -m pip install alembic uvicorn fastapi sqlalchemy psycopg2-binary passlib[bcrypt] python-jose[cryptography] python-multipart python-dotenv bcrypt --break-system-packages"
        stdin, stdout, stderr = ssh.exec_command(install_cmd)
        # Esperar a que termine
        stdout.channel.recv_exit_status()

        # 2. Ejecutar Alembic vía módulo de python (más seguro)
        print("\n2. Ejecutando Alembic upgrade head...")
        alembic_cmd = "cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && python3 -m alembic upgrade head"
        stdin, stdout, stderr = ssh.exec_command(alembic_cmd)
        print(f"Alembic stdout: {stdout.read().decode()}")
        print(f"Alembic stderr: {stderr.read().decode()}")

        # 3. Arrancar Backend Nativo
        print("\n3. Arrancando Backend...")
        ssh.exec_command("pkill -9 -f uvicorn")
        # TECHNICAL.md usa: uvicorn main:app --reload --host 0.0.0.0 --port 8000
        # Nosotros usamos nohup y quitamos --reload para estabilidad en servidor
        backend_cmd = "cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && nohup python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 > /root/backend_native.log 2>&1 &"
        ssh.exec_command(backend_cmd)

        # 4. Arrancar n8n Nativo
        print("\n4. Arrancando n8n...")
        ssh.exec_command("pkill -9 -f n8n")
        n8n_cmd = "export PATH=$PATH:/usr/local/bin:/usr/bin && nohup n8n start > /root/n8n_native.log 2>&1 &"
        ssh.exec_command(n8n_cmd)

        # 5. Verificación final
        import time
        print("Esperando estabilización...")
        time.sleep(15)
        
        print("\n--- Verificación de Procesos ---")
        stdin, stdout, stderr = ssh.exec_command("ps -ef | grep -E 'uvicorn|n8n' | grep -v grep")
        print(stdout.read().decode())
        
        print("\n--- Verificación de Health Check ---")
        stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost:8000/api/health")
        print(f"Health API: {stdout.read().decode().strip()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    fix_and_start_native_v3()
