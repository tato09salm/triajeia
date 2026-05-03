
import paramiko
import time

def setup_n8n():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("Checking if n8n is installed...")
        stdin, stdout, stderr = ssh.exec_command("n8n --version")
        version = stdout.read().decode().strip()
        
        if not version:
            print("n8n not found. Installing n8n globally...")
            # Using --unsafe-perm because sometimes it's needed for global installs as root
            stdin, stdout, stderr = ssh.exec_command("npm install -g n8n --unsafe-perm")
            # Wait for installation to complete
            exit_status = stdout.channel.recv_exit_status()
            if exit_status == 0:
                print("n8n installed successfully.")
            else:
                print(f"Failed to install n8n. Error: {stderr.read().decode()}")
                return

        print("Checking for PM2...")
        stdin, stdout, stderr = ssh.exec_command("pm2 -v")
        if not stdout.read().decode().strip():
            print("PM2 not found. Installing PM2...")
            ssh.exec_command("npm install -g pm2")
            stdout.channel.recv_exit_status()

        print("Starting n8n with PM2...")
        # Delete existing n8n process if any
        ssh.exec_command("pm2 delete n8n")
        
        # Start n8n. We use 'n8n start'
        # Sometimes n8n needs a bit of memory, so we can set that if needed, 
        # but let's try simple start first.
        stdin, stdout, stderr = ssh.exec_command("pm2 start n8n --name n8n -- start")
        stdout.channel.recv_exit_status()
        
        print("Waiting for n8n to start (15s)...")
        time.sleep(15)
        
        print("Checking port 5678...")
        stdin, stdout, stderr = ssh.exec_command("netstat -tuln | grep 5678")
        port_out = stdout.read().decode().strip()
        
        if "5678" in port_out:
            print(f"SUCCESS: n8n is running on port 5678.")
            print(f"URL: http://165.227.83.231:5678")
        else:
            print("n8n started but port 5678 is not active. Checking logs...")
            stdin, stdout, stderr = ssh.exec_command("pm2 logs n8n --lines 50 --nostream")
            print(stdout.read().decode('utf-8', errors='replace'))

    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    setup_n8n()
