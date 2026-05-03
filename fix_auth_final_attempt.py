
import paramiko

def fix_auth_final_attempt():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Reparación de Autenticación Definitiva ---")

        # 1. Matar procesos
        ssh.exec_command("pkill -9 -f uvicorn")
        ssh.exec_command("pkill -9 -f python")
        
        # 2. Reinstalar bcrypt en el entorno global por si hay conflicto de versiones
        ssh.exec_command("python3 -m pip install --upgrade bcrypt passlib")

        # 3. Iniciar el backend con el python del sistema
        cmd = "cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && nohup python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 > /root/backend_auth_fix.log 2>&1 &"
        ssh.exec_command(cmd)
        print("Backend iniciado.")

        # 4. Esperar y probar login localmente
        import time
        time.sleep(10)
        
        login_cmd = "curl -s -X POST http://localhost:8000/api/auth/token -H 'Content-Type: application/x-www-form-urlencoded' -d 'username=admin&password=admin123'"
        stdin, stdout, stderr = ssh.exec_command(login_cmd)
        result = stdout.read().decode().strip()
        print(f"Prueba Login Directa (admin/admin123): {result}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    fix_auth_final_attempt()
