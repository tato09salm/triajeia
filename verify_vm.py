
import paramiko

def verify_vm():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Verification Results ---")
        
        # Check DB tables
        stdin, stdout, stderr = ssh.exec_command("sudo -u postgres psql -d triaje_ia -c '\dt'")
        tables = stdout.read().decode()
        if "No relations found" in tables or not tables.strip():
            print("DB Status: Database is empty (no tables found).")
        else:
            print(f"DB Status: Tables found:\n{tables}")
            # Check users count
            stdin, stdout, stderr = ssh.exec_command("sudo -u postgres psql -d triaje_ia -c 'SELECT count(*) FROM users'")
            print(f"Users Count: {stdout.read().decode().strip()}")

        # Check n8n process
        stdin, stdout, stderr = ssh.exec_command("ps -ef | grep n8n | grep -v grep")
        n8n_process = stdout.read().decode()
        if n8n_process:
            print(f"n8n Status: Running\n{n8n_process}")
        else:
            print("n8n Status: NOT running.")
            # Try to see why
            stdin, stdout, stderr = ssh.exec_command("tail -n 20 /root/n8n.log")
            print(f"n8n Logs:\n{stdout.read().decode()}")

        # Check App process (assuming it's a python app)
        stdin, stdout, stderr = ssh.exec_command("ps -ef | grep python | grep -v grep")
        python_processes = stdout.read().decode()
        print(f"Python processes:\n{python_processes}")

    except Exception as e:
        print(f"Verification error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    verify_vm()
