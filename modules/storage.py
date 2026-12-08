
import os
import uuid
import logging
from pathlib import Path

from dotenv import load_dotenv
from cryptography.fernet import Fernet, InvalidToken


# =====================================================
# CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parents[1]

load_dotenv(BASE_DIR / ".env")

SECURE_STORAGE_DIR = BASE_DIR / "secure_uploads"

MAX_FILE_SIZE_MB = 20
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".png",
    ".jpg",
    ".jpeg"
}

logger = logging.getLogger(__name__)


# =====================================================
# ENCRYPTION KEY
# =====================================================

def get_cipher():

    key = os.getenv("INVOICE_ENCRYPTION_KEY")

    if not key:
        raise RuntimeError(
            "Encryption key missing. Check your .env file."
        )

    try:
        return Fernet(key.encode("utf-8"))

    except (ValueError, TypeError):
        raise RuntimeError(
            "Invalid Fernet encryption key."
        )


def generate_encryption_key():

    return Fernet.generate_key().decode("utf-8")


# =====================================================
# STORAGE DIRECTORY
# =====================================================

def create_storage_directory():

    SECURE_STORAGE_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    return SECURE_STORAGE_DIR


# =====================================================
# FILE VALIDATION
# =====================================================

def validate_file(filename, file_bytes):

    if not isinstance(file_bytes, bytes):
        raise ValueError("File content must be bytes.")

    if not file_bytes:
        raise ValueError("Cannot save an empty file.")

    if len(file_bytes) > MAX_FILE_SIZE_BYTES:
        raise ValueError(
            f"File exceeds {MAX_FILE_SIZE_MB} MB."
        )

    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError("Unsupported document format.")

    return True


# =====================================================
# SAVE ENCRYPTED FILE
# =====================================================

def save_encrypted_file(filename, file_bytes):

    validate_file(filename, file_bytes)

    create_storage_directory()

    cipher = get_cipher()

    encrypted_data = cipher.encrypt(file_bytes)

    file_id = uuid.uuid4().hex

    destination = SECURE_STORAGE_DIR / (
        f"{file_id}.encrypted"
    )

    with open(destination, "xb") as file:
        file.write(encrypted_data)

    logger.info(
        "Encrypted document stored successfully: %s",
        file_id
    )

    return str(destination)


# =====================================================
# SECURE PATH VALIDATION
# =====================================================

def get_safe_path(file_path):

    storage_root = SECURE_STORAGE_DIR.resolve()

    path = Path(file_path).resolve()

    if path.parent != storage_root:
        raise ValueError(
            "Access denied: file is outside secure storage."
        )

    if path.suffix != ".encrypted":
        raise ValueError("Invalid encrypted file.")

    return path


# =====================================================
# READ AND DECRYPT
# =====================================================

def read_encrypted_file(file_path):

    path = get_safe_path(file_path)

    if not path.is_file():
        raise FileNotFoundError(
            "Encrypted document not found."
        )

    encrypted_data = path.read_bytes()

    try:
        return get_cipher().decrypt(encrypted_data)

    except InvalidToken:
        raise ValueError(
            "Decryption failed. Check the encryption key "
            "or stored document integrity."
        )


# =====================================================
# DELETE ENCRYPTED FILE
# =====================================================

def delete_encrypted_file(file_path):

    path = get_safe_path(file_path)

    if not path.is_file():
        return False

    path.unlink()

    logger.info(
        "Encrypted document deleted: %s",
        path.stem
    )

    return True


# =====================================================
# LIST ENCRYPTED FILES
# =====================================================

def list_encrypted_files():

    create_storage_directory()

    return [
        str(path)
        for path in SECURE_STORAGE_DIR.glob("*.encrypted")
        if path.is_file()
    ]


# =====================================================
# STORAGE INFORMATION
# =====================================================

def get_storage_info():

    files = list_encrypted_files()

    total_size = sum(
        path.stat().st_size
        for path in map(Path, files)
    )

    return {
        "file_count": len(files),
        "total_size_bytes": total_size,
        "storage_directory": str(SECURE_STORAGE_DIR),
        "encryption": "Fernet",
        "storage_type": "Local encrypted storage"
    }
