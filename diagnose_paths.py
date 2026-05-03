
import paramiko

def diagnose_server_paths():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Diagnóstico de Rutas y Paquetes ---")
        
        # 1. Ver dónde se instalaron los paquetes de pip
        print("\n1. Pip show uvicorn:")
        stdin, stdout, stderr = ssh.exec_command("python3 -m pip show uvicorn")
        print(stdout.read().decode())

        # 2. Ver el PATH de root
        print("\n2. PATH actual:")
        stdin, stdout, stderr = ssh.exec_command("echo $PATH")
        print(stdout.read().decode())

        # 3. Listar archivos en /root/.local/bin
        print("\n3. Contenido de /root/.local/bin:")
        stdin, stdout, stderr = ssh.exec_command("ls -F /root/.local/bin")
        print(stdout.read().decode())

        # 4. Listar archivos en /usr/local/bin
        print("\n4. Contenido de /usr/local/bin:")
        stdin, stdout, stderr = ssh.exec_command("ls -F /usr/local/bin")
        print(stdout.read().decode())

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    diagnose_server_paths()
