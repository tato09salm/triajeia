
import paramiko

def find_python_and_run():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Localizando Python y Ejecutando ---")

        # 1. Encontrar la ruta real de python3.11 o similar
        stdin, stdout, stderr = ssh.exec_command("find /usr -name python3* -type f -executable")
        py_paths = stdout.read().decode().splitlines()
        print(f"Rutas de python encontradas: {py_paths}")
        
        # Filtrar para evitar carpetas de config o lib
        valid_py = next((p for p in py_paths if "/bin/python" in p and "config" not in p and "m" not in p), "/usr/bin/python3")
        print(f"Usando: {valid_py}")

        # 2. Actualizar el wrapper
        wrapper_script = f"""#!/bin/bash
cd /root/triaje-clinico/backend
pkill -9 -f uvicorn
export $(grep -v '^#' .env | xargs)
nohup {valid_py} -m uvicorn main:app --host 0.0.0.0 --port 8000 > /root/backend_deploy.log 2>&1 &
"""
        ssh.exec_command(f"echo '{wrapper_script}' > /root/run_backend.sh")
        ssh.exec_command("chmod +x /root/run_backend.sh")
        
        # 3. Ejecutar
        ssh.exec_command("/root/run_backend.sh")
        print("Backend ejecutado.")

        # 4. Esperar y verificar
        import time
        time.sleep(10)
        
        stdin, stdout, stderr = ssh.exec_command("curl -s http://127.0.0.1:8000/health")
        print(f"Health Check: {stdout.read().decode().strip()}")
        
        stdin, stdout, stderr = ssh.exec_command("tail -n 20 /root/backend_deploy.log")
        print(f"Logs:\n{stdout.read().decode()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    find_python_and_run()
