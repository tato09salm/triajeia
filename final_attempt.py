
import paramiko

def final_attempt():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Intento Definitivo ---")

        # 1. Matar todo
        ssh.exec_command("pkill -9 -f uvicorn")
        ssh.exec_command("pkill -9 -f python")
        
        # 2. Iniciar con la ruta absoluta que funciona
        cmd = "cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && nohup /usr/local/bin/python3.11 /usr/local/bin/uvicorn main:app --host 127.0.0.1 --port 8000 > /root/backend_ok.log 2>&1 &"
        ssh.exec_command(cmd)
        print("Backend iniciado con ruta absoluta.")

        # 3. Dar tiempo y verificar
        import time
        time.sleep(10)
        
        stdin, stdout, stderr = ssh.exec_command("curl -s http://127.0.0.1:8000/health")
        print(f"Resultado Health Check: {stdout.read().decode().strip()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    final_attempt()
