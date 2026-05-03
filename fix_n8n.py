
import paramiko

def fix_n8n():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("Ensuring PM2 is globally available...")
        ssh.exec_command("npm install -g pm2")
        
        print("Finding n8n binary...")
        stdin, stdout, stderr = ssh.exec_command("find /usr -name n8n")
        n8n_find = stdout.read().decode().strip()
        print(f"Find n8n: {n8n_find}")
        
        # Look for the bin/n8n specifically
        n8n_bin = "n8n"
        for line in n8n_find.split('\n'):
            if line.endswith('bin/n8n'):
                n8n_bin = line
                break
            
        print(f"Using n8n binary: {n8n_bin}")
        
        print("Installing n8n globally...")
        ssh.exec_command("npm install -g n8n")
        
        print("Starting n8n with PM2...")
        # Clear existing
        ssh.exec_command("pm2 delete n8n")
        # Start n8n using full path to binary
        pm2_cmd = "pm2 start n8n -- start"
        stdin, stdout, stderr = ssh.exec_command(pm2_cmd)
        
        print("Wait 15s...")
        import time
        time.sleep(15)
        
        print("Checking port 5678...")
        stdin, stdout, stderr = ssh.exec_command("netstat -tuln | grep 5678")
        print(stdout.read().decode())

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    fix_n8n()
