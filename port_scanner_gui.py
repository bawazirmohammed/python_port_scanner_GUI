#!/usr/bin/env python3
"""Simple TCP port scanner with a Tkinter GUI (standard library only).

Run:  python port_scanner_gui.py
Only scan hosts you own or have permission to test.
"""

import socket
import threading
import tkinter as tk
from concurrent.futures import ThreadPoolExecutor
from tkinter import ttk, messagebox


class PortScannerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Simple Port Scanner")
        self.geometry("460x520")
        self.minsize(420, 460)
        self.stop_event = threading.Event()
        self.scanning = False
        self._build_ui()

    def _build_ui(self):
        form = ttk.Frame(self, padding=12)
        form.pack(fill="x")

        ttk.Label(form, text="Host").grid(row=0, column=0, sticky="w")
        self.host_var = tk.StringVar(value="127.0.0.1")
        ttk.Entry(form, textvariable=self.host_var).grid(row=0, column=1, columnspan=3, sticky="ew", padx=(8, 0), pady=3)

        ttk.Label(form, text="Ports").grid(row=1, column=0, sticky="w")
        self.start_var = tk.StringVar(value="1")
        self.end_var = tk.StringVar(value="1024")
        ttk.Entry(form, textvariable=self.start_var, width=8).grid(row=1, column=1, sticky="w", padx=(8, 0), pady=3)
        ttk.Label(form, text="to").grid(row=1, column=2)
        ttk.Entry(form, textvariable=self.end_var, width=8).grid(row=1, column=3, sticky="w", pady=3)

        ttk.Label(form, text="Timeout (s)").grid(row=2, column=0, sticky="w")
        self.timeout_var = tk.StringVar(value="0.5")
        ttk.Entry(form, textvariable=self.timeout_var, width=8).grid(row=2, column=1, sticky="w", padx=(8, 0), pady=3)

        form.columnconfigure(1, weight=1)

        btns = ttk.Frame(self, padding=(12, 0))
        btns.pack(fill="x")
        self.scan_btn = ttk.Button(btns, text="Scan", command=self.start_scan)
        self.scan_btn.pack(side="left")
        self.stop_btn = ttk.Button(btns, text="Stop", command=self.stop_scan, state="disabled")
        self.stop_btn.pack(side="left", padx=6)
        ttk.Button(btns, text="Clear", command=self.clear).pack(side="left")

        self.progress = ttk.Progressbar(self, mode="determinate")
        self.progress.pack(fill="x", padx=12, pady=10)

        cols = ("port", "service")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=14)
        self.tree.heading("port", text="Open Port")
        self.tree.heading("service", text="Service")
        self.tree.column("port", width=100, anchor="center")
        self.tree.column("service", width=200)
        self.tree.pack(fill="both", expand=True, padx=12)

        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(self, textvariable=self.status_var, padding=12).pack(fill="x")

    def clear(self):
        if not self.scanning:
            self.tree.delete(*self.tree.get_children())
            self.progress["value"] = 0
            self.status_var.set("Ready")

    def start_scan(self):
        try:
            start, end = int(self.start_var.get()), int(self.end_var.get())
            timeout = float(self.timeout_var.get())
            if not (1 <= start <= end <= 65535) or timeout <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid input", "Ports must be 1-65535 (start <= end) and timeout > 0.")
            return

        host = self.host_var.get().strip()
        try:
            ip = socket.gethostbyname(host)
        except socket.gaierror:
            messagebox.showerror("Error", f"Could not resolve host: {host}")
            return

        self.tree.delete(*self.tree.get_children())
        self.stop_event.clear()
        self.scanning = True
        self.scan_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        self.progress.config(maximum=end - start + 1, value=0)
        self.status_var.set(f"Scanning {host} ({ip})...")

        threading.Thread(target=self._run_scan, args=(ip, start, end, timeout), daemon=True).start()

    def stop_scan(self):
        self.stop_event.set()

    def _scan_port(self, ip, port, timeout):
        if self.stop_event.is_set():
            return port, None
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(timeout)
                if s.connect_ex((ip, port)) == 0:
                    try:
                        service = socket.getservbyport(port, "tcp")
                    except OSError:
                        service = "unknown"
                    return port, service
        except OSError:
            pass
        return port, None

    def _run_scan(self, ip, start, end, timeout):
        found = 0
        with ThreadPoolExecutor(max_workers=100) as pool:
            for port, service in pool.map(lambda p: self._scan_port(ip, p, timeout), range(start, end + 1)):
                if service:
                    found += 1
                    self.after(0, lambda p=port, s=service: self.tree.insert("", "end", values=(p, s)))
                self.after(0, self.progress.step, 1)
        self.after(0, self._finish, found)

    def _finish(self, found):
        stopped = self.stop_event.is_set()
        self.scanning = False
        self.scan_btn.config(state="normal")
        self.stop_btn.config(state="disabled")
        self.status_var.set(f"{'Stopped' if stopped else 'Done'}. {found} open port(s) found.")


if __name__ == "__main__":
    PortScannerApp().mainloop()
