#!/usr/bin/env python3
"""Quick binary analysis using r2pipe."""

import sys
import json
import subprocess

def run_r2(binary, commands):
    """Run r2 commands and return output."""
    cmd_str = "; ".join(commands)
    result = subprocess.run(
        ["r2", "-q", "-c", cmd_str, binary],
        capture_output=True,
        text=True
    )
    return result.stdout

def analyze(binary):
    """Perform quick analysis of a binary."""
    print(f"Analyzing: {binary}\n")

    # Basic info
    print("=== File Info ===")
    print(run_r2(binary, ["i"]))

    # Sections
    print("=== Sections ===")
    print(run_r2(binary, ["iS"]))

    # Imports
    print("=== Imports ===")
    print(run_r2(binary, ["ii"]))

    # Functions (with analysis)
    print("=== Functions ===")
    print(run_r2(binary, ["aaa", "afl"]))

    # Strings
    print("=== Interesting Strings ===")
    strings = run_r2(binary, ["izz"])
    for line in strings.split("\n"):
        lower = line.lower()
        if any(kw in lower for kw in ["flag", "password", "secret", "key", "admin", "root"]):
            print(line)

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <binary>")
        sys.exit(1)
    analyze(sys.argv[1])
