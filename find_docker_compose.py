
import paramiko

def find_docker_compose():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        
        stdin, stdout, stderr = ssh.exec_command("ls /root/triaje-clinico/docker-compose.yml")
        if stdout.channel.recv_exit_status() == 0:
            print("Docker compose encontrado.")
            stdin, stdout, stderr = ssh.exec_command("cat /root/triaje-clinico/docker-compose.yml")
            print(stdout.read().decode())
        else:
            print("No hay docker-compose.yml")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    find_docker_compose()
