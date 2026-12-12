# Simple Port Scanner (GUI)

A lightweight TCP port scanner with a graphical interface, built in Python with Tkinter. No third-party dependencies.

## Features

- Clean desktop GUI, no command-line flags to remember
- Scan any host or IP over a custom port range (1-65535)
- Multithreaded for fast scans (100 workers)
- Live results table showing open ports and service names
- Progress bar, plus a Stop button to cancel a scan mid-way
- Adjustable connection timeout
- Cross-platform: Windows, macOS, Linux

## Requirements

- Python 3.7+
- Tkinter (included with most Python installs)

On some Linux distros you may need to install it separately:

```bash
sudo apt install python3-tk
```

## Usage

```bash
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>
python port_scanner_gui.py
```

1. Enter a **host** (hostname or IP address)
2. Set the **start** and **end** ports
3. Optionally adjust the **timeout** (default 0.5s)
4. Click **Scan**

Open ports appear in the table as they are found. Click **Stop** to cancel, or **Clear** to reset the results.

## How it works

The scanner attempts a TCP connection to each port using Python's `socket` module. If the connection succeeds, the port is reported as open and its service name is looked up with `socket.getservbyport()`. Scans run in a thread pool so the interface stays responsive.

## Limitations

- TCP connect scans only (no UDP, SYN, or stealth scanning)
- Service names come from the local services database, not banner grabbing, so they show the common use of a port rather than what is actually running
- Firewalls may drop packets, which shows up as closed ports; raise the timeout for slow or remote hosts

## Legal disclaimer

**Only scan systems you own or have explicit permission to test.** Unauthorized port scanning may violate laws or terms of service in your region. The author is not responsible for misuse of this tool.

## Contributing

Issues and pull requests are welcome. Ideas for improvements:

- Export results to CSV or JSON
- Common-ports preset
- Banner grabbing
- UDP scanning

## License

MIT License. See `LICENSE` for details.
