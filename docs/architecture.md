# Architecture

Network Information Pro uses a small layered design:

```text
NETINFO.py / python -m netinfo / network-info-pro
                    |
                    v
                netinfo.cli
                    |
                    v
                netinfo.app
                 /       \
                v         v
       netinfo.network  netinfo.lldp
                |          |
                v          v
       Windows commands   Scapy/Npcap
```

- `models.py` contains immutable values shared between layers.
- `commands.py` is the only direct subprocess boundary.
- `network.py` obtains IP, gateway, public-IP, ping, and link-speed data.
- `lldp.py` owns adapter filtering, Scapy loading, packet traversal, and discovery.
- `app.py` owns only Tkinter presentation and background-worker coordination.
- `cli.py` owns startup and delays GUI imports until the program is launched.

The GUI never performs a network operation on Tkinter's event loop. Worker threads
collect values, then schedule widget updates with `root.after(...)`.
