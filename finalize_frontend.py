
import paramiko

def check_build_and_finalize():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Verificando Estado del Frontend ---")
        
        # 1. Revisar logs de construcción
        print("\n1. Últimas líneas de frontend_build.log:")
        stdin, stdout, stderr = ssh.exec_command("tail -n 20 /root/frontend_build.log")
        print(stdout.read().decode())

        # 2. Verificar si index.html es el real o el temporal
        print("\n2. Verificando contenido de index.html...")
        stdin, stdout, stderr = ssh.exec_command("grep 'Construyendo' /var/www/triaje-clinico/frontend/dist/index.html")
        is_temp = stdout.read().decode().strip()
        
        stdin, stdout, stderr = ssh.exec_command("ls -lh /var/www/triaje-clinico/frontend/dist/assets")
        assets_exist = stdout.read().decode().strip()

        if assets_exist and not is_temp:
            print("¡La compilación ha finalizado exitosamente!")
            
            # 3. Aplicar configuración final de Nginx
            print("\n3. Aplicando configuración final de Nginx...")
            nginx_config = """
server {
    listen 80;
    server_name triajeia.duckdns.org;

    root /var/www/triaje-clinico/frontend/dist;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api/ {
        proxy_pass http://127.0.0.1:8000/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
"""
            ssh.exec_command(f"echo '{nginx_config}' > /etc/nginx/sites-available/triajeia")
            ssh.exec_command("systemctl restart nginx")
            print("Nginx actualizado y reiniciado. El sistema debería estar listo.")
        else:
            if is_temp:
                print("El archivo index.html sigue siendo el temporal.")
            if not assets_exist:
                print("No se encontró la carpeta de assets (compilación incompleta).")
            
            # Intentar ver si hay errores en el log
            stdin, stdout, stderr = ssh.exec_command("grep -i 'error' /root/frontend_build.log")
            print(f"Posibles errores detectados:\n{stdout.read().decode()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    check_build_and_finalize()
