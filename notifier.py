import sys
import logging
import subprocess
import models

logger = logging.getLogger(__name__)

DASHBOARD_URL = "http://127.0.0.1:5000"


def send_reminder():
    try:
        count = models.get_pending_count()
        if count == 0:
            logger.info("No pending action items, skipping notification.")
            return

        items = models.get_pending_items(limit=3)
        lines = []
        for i, item in enumerate(items, 1):
            desc = item["description"]
            if len(desc) > 60:
                desc = desc[:57] + "..."
            lines.append(f"{i}. {desc}")

        if count > 3:
            lines.append(f"...and {count - 3} more")

        message = "\n".join(lines)
        title = f"Action Items: {count} pending"

        if sys.platform == "win32":
            _notify_windows(title, message)
        elif sys.platform == "darwin":
            _notify_macos(title, message)
        else:
            logger.info("Notifications not supported on %s", sys.platform)
            return

        logger.info("Reminder notification sent (%d pending items).", count)

    except Exception as e:
        logger.error("Failed to send notification: %s", e)


def _notify_windows(title, message):
    from winotify import Notification
    toast = Notification(
        app_id="Transcript Tracker",
        title=title,
        msg=message,
        duration="long",
        launch=DASHBOARD_URL,
    )
    toast.show()


def _notify_macos(title, message):
    subprocess.run([
        "osascript", "-e",
        f'display notification "{message}" with title "{title}"'
    ], check=True)
