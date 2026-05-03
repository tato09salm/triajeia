
import paramiko

def extreme_fix():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Reparación Extrema del Backend ---")

        # 1. Matar absolutamente todo lo relacionado a python o uvicorn
        ssh.exec_command("pkill -9 -f uvicorn")
        ssh.exec_command("pkill -9 -f python")
        
        # 2. Reinstalar uvicorn y dependencias críticas en el python del sistema (si faltan)
        print("Asegurando dependencias...")
        ssh.exec_command("python3 -m pip install uvicorn fastapi sqlalchemy psycopg2-binary passlib[bcrypt] python-jose[cryptography] python-multipart python-dotenv bcrypt")

        # 3. Iniciar el backend con el python3 del sistema directamente
        # Usamos --host 0.0.0.0 para evitar problemas de resolución de localhost
        cmd = "cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && nohup python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 > /root/backend_extreme.log 2>&1 &"
        ssh.exec_command(cmd)
        print("Backend iniciado con python3 (sistema).")

        # 4. Esperar y verificar
        import time
        time.sleep(15)
        
        stdin, stdout, stderr = ssh.exec_command("curl -s http://127.0.0.1:8000/api/health")
        health = stdout.read().decode().strip()
        print(f"Health Check (8000/api/health): {health}")
        
        if not health:
            stdin, stdout, stderr = ssh.exec_command("tail -n 20 /root/backend_extreme.log")
            print(f"Logs de error:\n{stdout.read().decode()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    extreme_fix()
