
import paramiko

def check_admin_user():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Verificando Usuario Admin ---")
        
        # 1. Consultar el usuario admin
        cmd = "sudo -u postgres psql -d triaje_ia -c \"SELECT username, email, role, is_active FROM users WHERE username = 'admin';\""
        stdin, stdout, stderr = ssh.exec_command(cmd)
        result = stdout.read().decode()
        print(f"Resultado consulta:\n{result}")

        if "admin" not in result:
            print("El usuario 'admin' NO existe. Buscando todos los usuarios:")
            cmd_all = "sudo -u postgres psql -d triaje_ia -c \"SELECT username, role FROM users;\""
            stdin, stdout, stderr = ssh.exec_command(cmd_all)
            print(stdout.read().decode())
        else:
            print("El usuario 'admin' existe.")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    check_admin_user()
