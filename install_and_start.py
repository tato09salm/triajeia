
import paramiko

def install_and_start():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("Instalando uvicorn y dependencias...")
        # Usar sudo si es necesario, aunque somos root
        ssh.exec_command("apt-get update && apt-get install -y python3-pip")
        ssh.exec_command("python3 -m pip install --upgrade pip")
        
        # Instalar todo lo necesario
        deps = "uvicorn fastapi sqlalchemy psycopg2-binary passlib[bcrypt] python-jose[cryptography] python-multipart python-dotenv bcrypt"
        stdin, stdout, stderr = ssh.exec_command(f"python3 -m pip install {deps}")
        
        # Esperar a que termine la instalación
        print("Esperando instalación...")
        exit_status = stdout.channel.recv_exit_status()
        print(f"Instalación terminada con status {exit_status}")

        # Reiniciar backend
        print("Iniciando backend...")
        ssh.exec_command("pkill -9 -f uvicorn")
        cmd = "cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && nohup python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 > /root/backend_final.log 2>&1 &"
        ssh.exec_command(cmd)
        
        time.sleep(5)
        stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost:8000/api/health")
        print(f"Health Check: {stdout.read().decode().strip()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    import time
    install_and_start()
