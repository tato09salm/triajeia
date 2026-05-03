
import paramiko

def debug_uvicorn():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Depurando Inicio de Uvicorn ---")
        
        # 1. Ver qué hay en el log
        stdin, stdout, stderr = ssh.exec_command("cat /root/backend_db_fix.log")
        print(f"Log:\n{stdout.read().decode()}")

        # 2. Intentar ejecutarlo sin nohup para ver el error inmediato
        cmd = "cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && /usr/bin/python3 -m uvicorn main:app --host 0.0.0.0 --port 8000"
        stdin, stdout, stderr = ssh.exec_command(cmd)
        
        # Leer salida de error
        print(f"Error Directo:\n{stderr.read().decode()}")
        print(f"Salida Directa:\n{stdout.read().decode()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    debug_uvicorn()
