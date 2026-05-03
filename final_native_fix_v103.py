
import paramiko

def fix_backend_native_final_v103():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Intento Definitivo Nativo v103 ---")

        # 1. Matar procesos
        ssh.exec_command("pkill -9 -f uvicorn")
        ssh.exec_command("pkill -9 -f python")
        
        # 2. Iniciar usando el ejecutable directo de uvicorn y puerto 8000
        # Sin --reload para evitar procesos hijos extra y asegurar estabilidad
        cmd = "cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && nohup /usr/local/bin/uvicorn main:app --host 0.0.0.0 --port 8000 > /root/backend_stable.log 2>&1 &"
        ssh.exec_command(cmd)
        print("Backend iniciado.")

        # 3. Iniciar n8n
        ssh.exec_command("pkill -9 -f n8n")
        ssh.exec_command("nohup n8n start > /root/n8n_stable.log 2>&1 &")
        print("n8n iniciado.")

        # 4. Esperar y verificar
        import time
        time.sleep(10)
        
        stdin, stdout, stderr = ssh.exec_command("curl -s http://127.0.0.1:8000/api/health")
        print(f"Health Check: {stdout.read().decode().strip()}")
        
        stdin, stdout, stderr = ssh.exec_command("ps -ef | grep -E 'uvicorn|n8n' | grep -v grep")
        print(f"Procesos:\n{stdout.read().decode()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    fix_backend_native_final_v103()
