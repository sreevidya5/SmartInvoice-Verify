
from modules.storage import (
    save_encrypted_file,
    read_encrypted_file,
    delete_encrypted_file,
    get_storage_info
)

original = b"SmartInvoice Verify encryption test"

# Save encrypted data
path = save_encrypted_file("test.txt", original)
print("Encrypted file saved.")

# Read and decrypt
restored = read_encrypted_file(path)

assert restored == original
print("Encryption and decryption successful.")

# Check storage information
print("Storage information:", get_storage_info())

# Delete test file
delete_encrypted_file(path)
print("Test file deleted.")
