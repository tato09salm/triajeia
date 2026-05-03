
import paramiko

def check_nginx_and_files():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Verificando Configuración de Nginx ---")
        stdin, stdout, stderr = ssh.exec_command("cat /etc/nginx/sites-enabled/triajeia")
        print(stdout.read().decode())

        print("\n--- Verificando Archivos Estáticos en el Servidor ---")
        # El SyntaxError '<' suele ocurrir porque Nginx devuelve el index.html (HTML) cuando el navegador pide un .js
        stdin, stdout, stderr = ssh.exec_command("ls -R /var/www/triaje-clinico/frontend/build")
        print(stdout.read().decode())

        print("\n--- Probando respuesta de Nginx para un archivo JS ---")
        # Intentamos pedir un JS localmente en el servidor para ver si Nginx lo encuentra o devuelve el index.html
        stdin, stdout, stderr = ssh.exec_command("curl -I http://localhost/static/js/main.d9b7d23c.js")
        print(stdout.read().decode())

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    check_nginx_and_files()
