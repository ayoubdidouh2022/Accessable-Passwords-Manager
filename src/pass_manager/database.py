import json
import os
from . import encryption

class PasswordDatabase:
    def __init__(self, filepath: str):
        self.filepath = filepath
        self._entries = {}  # In-memory storage for password entries
        self._loaded = False

    def load(self, password: str) -> None:
        """
        Loads and decrypts the password database from disk.
        """
        if not os.path.exists(self.filepath):
            # If the file doesn't exist, initialize with an empty database
            self._entries = {}
            self._loaded = True
            return

        with open(self.filepath, "rb") as f:
            salt = f.read(encryption.SALT_SIZE)
            encrypted_data = f.read()

        decrypted_data = encryption.decrypt(encrypted_data, password, salt)
        self._entries = json.loads(decrypted_data.decode())
        self._loaded = True

    def save(self, password: str) -> None:
        """
        Encrypts and saves the password database to disk.
        """
        data_to_encrypt = json.dumps(self._entries).encode()
        salt, encrypted_data = encryption.encrypt(data_to_encrypt, password)

        with open(self.filepath, "wb") as f:
            f.write(salt)
            f.write(encrypted_data)

    def get_entries(self) -> dict:
        """
        Returns all password entries.
        """
        return self._entries

    def add_entry(self, name: str, entry: dict) -> None:
        """
        Adds a new password entry.
        """
        self._entries[name] = entry

    def remove_entry(self, name: str) -> None:
        """
        Removes a password entry.
        """
        if name in self._entries:
            del self._entries[name]

    def is_loaded(self) -> bool:
        """
        Checks if the database has been loaded into memory.
        """
        return self._loaded