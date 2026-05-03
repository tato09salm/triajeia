
import paramiko

def fix_nginx_gateway():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Corrigiendo Nginx Proxy Pass ---")

        # Configuración de Nginx usando 127.0.0.1 explícito
        nginx_config = """
server {
    listen 80;
    server_name triajeia.duckdns.org;

    root /var/www/triaje-clinico/frontend/build;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Eliminar trailing slash si es necesario
        proxy_redirect off;
    }
}
"""
        ssh.exec_command(f"echo '{nginx_config}' > /etc/nginx/sites-available/triajeia")
        ssh.exec_command("systemctl restart nginx")
        print("Nginx reiniciado.")

        # Verificar si el backend está realmente corriendo
        stdin, stdout, stderr = ssh.exec_command("ps -ef | grep uvicorn")
        print(f"Procesos actuales:\n{stdout.read().decode()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    fix_nginx_gateway()
