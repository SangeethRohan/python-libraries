#!/usr/bin/env bash

set -e

# Project directory
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Virtual environment
VENV_DIR="$PROJECT_DIR/.venv"

echo "========================================"
echo "       Ollama Client - Setup"
echo "========================================"

# Check Python
if ! command -v python3 >/dev/null 2>&1; then
    echo "ERROR: Python3 is not installed."
    exit 1
fi

echo "[1/4] Python version:"
python3 --version

# Check venv support
if ! python3 -m venv --help >/dev/null 2>&1; then
    echo "ERROR: Python venv support is missing."
    echo "Install it using:"
    echo "sudo apt install python3-venv python3-full"
    exit 1
fi

# Create virtual environment
echo "[2/4] Creating virtual environment..."

if [ ! -d "$VENV_DIR" ]; then
    python3 -m venv "$VENV_DIR"
else
    echo "Existing virtual environment found."
fi

# Activate environment
source "$VENV_DIR/bin/activate"

# Upgrade pip
echo "[3/4] Upgrading pip..."

python -m pip install --upgrade pip

# Install package
echo "[4/4] Installing Ollama Client..."

python -m pip install -e "$PROJECT_DIR"

echo ""
echo "========================================"
echo "       Installation Completed!"
echo "========================================"

echo ""
echo "Activate your environment:"
echo "source $VENV_DIR/bin/activate"

echo ""
echo "Verify installation:"
echo "python -c 'import ollama_client; print(ollama_client)'"

echo ""