import os
import sys
import atexit
import signal
import logging
from pathlib import Path
from datetime import datetime, timedelta

from flask import Flask, render_template, request, redirect
from apscheduler.schedulers.background import BackgroundScheduler

import config
import models
import extractor
import notifier

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

TRANSCRIPT_DIR = Path(__file__).parent

app = Flask(__name__)


def scan_transcripts():
    logger.info("Scanning for new transcripts in %s", TRANSCRIPT_DIR)
    txt_files = list(TRANSCRIPT_DIR.glob("*.txt"))
    new_count = 0

    for filepath in txt_files:
        # Skip requirements.txt
        if filepath.name == "requirements.txt":
            continue

        fhash = models.file_hash(filepath)
        if models.is_processed(fhash):
            continue

        logger.info("Processing new transcript: %s", filepath.name)
        try:
            text = filepath.read_text(encoding="utf-8", errors="replace")
        except Exception as e:
            logger.error("Failed to read %s: %s", filepath.name, e)
            continue

        items = extractor.extract_action_items(text, filepath.name)
        if items is None:
            logger.warning("Extraction failed for %s, will retry next cycle.", filepath.name)
            continue

        transcript_id = models.insert_transcript(filepath.name, fhash)
        if items:
            models.insert_action_items(transcript_id, items)
            logger.info("Extracted %d action items from %s", len(items), filepath.name)
        else:
            logger.info("No action items found in %s", filepath.name)

        new_count += 1

    logger.info("Scan complete. Processed %d new transcript(s).", new_count)


@app.route("/")
def dashboard():
    status_filter = request.args.get("status")
    assignee_filter = request.args.get("assignee")
    transcript_filter = request.args.get("transcript_id")

    items = models.get_action_items(
        status=status_filter,
        assignee=assignee_filter,
        transcript_id=transcript_filter,
    )
    assignees = models.get_unique_assignees()
    transcripts = models.get_transcripts()

    return render_template(
        "dashboard.html",
        items=items,
        assignees=assignees,
        transcripts=transcripts,
        status_filter=status_filter,
        assignee_filter=assignee_filter,
        transcript_filter=str(transcript_filter) if transcript_filter else None,
    )


@app.route("/toggle/<int:item_id>", methods=["POST"])
def toggle(item_id):
    models.toggle_item_status(item_id)
    referrer = request.referrer or "/"
    return redirect(referrer)


@app.route("/scan", methods=["POST"])
def manual_scan():
    scan_transcripts()
    return redirect("/")


if __name__ == "__main__":
    logger.info("Using AI provider: %s", config.PROVIDER)

    if config.PROVIDER == "ollama":
        # Check Ollama is running
        try:
            import httpx
            resp = httpx.get("http://localhost:11434/api/tags", timeout=5)
            resp.raise_for_status()
            logger.info("Ollama is running with models: %s", [m["name"] for m in resp.json().get("models", [])])
        except Exception:
            print("ERROR: Ollama is not running. Start it with: ollama serve")
            print("Then pull a model with: ollama pull llama3.1:8b")
            sys.exit(1)
    elif config.PROVIDER == "gemini" and not config.GEMINI_API_KEY:
        print("ERROR: GEMINI_API_KEY not set in config.txt")
        sys.exit(1)
    elif config.PROVIDER == "claude" and not config.CLAUDE_API_KEY:
        print("ERROR: CLAUDE_API_KEY not set in config.txt")
        sys.exit(1)

    # Initialize database
    models.init_db()

    # Set up scheduler
    scheduler = BackgroundScheduler()
    scheduler.add_job(
        scan_transcripts,
        "interval",
        hours=1,
        id="scan_job",
        next_run_time=datetime.now(),  # Run immediately on startup
    )
    scheduler.add_job(
        notifier.send_reminder,
        "interval",
        hours=1.5,
        id="reminder_job",
        next_run_time=datetime.now() + timedelta(seconds=10),
    )
    scheduler.start()
    logger.info("Scheduler started: scanning every 1h, reminders every 1.5h")

    # Ensure scheduler shuts down no matter how the app exits
    def shutdown_scheduler():
        if scheduler.running:
            scheduler.shutdown(wait=False)
            logger.info("Scheduler shut down.")

    atexit.register(shutdown_scheduler)
    signal.signal(signal.SIGTERM, lambda *args: sys.exit(0))
    signal.signal(signal.SIGINT, lambda *args: sys.exit(0))

    # Run Flask
    try:
        app.run(host="127.0.0.1", port=5000, debug=False)
    finally:
        shutdown_scheduler()
