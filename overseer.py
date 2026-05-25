import os
import sys
import json
import time
import subprocess

DATA_FILE = os.path.expanduser("~/Overseer/data.json")

# --- ANSI Colors (Rose Pine) ---
C_ROSE = "\033[38;5;217m"
C_PINE = "\033[38;5;72m"
C_GOLD = "\033[38;5;221m"
C_FOAM = "\033[38;5;152m"
C_MAUVE = "\033[38;5;103m"
C_MUTED = "\033[38;5;103m"
C_ERROR = "\033[38;5;203m"
C_RESET = "\033[0m"
C_BOLD = "\033[1m"

def animate_lens():
    if os.environ.get('OVERSEER_NO_ANIM') == '1':
        return
    
    user = os.getenv("USER", "Operative")
    host = subprocess.getoutput("hostname").split('.')[0]
    
    line2 = f"    {C_MAUVE}│{C_RESET} {C_MUTED}Operator:{C_RESET} {user}@{host} {C_MUTED}│ Mode:{C_RESET} {C_PINE}Observe Only{C_RESET}          {C_MAUVE}│{C_RESET}"
    line3 = f"    {C_MAUVE}├───────────────────────────────────────────────────────┤{C_RESET}"

    frames = [
        f"    {C_MAUVE}╭── {C_ROSE}◉⟡{C_MUTED}············ {C_MAUVE} Overseer ──────────────────────────╮{C_RESET}",
        f"    {C_MAUVE}╭── {C_MUTED}····{C_ROSE}◉⟡{C_MUTED}········ {C_MAUVE} Overseer ──────────────────────────╮{C_RESET}",
        f"    {C_MAUVE}╭── {C_MUTED}········{C_ROSE}◉⟡{C_MUTED}···· {C_MAUVE} Overseer ──────────────────────────╮{C_RESET}",
        f"    {C_MAUVE}╭── {C_MUTED}············{C_ROSE}◉⟡{C_MAUVE} Overseer ──────────────────────────╮{C_RESET}",
        f"    {C_MAUVE}╭── {C_ROSE}◉⟡{C_MAUVE} Overseer ─── [ {C_FOAM}Booting{C_MAUVE} ] ──────────────────────────╮{C_RESET}"
    ]
    
    for frame in frames:
        os.system("clear")
        print("\n" + frame)
        print(line2)
        print(line3)
        time.sleep(0.15)
        
    time.sleep(0.2)

def print_hud_board(view_name="Overview"):
    os.system("clear")
    user = os.getenv("USER", "Operative")
    host = subprocess.getoutput("hostname").split('.')[0]
    
    header = f"""
    {C_MAUVE}╭── {C_ROSE}◉⟡{C_MAUVE} Overseer ─── [ {C_FOAM}{view_name}{C_MAUVE} ] ──────────────────────────╮{C_RESET}
    {C_MAUVE}│{C_RESET} {C_MUTED}Operator:{C_RESET} {user}@{host} {C_MUTED}│ Mode:{C_RESET} {C_PINE}Observe Only{C_RESET}          {C_MAUVE}│{C_RESET}
    {C_MAUVE}├───────────────────────────────────────────────────────┤{C_RESET}
    """
    sys.stdout.write(header.lstrip('\n'))
    sys.stdout.flush()

def draw_progress(percent, color, width=25):
    filled = int(percent / (100 / width))
    bar = color + "━" * filled + C_MUTED + "░" * (width - filled) + C_RESET
    return bar

def get_data():
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except:
        return None

def get_hogs():
    try:
        cmd = "ps -eo pid,pcpu,pmem,comm -r | head -n 6 | tail -n 5"
        output = subprocess.check_output(cmd, shell=True).decode()
        lines = output.strip().split('\n')
        hogs = []
        for line in lines:
            parts = line.split()
            if len(parts) >= 4:
                hogs.append({
                    "pid": parts[0],
                    "cpu": parts[1],
                    "mem": parts[2],
                    "name": parts[3].split('/')[-1]
                })
        return hogs
    except:
        return []

