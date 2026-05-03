
import paramiko

def fix_with_docker():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("Intentando arrancar con Docker...")
        ssh.exec_command("pkill -9 -f uvicorn")
        
        # Build image
        print("Construyendo imagen docker (esto tardará)...")
        stdin, stdout, stderr = ssh.exec_command("cd /root/triaje-clinico/backend && docker build -t triaje-backend .")
        for line in iter(stdout.readline, ""):
            print(line.strip())
            
        # Run container
        print("Iniciando contenedor...")
        ssh.exec_command("docker stop triaje-api || true && docker rm triaje-api || true")
        cmd = "docker run -d --name triaje-api --network host --env-file /root/triaje-clinico/backend/.env triaje-backend"
        ssh.exec_command(cmd)
        
        import time
        time.sleep(15)
        stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost:8000/api/health")
        print(f"Health Check: {stdout.read().decode().strip()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    fix_with_docker()
