
import paramiko

def diagnose_final():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Diagnóstico de Última Instancia ---")
        
        # 1. ¿Qué está escuchando en el puerto 8000?
        print("\n1. Puerto 8000 (ss -lptn):")
        stdin, stdout, stderr = ssh.exec_command("ss -lptn | grep 8000")
        print(stdout.read().decode())

        # 2. Intentar un curl local con verbose
        print("\n2. Curl verbose (curl -v http://127.0.0.1:8000/api/health):")
        stdin, stdout, stderr = ssh.exec_command("curl -v http://127.0.0.1:8000/api/health")
        print(stdout.read().decode())
        print(stderr.read().decode())

        # 3. Ver el log del backend estable
        print("\n3. Log del backend stable (cat /root/backend_stable.log):")
        stdin, stdout, stderr = ssh.exec_command("cat /root/backend_stable.log")
        print(stdout.read().decode())

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    diagnose_final()
