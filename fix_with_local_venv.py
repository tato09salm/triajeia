
import paramiko

def fix_with_local_venv():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("Buscando venv en el servidor...")
        stdin, stdout, stderr = ssh.exec_command("ls -d /root/triaje-clinico/backend/.venv")
        if stdout.channel.recv_exit_status() == 0:
            print("Venv encontrado. Intentando arrancar...")
            ssh.exec_command("pkill -9 -f uvicorn")
            cmd = "cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && nohup .venv/bin/python -m uvicorn main:app --host 0.0.0.0 --port 8000 > /root/backend_venv_real.log 2>&1 &"
            ssh.exec_command(cmd)
            
            import time
            time.sleep(10)
            stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost:8000/api/health")
            print(f"Health Check: {stdout.read().decode().strip()}")
        else:
            print("No se encontró venv local.")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    fix_with_local_venv()
