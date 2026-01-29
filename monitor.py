#!/usr/bin/env python3
"""
Pi Monitor - Real-time Raspberry Pi system monitoring dashboard
"""

import os
import time
import socket
import subprocess
from datetime import datetime, timedelta
from typing import Optional, Tuple

try:
    import psutil
    from rich.console import Console
    from rich.live import Live
    from rich.table import Table
    from rich.panel import Panel
    from rich.layout import Layout
    from rich.text import Text
    from rich.progress import BarColumn, Progress, TextColumn
except ImportError:
    print("Installing required packages...")
    os.system("pip install rich psutil")
    import psutil
    from rich.console import Console
    from rich.live import Live
    from rich.table import Table
    from rich.panel import Panel
    from rich.layout import Layout
    from rich.text import Text
    from rich.progress import BarColumn, Progress, TextColumn

console = Console()


def get_cpu_temp() -> Optional[float]:
    """Get CPU temperature on Raspberry Pi."""
    try:
        # Try vcgencmd first (Pi-specific)
        result = subprocess.run(
            ['vcgencmd', 'measure_temp'],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            temp_str = result.stdout.strip()
            return float(temp_str.replace("temp=", "").replace("'C", ""))
    except FileNotFoundError:
        pass
    
    # Fallback to thermal zone
    try:
        with open('/sys/class/thermal/thermal_zone0/temp', 'r') as f:
            return float(f.read().strip()) / 1000
    except:
        return None


def get_network_info() -> dict:
    """Get network interface information."""
    info = {}
    
    # Get interfaces
    addrs = psutil.net_if_addrs()
    stats = psutil.net_io_counters(pernic=True)
    
    for iface, addr_list in addrs.items():
        if iface == 'lo':
            continue
        
        for addr in addr_list:
            if addr.family == socket.AF_INET:
                info[iface] = {
                    'ip': addr.address,
                    'netmask': addr.netmask,
                }
                if iface in stats:
                    info[iface]['bytes_sent'] = stats[iface].bytes_sent
                    info[iface]['bytes_recv'] = stats[iface].bytes_recv
                break
    
    return info


def ping_host(host: str = "8.8.8.8") -> Optional[float]:
    """Ping a host and return latency in ms."""
    try:
        result = subprocess.run(
            ['ping', '-c', '1', '-W', '2', host],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            # Parse time from output
            for line in result.stdout.split('\n'):
                if 'time=' in line:
                    time_str = line.split('time=')[1].split()[0]
                    return float(time_str)
    except:
        pass
    return None


def format_bytes(bytes_val: int) -> str:
    """Format bytes to human readable string."""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_val < 1024:
            return f"{bytes_val:.1f} {unit}"
        bytes_val /= 1024
    return f"{bytes_val:.1f} PB"


def get_uptime() -> str:
    """Get system uptime as formatted string."""
    boot_time = datetime.fromtimestamp(psutil.boot_time())
    uptime = datetime.now() - boot_time
    
    days = uptime.days
    hours, remainder = divmod(uptime.seconds, 3600)
    minutes, _ = divmod(remainder, 60)
    
    parts = []
    if days:
        parts.append(f"{days}d")
    if hours:
        parts.append(f"{hours}h")
    parts.append(f"{minutes}m")
    
    return " ".join(parts)


def create_bar(percent: float, width: int = 20) -> str:
    """Create a progress bar string."""
    filled = int(width * percent / 100)
    empty = width - filled
    
    if percent >= 90:
        color = "red"
    elif percent >= 70:
        color = "yellow"
    else:
        color = "green"
    
    bar = "█" * filled + "░" * empty
    return f"[{color}]{bar}[/{color}]"


def create_dashboard() -> Panel:
    """Create the monitoring dashboard."""
    # System metrics
    cpu_percent = psutil.cpu_percent(interval=0.1)
    memory = psutil.virtual_memory()
    swap = psutil.swap_memory()
    disk = psutil.disk_usage('/')
    cpu_temp = get_cpu_temp()
    
    # Network
    net_info = get_network_info()
    latency = ping_host()
    
    # Build the dashboard
    lines = []
    
    # Header
    hostname = socket.gethostname()
    lines.append(f"[bold cyan]🖥️  {hostname}[/bold cyan]")
    lines.append("")
    
    # CPU
    temp_str = f"{cpu_temp:.1f}°C" if cpu_temp else "N/A"
    temp_color = "red" if cpu_temp and cpu_temp > 70 else "green"
    lines.append(f"  CPU:  {create_bar(cpu_percent)} {cpu_percent:5.1f}%    Temp: [{temp_color}]{temp_str}[/{temp_color}]")
    
    # Memory
    lines.append(f"  RAM:  {create_bar(memory.percent)} {memory.percent:5.1f}%    Used: {format_bytes(memory.used)}")
    
    # Swap
    lines.append(f"  Swap: {create_bar(swap.percent)} {swap.percent:5.1f}%    Used: {format_bytes(swap.used)}")
    
    # Disk
    lines.append(f"  Disk: {create_bar(disk.percent)} {disk.percent:5.1f}%    Free: {format_bytes(disk.free)}")
    
    lines.append("")
    lines.append("[bold]Network[/bold]")
    
    for iface, info in net_info.items():
        lines.append(f"  ├─ {iface}: {info.get('ip', 'N/A')}")
    
    if latency:
        lines.append(f"  └─ Latency: [green]{latency:.1f}ms[/green] (Google DNS)")
    else:
        lines.append(f"  └─ Latency: [red]timeout[/red]")
    
    lines.append("")
    
    # Footer stats
    proc_count = len(psutil.pids())
    uptime = get_uptime()
    lines.append(f"  Processes: {proc_count}  │  Uptime: {uptime}  │  {datetime.now().strftime('%H:%M:%S')}")
    
    return Panel(
        "\n".join(lines),
        title="[bold white]📊 Pi Monitor[/bold white]",
        border_style="cyan",
        padding=(1, 2),
    )


def main():
    """Main monitoring loop."""
    console.clear()
    console.print("[bold cyan]Starting Pi Monitor...[/bold cyan]")
    console.print("Press Ctrl+C to exit\n")
    
    try:
        with Live(create_dashboard(), refresh_per_second=2, console=console) as live:
            while True:
                time.sleep(0.5)
                live.update(create_dashboard())
    except KeyboardInterrupt:
        console.print("\n[yellow]Monitoring stopped.[/yellow]")


if __name__ == "__main__":
    main()
