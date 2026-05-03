
import paramiko

def check_python_version():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        stdin, stdout, stderr = ssh.exec_command("python3 --version")
        print(f"Python3: {stdout.read().decode().strip()}")
        
        stdin, stdout, stderr = ssh.exec_command("which python3")
        print(f"Which Python3: {stdout.read().decode().strip()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    check_python_version()
