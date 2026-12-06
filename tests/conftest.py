import os
import sys
import tempfile
from pathlib import Path

# Isolated settings before any project module is imported.
_tmp = tempfile.mkdtemp(prefix="covision-test-")
os.environ["NOTIFY_DB"] = str(Path(_tmp) / "test.db")
os.environ["RISK_SOURCE"] = "mock"
os.environ["ALERT_SCHEDULE"] = "off"
os.environ["RUN_BOT"] = "off"
os.environ["ALERT_API_TOKEN"] = "test-token"
os.environ["VAPID_PUBLIC_KEY"] = "test-public"

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
