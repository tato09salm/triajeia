
import paramiko

def build_and_fix():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Ejecutando Build del Frontend ---")
        
        # 1. Ejecutar build en segundo plano
        build_cmd = "cd /var/www/triaje-clinico/frontend && npm install && npm run build"
        stdin, stdout, stderr = ssh.exec_command(build_cmd)
        
        # Mostrar salida en tiempo real
        for line in iter(stdout.readline, ""):
            print(f"[Build] {line.strip()}")
        
        err = stderr.read().decode()
        if err:
            print(f"[Error Build] {err}")

        # 2. Re-configurar Nginx (asegurar que apunte a la carpeta correcta)
        print("\n--- Actualizando Nginx ---")
        nginx_config = """
server {
    listen 80;
    server_name triajeia.duckdns.org;

    location / {
        root /var/www/triaje-clinico/frontend/dist;
        index index.html;
        try_files $uri $uri/ /index.html;
    }

    location /api {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
"""
        ssh.exec_command(f"echo '{nginx_config}' > /etc/nginx/sites-available/triajeia")
        ssh.exec_command("ln -sf /etc/nginx/sites-available/triajeia /etc/nginx/sites-enabled/triajeia")
        ssh.exec_command("rm -f /etc/nginx/sites-enabled/default")
        ssh.exec_command("systemctl restart nginx")
        print("Nginx reiniciado.")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    build_and_fix()
