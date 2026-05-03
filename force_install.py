
import paramiko

def force_install():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("Instalando dependencias con --break-system-packages...")
        deps = "uvicorn fastapi sqlalchemy psycopg2-binary passlib[bcrypt] python-jose[cryptography] python-multipart python-dotenv bcrypt"
        # Usamos --break-system-packages para evitar el error de entorno gestionado externamente en Ubuntu nuevo
        ssh.exec_command(f"python3 -m pip install {deps} --break-system-packages")
        
        import time
        time.sleep(30) # Esperar un tiempo razonable
        
        print("Iniciando backend...")
        ssh.exec_command("pkill -9 -f uvicorn")
        cmd = "cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && nohup python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 > /root/backend_final.log 2>&1 &"
        ssh.exec_command(cmd)
        
        time.sleep(10)
        stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost:8000/api/health")
        print(f"Health Check: {stdout.read().decode().strip()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    force_install()
