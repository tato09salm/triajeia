
import paramiko

def fix_docker_conflict():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Resolviendo Conflicto de Docker ---")

        # 1. Detener contenedores Docker que usan el puerto 8000
        print("Buscando contenedores en puerto 8000...")
        ssh.exec_command("docker stop $(docker ps -q --filter 'publish=8000')")
        ssh.exec_command("docker rm $(docker ps -aq --filter 'publish=8000')")
        
        # 2. Matar cualquier proceso uvicorn
        ssh.exec_command("pkill -9 -f uvicorn")
        
        # 3. Iniciar el backend nativo (el que configuramos con .env)
        print("Reiniciando backend nativo...")
        cmd = "cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && nohup /usr/local/bin/python3.11 -m uvicorn main:app --host 0.0.0.0 --port 8000 > /root/backend_native.log 2>&1 &"
        ssh.exec_command(cmd)

        import time
        time.sleep(10)
        
        # 4. Verificar salud
        stdin, stdout, stderr = ssh.exec_command("curl -s http://127.0.0.1:8000/api/health")
        health = stdout.read().decode().strip()
        print(f"Health Check (8000): {health}")
        
        if not health:
            stdin, stdout, stderr = ssh.exec_command("tail -n 20 /root/backend_native.log")
            print(f"Logs:\n{stdout.read().decode()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    fix_docker_conflict()
