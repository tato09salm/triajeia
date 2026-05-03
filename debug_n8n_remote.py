
import paramiko
import time

def debug_n8n():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("Checking n8n.log...")
        stdin, stdout, stderr = ssh.exec_command("cat /root/n8n.log")
        logs = stdout.read().decode('utf-8', errors='replace')
        # Clean logs for printing
        clean_logs = "".join([c if ord(c) < 128 else "?" for c in logs])
        print(clean_logs)

        print("\nChecking port 5678...")
        stdin, stdout, stderr = ssh.exec_command("netstat -tuln | grep 5678")
        print(stdout.read().decode())

    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    debug_n8n()