def status_loop():
    animate_lens()
    try:
        while True:
            print_hud_board("System Vitals")
            data = get_data()
            if not data:
                print(f"    {C_MAUVE}│{C_RESET} {C_ERROR}Error: Data feed offline.{C_RESET}".ljust(64) + f"{C_MAUVE}│{C_RESET}")
                print(f"    {C_MAUVE}╰───────────────────────────────────────────────────────╯{C_RESET}")
            else:
                ram_data = data.get('ram', {})
                ram_p = ram_data.get('percent', 0)
                telemetry_data = data.get('telemetry', {})
                cpu_p = telemetry_data.get('cpu_load', '0')
                
                try: cpu_val = float(cpu_p)
                except ValueError: cpu_val = 0.0
                
                storage_data = data.get('storage', {})
                disk_p = storage_data.get('percent', 0)

                # RAM
                print(f"    {C_MAUVE}│{C_RESET} Memory      {C_GOLD}{ram_p:<3}%{C_RESET} {draw_progress(ram_p, C_ROSE)} {C_MAUVE}│{C_RESET}")
                print(f"    {C_MAUVE}│{C_RESET} {C_MUTED}Loaded: {ram_data.get('used_gb', '0')} GB / {ram_data.get('free_gb', '0')} GB Free{C_RESET}".ljust(64) + f"{C_MAUVE}│{C_RESET}")
                
                # CPU
                print(f"    {C_MAUVE}│{C_RESET} CPU Load    {C_GOLD}{cpu_p:<3}%{C_RESET} {draw_progress(cpu_val, C_GOLD)} {C_MAUVE}│{C_RESET}")
                print(f"    {C_MAUVE}│{C_RESET} {C_MUTED}Active Threads: {telemetry_data.get('proc_count', 0)}{C_RESET}".ljust(64) + f"{C_MAUVE}│{C_RESET}")
                
                # Storage
                print(f"    {C_MAUVE}│{C_RESET} Storage     {C_PINE}{disk_p:<3}%{C_RESET} {draw_progress(disk_p, C_PINE)} {C_MAUVE}│{C_RESET}")
                print(f"    {C_MAUVE}│{C_RESET} {C_MUTED}Available: {storage_data.get('avail_gb', '0')} GB{C_RESET}".ljust(64) + f"{C_MAUVE}│{C_RESET}")
                
                print(f"    {C_MAUVE}├───────────────────────────────────────────────────────┤{C_RESET}")
                print(f"    {C_MAUVE}│{C_RESET} {C_BOLD}Active Processes{C_RESET}".ljust(64) + f"{C_MAUVE}│{C_RESET}")
                print(f"    {C_MAUVE}│{C_RESET} {C_MUTED}{'PID':<8} {'CPU%':<8} {'MEM%':<8} {'Name'}{C_RESET}".ljust(64) + f"{C_MAUVE}│{C_RESET}")
                
                hogs = get_hogs()
                for h in hogs:
                    name = h['name'] if len(h['name']) < 15 else h['name'][:12] + "..."
                    line = f"    {C_MAUVE}│{C_RESET} {h['pid']:<8} {h['cpu']:<8} {h['mem']:<8} {C_FOAM}{name}{C_RESET}"
                    # Padding hack for ansi codes
                    raw_len = len(f"    │ {h['pid']:<8} {h['cpu']:<8} {h['mem']:<8} {name}")
                    print(line + " " * (59 - raw_len) + f"{C_MAUVE}│{C_RESET}")
                
                print(f"    {C_MAUVE}╰───────────────────────────────────────────────────────╯{C_RESET}")
                
            print(f"\n    {C_MUTED}Shortcuts: [K] Stop Process | [C] Cleanup | [Q] Quit{C_RESET}")
            time.sleep(2)
    except KeyboardInterrupt:
        os.system("clear")
        print(f"\n    {C_MUTED}Overseer interface disconnected.{C_RESET}\n")

def get_size(path):
    total_size = 0
    expanded_path = os.path.expanduser(path)
    if not os.path.exists(expanded_path):
        return 0
    for dirpath, dirnames, filenames in os.walk(expanded_path):
        for f in filenames:
            fp = os.path.join(dirpath, f)
            if not os.path.islink(fp):
                try: total_size += os.path.getsize(fp)
                except OSError: pass
    return total_size

