import os
import platform
import msvcrt
import socket
import subprocess
import psutil

report = []

def header(title):
    print("\n" + "=" * 50)
    print(title)
    print("=" * 50)
    report.append(f"\n{title}\n" + "=" * 50)

# -------------------------------
# System Information
# -------------------------------
header("SYSTEM INFORMATION")

system = platform.system()
hostname = platform.node()
os_version = platform.version()

print(f"Operating System : {system}")
print(f"Hostname         : {hostname}")
print(f"OS Version       : {os_version}")

report.append(f"Operating System : {system}")
report.append(f"Hostname         : {hostname}")
report.append(f"OS Version       : {os_version}")

# -------------------------------
# Open Listening Ports
# -------------------------------
header("OPEN LISTENING PORTS")

connections = psutil.net_connections(kind='inet')

found = False
for conn in connections:
    if conn.status == "LISTEN":
        port = conn.laddr.port
        print(f"Port {port} is LISTENING")
        report.append(f"Port {port} is LISTENING")
        found = True

if not found:
    print("No listening ports found.")
    report.append("No listening ports found.")

# -------------------------------
# Firewall Status
# -------------------------------
header("FIREWALL STATUS")

if system == "Linux":
    try:
        result = subprocess.check_output(["ufw", "status"], text=True)
        print(result)
        report.append(result)
    except:
        print("UFW not installed.")
        report.append("UFW not installed.")
elif system == "Windows":
    try:
        result = subprocess.check_output(
            ["netsh", "advfirewall", "show", "allprofiles"],
            text=True
        )
        print(result)
        report.append(result)
    except:
        print("Unable to check firewall.")
        report.append("Unable to check firewall.")

# -------------------------------
# User Accounts
# -------------------------------
header("USER ACCOUNTS")

if system == "Linux":
    try:
        with open("/etc/passwd") as file:
            for line in file:
                username = line.split(":")[0]
                print(username)
                report.append(username)
    except:
        print("Unable to read user accounts.")
else:
    try:
        users = subprocess.check_output(["net", "user"], text=True)
        print(users)
        report.append(users)
    except:
        print("Unable to list users.")

# -------------------------------
# World Writable Files (Linux)
# -------------------------------
header("WORLD WRITABLE FILES")

if system == "Linux":
    try:
        result = subprocess.check_output(
            ["find", "/tmp", "-type", "f", "-perm", "-002"],
            text=True
        )
        print(result if result else "None Found")
        report.append(result if result else "None Found")
    except:
        print("Permission denied.")
        report.append("Permission denied.")
else:
    print("Not supported on Windows.")
    report.append("Not supported on Windows.")

# -------------------------------
# Security Score
# -------------------------------
header("SECURITY SCORE")

score = 100

listen_ports = [c for c in connections if c.status == "LISTEN"]
score -= min(len(listen_ports) * 2, 30)

if score < 0:
    score = 0

print(f"Security Score : {score}/100")
report.append(f"Security Score : {score}/100")

# -------------------------------
# Save Report
# -------------------------------
with open("security_report.txt", "w") as f:
    for line in report:
        f.write(line + "\n")

print("\nReport saved as security_report.txt")
input("\nPress Enter to exit...")
msvcrt.getch()