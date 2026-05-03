
import paramiko

def verify_backend_and_db():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Verificando Salud del Backend y DB ---")
        
        # 1. Probar health check
        stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost:8000/api/health")
        health = stdout.read().decode().strip()
        print(f"Health Check: {health}")

        # 2. Ver logs del backend para errores de conexión a la DB
        stdin, stdout, stderr = ssh.exec_command("tail -n 20 /root/backend_db_fix.log")
        print(f"Logs del Backend:\n{stdout.read().decode()}")

        # 3. Probar login vía API (localhost)
        login_cmd = "curl -s -X POST http://localhost:8000/api/auth/token -H 'Content-Type: application/x-www-form-urlencoded' -d 'username=admin&password=admin123'"
        stdin, stdout, stderr = ssh.exec_command(login_cmd)
        login_res = stdout.read().decode().strip()
        print(f"Prueba de Login Local: {login_res}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    verify_backend_and_db()
