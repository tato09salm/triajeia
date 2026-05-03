
import paramiko

def extreme_debug():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        print("--- Depuración de Puerto 8000 ---")

        # 1. ¿Qué procesos ocupan el puerto?
        stdin, stdout, stderr = ssh.exec_command("lsof -i :8000")
        print(f"LSOF 8000:\n{stdout.read().decode()}")

        # 2. Ver procesos de docker
        stdin, stdout, stderr = ssh.exec_command("docker ps")
        print(f"Docker PS:\n{stdout.read().decode()}")

        # 3. Ver procesos python
        stdin, stdout, stderr = ssh.exec_command("ps -ef | grep python")
        print(f"Python PS:\n{stdout.read().decode()}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    extreme_debug()
