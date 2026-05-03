
import paramiko

def try_everything():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("Buscando uvicorn...")
        stdin, stdout, stderr = ssh.exec_command("find /usr -name uvicorn")
        print(f"Uvicorn paths: {stdout.read().decode()}")

        print("Instalando uvicorn globalmente...")
        ssh.exec_command("apt-get install -y uvicorn") # Intentar vía apt
        
        print("Iniciando con uvicorn directo...")
        ssh.exec_command("pkill -9 -f uvicorn")
        cmd = "cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && nohup uvicorn main:app --host 0.0.0.0 --port 8000 > /root/backend_direct.log 2>&1 &"
        ssh.exec_command(cmd)
        
        import time
        time.sleep(5)
        stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost:8000/api/health")
        print(f"Health Check: {stdout.read().decode().strip()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    try_everything()
