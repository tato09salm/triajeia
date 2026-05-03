
import paramiko

def check_progress():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Estado Actual ---")
        
        # 1. Backend Health
        stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost:8000/health")
        print(f"Backend API: {stdout.read().decode().strip()}")

        # 2. Build Progress
        stdin, stdout, stderr = ssh.exec_command("tail -n 10 /root/frontend_build.log")
        print(f"Progreso Build:\n{stdout.read().decode()}")

        # 3. Check dist
        stdin, stdout, stderr = ssh.exec_command("ls -l /var/www/triaje-clinico/frontend/dist/index.html")
        print(f"¿Existe index.html?: {stdout.read().decode().strip() or 'No aún'}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    check_progress()
