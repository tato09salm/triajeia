
import paramiko

def fix_nginx_paths():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Corrigiendo Rutas de Archivos en el Servidor ---")
        
        # 1. Limpiar la carpeta y mover los archivos del "build" interno a la raíz del root de nginx
        # Actualmente hay: /var/www/triaje-clinico/frontend/build/build/static/...
        # Queremos: /var/www/triaje-clinico/frontend/build/static/...
        
        # Primero movemos todo lo que esté dentro de build/build/ un nivel arriba
        commands = [
            "cp -r /var/www/triaje-clinico/frontend/build/build/* /var/www/triaje-clinico/frontend/build/",
            "rm -rf /var/www/triaje-clinico/frontend/build/build",
            "chown -R www-data:www-data /var/www/triaje-clinico/frontend/build",
            "chmod -R 755 /var/www/triaje-clinico/frontend/build"
        ]
        
        for cmd in commands:
            stdin, stdout, stderr = ssh.exec_command(cmd)
            print(f"Ejecutando: {cmd}")
            err = stderr.read().decode()
            if err:
                print(f"Error: {err}")

        # 2. Asegurar que Nginx sepa manejar los tipos MIME correctamente
        # A veces el error de SyntaxError es porque no carga el mime.types correctamente
        # Pero aquí el problema principal es la ruta.
        
        print("\nReiniciando Nginx...")
        ssh.exec_command("systemctl restart nginx")
        
        print("\n--- Verificación Final ---")
        stdin, stdout, stderr = ssh.exec_command("ls -F /var/www/triaje-clinico/frontend/build/")
        print(f"Contenido final de /build/:\n{stdout.read().decode()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    fix_nginx_paths()
