
import paramiko

def debug_build():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Depurando Construcción ---")
        
        # 1. Verificar node y npm
        print("\n1. Verificando Node y NPM:")
        stdin, stdout, stderr = ssh.exec_command("node -v && npm -v")
        print(stdout.read().decode())
        print(stderr.read().decode())

        # 2. Verificar memoria
        print("\n2. Memoria del sistema:")
        stdin, stdout, stderr = ssh.exec_command("free -h")
        print(stdout.read().decode())

        # 3. Intentar correr npm install manualmente y ver qué pasa
        print("\n3. Intentando npm install...")
        stdin, stdout, stderr = ssh.exec_command("cd /var/www/triaje-clinico/frontend && npm install --no-audit --no-fund")
        print(stdout.read().decode())
        print(stderr.read().decode())

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    debug_build()
