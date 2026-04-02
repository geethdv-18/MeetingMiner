#!/bin/bash
echo "============================================"
echo "  Transcript Reader - Starting..."
echo "============================================"
echo

# --- Check virtual environment exists ---
if [ ! -f "venv/bin/python" ]; then
    echo "[ERROR] Setup has not been run yet."
    echo "Please run ./setup.sh first."
    exit 1
fi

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

# --- Start Ollama if needed ---
if [ "$PROVIDER" = "ollama" ]; then
    if ! pgrep -x "ollama" > /dev/null; then
        echo "Starting Ollama..."
        ollama serve &
        sleep 3
    fi
fi

# --- Launch the app ---
echo "Starting the app ($PROVIDER mode)..."
echo
echo "The dashboard will open in your browser."
echo "To stop the app, press Ctrl+C or close this terminal."
echo

# Open browser after a short delay
(sleep 2 && open "http://127.0.0.1:5000") &

# Run the Flask app
venv/bin/python app.py
