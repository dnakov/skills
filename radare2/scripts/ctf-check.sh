#!/bin/bash
# Quick CTF binary analysis checklist

if [ -z "$1" ]; then
    echo "Usage: $0 <binary>"
    exit 1
fi

BIN="$1"

echo "=== File Type ==="
file "$BIN"
echo

echo "=== Security Features ==="
rabin2 -I "$BIN" | grep -E "(canary|nx|pic|relro|crypto|stripped)"
echo

echo "=== Entrypoint ==="
rabin2 -e "$BIN"
echo

echo "=== Sections ==="
rabin2 -S "$BIN"
echo

echo "=== Imports ==="
rabin2 -i "$BIN"
echo

echo "=== Interesting Strings ==="
rabin2 -z "$BIN" | grep -iE "(flag|password|secret|key|admin|root|shell|/bin)" | head -20
echo

echo "=== Functions (requires analysis) ==="
r2 -q -c 'aa; afl' "$BIN" | head -30
