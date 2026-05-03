
import paramiko

def diagnose_crash():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Diagnóstico de Crash del Backend ---")
        
        # 1. Ver qué pasó en el log
        stdin, stdout, stderr = ssh.exec_command("cat /root/backend_auth_fix.log")
        print(f"Log del Backend:\n{stdout.read().decode()}")

        # 2. Ver procesos uvicorn
        stdin, stdout, stderr = ssh.exec_command("ps -ef | grep uvicorn")
        print(f"Procesos:\n{stdout.read().decode()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    diagnose_crash()
