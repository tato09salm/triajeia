
import paramiko

def final_verify():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("Esperando 15 segundos para el inicio del backend...")
        import time
        time.sleep(15)
        
        print("--- Verificando Procesos ---")
        stdin, stdout, stderr = ssh.exec_command("ps -ef | grep python")
        print(stdout.read().decode())
        
        print("--- Verificando Puerto 8000 ---")
        stdin, stdout, stderr = ssh.exec_command("netstat -tuln | grep 8000")
        print(stdout.read().decode())

        print("--- Verificando Health Check ---")
        stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost:8000/api/health")
        print(f"Health Check: {stdout.read().decode().strip()}")

        print("--- Últimas líneas de backend_run.log ---")
        stdin, stdout, stderr = ssh.exec_command("tail -n 20 /root/backend_run.log")
        print(stdout.read().decode())

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    final_verify()
