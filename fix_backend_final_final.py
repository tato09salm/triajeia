
import paramiko

def fix_backend_final_final():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("Configurando entorno y arrancando...")
        # 1. Asegurar que uvicorn esté en el PATH
        ssh.exec_command("export PATH=$PATH:/root/.local/bin")
        
        # 2. Arrancar usando el módulo de python directamente
        cmd = "cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && nohup python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 > /root/backend_last_try.log 2>&1 &"
        ssh.exec_command(cmd)
        
        import time
        time.sleep(10)
        
        stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost:8000/api/health")
        res = stdout.read().decode().strip()
        print(f"Health Check: {res}")
        
        if not res:
            print("Logs de error:")
            stdin, stdout, stderr = ssh.exec_command("cat /root/backend_last_try.log")
            print(stdout.read().decode())

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    fix_backend_final_final()
