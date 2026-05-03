
import paramiko

def debug_pip():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        # Intentar instalar solo uvicorn y ver el error
        stdin, stdout, stderr = ssh.exec_command("python3 -m pip install uvicorn")
        print(f"Stdout:\n{stdout.read().decode()}")
        print(f"Stderr:\n{stderr.read().decode()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    debug_pip()
