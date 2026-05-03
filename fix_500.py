
import paramiko

def fix_all():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Aplicando Correcciones ---")

        # 1. Encontrar la ruta correcta de Python
        print("\n1. Buscando Python...")
        stdin, stdout, stderr = ssh.exec_command("which python3")
        py_path = stdout.read().decode().strip()
        if not py_path:
            stdin, stdout, stderr = ssh.exec_command("which python")
            py_path = stdout.read().decode().strip()
        print(f"Ruta detectada: {py_path}")

        # 2. Reiniciar Backend con la ruta correcta
        print("\n2. Reiniciando Backend...")
        ssh.exec_command("pkill -f uvicorn")
        # Asegurarnos de estar en el directorio correcto y usar python3
        backend_cmd = f"cd /root/triaje-clinico/backend && export $(cat .env | xargs) && nohup {py_path} -m uvicorn main:app --host 0.0.0.0 --port 8000 > /root/backend.log 2>&1 &"
        ssh.exec_command(backend_cmd)
        print("Backend iniciado.")

        # 3. Corregir permisos y Nginx (Evitar ciclo de redirección)
        print("\n3. Corregiendo Nginx y permisos...")
        # Crear carpeta dist si no existe para evitar el error 500 de Nginx
        ssh.exec_command("mkdir -p /var/www/triaje-clinico/frontend/dist")
        ssh.exec_command("chown -R www-data:www-data /var/www/triaje-clinico/frontend")
        ssh.exec_command("chmod -R 755 /var/www/triaje-clinico/frontend")

        # Configuración simplificada de Nginx para evitar el ciclo de redirección si no hay index.html
        nginx_config = """
server {
    listen 80;
    server_name triajeia.duckdns.org;

    location / {
        root /var/www/triaje-clinico/frontend/dist;
        index index.html;
        try_files $uri $uri/ =404; # Cambiado para evitar ciclos si falta index.html
    }

    location /api/ {
        proxy_pass http://127.0.0.1:8000/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
"""
        ssh.exec_command(f"echo '{nginx_config}' > /etc/nginx/sites-available/triajeia")
        ssh.exec_command("systemctl restart nginx")
        print("Nginx reiniciado.")

        # 4. Intentar construir el frontend de nuevo (esencial)
        print("\n4. Iniciando construcción del frontend (esto tomará tiempo)...")
        build_cmd = "cd /var/www/triaje-clinico/frontend && npm install && npm run build"
        # Lo ejecutamos de forma que no bloquee demasiado pero podamos ver si inicia
        ssh.exec_command(f"nohup {build_cmd} > /root/frontend_build.log 2>&1 &")
        print("Proceso de construcción enviado a segundo plano. Revisa /root/frontend_build.log")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    fix_all()
