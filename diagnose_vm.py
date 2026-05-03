
import paramiko

def diagnose_vm():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Diagnóstico del Servidor ---")
        
        # 1. Verificar Nginx (Configuración de duckdns)
        print("\n1. Configuración de Nginx:")
        stdin, stdout, stderr = ssh.exec_command("ls /etc/nginx/sites-enabled/")
        print(f"Sitios habilitados: {stdout.read().decode().strip()}")
        
        stdin, stdout, stderr = ssh.exec_command("cat /etc/nginx/sites-enabled/*")
        print(f"Contenido de configuración Nginx:\n{stdout.read().decode()}")

        # 2. Verificar si el Frontend existe
        print("\n2. Directorio del Frontend:")
        stdin, stdout, stderr = ssh.exec_command("ls -R /var/www/ | grep triaje")
        print(f"Archivos en /var/www/:\n{stdout.read().decode()}")

        # 3. Verificar Backend y Logs
        print("\n3. Estado del Backend:")
        stdin, stdout, stderr = ssh.exec_command("ps -ef | grep uvicorn | grep -v grep")
        print(f"Procesos Uvicorn:\n{stdout.read().decode()}")

        # 4. Verificar Conexión DB desde el backend
        print("\n4. Verificando .env del backend:")
        stdin, stdout, stderr = ssh.exec_command("cat /root/triaje-clinico/backend/.env | grep DB_")
        print(f"Config DB en .env:\n{stdout.read().decode()}")

        # 5. Probar conexión DB manual desde el servidor
        print("\n5. Prueba de consulta SQL:")
        stdin, stdout, stderr = ssh.exec_command("sudo -u postgres psql -d triaje_ia -c 'SELECT count(*) FROM users;'")
        print(f"Resultado conteo usuarios: {stdout.read().decode().strip()}")

    except Exception as e:
        print(f"Error en diagnóstico: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    diagnose_vm()
