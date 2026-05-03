
import paramiko

def final_status_check():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Estado Actual de Servicios ---")
        
        # 1. Health check vía DuckDNS (externo/Nginx)
        stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost/api/health")
        print(f"Health API (Nginx): {stdout.read().decode().strip()}")

        # 2. Health check directo al puerto 8000
        stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost:8000/api/health")
        print(f"Health API (Directo): {stdout.read().decode().strip()}")

        # 3. Procesos
        stdin, stdout, stderr = ssh.exec_command("ps -ef | grep -E 'uvicorn|n8n' | grep -v grep")
        print(f"Procesos:\n{stdout.read().decode()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    final_status_check()
