
import paramiko

def fix_vm():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Reparando Servidor ---")
        
        # 1. Verificar si existe el build del frontend
        print("\n1. Verificando build del frontend...")
        stdin, stdout, stderr = ssh.exec_command("ls -d /var/www/triaje-clinico/frontend/dist")
        if stdout.channel.recv_exit_status() != 0:
            print("Carpeta 'dist' no encontrada. Intentando construir el frontend...")
            # Instalar dependencias y build (esto puede tardar)
            build_cmd = "cd /var/www/triaje-clinico/frontend && npm install && npm run build"
            stdin, stdout, stderr = ssh.exec_command(build_cmd)
            print(f"Build stdout: {stdout.read().decode()}")
            print(f"Build stderr: {stderr.read().decode()}")
        else:
            print("Carpeta 'dist' encontrada.")

        # 2. Configurar Nginx para triajeia.duckdns.org
        print("\n2. Configurando Nginx...")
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
        # Crear archivo temporal y moverlo
        ssh.exec_command(f"echo '{nginx_config}' > /tmp/triajeia")
        ssh.exec_command("mv /tmp/triajeia /etc/nginx/sites-available/triajeia")
        ssh.exec_command("ln -s /etc/nginx/sites-available/triajeia /etc/nginx/sites-enabled/triajeia")
        ssh.exec_command("rm /etc/nginx/sites-enabled/default") # Quitar default si estorba
        
        # Probar y reiniciar nginx
        stdin, stdout, stderr = ssh.exec_command("nginx -t")
        if stdout.channel.recv_exit_status() == 0:
            ssh.exec_command("systemctl restart nginx")
            print("Nginx configurado y reiniciado.")
        else:
            print(f"Error en configuración Nginx: {stderr.read().decode()}")

        # 3. Corregir .env del backend para producción
        print("\n3. Actualizando .env del backend...")
        # Cambiar DB_PASSWORD de 'sa' a vacio o lo que use el usuario postgres de linux si es Peer Auth
        # Pero antes, asegurar que el backend use la DB triaje_ia
        ssh.exec_command("sed -i 's/DB_NAME=.*/DB_NAME=triaje_ia/' /root/triaje-clinico/backend/.env")
        # Si falla por password, intentaremos configurar postgres para permitir login local
        
        # Reiniciar Backend (Uvicorn)
        print("Reiniciando Backend...")
        ssh.exec_command("pkill -f uvicorn")
        ssh.exec_command("cd /root/triaje-clinico/backend && nohup /usr/local/bin/python3.11 /usr/local/bin/uvicorn main:app --host 0.0.0.0 --port 8000 > /root/backend.log 2>&1 &")
        print("Backend reiniciado.")

    except Exception as e:
        print(f"Error en reparación: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    fix_vm()