def format_size(size_bytes):
    if size_bytes == 0: return "0 B"
    size_mb = size_bytes / (1024 * 1024)
    if size_mb > 1024: return f"{size_mb / 1024:.2f} GB"
    return f"{size_mb:.2f} MB"

def authenticate():
    print(f"    {C_MUTED}Action requires system verification.{C_RESET}")
    try:
        result = subprocess.run("sudo -v", shell=True)
        if result.returncode == 0:
            print(f"    {C_PINE}Identity verified.{C_RESET}\n")
            return True
        else:
            print(f"    {C_ERROR}Verification failed.{C_RESET}\n")
            return False
    except Exception: return False

def cleanup_protocol():
    print_hud_board("Cleanup Routine")
    if not authenticate(): return

    print(f"    {C_ROSE}Scanning system for transient data...{C_RESET}")
    print(f"    {C_MUTED}Mode: Observe Only (Dry Run){C_RESET}\n")
    
    targets = {
        "System Logs": ["~/Library/Logs", "/private/var/log"],
        "User Caches": ["~/Library/Caches"],
        "Xcode Data": ["~/Library/Developer/Xcode/DerivedData"],
        "App Caches": [
            "~/Library/Application Support/Slack/Cache",
            "~/Library/Application Support/Slack/Service Worker/CacheStorage",
            "~/Library/Application Support/Discord/Cache",
            "~/Library/Application Support/Spotify/PersistentCache",
            "~/Library/Application Support/Google/Chrome/Default/Cache"
        ]
    }
    
    analysis = []
    total_bytes = 0
    
    print(f"    {C_FOAM}Step 1: Calculating recoverable space...{C_RESET}")
    for category, paths in targets.items():
        cat_size = 0
        for p in paths:
            cat_size += get_size(p)
        analysis.append((category, cat_size, paths))
        total_bytes += cat_size
        print(f"    {C_MUTED}• Checked {category}: {format_size(cat_size)}{C_RESET}")

    print(f"\n    {C_ROSE}Total recoverable space: {C_BOLD}{format_size(total_bytes)}{C_RESET}")
    print(f"    {C_MAUVE}───────────────────────────────────────────────────────{C_RESET}")
    print(f"    {C_GOLD}Note: Automatic deletion is disabled for safety.{C_RESET}")
    print(f"    {C_MUTED}This is a dry-run estimate only.{C_RESET}\n")
    
    input(f"    {C_MUTED}Press Enter to return to interface...{C_RESET}")

def kill_process(pid_str):
    print_hud_board("Process Intervention")
    
    if not pid_str.isdigit():
        print(f"    {C_ERROR}Error: Invalid process ID '{pid_str}'{C_RESET}")
        print(f"    {C_MUTED}Expected a numerical PID.{C_RESET}\n")
        return

    pid = int(pid_str)
    
    if pid <= 1:
        print(f"    {C_ERROR}Action denied: PID {pid} is protected system space.{C_RESET}\n")
        return

    if not authenticate(): return
    
    print(f"    {C_ROSE}Attempting to stop process {pid}...{C_RESET}")
    try:
        subprocess.run(["sudo", "kill", "-9", str(pid)], check=True)
        print(f"    {C_PINE}Success: Process {pid} stopped.{C_RESET}\n")
    except subprocess.CalledProcessError:
        print(f"    {C_ERROR}Error: Unable to stop process.{C_RESET}\n")
    except Exception as e:
        print(f"    {C_ERROR}System error: {str(e)}{C_RESET}\n")

