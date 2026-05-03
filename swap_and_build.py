
import paramiko

def enable_swap_and_build():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Optimizando Servidor para Compilación ---")
        
        # 1. Crear un archivo swap de 2GB si no existe
        print("\n1. Verificando/Creando SWAP...")
        ssh.exec_command("fallocate -l 2G /swapfile && chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile")
        
        # 2. Ejecutar build con límite de memoria para Node
        print("\n2. Ejecutando compilación con límite de memoria...")
        # Usamos --max-old-space-size=1024 para evitar que node use demasiada RAM
        build_cmd = "cd /var/www/triaje-clinico/frontend && export NODE_OPTIONS=--max-old-space-size=1024 && npm install && npm run build"
        
        stdin, stdout, stderr = ssh.exec_command(build_cmd)
        
        # Leemos la salida para esperar a que termine
        print("Esperando a que termine el build (esto puede tardar unos minutos)...")
        while not stdout.channel.exit_status_ready():
            if stdout.channel.recv_ready():
                print(stdout.channel.recv(1024).decode(), end="")
        
        print("\n¡Proceso de construcción finalizado!")

        # 3. Configurar Nginx final
        print("\n3. Configurando Nginx final...")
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
        print("Servidor configurado y listo.")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    enable_swap_and_build()
