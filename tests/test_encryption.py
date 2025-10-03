import unittest
import os
from src.pass_manager import encryption

class TestEncryption(unittest.TestCase):

    def test_derive_key(self):
        password = "test_password"
        salt = os.urandom(encryption.SALT_SIZE)
        key1 = encryption.derive_key(password.encode(), salt)
        key2 = encryption.derive_key(password.encode(), salt)
        self.assertEqual(key1, key2)
        self.assertEqual(len(key1), 44) # base64 encoded 32 bytes

    def test_generate_salt(self):
        salt1 = encryption.generate_salt()
        salt2 = encryption.generate_salt()
        self.assertEqual(len(salt1), encryption.SALT_SIZE)
        self.assertNotEqual(salt1, salt2)

    def test_encrypt_decrypt(self):
        password = "supersecretpassword"
        data = b"this is some very secret data"

        salt, encrypted_data = encryption.encrypt(data, password)

        decrypted_data = encryption.decrypt(encrypted_data, password, salt)
        self.assertEqual(data, decrypted_data)

    def test_decrypt_with_wrong_password(self):
        password = "supersecretpassword"
        wrong_password = "wrongpassword"
        data = b"this is some very secret data"

        salt, encrypted_data = encryption.encrypt(data, password)

        with self.assertRaises(Exception):
            encryption.decrypt(encrypted_data, wrong_password, salt)

if __name__ == '__main__':
    unittest.main()