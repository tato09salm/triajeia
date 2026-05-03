
import paramiko

def run_via_script():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("Subiendo run.py...")
        with paramiko.SFTPClient.from_transport(ssh.get_transport()) as sftp:
            sftp.put(r"C:\Users\LENOVO\Downloads\triaje-clinico\backend\run.py", "/root/triaje-clinico/backend/run.py")

        print("Iniciando backend con python3 run.py...")
        ssh.exec_command("pkill -9 -f uvicorn")
        ssh.exec_command("pkill -9 -f python")
        cmd = "cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && nohup python3 run.py > /root/backend_run.log 2>&1 &"
        ssh.exec_command(cmd)
        
        import time
        time.sleep(10)
        
        stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost:8000/api/health")
        print(f"Health Check: {stdout.read().decode().strip()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    run_via_script()
