
import paramiko

def check_js_response():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        # Encontrar el nombre real del archivo JS principal ahora
        stdin, stdout, stderr = ssh.exec_command("ls /var/www/triaje-clinico/frontend/build/static/js/main.*.js | head -n 1")
        js_path = stdout.read().decode().strip()
        
        if js_path:
            js_file = js_path.split('/')[-1]
            print(f"Probando archivo JS: {js_file}")
            stdin, stdout, stderr = ssh.exec_command(f"curl -I http://localhost/static/js/{js_file}")
            print(stdout.read().decode())
        else:
            print("No se encontró el archivo JS.")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    check_js_response()
