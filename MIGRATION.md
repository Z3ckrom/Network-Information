# Migration from the original NETINFO.txt

1. Keep a backup of the original 411-line `NETINFO.txt`.
2. Copy the complete refactored folder; do not copy only a launcher.
3. Create and activate a virtual environment.
4. Install `requirements.txt` and Npcap on Windows.
5. Start with `python NETINFO.py --show-console` for the first test.
6. Confirm IP, gateway, public IP, and link-speed values.
7. Run **Ping Google DNS** and confirm its output reaches the activity log.
8. Connect to a switch port where LLDP is enabled, select **Refresh**, and confirm
   the switch and port appear. Run PowerShell as Administrator if capture access
   is denied.
9. After the console-assisted test succeeds, use `python NETINFO.py` for the
   original console-hidden experience.

The whole `netinfo` directory is required. `NETINFO.py` and `NETINFO.txt` are now
small launchers and intentionally do not contain the application implementation.
