
import paramiko

def real_install():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("Instalando dependencias (esto puede tardar)...")
        # Usamos pip3 install directamente y capturamos la salida
        cmd = "python3 -m pip install uvicorn fastapi sqlalchemy psycopg2-binary passlib[bcrypt] python-jose[cryptography] python-multipart python-dotenv bcrypt --break-system-packages"
        stdin, stdout, stderr = ssh.exec_command(cmd)
        
        # Leemos la salida línea a línea para evitar timeouts
        for line in iter(stdout.readline, ""):
            print(line.strip())
        
        print("Instalación completada.")

        # Iniciar backend
        ssh.exec_command("pkill -9 -f uvicorn")
        ssh.exec_command("pkill -9 -f python")
        cmd_run = "cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && nohup python3 run.py > /root/backend_run.log 2>&1 &"
        ssh.exec_command(cmd_run)
        
        import time
        time.sleep(10)
        
        stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost:8000/api/health")
        print(f"Health Check: {stdout.read().decode().strip()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    real_install()
