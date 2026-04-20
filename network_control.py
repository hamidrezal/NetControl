import psutil
import subprocess
import os

def get_network_processes():
    """
    Get a list of applications that use the network
    """
    connections = []
    
    # Get all network connections
    for conn in psutil.net_connections(kind='inet'):
        if conn.pid and conn.status == 'ESTABLISHED':
            try:
                process = psutil.Process(conn.pid)
                connections.append({
                    'pid': conn.pid,
                    'name': process.name(),
                    'exe': process.exe() if process.exe() else 'Uncertain',
                    'local_ip': conn.laddr.ip if conn.laddr else 'Uncertain',
                    'remote_ip': conn.raddr.ip if conn.raddr else 'Uncertain'
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
    
    # Remove duplicates
    unique_connections = []
    seen = set()
    for conn in connections:
        key = (conn['pid'], conn['name'])
        if key not in seen:
            seen.add(key)
            unique_connections.append(conn)
    
    return unique_connections

def display_processes(processes):
    if not processes:
        print("\n[!] ")
        return
    
    print("\n" + "="*80)
    print(f"{'Number':<6} {'PID':<8} {'Program name':<30} {'IP':<20}")
    print("="*80)
    
    for idx, proc in enumerate(processes, 1):
        remote_ip = proc['remote_ip'][:20] if proc['remote_ip'] != 'Uncertain' else 'Uncertain'
        print(f"{idx:<6} {proc['pid']:<8} {proc['name'][:30]:<30} {remote_ip:<20}")
    
    print("="*80)

# Main performance
if __name__ == "__main__":
    print("[*] Retrieving a list of applications connected to the Internet...")
    procs = get_network_processes()
    display_processes(procs)



def block_process_firewall(process_name, block=True):
    """
   Block or unblock a program in Windows Firewall
    """
    action = "block" if block else "allow"
    rule_name = f"NetControl_{process_name}"
    
    # Delete previous rule if it exists
    subprocess.run(f'netsh advfirewall firewall delete rule name="{rule_name}"', 
                   shell=True, capture_output=True)
    
    if block:
        # Create a block rule
        command = f'netsh advfirewall firewall add rule name="{rule_name}" dir=out program="{process_name}" action=block'
    else:
        # Create an allow rule
        command = f'netsh advfirewall firewall add rule name="{rule_name}" dir=out program="{process_name}" action=allow'
    
    result = subprocess.run(command, shell=True, capture_output=True, text=True)
    
    if result.returncode == 0:
        print(f"[✓] Program {process_name} {'blocked' if block else 'allowed'}")
    else:
        print(f"[✗] Error: {result.stderr}")

def block_by_pid(pid, block=True):
    """
   Blocking based on PID (we need to find the full path of the file)
    """
    try:
        process = psutil.Process(pid)
        exe_path = process.exe()
        if os.path.exists(exe_path):
            block_process_firewall(exe_path, block)
        else:
            print(f"[!] File path for PID {pid} not found")
    except Exception as e:
        print(f"[!] Error accessing process: {e}")



def interactive_menu():
    """
   Interactive menu for controlling application access
    """
    while True:
        print("\n" + "="*50)
        print("    Interactive Menu for Controlling Application Access")
        print("="*50)
        print("1. Display internet-connected applications")
        print("2. Block an application")
        print("3. Allow an application")
        print("4. Exit")
        print("="*50)
        
        choice = input("Your choice (1-4): ").strip()
        
        if choice == '1':
            procs = get_network_processes()
            display_processes(procs)
            input("\n[Enter] to continue...")
        
        elif choice == '2':
            procs = get_network_processes()
            if not procs:
                print("[!] No applications found")
                continue
            
            display_processes(procs)
            try:
                num = int(input("\nEnter the number of the application to block (0 to cancel): "))
                if num == 0:
                    continue
                if 1 <= num <= len(procs):
                    proc = procs[num-1]
                    print(f"\n[?] Do you want to block {proc['name']}?")
                    confirm = input("Yes (1) or No (0): ")
                    if confirm == '1':
                        block_by_pid(proc['pid'], block=True)
                else:
                    print("[!] Invalid number")
            except ValueError:
                print("[!] Please enter a valid number")
        
        elif choice == '3':
            print("\n[*] Displaying firewall rules...")
            subprocess.run('netsh advfirewall firewall show rule name=all | findstr "NetControl_"', shell=True)
            rule_name = input("\nEnter the name of the rule to delete (e.g., NetControl_notepad.exe): ")
            if rule_name:
                subprocess.run(f'netsh advfirewall firewall delete rule name="{rule_name}"', shell=True)
                print(f"[✓] Rule {rule_name} deleted")
        
        elif choice == '4':
            print("[*] Exiting the program")
            break
        
        else:
            print("[!] Invalid choice")


if __name__ == "__main__":
   # Check running as admin
    import ctypes
    if not ctypes.windll.shell32.IsUserAnAdmin():
        print("[!] Please run the program as Administrator!")
        print("[!] You need admin privileges to control the firewall")
        input("[Enter] to exit...")
        exit()
    
    interactive_menu()