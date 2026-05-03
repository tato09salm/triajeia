
import paramiko

def fix_backend_native_final():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Reparación Nativa Final v2 ---")

        # 1. Matar procesos
        ssh.exec_command("pkill -9 -f uvicorn")
        ssh.exec_command("pkill -9 -f python")
        ssh.exec_command("pkill -9 -f n8n")
        
        # 2. Iniciar Backend usando la ruta absoluta del python que encontramos antes
        # Y el comando que sabemos que funciona por TECHNICAL.md
        print("Arrancando Backend...")
        cmd_backend = "cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && nohup /usr/bin/python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 > /root/backend_stable.log 2>&1 &"
        ssh.exec_command(cmd_backend)

        # 3. Iniciar n8n
        print("Arrancando n8n...")
        cmd_n8n = "export PATH=$PATH:/usr/local/bin:/usr/bin && nohup n8n start > /root/n8n_stable.log 2>&1 &"
        ssh.exec_command(cmd_n8n)

        import time
        time.sleep(10)
        
        # 4. Verificar
        print("\n--- Verificación ---")
        stdin, stdout, stderr = ssh.exec_command("ps -ef | grep -E 'uvicorn|n8n' | grep -v grep")
        print(f"Procesos:\n{stdout.read().decode()}")
        
        stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost:8000/api/health")
        print(f"Health Check: {stdout.read().decode().strip()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    fix_backend_native_final()