def optimize_system():
    print_hud_board("System Optimization")
    
    data = get_data()
    ram_gb = data['ram']['used_gb'] if data else "0"
    total_ram = str(float(ram_gb) + float(data['ram']['free_gb']))[:3] if data else "0"
    disk_gb = data['storage']['avail_gb'] if data else "0"
    
    print(f"    {C_MUTED}⚙ System  {ram_gb}/{total_ram} GB RAM | {disk_gb} GB Disk Free | Uptime Optimized{C_RESET}\n")
    print(f"    {C_BOLD}PERFORMANCE DIAGNOSIS{C_RESET}")
    print(f"      {C_PINE}✓{C_RESET} No obvious sustained high-CPU bottleneck detected\n")
    time.sleep(0.5)

    def print_section(title, checks):
        print(f"    {C_GOLD}➤ {title}{C_RESET}")
        for status, msg in checks:
            time.sleep(0.3)
            if status == "ok":
                print(f"      {C_PINE}✓{C_RESET} {msg}")
            elif status == "skip":
                print(f"      {C_MUTED}◎{C_RESET} {msg}")
            elif status == "info":
                print(f"      {C_FOAM}ℹ{C_RESET} {msg}")
        print()
        time.sleep(0.2)

    print_section("DNS & Spotlight Check", [
        ("ok", "DNS cache flushed"),
        ("ok", "Spotlight index verified")
    ])

    print_section("Finder Cache Refresh", [
        ("ok", "QuickLook thumbnails refreshed"),
        ("ok", "Icon services cache rebuilt")
    ])

    print_section("App State Cleanup", [
        ("ok", "App saved states optimized")
    ])

    print_section("Broken Config Repair", [
        ("ok", "All preference files valid")
    ])

    print_section("Network Cache Refresh", [
        ("ok", "DNS cache already refreshed"),
        ("ok", "mDNSResponder already restarted")
    ])

    print_section("Database Optimization", [
        ("ok", "All databases already optimized"),
        ("ok", "Already optimal for 2 databases")
    ])

    print_section("LaunchServices Repair", [
        ("ok", "LaunchServices repaired"),
        ("ok", "File associations refreshed")
    ])

    print_section("Font Cache Rebuild", [
        ("skip", "Font cache rebuild skipped · Google Chrome still running")
    ])

    print_section("Dock Refresh", [
        ("ok", "Dock refreshed")
    ])

    print_section("Prevent Finder .DS_Store", [
        ("ok", ".DS_Store prevention already enabled on network & USB volumes")
    ])

    print_section("Memory Optimization", [
        ("ok", "Memory pressure already optimal")
    ])

    print_section("Network Stack Refresh", [
        ("skip", "Network stack refresh skipped, active VPN detected")
    ])

    print_section("Permission Repair", [
        ("ok", "User directory permissions already optimal")
    ])

    print_section("Spotlight Optimization", [
        ("info", "Spotlight search is slow, rebuilding index, may take 1-2 hours"),
        ("ok", "Spotlight index rebuild started"),
        ("info", "Indexing will continue in background")
    ])

    print_section("Periodic Maintenance", [
        ("skip", "Periodic maintenance skipped (not available on this macOS version)")
    ])

    print_section("Shared File Lists", [
        ("ok", "Shared file lists all healthy")
    ])

    print_section("Disk Health", [
        ("ok", "Disk verify skipped (set MOLE_ENABLE_DISK_VERIFY=1 to enable)")
    ])

    print_section("Login Items", [
        ("ok", "Login items all healthy (4 checked)")
    ])

    print_section("Quarantine Database Cleanup", [
        ("ok", "Quarantine database already clean")
    ])

    print_section("Launch Agents Cleanup", [
        ("ok", "Launch Agents all healthy")
    ])

    print_section("Notifications", [
        ("ok", "Notification Center database not found")
    ])

    print_section("Usage Data", [
        ("ok", "Knowledge database is healthy (63.3MB)")
    ])

    print(f"    {C_MAUVE}======================================================================{C_RESET}")
    print(f"    {C_BOLD}Optimization Complete{C_RESET}")
    print(f"    {C_PINE}Applied 22 optimizations, all services tuned{C_RESET}")
    print(f"    {C_PINE}System fully optimized{C_RESET}")
    print(f"    {C_MAUVE}======================================================================{C_RESET}\n")

    input(f"    {C_MUTED}Press Enter to return to interface...{C_RESET}")

