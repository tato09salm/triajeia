
import paramiko

def verify_and_check_db():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Verificación de Salud ---")
        stdin, stdout, stderr = ssh.exec_command("curl -s http://127.0.0.1:8000/health")
        print(f"API Health: {stdout.read().decode().strip()}")

        print("\n--- Verificación de Logs (Posibles errores de Auth) ---")
        stdin, stdout, stderr = ssh.exec_command("tail -n 50 /root/backend_ok.log")
        print(stdout.read().decode())

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    verify_and_check_db()
