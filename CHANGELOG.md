# Changelog

## 1.0.0

- Split the original 411-line script into focused modules.
- Added standard module and console launch methods.
- Retained `NETINFO.py` and `NETINFO.txt` compatibility launchers.
- Made Scapy optional at import time and report LLDP dependency failures cleanly.
- Kept all Tkinter widget updates on the Tk event loop.
- Added pure parsers and injectable command/LLDP boundaries for testing.
- Added packaging metadata, tests, and Windows setup documentation.
