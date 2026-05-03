
import paramiko

def fix_backend_final_v8():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Intento Final de Reparación v8 ---")

        # 1. Matar procesos
        ssh.exec_command("pkill -9 -f uvicorn")
        ssh.exec_command("pkill -9 -f python")
        
        # 2. Iniciar usando el ejecutable directo de uvicorn y puerto 8000
        # Sin --reload para evitar procesos hijos extra y asegurar estabilidad
        cmd = "cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && nohup /usr/local/bin/python3.11 /usr/local/bin/uvicorn main:app --host 0.0.0.0 --port 8000 > /root/backend_stable.log 2>&1 &"
        ssh.exec_command(cmd)
        print("Backend iniciado en modo estable.")

        # 3. Esperar y verificar
        import time
        time.sleep(10)
        
        stdin, stdout, stderr = ssh.exec_command("curl -s http://127.0.0.1:8000/api/health")
        print(f"Health Check: {stdout.read().decode().strip()}")
        
        # 4. Asegurar Nginx
        nginx_config = """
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
        ssh.exec_command(f"echo '{nginx_config}' > /etc/nginx/sites-available/triajeia")
        ssh.exec_command("systemctl restart nginx")
        print("Nginx reiniciado.")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    fix_backend_final_v8()
