#!/bin/bash
echo "============================================"
echo "  Transcript Reader - First Time Setup"
echo "============================================"
echo

# --- Check Python ---
if ! command -v python3 &> /dev/null; then
    echo "[!] Python 3 is not installed."
    echo "    Install it with: brew install python3"
    echo "    Or download from https://www.python.org/downloads/"
    exit 1
fi
echo "[OK] Python found: $(python3 --version)"

# --- Create virtual environment ---
if [ ! -d "venv" ]; then
    echo
    echo "Creating virtual environment..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "[ERROR] Failed to create virtual environment."
        exit 1
    fi
fi
echo "[OK] Virtual environment ready."

# --- Install dependencies ---
echo
echo "Installing Python packages..."
venv/bin/pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "[ERROR] Failed to install dependencies."
    exit 1
fi
echo "[OK] Python packages installed."

# --- Read provider from config.txt ---
PROVIDER="ollama"
if [ -f "config.txt" ]; then
    while IFS='=' read -r key value; do
        key=$(echo "$key" | xargs)
        value=$(echo "$value" | xargs)
        if [ "$key" = "PROVIDER" ]; then
            PROVIDER=$(echo "$value" | tr '[:upper:]' '[:lower:]')
        fi
    done < config.txt
fi

# --- Ollama setup (only if using Ollama) ---
if [ "$PROVIDER" = "ollama" ]; then
    echo
    if ! command -v ollama &> /dev/null; then
        echo "[!] Ollama is not installed."
        read -p "Would you like to install Ollama automatically? (Y/N): " INSTALL_OLLAMA
        if [[ "$INSTALL_OLLAMA" =~ ^[Yy]$ ]]; then
            echo
            echo "Installing Ollama..."
            curl -fsSL https://ollama.com/install.sh | sh
            if [ $? -ne 0 ]; then
                echo "[ERROR] Ollama installation failed."
                exit 1
            fi
        else
            echo
            echo "Please install Ollama from https://ollama.com/download"
            exit 1
        fi
    fi
    echo "[OK] Ollama found."
    echo
    echo "Downloading the AI model (this may take several minutes on first run)..."
    ollama pull llama3.1:8b
    if [ $? -ne 0 ]; then
        echo "[ERROR] Failed to pull the model. Make sure Ollama is running."
        exit 1
    fi
    echo "[OK] Model ready."
fi

if [ "$PROVIDER" = "gemini" ]; then
    echo
    echo "[OK] Using Google Gemini. Make sure your API key is set in config.txt."
fi

if [ "$PROVIDER" = "claude" ]; then
    echo
    echo "[OK] Using Anthropic Claude. Make sure your API key is set in config.txt."
fi

echo
echo "============================================"
echo "  Setup complete! You can now run ./start.sh"
echo "============================================"
echo
