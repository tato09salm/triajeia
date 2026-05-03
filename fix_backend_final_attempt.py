
import paramiko

def fix_backend_final_attempt():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("Instalando uvicorn vía pip3...")
        ssh.exec_command("python3 -m pip install uvicorn fastapi sqlalchemy psycopg2-binary passlib[bcrypt] python-jose[cryptography] python-multipart python-dotenv bcrypt --break-system-packages")
        
        import time
        time.sleep(20)
        
        print("Buscando uvicorn en ~/.local/bin...")
        stdin, stdout, stderr = ssh.exec_command("ls /root/.local/bin/uvicorn")
        uvicorn_bin = "/root/.local/bin/uvicorn" if stdout.channel.recv_exit_status() == 0 else "uvicorn"
        
        print(f"Iniciando con {uvicorn_bin}...")
        ssh.exec_command("pkill -9 -f uvicorn")
        cmd = f"cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && nohup {uvicorn_bin} main:app --host 0.0.0.0 --port 8000 > /root/backend_stable.log 2>&1 &"
        ssh.exec_command(cmd)
        
        time.sleep(10)
        stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost:8000/api/health")
        print(f"Health Check: {stdout.read().decode().strip()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    fix_backend_final_attempt()
