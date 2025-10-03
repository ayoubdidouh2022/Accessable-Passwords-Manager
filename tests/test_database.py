import unittest
import os
import json
from src.pass_manager import database, encryption

class TestPasswordDatabase(unittest.TestCase):

    def setUp(self):
        self.db_path = "test_passwords.db"
        self.password = "testpassword"
        # Ensure the test database file doesn't exist before each test
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        self.db = database.PasswordDatabase(self.db_path)

    def tearDown(self):
        # Clean up the test database file after each test
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def test_initial_state(self):
        self.assertFalse(self.db.is_loaded())
        self.assertEqual(self.db.get_entries(), {})

    def test_load_non_existent_file(self):
        self.db.load(self.password)
        self.assertTrue(self.db.is_loaded())
        self.assertEqual(self.db.get_entries(), {})

    def test_add_and_save_entry(self):
        entry_name = "test_site"
        entry_data = {"username": "testuser", "password": "testpassword"}

        self.db.load(self.password) # Load empty db
        self.db.add_entry(entry_name, entry_data)
        self.db.save(self.password)

        # Verify by reloading into a new database instance
        new_db = database.PasswordDatabase(self.db_path)
        new_db.load(self.password)

        self.assertEqual(new_db.get_entries()[entry_name], entry_data)

    def test_remove_entry(self):
        entry_name = "test_site_to_delete"
        entry_data = {"username": "testuser", "password": "testpassword"}

        self.db.load(self.password)
        self.db.add_entry(entry_name, entry_data)
        self.db.save(self.password)

        # Now remove it
        self.db.remove_entry(entry_name)
        self.db.save(self.password)

        # Verify it's gone
        new_db = database.PasswordDatabase(self.db_path)
        new_db.load(self.password)

        self.assertNotIn(entry_name, new_db.get_entries())

    def test_save_and_load_multiple_entries(self):
        entries = {
            "site1": {"username": "user1", "password": "pw1"},
            "site2": {"username": "user2", "password": "pw2"},
            "site3": {"username": "user3", "password": "pw3"},
        }

        self.db.load(self.password)
        for name, data in entries.items():
            self.db.add_entry(name, data)
        self.db.save(self.password)

        new_db = database.PasswordDatabase(self.db_path)
        new_db.load(self.password)

        self.assertEqual(new_db.get_entries(), entries)

if __name__ == '__main__':
    unittest.main()