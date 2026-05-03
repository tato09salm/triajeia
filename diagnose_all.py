
import paramiko

def diagnose_all():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Diagnóstico Total ---")
        
        # 1. Puertos abiertos
        print("\n1. Puertos escuchando:")
        stdin, stdout, stderr = ssh.exec_command("netstat -tuln")
        print(stdout.read().decode())

        # 2. Procesos de Python
        print("\n2. Procesos Python/Uvicorn:")
        stdin, stdout, stderr = ssh.exec_command("ps -ef | grep python")
        print(stdout.read().decode())

        # 3. Logs de Nginx Error
        print("\n3. Errores de Nginx (últimos 10):")
        stdin, stdout, stderr = ssh.exec_command("tail -n 10 /var/log/nginx/error.log")
        print(stdout.read().decode())

        # 4. Logs de Backend Stable
        print("\n4. Logs de Backend Stable (últimos 20):")
        stdin, stdout, stderr = ssh.exec_command("tail -n 20 /root/backend_stable.log")
        print(stdout.read().decode())

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    diagnose_all()
