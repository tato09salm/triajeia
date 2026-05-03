
import paramiko

def check_one_last_time_v14():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Estado Final v14 ---")
        stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost:8000/api/health")
        print(f"Health Check: {stdout.read().decode().strip()}")
        
        stdin, stdout, stderr = ssh.exec_command("ps -ef | grep uvicorn")
        print(f"Procesos:\n{stdout.read().decode()}")
        
        stdin, stdout, stderr = ssh.exec_command("tail -n 20 /root/backend_stable.log")
        print(f"Logs:\n{stdout.read().decode()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    check_one_last_time_v14()
