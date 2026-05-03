
import paramiko

def final_fix():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Aplicando Solución Definitiva ---")

        # 1. Corregir configuración de Nginx para evitar el 500
        # El error 500 ocurre por el ciclo de redirección de try_files cuando la carpeta está vacía
        nginx_config = """
server {
    listen 80;
    server_name triajeia.duckdns.org;

    root /var/www/triaje-clinico/frontend/dist;
    index index.html;

    location / {
        # Si no existe el archivo, devolver 404 en lugar de redireccionar a index.html (evita el ciclo)
        # Una vez que el build termine, cambiaremos esto a try_files $uri $uri/ /index.html;
        try_files $uri $uri/ =404;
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
        print("1. Nginx re-configurado para evitar ciclos de error.")

        # 2. Forzar la creación de un index.html básico temporal para que el sitio cargue algo
        print("2. Creando página de carga temporal...")
        temp_html = "<html><body><h1>Construyendo Sistema...</h1><p>El frontend se esta compilando en el servidor. Por favor refresca en 2 minutos.</p></body></html>"
        ssh.exec_command(f"echo '{temp_html}' > /var/www/triaje-clinico/frontend/dist/index.html")
        ssh.exec_command("chown www-data:www-data /var/www/triaje-clinico/frontend/dist/index.html")

        # 3. Asegurar que el backend esté vivo
        stdin, stdout, stderr = ssh.exec_command("ps -ef | grep uvicorn | grep -v grep")
        if not stdout.read().decode():
            print("3. Backend estaba caído, reiniciando...")
            ssh.exec_command("cd /root/triaje-clinico/backend && export $(cat .env | xargs) && nohup python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 > /root/backend.log 2>&1 &")
        else:
            print("3. Backend ya está funcionando.")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    final_fix()
