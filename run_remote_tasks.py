
import paramiko
import time
import json

def run_remote_tasks():
    hostname = "165.227.83.231"
    username = "root"
    key_path = r"C:\Users\LENOVO\Downloads\tatO9tatitosX"
    passphrase = "tatO9tatitosX"

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        print(f"Connecting to {hostname}...")
        ssh.connect(hostname, username=username, key_filename=key_path, passphrase=passphrase)
        print("Connected successfully!")

        # 0. Fix Remote Syntax Error
        print("\n--- Fixing Remote Syntax Error in routes.py ---")
        
        # Create a local fix script
        with open("fix_remote.py", "w") as f:
            f.write("path = '/root/triaje-clinico/backend/app/api/routes.py'\n")
            f.write("lines = open(path).readlines()\n")
            f.write("lines[48] = '        query = query.filter(Patient.full_name.ilike(f\"%{q}%\") | Patient.dni.ilike(f\"%{q}%\"))\\n'\n")
            f.write("with open(path, 'w') as f: f.writelines(lines)\n")
        
        # Upload fix script
        sftp = ssh.open_sftp()
        sftp.put("fix_remote.py", "/tmp/fix_remote.py")
        sftp.close()
        
        # Run fix script
        ssh.exec_command("python3 /tmp/fix_remote.py")
        print("Applied fix using uploaded python script.")

        # Re-check with cat -A
        stdin, stdout, stderr = ssh.exec_command("cat -A /root/triaje-clinico/backend/app/api/routes.py | sed -n '47,51p'")
        print(f"Remote lines 47-51 after fix with cat -A:\n{stdout.read().decode()}")

        # 1. Restart Backend
        print("\n--- Restarting Backend Service ---")
        # Find python in venv
        python_venv = "/root/triaje-clinico/backend/venv/bin/python3"
        stdin, stdout, stderr = ssh.exec_command(f"ls {python_venv}")
        if stdout.channel.recv_exit_status() != 0:
            # Try .venv
            python_venv = "/root/triaje-clinico/backend/.venv/bin/python3"
            stdin, stdout, stderr = ssh.exec_command(f"ls {python_venv}")
            if stdout.channel.recv_exit_status() != 0:
                python_venv = "python3"

        uvicorn_cmd = f"{python_venv} -m uvicorn"
        
        # Kill existing processes
        ssh.exec_command("pkill -9 -f uvicorn")
        ssh.exec_command("pkill -9 -f python")
        time.sleep(2)
        
        # Start backend
        start_cmd = (
            "cd /root/triaje-clinico/backend && "
            "export $(grep -v '^#' .env | xargs) && "
            f"nohup {uvicorn_cmd} main:app --host 0.0.0.0 --port 8000 > /root/backend_final.log 2>&1 &"
        )
        print(f"Running start command: {start_cmd}")
        ssh.exec_command(start_cmd)
        print("Backend started in background.")
        
        # Wait for backend to start
        print("Waiting for backend to initialize (10s)...")
        time.sleep(10)

        # 2. Check Logs
        print("\n--- Backend Logs (Last 30 lines) ---")
        stdin, stdout, stderr = ssh.exec_command("tail -n 30 /root/backend_final.log")
        log_output = stdout.read().decode('utf-8', errors='replace')
        # Strip non-ascii for windows terminal printing
        clean_logs = "".join([c if ord(c) < 128 else "?" for c in log_output])
        print(clean_logs)

        # 3. Verify Database Data
        print("\n--- Database Verification ---")
        db_queries = [
            ("Users count", "SELECT count(*) FROM users;"),
            ("Patients count", "SELECT count(*) FROM patients;"),
            ("Triages count", "SELECT count(*) FROM triages;"),
            ("Sample Patient", "SELECT full_name, dni FROM patients LIMIT 1;")
        ]
        
        for desc, query in db_queries:
            cmd = f"sudo -u postgres psql -d triaje_ia -c '{query}'"
            stdin, stdout, stderr = ssh.exec_command(cmd)
            result = stdout.read().decode().strip()
            print(f"{desc}:\n{result}\n")

        # 4. Test APIs and Login
        print("\n--- API and Auth Verification ---")
        
        # Health check
        print("Testing /api/health...")
        stdin, stdout, stderr = ssh.exec_command("curl -s http://localhost:8000/api/health")
        health_res = stdout.read().decode('utf-8', errors='replace').strip()
        print(f"Health Response: {health_res}")

        # Login test
        print("Testing Login (admin/admin123)...")
        login_cmd = (
            "curl -s -X POST http://localhost:8000/api/auth/token "
            "-H 'Content-Type: application/x-www-form-urlencoded' "
            "-d 'username=admin&password=admin123'"
        )
        stdin, stdout, stderr = ssh.exec_command(login_cmd)
        login_res = stdout.read().decode('utf-8', errors='replace').strip()
        print(f"Login Result: {login_res}")
        
        if "access_token" in login_res:
            print("[SUCCESS] Login successful!")
            try:
                token_data = json.loads(login_res)
                token = token_data["access_token"]
                
                # Test protected endpoint (e.g., list patients)
                print("\nTesting Protected Endpoint (/api/patients)...")
                patients_cmd = f"curl -s -X GET http://localhost:8000/api/patients -H 'Authorization: Bearer {token}'"
                stdin, stdout, stderr = ssh.exec_command(patients_cmd)
                patients_res = stdout.read().decode('utf-8', errors='replace').strip()
                print(f"Patients API Response (first 100 chars): {patients_res[:100]}...")
            except Exception as je:
                print(f"Error parsing token response: {je}")
        else:
            print("[FAILURE] Login failed!")

        print("\n--- All checks completed! ---")

    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    run_remote_tasks()
