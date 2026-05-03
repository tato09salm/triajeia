
import paramiko
from scp import SCPClient
import os

def upload_and_finalize():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"
    
    local_build_path = r"C:\Users\LENOVO\Downloads\triaje-clinico\frontend\build"
    remote_path = "/var/www/triaje-clinico/frontend/build"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Subiendo Build Local al Servidor ---")
        
        # 1. Preparar carpeta remota
        ssh.exec_command(f"mkdir -p {remote_path}")
        
        # 2. Subir archivos usando SCP
        with SCPClient(ssh.get_transport()) as scp:
            print(f"Subiendo contenido de {local_build_path}...")
            # Subir recursivamente
            scp.put(local_build_path, remote_path, recursive=True)
        
        print("Carga completa.")

        # 3. Configurar Nginx para usar la carpeta 'build'
        print("\n3. Configurando Nginx para la carpeta 'build'...")
        nginx_config = """
server {
    listen 80;
    server_name triajeia.duckdns.org;

    root /var/www/triaje-clinico/frontend/build/build; # Nota: SCP puede haber creado build/build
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
        
        # Corregir posible ruta doble si scp subió la carpeta entera
        ssh.exec_command("if [ -d /var/www/triaje-clinico/frontend/build/build ]; then mv /var/www/triaje-clinico/frontend/build/build/* /var/www/triaje-clinico/frontend/build/ && rm -rf /var/www/triaje-clinico/frontend/build/build; fi")
        
        # Ajustar la configuración de nuevo a la ruta correcta sin el doble build
        nginx_config_fixed = """
server {
    listen 80;
    server_name triajeia.duckdns.org;

    root /var/www/triaje-clinico/frontend/build;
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
        ssh.exec_command(f"echo '{nginx_config_fixed}' > /etc/nginx/sites-available/triajeia")
        ssh.exec_command("chown -R www-data:www-data /var/www/triaje-clinico/frontend/build")
        ssh.exec_command("systemctl restart nginx")
        
        print("Servidor listo y accesible.")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    upload_and_finalize()
