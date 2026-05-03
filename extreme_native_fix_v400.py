
import paramiko

def fix_backend_native_v400():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Reparación Nativa Crítica v400 ---")

        # 1. Limpieza absoluta
        ssh.exec_command("pkill -9 -f uvicorn")
        ssh.exec_command("pkill -9 -f python")
        ssh.exec_command("pkill -9 -f n8n")
        
        # 2. Iniciar Backend con el comando exacto que funciona en terminal
        print("Iniciando Backend...")
        cmd_backend = "cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && nohup python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 > /root/backend_v400.log 2>&1 &"
        ssh.exec_command(cmd_backend)

        # 3. Iniciar n8n
        print("Iniciando n8n...")
        cmd_n8n = "export PATH=$PATH:/usr/local/bin:/usr/bin && nohup n8n start > /root/n8n_v400.log 2>&1 &"
        ssh.exec_command(cmd_n8n)

        import time
        time.sleep(10)
        
        # 4. Verificación
        stdin, stdout, stderr = ssh.exec_command("ps -ef | grep -E 'uvicorn|n8n' | grep -v grep")
        print(f"Procesos:\n{stdout.read().decode()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    fix_backend_native_v400()
