
import paramiko

def extreme_debug_native():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Diagnóstico Final de Servicios Nativos ---")

        # 1. Ver qué pasó con el comando nohup
        print("\n1. Contenido de /root/backend_stable.log:")
        stdin, stdout, stderr = ssh.exec_command("cat /root/backend_stable.log")
        print(stdout.read().decode())

        # 2. Intentar ejecutar el backend directamente para ver el error
        print("\n2. Ejecutando backend directamente (sin nohup)...")
        cmd = "cd /root/triaje-clinico/backend && export $(grep -v '^#' .env | xargs) && /usr/bin/python3 -m uvicorn main:app --host 0.0.0.0 --port 8000"
        stdin, stdout, stderr = ssh.exec_command(cmd)
        # Leer salida de error inmediata
        print(f"Stdout:\n{stdout.read().decode()}")
        print(f"Stderr:\n{stderr.read().decode()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    extreme_debug_native()
