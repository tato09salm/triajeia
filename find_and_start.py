
import paramiko

def find_uvicorn_and_start():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        # 1. Buscar uvicorn
        stdin, stdout, stderr = ssh.exec_command("which uvicorn")
        uvicorn_path = stdout.read().decode().strip()
        if not uvicorn_path:
            stdin, stdout, stderr = ssh.exec_command("find / -name uvicorn -type f -executable 2>/dev/null")
            uvicorn_path = stdout.read().decode().splitlines()[0] if stdout.read().decode() else "uvicorn"
        
        print(f"Uvicorn encontrado en: {uvicorn_path}")

        # 2. Asegurar que las dependencias estén instaladas
        print("Instalando dependencias faltantes...")
        ssh.exec_command("python3 -m pip install uvicorn fastapi sqlalchemy psycopg2-binary bcrypt passlib python-jose[cryptography] python-multipart python-dotenv")

        # 3. Reiniciar backend
        ssh.exec_command("pkill -9 -f uvicorn")
        cmd = f"cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && nohup python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 > /root/backend_final_fix.log 2>&1 &"
        ssh.exec_command(cmd)
        print("Backend reiniciado.")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    find_uvicorn_and_start()
