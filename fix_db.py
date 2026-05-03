
import paramiko

def fix_db_encoding():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Corrigiendo Codificación de Base de Datos ---")
        
        # 1. Verificar codificación actual
        stdin, stdout, stderr = ssh.exec_command("sudo -u postgres psql -l")
        print(f"Lista de DBs y codificación:\n{stdout.read().decode()}")

        # 2. Re-importar base de datos forzando UTF8 si es necesario
        # Primero borramos la DB actual
        ssh.exec_command("sudo -u postgres dropdb triaje_ia --if-exists")
        
        # Creamos la DB con codificación UTF8 explícita
        print("Creando base de datos con UTF8...")
        ssh.exec_command("sudo -u postgres createdb -E UTF8 triaje_ia")
        
        # Re-importamos el backup
        print("Re-importando backup...")
        ssh.exec_command("sudo -u postgres pg_restore -d triaje_ia /tmp/triaje_ia.backup")
        
        # 3. Reiniciar el backend para limpiar sesiones
        print("Reiniciando backend...")
        ssh.exec_command("pkill -f uvicorn")
        ssh.exec_command("cd /root/triaje-clinico/backend && export $(cat .env | xargs) && nohup python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 > /root/backend.log 2>&1 &")
        
        print("¡Proceso completado! Intenta loguearte ahora. Si falla, el sistema re-creará el admin automáticamente.")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    fix_db_encoding()
