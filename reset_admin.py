
import paramiko
import bcrypt

def get_password_hash(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

def reset_admin_password():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    new_password = "admin123"
    hashed_password = get_password_hash(new_password)

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print(f"--- Restableciendo Contraseña de Admin ---")
        
        # Usar un heredoc en bash para escribir el SQL de forma segura
        cmd_write = f"sudo -u postgres psql -d triaje_ia <<EOF\nUPDATE users SET hashed_password = '{hashed_password}' WHERE username = 'admin';\nEOF"
        stdin, stdout, stderr = ssh.exec_command(cmd_write)
        
        print(stdout.read().decode())
        print(stderr.read().decode())

        # Verificar final
        print("--- Verificación Final ---")
        cmd_verify = "sudo -u postgres psql -d triaje_ia -c \"SELECT username, LEFT(hashed_password, 10) FROM users WHERE username = 'admin';\""
        stdin, stdout, stderr = ssh.exec_command(cmd_verify)
        print(stdout.read().decode())

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    reset_admin_password()
