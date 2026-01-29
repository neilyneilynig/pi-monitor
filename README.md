# 📊 Pi Monitor

A beautiful terminal dashboard for monitoring Raspberry Pi system metrics in real-time.

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

## Features

- 🖥️ Real-time CPU, memory, and disk monitoring
- 🌡️ Temperature tracking with alerts
- 📶 Network statistics and latency
- 📈 Historical graphs in the terminal
- 🎨 Beautiful TUI with rich colors

## Quick Start

```bash
# Clone
git clone https://github.com/neilyneilynig/pi-monitor.git
cd pi-monitor

# Install
pip install -r requirements.txt

# Run
python monitor.py
```

## Screenshot

```
┌──────────────────── Pi Monitor ────────────────────┐
│                                                     │
│  CPU: ████████░░░░░░░░░░░░  42%    Temp: 58.3°C   │
│  RAM: ██████░░░░░░░░░░░░░░  31%    Swap: 0%       │
│  Disk: █████░░░░░░░░░░░░░░  24%    IO: 2.1 MB/s  │
│                                                     │
│  Network                                            │
│  ├─ eth0: 192.168.2.117                           │
│  ├─ Download: 125.3 Mbps                          │
│  └─ Latency: 2.4ms (Google)                       │
│                                                     │
│  Processes: 142  │  Uptime: 3h 24m                 │
└─────────────────────────────────────────────────────┘
```

## Requirements

- Python 3.9+
- Raspberry Pi (tested on Pi 4/5)
- Rich library for terminal UI

## License

MIT