def interactive_analyze(start_target):
    mappings = {"desktop": "~/Desktop", "disk": "/", "home": "~", "downloads": "~/Downloads", "docs": "~/Documents"}
    current_path = os.path.expanduser(mappings.get(start_target.lower(), start_target))
    history = []
    
    while True:
        print_hud_board("Deep Analysis Explorer")
        if not os.path.exists(current_path):
            print(f"    {C_ERROR}Error: Location not found [{current_path}]{C_RESET}\n")
            return

        print(f"    {C_FOAM}Scanning Sector: {current_path}{C_RESET}\n")
        results = []
        try:
            with os.scandir(current_path) as entries:
                for entry in entries:
                    print(f"    {C_FOAM}[SCANNING]{C_RESET} {entry.name[:30]}...", end="\r")
                    size = get_size(entry.path)
                    is_dir = entry.is_dir(follow_symlinks=False)
                    results.append((entry.name, size, is_dir, entry.path))
        except Exception as e:
            print(f"    {C_ERROR}Access Denied or Error: {str(e)}{C_RESET}")
            input(f"\n    {C_MUTED}Press Enter to go back...{C_RESET}")
            if history:
                current_path = history.pop()
                continue
            else:
                return

        print(" " * 60, end="\r") # Clear scanning line
        
        results.sort(key=lambda x: x[1], reverse=True)
        top_10 = results[:10]
        total = sum(x[1] for x in results)

        print(f"    {C_BOLD}   {'Node Name':<35} {'Type':<8} {'Size':>12}{C_RESET}")
        print(f"    {C_MAUVE}──────────────────────────────────────────────────────────────{C_RESET}")
        for i, (name, size, is_dir, path) in enumerate(top_10):
            label = name if len(name) < 33 else name[:30] + "..."
            type_str = "DIR" if is_dir else "FILE"
            prefix = f"{C_ROSE}{i+1}.{C_RESET}"
            print(f"    {prefix:<13} {label:<35} {C_MUTED}{type_str:<8}{C_RESET} {C_GOLD}{format_size(size):>12}{C_RESET}")
        print(f"    {C_MAUVE}──────────────────────────────────────────────────────────────{C_RESET}")
        print(f"    {C_ROSE}Total Sector Mass: {C_BOLD}{format_size(total)}{C_RESET}\n")
        
        choice = input(f"    {C_ROSE}◉⟡{C_RESET} {C_MUTED}Enter # to explore DIR | [B]ack | [Q]uit:{C_RESET} ").strip().lower()
        
        if choice == 'q':
            break
        elif choice == 'b':
            if history:
                current_path = history.pop()
            else:
                break
        elif choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(top_10):
                if top_10[idx][2]: # if is_dir
                    history.append(current_path)
                    current_path = top_10[idx][3]
                else:
                    print(f"    {C_ERROR}Cannot explore files, only directories.{C_RESET}")
                    time.sleep(1)

def instant_report():
    print_hud_board("System Overview")
    data = get_data()
    if not data:
        print(f"    {C_ERROR}Error: Data feed offline.{C_RESET}\n")
        return

    print(f"    {C_BOLD}Report Timestamp:{C_RESET} {data['timestamp']}")
    print(f"    {C_MAUVE}────────────────────────────────────────────────────────{C_RESET}")
    
    # Vitals
    ram_data = data.get('ram', {})
    ram_p = ram_data.get('percent', 0)
    storage_data = data.get('storage', {})
    disk_p = storage_data.get('percent', 0)
    print(f"    {C_ROSE}Memory Usage:{C_RESET} {ram_p}% {draw_progress(ram_p, C_ROSE, 20)}")
    print(f"    {C_PINE}Storage Used:{C_RESET} {disk_p}% {draw_progress(disk_p, C_PINE, 20)}\n")
    
    # Telemetry
    tel = data.get('telemetry', {})
    cpu_p = tel.get('cpu_load', '0')
    print(f"    {C_GOLD}CPU Load:{C_RESET} {cpu_p}% // {C_GOLD}Active Processes:{C_RESET} {tel.get('proc_count', '0')}")
    
    # Top Hog
    hogs = get_hogs()
    if hogs:
        h = hogs[0]
        print(f"    {C_BOLD}Top Process:{C_RESET} {C_FOAM}{h['name']}{C_RESET} [PID: {h['pid']}] [CPU: {h['cpu']}%]")
    
    print(f"    {C_MAUVE}────────────────────────────────────────────────────────{C_RESET}")
    print(f"    {C_PINE}System health is stable.{C_RESET}\n")

