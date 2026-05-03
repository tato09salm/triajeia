
import paramiko

def check_v2():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        # Test /health
        stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost:8000/health")
        print(f"Health check: {stdout.read().decode().strip()}")

        # Test users from API (assuming /api/users or similar exists, let's try /)
        stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost:8000/")
        print(f"Root endpoint: {stdout.read().decode().strip()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    check_v2()
