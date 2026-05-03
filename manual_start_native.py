
import paramiko

def manual_backend_start():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Intento Manual de Arranque ---")

        # 1. Instalar pip3 si no existe
        print("\n1. Instalando pip...")
        ssh.exec_command("apt-get update && apt-get install -y python3-pip")

        # 2. Instalar dependencias esenciales
        print("\n2. Instalando dependencias críticas...")
        deps = "uvicorn fastapi sqlalchemy psycopg2-binary alembic python-dotenv"
        stdin, stdout, stderr = ssh.exec_command(f"python3 -m pip install {deps} --break-system-packages")
        stdout.channel.recv_exit_status()

        # 3. Localizar uvicorn y alembic
        print("\n3. Localizando binarios...")
        stdin, stdout, stderr = ssh.exec_command("find / -name uvicorn -type f -executable 2>/dev/null | head -n 1")
        uv_bin = stdout.read().decode().strip() or "uvicorn"
        
        stdin, stdout, stderr = ssh.exec_command("find / -name alembic -type f -executable 2>/dev/null | head -n 1")
        al_bin = stdout.read().decode().strip() or "alembic"
        
        print(f"Uvicorn: {uv_bin}")
        print(f"Alembic: {al_bin}")

        # 4. Migraciones
        print("\n4. Migraciones...")
        al_cmd = f"cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && {al_bin} upgrade head"
        stdin, stdout, stderr = ssh.exec_command(al_cmd)
        print(stdout.read().decode())
        print(stderr.read().decode())

        # 5. Arrancar
        print("\n5. Arrancando Backend y n8n...")
        ssh.exec_command("pkill -9 -f uvicorn")
        ssh.exec_command(f"cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && nohup {uv_bin} main:app --host 0.0.0.0 --port 8000 > /root/backend_manual.log 2>&1 &")
        
        ssh.exec_command("pkill -9 -f n8n")
        ssh.exec_command("nohup n8n start > /root/n8n_manual.log 2>&1 &")

        import time
        time.sleep(10)
        stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost:8000/api/health")
        print(f"Final Health Check: {stdout.read().decode().strip()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    manual_backend_start()
