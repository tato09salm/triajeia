
import paramiko

def fix_backend_working_dir():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Reparación de Directorio y Ejecución ---")

        # 1. Matar procesos
        ssh.exec_command("pkill -9 -f uvicorn")
        
        # 2. Iniciar usando el módulo de python y asegurando PYTHONPATH
        cmd = "cd /root/triaje-clinico/backend && export PYTHONPATH=$PYTHONPATH:. && export $(grep -v '^#' .env | xargs) && nohup /usr/local/bin/python3.11 -m uvicorn main:app --host 0.0.0.0 --port 8000 > /root/backend_dir.log 2>&1 &"
        ssh.exec_command(cmd)
        print("Backend iniciado con PYTHONPATH.")

        import time
        time.sleep(10)
        
        stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost:8000/health")
        print(f"Health Check: {stdout.read().decode().strip()}")
        
        stdin, stdout, stderr = ssh.exec_command("tail -n 30 /root/backend_dir.log")
        print(f"Logs:\n{stdout.read().decode()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    fix_backend_working_dir()
