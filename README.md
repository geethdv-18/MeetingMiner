# Transcript Reader - AI-Powered Meeting Action Item Tracker

A lightweight, self-hosted tool that automatically extracts action items from meeting transcripts using AI. Drop your transcript `.txt` files into the folder, and the app identifies tasks, assignees, and due dates -- then presents them in a clean web dashboard with filtering, status tracking, and desktop notifications.

---

## What It Does

- **Reads meeting transcript files** (`.txt`) and uses AI to extract concrete action items
- **Identifies assignees and due dates** from the conversation context
- **Displays everything in a web dashboard** with real-time stats (total, pending, completed)
- **Filters by status, assignee, or source transcript** so you can focus on what matters
- **Sends desktop notifications** reminding you of pending items (every 1.5 hours)
- **Auto-scans every hour** for new transcripts, or scan on-demand with one click

---

## Features at a Glance

| Feature | Details |
|---|---|
| AI Extraction | Parses transcripts and pulls out actionable tasks with assignee + due date |
| Web Dashboard | Clean, responsive UI at `http://127.0.0.1:5000` |
| Filtering | Filter action items by status, assignee, or source transcript |
| Status Tracking | Mark items as complete/reopen with one click |
| Auto-Scan | Background job scans for new `.txt` files every hour |
| Desktop Notifications | Native notifications for pending items (Windows and macOS) |
| Duplicate Detection | File hashing ensures each transcript is only processed once |
| Multi-Provider AI | Choose between Ollama (free/local), Google Gemini, or Anthropic Claude |

---

## Supported AI Providers

| Provider | Cost | Notes |
|---|---|---|
| **Ollama** (default) | Free | Runs locally on your machine. No API key needed. Uses `llama3.1:8b` model. |
| **Google Gemini** | Pay per use | Cloud-based. Requires API key from [Google AI Studio](https://aistudio.google.com/apikey). Uses `gemini-2.0-flash`. |
| **Anthropic Claude** | Pay per use | Cloud-based. Requires API key from [Anthropic Console](https://console.anthropic.com/). Uses `claude-sonnet-4`. |

---

## Supported Platforms

| Platform | Notifications | Setup Script | Start Script |
|---|---|---|---|
| **Windows 10+** | Windows toast (winotify) | `setup.bat` | `start.bat` |
| **macOS** | Native (osascript) | `setup.sh` | `start.sh` |

---

## Prerequisites

- **Windows 10+** or **macOS**
- **If using Gemini or Claude:** Have your API key ready.

> **Note:** You do NOT need to install Python or Ollama beforehand. The setup script will detect if they are missing and offer to install them for you automatically.

---

## Installation

### 1. Download the project

Clone or extract the project to any location on your machine (e.g., your Desktop).

### 2. Configure your AI provider

Open `config.txt` in a text editor. By default it uses Ollama (free, local). To switch providers, uncomment the relevant lines:

```ini
# --- Option 1: Ollama (free, runs locally, no API key needed) ---
PROVIDER=ollama

# --- Option 2: Google Gemini ---
# PROVIDER=gemini
# GEMINI_API_KEY=paste-your-key-here

# --- Option 3: Anthropic Claude ---
# PROVIDER=claude
# CLAUDE_API_KEY=paste-your-key-here
```

### 3. Run the setup

**Windows:** Double-click **`setup.bat`**.

**macOS:** Open a terminal in the project folder and run:
```bash
chmod +x setup.sh start.sh
./setup.sh
```

This will:
- Check if Python is installed -- if not, it will ask your permission and install it for you
- Create a virtual environment
- Install all required Python packages
- Check if Ollama is installed (if using Ollama) -- if not, it will ask your permission and install it for you
- Download the AI model (if using Ollama)

> **Tip:** If the script installs Python or Ollama, it will ask you to close and re-run the setup script so the new PATH takes effect.

You only need to run this once.

### 4. Start the app

**Windows:** Double-click **`start.bat`**.

**macOS:** Run `./start.sh` in your terminal.

This will:
- Start Ollama automatically (if using Ollama)
- Launch the Flask web server
- Open the dashboard in your browser at http://127.0.0.1:5000

---

## Usage

1. **Add transcripts** -- Copy/paste your meeting transcript `.txt` files into the app folder (the same folder where the start script lives).

2. **Scan for action items** -- Click the **"Scan Now"** button in the top-right of the dashboard, or wait for the automatic hourly scan.

3. **Review and manage** -- Use the filters to narrow down by status, assignee, or transcript. Click **"Complete"** to mark items done, or **"Reopen"** to bring them back.

4. **Stay notified** -- Desktop notifications will pop up every 1.5 hours if you have pending action items. Clicking the notification opens the dashboard.

---

## Stopping the App

**Windows:** Close the command prompt window that appeared when you ran `start.bat`.

**macOS:** Press `Ctrl+C` in the terminal where you ran `start.sh`, or close the terminal window.

---

## Folder Structure

```
Transcript Reader/
  app.py              # Main Flask application + scheduler
  config.py           # Reads config.txt settings
  config.txt          # Your AI provider configuration
  extractor.py        # AI-powered action item extraction
  models.py           # SQLite database layer
  notifier.py         # Desktop notifications (Windows + macOS)
  requirements.txt    # Python dependencies
  setup.bat           # One-time setup script (Windows)
  setup.sh            # One-time setup script (macOS)
  start.bat           # Launch script (Windows)
  start.sh            # Launch script (macOS)
  templates/          # HTML templates for the dashboard
  transcripts.db      # SQLite database (auto-created on first run)
```

---

## Troubleshooting

| Problem | Solution |
|---|---|
| Setup script says Python not found | Choose "Y" when prompted to install automatically, or install Python 3.10+ manually and ensure it's in your PATH |
| Setup installed Python/Ollama but still not found | Close the script and re-run the setup -- the new PATH needs a restart to take effect |
| Ollama errors on startup | Make sure Ollama is installed and run `ollama serve` in a terminal |
| No action items extracted | Check that your `.txt` file contains actual meeting dialogue with tasks |
| Dashboard not loading | Ensure the terminal is still running and try http://127.0.0.1:5000 |
| API key errors (Gemini/Claude) | Double-check your key in `config.txt` -- no extra spaces or quotes |
| Notifications after closing the app (Windows) | Open Task Manager and end any orphan `python.exe` processes |

---

## Tech Stack

- **Backend:** Python, Flask, APScheduler
- **Database:** SQLite
- **AI:** OpenAI-compatible API (Ollama), Google Generative AI, Anthropic Claude
- **Frontend:** Vanilla HTML/CSS (no JS frameworks)
- **Notifications:** winotify (Windows), osascript (macOS)
