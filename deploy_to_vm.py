import paramiko
from scp import SCPClient
import os
import sys

def deploy():
    host = "165.227.83.231"
    user = "root"
    key_path = r"..\tatO9tatitosX"
    passphrase = "tatO9tatitosX"
    
    # Connect
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    print(f"Conectando a {host}...")
    sys.stdout.flush()
    try:
        # Intentar con llave y frase
        ssh.connect(host, username=user, key_filename=key_path, passphrase=passphrase)
    except Exception as e:
        print(f"Error conectando con llave: {e}")
        print("Intentando con contraseña...")
        sys.stdout.flush()
        ssh.connect(host, username=user, password=passphrase)

    # Upload (Already done)
    # print("Subiendo archivos...")
    # sys.stdout.flush()
    # with SCPClient(ssh.get_transport()) as scp:
    #     scp.put("triaje-clinico.tar.gz", "/root/triaje-clinico.tar.gz")

    # Commands
    commands = [
        "cd /var/www/triaje-clinico/frontend && npm install --legacy-peer-deps",
        "cd /var/www/triaje-clinico/frontend && npm run build",
        "cp /var/www/triaje-clinico/frontend/nginx.conf /etc/nginx/sites-available/default",
        "nginx -t && systemctl restart nginx",
        "cd /var/www/triaje-clinico/backend && python3 -m venv venv || true",
        "cd /var/www/triaje-clinico/backend && ./venv/bin/pip install -r requirements.txt",
        "cd /var/www/triaje-clinico && pm2 delete all || true",
        "cd /var/www/triaje-clinico && pm2 start ecosystem.config.js",
        "pm2 save"
    ]

    for cmd in commands:
        print(f"Ejecutando: {cmd}")
        sys.stdout.flush()
        stdin, stdout, stderr = ssh.exec_command(cmd)
        
        # Leer salida en tiempo real
        while True:
            line = stdout.readline()
            if not line:
                break
            print(line, end="")
            sys.stdout.flush()
            
        exit_status = stdout.channel.recv_exit_status()
        if exit_status != 0:
            error_msg = stderr.read().decode()
            print(f"\nERROR ({exit_status}): {error_msg}")
            sys.stdout.flush()
            ssh.close()
            sys.exit(1)
        else:
            print(f"\nCompletado: {cmd}")
            sys.stdout.flush()

    ssh.close()
    print("Despliegue completado.")
    sys.stdout.flush()

if __name__ == "__main__":
    deploy()
