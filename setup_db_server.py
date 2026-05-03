
import paramiko

def setup_db_credentials():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Configurando Credenciales de Base de Datos en el Servidor ---")
        
        # 1. Cambiar la contraseña del usuario postgres a 'sa'
        print("Cambiando password de usuario postgres...")
        ssh.exec_command("sudo -u postgres psql -c \"ALTER USER postgres PASSWORD 'sa';\"")
        
        # 2. Asegurar que la DB triaje_ia existe
        print("Verificando existencia de la base de datos triaje_ia...")
        stdin, stdout, stderr = ssh.exec_command("sudo -u postgres psql -lqt | cut -d \| -f 1 | grep -qw triaje_ia")
        if stdout.channel.recv_exit_status() != 0:
            print("Creando base de datos triaje_ia...")
            ssh.exec_command("sudo -u postgres createdb triaje_ia")
        else:
            print("La base de datos triaje_ia ya existe.")

        # 3. Actualizar .env del backend en el servidor
        print("Actualizando .env del backend...")
        env_content = """
DB_HOST=localhost
DB_PORT=5432
DB_NAME=triaje_ia
DB_USER=postgres
DB_PASSWORD=sa
SECRET_KEY=tu_secret_key_aqui
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
"""
        ssh.exec_command(f"echo '{env_content}' > /root/triaje-clinico/backend/.env")
        
        # Reiniciar backend para aplicar cambios
        ssh.exec_command("pkill -9 -f uvicorn")
        ssh.exec_command("cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && nohup /usr/local/bin/python3.11 -m uvicorn main:app --host 0.0.0.0 --port 8000 > /root/backend_db_fix.log 2>&1 &")
        print("Backend reiniciado con nuevas credenciales.")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    setup_db_credentials()