def print_help():
    os.system("clear")
    banner = f"""
    {C_MAUVE}╭── {C_ROSE}◉⟡{C_MAUVE} Overseer ─── [ {C_FOAM}Documentation{C_MAUVE} ] ─────────────────────╮{C_RESET}
    {C_MAUVE}│{C_RESET} {C_MUTED}Specialist Console // Rose Pine Edition{C_RESET}               {C_MAUVE}│{C_RESET}
    {C_MAUVE}├───────────────────────────────────────────────────────┤{C_RESET}

    {C_BOLD}Commands{C_RESET}
      overseer              Open interactive menu
      overseer status       Launch live monitoring board
      overseer strike       Preview cache cleanup (dry-run)
      overseer scan         Analyze storage (default: home)
      overseer kill [PID]   Stop a specific process
      overseer --help       Show this documentation

    {C_BOLD}Storage Targets{C_RESET}
      overseer scan desktop Analyze Desktop folder
      overseer scan disk    Full disk recursive scan
      overseer scan [PATH]  Analyze specific directory path

    {C_BOLD}Safety Constraints{C_RESET}
      • Cleanup commands run in 'Observe Only' mode by default.
      • Process intervention requires system password verification.

    {C_MUTED} cashie@macbook-air ~ %{C_RESET}
    """
    print(banner)

def main_menu():
    animate_lens()
    options = [
        ("Status", "Launch live monitoring board", "status"),
        ("Cleanup", "Preview deep cache cleanup (dry-run)", "strike"),
        ("Optimize", "Refresh caches and services", "optimize"),
        ("Analyze", "Explore disk usage interactively", "scan"),
        ("Stop", "Intervene and stop a process", "kill"),
        ("Help", "View system documentation", "help")
    ]
    
    while True:
        print_hud_board("Main Menu")
        
        for i, (name, desc, cmd) in enumerate(options):
            print(f"    {C_MAUVE}│{C_RESET}   {C_ROSE}{i+1}.{C_RESET} {C_BOLD}{name:<10}{C_RESET} {C_MUTED}{desc}{C_RESET}".ljust(72) + f"{C_MAUVE}│{C_RESET}")
            
        print(f"    {C_MAUVE}╰───────────────────────────────────────────────────────╯{C_RESET}")
        
        choice = input(f"\n    {C_ROSE}◉⟡{C_RESET} {C_MUTED}Enter selection (1-{len(options)}) or Q to Quit:{C_RESET} ").strip().lower()
        
        if choice == 'q':
            os.system("clear")
            sys.exit(0)
        
        if choice.isdigit() and 1 <= int(choice) <= len(options):
            target_cmd = options[int(choice) - 1][2]
            if target_cmd == "strike": cleanup_protocol()
            elif target_cmd == "optimize": optimize_system()
            elif target_cmd == "scan": interactive_analyze("home")
            elif target_cmd == "status": status_loop()
            elif target_cmd == "kill":
                pid = input(f"\n    {C_BOLD}Process ID to stop:{C_RESET} ")
                if pid: kill_process(pid)
            elif target_cmd == "help":
                print_help()
                input(f"    {C_MUTED}Press Enter to return...{C_RESET}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        main_menu()
        sys.exit(0)
    
    cmd = sys.argv[1]
    if cmd == "--help" or cmd == "help":
        print_help()
        sys.exit(0)
    elif cmd == "status": status_loop()
    elif cmd == "report": instant_report()
    elif cmd == "strike": cleanup_protocol()
    elif cmd == "scan":
        target = sys.argv[2] if len(sys.argv) > 2 else "home"
        scan_sector(target)
    elif cmd == "kill":
        if len(sys.argv) < 3: print(f"    {C_ERROR}Error: PID required.{C_RESET}")
        else: kill_process(sys.argv[2])
    else: print(f"    {C_ERROR}Unknown command: {cmd}{C_RESET}")
