
import paramiko

def manual_fix():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("Buscando uvicorn en todo el sistema...")
        stdin, stdout, stderr = ssh.exec_command("find / -name uvicorn 2>/dev/null")
        paths = stdout.read().decode().splitlines()
        print(f"Paths: {paths}")

        if paths:
            uvicorn_bin = paths[0]
            print(f"Usando {uvicorn_bin}")
            ssh.exec_command("pkill -9 -f uvicorn")
            cmd = f"cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && nohup {uvicorn_bin} main:app --host 0.0.0.0 --port 8000 > /root/backend_manual.log 2>&1 &"
            ssh.exec_command(cmd)
            
            import time
            time.sleep(10)
            stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost:8000/api/health")
            print(f"Health Check: {stdout.read().decode().strip()}")
        else:
            print("No se encontró uvicorn.")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    manual_fix()
