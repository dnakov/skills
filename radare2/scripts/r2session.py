#!/usr/bin/env python3
"""
Persistent r2 session manager.

Usage:
    r2session.py start <binary> [--port 9090] [--analyze]
    r2session.py cmd <command>
    r2session.py stop
    r2session.py status

Examples:
    r2session.py start ./binary --analyze
    r2session.py cmd "afl"
    r2session.py cmd "pdf @ main"
    r2session.py cmd "axt 0x401000"
    r2session.py stop
"""

import sys
import os
import signal
import subprocess
import urllib.request
import urllib.parse
import urllib.error
import json
import time

PIDFILE = "/tmp/r2session.pid"
PORTFILE = "/tmp/r2session.port"
DEFAULT_PORT = 9090


def get_port():
    if os.path.exists(PORTFILE):
        return int(open(PORTFILE).read().strip())
    return DEFAULT_PORT


def start(binary, port=DEFAULT_PORT, analyze=False):
    if os.path.exists(PIDFILE):
        print("Session already running. Use 'stop' first.", file=sys.stderr)
        sys.exit(1)

    if not os.path.exists(binary):
        print(f"Binary not found: {binary}", file=sys.stderr)
        sys.exit(1)

    binary = os.path.abspath(binary)
    cmds = "aaa; " if analyze else ""
    cmds += f"=h {port}"

    proc = subprocess.Popen(
        ["r2", "-q", "-c", cmds, binary],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True
    )

    with open(PIDFILE, "w") as f:
        f.write(str(proc.pid))
    with open(PORTFILE, "w") as f:
        f.write(str(port))

    # Wait for server to be ready
    for _ in range(30):
        try:
            urllib.request.urlopen(f"http://localhost:{port}/cmd/?", timeout=1)
            break
        except:
            time.sleep(0.2)

    print(f"r2 session started on port {port} (pid {proc.pid})")
    if analyze:
        print("Analysis complete.")


def cmd(command):
    port = get_port()
    encoded = urllib.parse.quote(command)
    try:
        resp = urllib.request.urlopen(f"http://localhost:{port}/cmd/{encoded}", timeout=60)
        print(resp.read().decode("utf-8", errors="replace"))
    except urllib.error.URLError as e:
        print(f"Error: {e}. Is the session running?", file=sys.stderr)
        sys.exit(1)


def stop():
    if not os.path.exists(PIDFILE):
        print("No session running.")
        return

    pid = int(open(PIDFILE).read().strip())
    try:
        os.kill(pid, signal.SIGTERM)
        print(f"Stopped r2 session (pid {pid})")
    except ProcessLookupError:
        print("Process already stopped.")

    os.remove(PIDFILE)
    if os.path.exists(PORTFILE):
        os.remove(PORTFILE)


def status():
    if not os.path.exists(PIDFILE):
        print("No session running.")
        return

    pid = int(open(PIDFILE).read().strip())
    port = get_port()

    try:
        os.kill(pid, 0)
        print(f"Session running (pid {pid}, port {port})")
        # Try to get binary info
        try:
            encoded = urllib.parse.quote("ij")
            resp = urllib.request.urlopen(f"http://localhost:{port}/cmd/{encoded}", timeout=5)
            info = json.loads(resp.read().decode())
            if "core" in info:
                print(f"Binary: {info['core'].get('file', 'unknown')}")
        except:
            pass
    except ProcessLookupError:
        print("Session pid exists but process dead. Cleaning up.")
        os.remove(PIDFILE)
        if os.path.exists(PORTFILE):
            os.remove(PORTFILE)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    action = sys.argv[1]

    if action == "start":
        if len(sys.argv) < 3:
            print("Usage: r2session.py start <binary> [--port N] [--analyze]")
            sys.exit(1)
        binary = sys.argv[2]
        port = DEFAULT_PORT
        analyze = False
        i = 3
        while i < len(sys.argv):
            if sys.argv[i] == "--port" and i + 1 < len(sys.argv):
                port = int(sys.argv[i + 1])
                i += 2
            elif sys.argv[i] == "--analyze":
                analyze = True
                i += 1
            else:
                i += 1
        start(binary, port, analyze)

    elif action == "cmd":
        if len(sys.argv) < 3:
            print("Usage: r2session.py cmd <command>")
            sys.exit(1)
        cmd(" ".join(sys.argv[2:]))

    elif action == "stop":
        stop()

    elif action == "status":
        status()

    else:
        print(f"Unknown action: {action}")
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
