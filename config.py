
from pathlib import Path

APP_NAME = "SmartInvoice Verify"
APP_VERSION = "2.0.0"

BASE_DIR = Path(__file__).resolve().parent

MAX_UPLOAD_SIZE_MB = 10
ALLOWED_EXTENSIONS = ["pdf", "png", "jpg", "jpeg"]

UPLOAD_DIR = BASE_DIR / "uploads"
DATABASE_DIR = BASE_DIR / "database"
REPORTS_DIR = BASE_DIR / "reports"
LOG_DIR = BASE_DIR / "logs"
SECURE_UPLOAD_DIR = BASE_DIR / "secure_uploads"

DB_PATH = DATABASE_DIR / "smartinvoice.sqlite3"

STORE_ORIGINAL_DOCUMENTS = True
MASK_SENSITIVE_DATA = True
ENABLE_AUDIT_LOG = True

PROCESSING_MODE = "local"
DELETE_TEMP_FILES = True
ALLOW_EXTERNAL_APIS = False

for folder in [
    UPLOAD_DIR,
    DATABASE_DIR,
    REPORTS_DIR,
    LOG_DIR,
    SECURE_UPLOAD_DIR
]:
    folder.mkdir(parents=True, exist_ok=True)
