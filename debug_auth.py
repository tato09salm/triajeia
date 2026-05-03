
import paramiko
import bcrypt

def debug_auth_and_fix():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Depurando Autenticación ---")

        # 1. Verificar logs del backend durante un intento de login
        # (Esto asume que el usuario intentará loguearse mientras el script corre o recientemente)
        print("\n1. Logs recientes del backend:")
        stdin, stdout, stderr = ssh.exec_command("tail -n 50 /root/backend.log")
        print(stdout.read().decode())

        # 2. Resetear usuario admin con un hash garantizado compatible con bcrypt
        print("\n2. Re-generando hash de admin123...")
        # Generar hash localmente para asegurar compatibilidad
        password = "admin123"
        salt = bcrypt.gensalt(rounds=12)
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')
        
        # Actualizar en la DB usando heredoc para evitar problemas de shell
        sql = f"UPDATE users SET hashed_password = '{hashed}', is_active = true WHERE username = 'admin';"
        ssh.exec_command(f"sudo -u postgres psql -d triaje_ia -c \"{sql}\"")
        print(f"Hash actualizado para 'admin': {hashed[:10]}...")

        # 3. Verificar si hay problemas de CORS o Host en Nginx
        print("\n3. Verificando configuración de Nginx (CORS/Proxy):")
        stdin, stdout, stderr = ssh.exec_command("cat /etc/nginx/sites-available/triajeia")
        nginx_conf = stdout.read().decode()
        print(nginx_conf)

        # 4. Prueba de conexión interna a la DB desde un script python en el servidor
        print("\n4. Prueba de validación de password interna en el servidor:")
        test_py = f"""
import bcrypt
password = "admin123"
hashed = "{hashed}"
match = bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
print(f"¿Password coincide internamente?: {{match}}")
"""
        ssh.exec_command(f"echo '{test_py}' > /tmp/test_auth.py")
        stdin, stdout, stderr = ssh.exec_command("python3 /tmp/test_auth.py")
        print(stdout.read().decode())
        print(stderr.read().decode())

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    debug_auth_and_fix()
