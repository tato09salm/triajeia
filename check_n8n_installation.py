
import paramiko

def check_n8n():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("Checking n8n status...")
        # Check if n8n binary exists, or npm global, or docker, or pm2
        cmd = "which n8n || npm list -g n8n --depth=0 || docker ps | grep n8n || pm2 list | grep n8n"
        stdin, stdout, stderr = ssh.exec_command(cmd)
        output = stdout.read().decode('utf-8', errors='replace')
        error = stderr.read().decode('utf-8', errors='replace')
        
        # Avoid printing non-ascii characters to windows terminal
        clean_output = "".join([c if ord(c) < 128 else "?" for c in output])
        print(f"Output: {clean_output}")
        
        if "n8n" in output.lower():
            print("n8n appears to be installed.")
            # Try to see if it's running on 5678
            stdin, stdout, stderr = ssh.exec_command("netstat -tuln | grep 5678")
            port_check = stdout.read().decode()
            if "5678" in port_check:
                print("n8n is RUNNING on port 5678.")
            else:
                print("n8n is installed but NOT RUNNING on port 5678.")
        else:
            print("n8n is NOT installed.")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    check_n8n()
