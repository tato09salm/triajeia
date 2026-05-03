
import paramiko

def check_fix_status():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Verificando Reparación ---")
        
        # Check Nginx
        stdin, stdout, stderr = ssh.exec_command("systemctl status nginx | grep Active")
        print(f"Nginx Status: {stdout.read().decode().strip()}")
        
        # Check dist folder
        stdin, stdout, stderr = ssh.exec_command("ls -F /var/www/triaje-clinico/frontend/dist")
        print(f"Contenido dist: {stdout.read().decode().strip()}")

        # Check Backend
        stdin, stdout, stderr = ssh.exec_command("ps -ef | grep uvicorn | grep -v grep")
        print(f"Backend Status: {stdout.read().decode().strip()}")

        # Check DB connection from backend log
        stdin, stdout, stderr = ssh.exec_command("tail -n 20 /root/backend.log")
        print(f"Últimos logs backend:\n{stdout.read().decode()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    check_fix_status()
