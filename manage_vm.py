
import paramiko
from scp import SCPClient
import os

def manage_vm():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"
    remote_backup_path = "/tmp/triaje_ia.backup"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        
        print(f"Connecting to {hostname}...")
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        print("Connected successfully!")

        # 1. Drop existing DB to start clean
        print("Dropping existing triaje_ia if it exists...")
        ssh.exec_command("sudo -u postgres dropdb triaje_ia --if-exists")

        # 2. Restore using pg_restore as postgres user
        print("Restoring database using pg_restore as postgres user...")
        # Note: --create will create the database 'triaje_ia' as defined in the backup
        cmd = f"sudo -u postgres pg_restore -d postgres --create {remote_backup_path}"
        stdin, stdout, stderr = ssh.exec_command(cmd)
        
        # We read to ensure it finishes
        restore_stdout = stdout.read().decode()
        restore_stderr = stderr.read().decode()
        
        print(f"Restore Stdout: {restore_stdout}")
        print(f"Restore Stderr: {restore_stderr}")

        # 3. Verify connection
        print("Verifying database content...")
        stdin, stdout, stderr = ssh.exec_command("sudo -u postgres psql -d triaje_ia -c '\dt'")
        tables = stdout.read().decode()
        print(f"Tables:\n{tables}")

        # 4. Start n8n
        print("Checking n8n...")
        stdin, stdout, stderr = ssh.exec_command("ps -ef | grep n8n | grep -v grep")
        if not stdout.read().decode():
            print("Starting n8n...")
            ssh.exec_command("nohup n8n start > /root/n8n.log 2>&1 &")
            print("n8n started.")
        else:
            print("n8n is already running.")

        print("All tasks completed!")

    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    manage_vm()
