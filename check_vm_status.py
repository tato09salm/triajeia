import paramiko
import sys

def check_status():
    host = "165.227.83.231"
    user = "root"
    key_path = r"..\tatO9tatitosX"
    passphrase = "tatO9tatitosX"
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(host, username=user, key_filename=key_path, passphrase=passphrase)
    
    cmd = "ls /root"
    print(f"Checking: {cmd}")
    stdin, stdout, stderr = ssh.exec_command(cmd)
    print(stdout.read().decode())
    
    ssh.close()

if __name__ == "__main__":
    check_status()
