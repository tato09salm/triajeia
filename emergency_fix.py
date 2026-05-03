
import paramiko

def fix_backend_and_nginx():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Corrigiendo Configuración ---")

        # 1. Configurar Nginx para servir el Frontend desde la carpeta de desarrollo temporalmente
        # O mejor, usar una configuración que no dependa de dist si no está listo
        nginx_config = """
server {
    listen 80;
    server_name triajeia.duckdns.org;

    location / {
        root /var/www/triaje-clinico/frontend/public; # Intento con public si dist falla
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
        ssh.exec_command("systemctl restart nginx")
        print("Nginx configurado temporalmente.")

        # 2. Verificar por qué el backend da 404
        print("\nVerificando rutas del backend...")
        stdin, stdout, stderr = ssh.exec_command("grep -r '@app.' /root/triaje-clinico/backend/main.py")
        print(f"Rutas encontradas:\n{stdout.read().decode()}")

        # 3. Forzar reinicio del backend con variables correctas
        ssh.exec_command("pkill -f uvicorn")
        ssh.exec_command("cd /root/triaje-clinico/backend && export $(cat .env | xargs) && nohup /usr/local/bin/python3.11 /usr/local/bin/uvicorn main:app --host 0.0.0.0 --port 8000 > /root/backend.log 2>&1 &")
        print("Backend reiniciado con variables de entorno.")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    fix_backend_and_nginx()
