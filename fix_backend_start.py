
import paramiko

def fix_backend_start():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        # 1. Encontrar python
        stdin, stdout, stderr = ssh.exec_command("which python3")
        py_path = stdout.read().decode().strip() or "/usr/bin/python3"
        print(f"Usando python en: {py_path}")

        # 2. Reiniciar backend
        ssh.exec_command("pkill -9 -f uvicorn")
        cmd = f"cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && nohup {py_path} -m uvicorn main:app --host 0.0.0.0 --port 8000 > /root/backend_db_fix.log 2>&1 &"
        ssh.exec_command(cmd)
        print("Backend reiniciado.")

        import time
        time.sleep(5)
        
        stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost:8000/api/health")
        print(f"Health Check: {stdout.read().decode().strip()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    fix_backend_start()
