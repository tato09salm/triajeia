
import paramiko

def diagnose_500():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Investigando Error 500 ---")
        
        # 1. Logs de Error de Nginx
        print("\n1. Últimas 20 líneas de error.log de Nginx:")
        stdin, stdout, stderr = ssh.exec_command("tail -n 20 /var/log/nginx/error.log")
        print(stdout.read().decode())

        # 2. Logs de Backend
        print("\n2. Últimas 20 líneas de backend.log:")
        stdin, stdout, stderr = ssh.exec_command("tail -n 20 /root/backend.log")
        print(stdout.read().decode())

        # 3. Verificar permisos de la carpeta dist
        print("\n3. Permisos de /var/www/triaje-clinico/frontend/dist:")
        stdin, stdout, stderr = ssh.exec_command("ls -ld /var/www/triaje-clinico/frontend/dist")
        print(stdout.read().decode())
        stdin, stdout, stderr = ssh.exec_command("ls -l /var/www/triaje-clinico/frontend/dist/index.html")
        print(stdout.read().decode())

        # 4. Verificar usuario de Nginx
        print("\n4. Usuario de Nginx:")
        stdin, stdout, stderr = ssh.exec_command("ps -ef | grep nginx | grep worker")
        print(stdout.read().decode())

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    diagnose_500()
