
import paramiko

def fix_backend_host_and_run():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Intento Final: Backend en 0.0.0.0 ---")

        # 1. Matar procesos uvicorn
        ssh.exec_command("pkill -9 -f uvicorn")
        
        # 2. Iniciar en 0.0.0.0 para que sea accesible desde el exterior y Nginx
        # Y asegurar que usamos el python3 del sistema
        cmd = "cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && nohup python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 > /root/backend_deploy.log 2>&1 &"
        ssh.exec_command(cmd)
        print("Backend iniciado en 0.0.0.0:8000.")

        # 3. Dar tiempo
        import time
        time.sleep(10)
        
        # 4. Verificar localmente
        stdin, stdout, stderr = ssh.exec_command("curl -s http://127.0.0.1:8000/api/health")
        print(f"Resultado Health Check (127.0.0.1): {stdout.read().decode().strip()}")
        
        stdin, stdout, stderr = ssh.exec_command("tail -n 20 /root/backend_deploy.log")
        print(f"Logs:\n{stdout.read().decode()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    fix_backend_host_and_run()
