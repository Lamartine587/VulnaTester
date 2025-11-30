#!/bin/bash

# Check if running in Termux
if [ -n "$TERMUX_VERSION" ]; then
    echo "[*] Termux detected."
    echo "[*] Installing Python and dependencies..."
    pkg update -y > /dev/null 2>&1
    pkg install python -y > /dev/null 2>&1
    pkg install libxml2 libxslt -y > /dev/null 2>&1

    echo "[*] Installing libraries..."
    pip3 install -r requirements.txt > /dev/null

    echo "[*] Starting CLI Scanner (Termux does not support standard GUI)..."
    python3 scanner.py

else
    # Standard Linux/macOS
    echo "[*] Desktop Environment detected."

    if ! command -v python3 &> /dev/null; then
        echo "[!] Python3 not found. Please install Python3 manually."
        exit 1
    fi

    # Try to install Tkinter for Linux (Debian/Ubuntu/Kali)
    if [ -f /etc/debian_version ]; then
        echo "[*] Installing python3-tk (required for GUI)..."
        sudo apt-get update -y > /dev/null 2>&1
        sudo apt-get install python3-tk -y > /dev/null 2>&1
    fi

    echo "[*] Installing Python libraries..."
    pip3 install -r requirements.txt > /dev/null

    clear
    echo "Starting GUI Version..."
    python3 gui.py
fi