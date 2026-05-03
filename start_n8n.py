
import paramiko

def start_n8n():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("Starting n8n with PM2...")
        # Check if pm2 is installed
        stdin, stdout, stderr = ssh.exec_command("which pm2")
        if not stdout.read().decode().strip():
            print("PM2 not found. Installing PM2...")
            ssh.exec_command("npm install -g pm2")
        
        # Start n8n using pm2
        # We use the full path to n8n if possible
        stdin, stdout, stderr = ssh.exec_command("which n8n")
        n8n_path = stdout.read().decode().strip()
        if not n8n_path:
            n8n_path = "n8n"
            
        cmd = f"pm2 start {n8n_path} --name n8n -- start"
        stdin, stdout, stderr = ssh.exec_command(cmd)
        print(stdout.read().decode())
        
        print("Saving PM2 list...")
        ssh.exec_command("pm2 save")
        
        print("Checking port 5678 again...")
        import time
        time.sleep(5)
        stdin, stdout, stderr = ssh.exec_command("netstat -tuln | grep 5678")
        print(stdout.read().decode())

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    start_n8n()
