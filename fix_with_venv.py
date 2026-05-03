
import paramiko

def fix_with_venv():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("Creando entorno virtual...")
        ssh.exec_command("apt-get install -y python3-venv")
        ssh.exec_command("cd /root/triaje-clinico/backend && python3 -m venv venv")
        
        print("Instalando dependencias en venv...")
        deps = "uvicorn fastapi sqlalchemy psycopg2-binary passlib[bcrypt] python-jose[cryptography] python-multipart python-dotenv bcrypt"
        stdin, stdout, stderr = ssh.exec_command(f"cd /root/triaje-clinico/backend && ./venv/bin/pip install {deps}")
        
        # Esperar a que termine
        for line in iter(stdout.readline, ""):
            print(line.strip())
        
        print("Iniciando backend desde venv...")
        ssh.exec_command("pkill -9 -f uvicorn")
        cmd = "cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && nohup ./venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000 > /root/backend_venv.log 2>&1 &"
        ssh.exec_command(cmd)
        
        import time
        time.sleep(10)
        
        stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost:8000/api/health")
        print(f"Health Check: {stdout.read().decode().strip()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    fix_with_venv()
