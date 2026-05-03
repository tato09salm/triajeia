
import paramiko

def fix_backend_once_and_for_all():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Reparación Crítica del Backend ---")

        # 1. Matar procesos zombies de uvicorn
        ssh.exec_command("pkill -9 -f uvicorn")
        ssh.exec_command("pkill -9 -f python")
        print("1. Procesos previos eliminados.")

        # 2. Iniciar el backend usando 'python3' explícitamente y asegurando que use el puerto 8000
        # También nos aseguramos de que el log se escriba correctamente
        cmd = "cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && nohup python3 -m uvicorn main:app --host 127.0.0.1 --port 8000 > /root/backend_new.log 2>&1 &"
        ssh.exec_command(cmd)
        print("2. Backend iniciado con python3 en 127.0.0.1:8000.")

        # 3. Esperar un momento y verificar si el puerto 8000 está abierto
        import time
        time.sleep(5)
        stdin, stdout, stderr = ssh.exec_command("netstat -tuln | grep 8000")
        netstat = stdout.read().decode().strip()
        if netstat:
            print(f"3. ¡ÉXITO! El backend está escuchando:\n{netstat}")
        else:
            print("3. ERROR: El puerto 8000 sigue cerrado. Revisando log:")
            stdin, stdout, stderr = ssh.exec_command("tail -n 20 /root/backend_new.log")
            print(stdout.read().decode())

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    fix_backend_once_and_for_all()
