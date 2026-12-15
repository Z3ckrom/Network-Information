# Network Information Pro

A modular version of the original `NETINFO.txt` Windows desktop utility. It keeps
the same network-information panel, LLDP discovery table, activity log, refresh,
Google DNS ping, and cable-pulse placeholder while separating operating-system,
LLDP, data-model, startup, and Tkinter responsibilities.

## Features preserved

- Local host IPv4 lookup
- Default gateway lookup through `ipconfig`
- Public IP lookup through `https://api.ipify.org`
- Active-adapter link speed through PowerShell `Get-NetAdapter`
- Four-request ping to Google DNS (`8.8.8.8`)
- LLDP listening on physical Ethernet adapters
- LLDP switch name and port extraction
- Background refresh and ping workers
- Tkinter network cards, LLDP table, activity log, and buttons
- Existing “Pulse Cable” not-implemented message
- Hidden Windows console during a normal GUI launch

## Requirements

- Windows 10 or Windows 11
- Python 3.10 or newer
- Tkinter (included with the standard Windows Python installer)
- Scapy and Requests (installed from `requirements.txt`)
- Npcap for packet capture; during Npcap setup, enable its WinPcap-compatible API
- Permission to capture LLDP traffic on the Ethernet adapter

LLDP is sent by the connected switch and may not be enabled in every network.
A three-second capture that finds nothing is therefore not necessarily an error.

## Windows setup

Open PowerShell in the extracted project folder:

```powershell
py -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Install Npcap separately if it is not already installed. Then launch with any of:

```powershell
python NETINFO.py
python NETINFO.txt
python -m netinfo
```

For troubleshooting, keep the console visible:

```powershell
python NETINFO.py --show-console
```

After installing the package, this command is also available:

```powershell
python -m pip install -e .
network-info-pro
```

## Tests

```powershell
python -m pip install -e ".[dev]"
python -m pytest
```

The tests do not require an Ethernet adapter, live LLDP traffic, or a Tk display.
They cover parsers, command construction, dependency failures, adapter filtering,
LLDP packet traversal, compatibility output, and every launcher.

## Project layout

```text
NETINFO-refactored/
├── NETINFO.py                 # Recommended compatibility launcher
├── NETINFO.txt                # Preserves `python NETINFO.txt`
├── netinfo/
│   ├── __init__.py
│   ├── __main__.py
│   ├── app.py                 # Tkinter UI and worker coordination
│   ├── cli.py                 # Argument parsing and startup
│   ├── commands.py            # Subprocess boundary
│   ├── lldp.py                # Adapter filtering and LLDP discovery
│   ├── models.py              # Shared immutable data models
│   └── network.py             # IP, gateway, public IP, ping, speed
├── tests/
├── docs/architecture.md
├── CHANGELOG.md
├── pyproject.toml
└── requirements.txt
```

## Design notes

- Scapy is imported only when LLDP discovery is actually requested. `--help` and
  package imports therefore work even before dependencies are installed.
- System commands are passed as argument lists and never through a shell.
- Slow network and capture work remains on daemon threads.
- Unlike the original script, background workers do not update Tk variables
  directly. Results are handed back to Tkinter with `root.after(...)`.
- `get_lldp_info()` still returns a list of dictionaries with `interface`,
  `description`, `switch`, and `port`, preserving the original public shape.

## Known limitation retained

“Pulse Cable” remains a placeholder because actual cable pulsing requires
vendor-specific switch, NIC, or cable-test hardware support.
