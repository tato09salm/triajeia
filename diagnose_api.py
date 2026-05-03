
import paramiko

def diagnose_api():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Diagnóstico de Accesibilidad de la API ---")
        
        # 1. Probar la API desde el servidor a través de Nginx
        print("\n1. Probando API vía Nginx (localhost/api/health):")
        stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost/api/health")
        print(stdout.read().decode().strip())

        # 2. Verificar logs de Nginx para ver el error de redirección o 401
        print("\n2. Logs de acceso de Nginx (últimos 10):")
        stdin, stdout, stderr = ssh.exec_command("tail -n 10 /var/log/nginx/access.log")
        print(stdout.read().decode())

        # 3. Probar login directamente con curl desde el servidor
        print("\n3. Probando Login directo a la API:")
        login_cmd = "curl -X POST http://localhost:8000/api/auth/token -H 'Content-Type: application/x-www-form-urlencoded' -d 'username=admin&password=admin123'"
        stdin, stdout, stderr = ssh.exec_command(login_cmd)
        print(stdout.read().decode())

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    diagnose_api()
