
import unittest
import os
import sqlite3
import pandas as pd
import sys

from utils.comparison_db_utils import initialize_comparison_db, add_comparison, export_to_csv

class TestComparisonDbUtils(unittest.TestCase):

    def setUp(self):
        """Set up a temporary test database and environment before each test."""
        self.test_db_file = "test_comparisons.db"
        self.csv_output_dir = "test_csv_output"
        self.csv_file = "test_comparison.csv"
        
        # Point the utility functions to the test database
        self.original_db_file = sys.modules['utils.comparison_db_utils'].DB_FILE
        sys.modules['utils.comparison_db_utils'].DB_FILE = self.test_db_file

    def tearDown(self):
        """Clean up any created files after each test."""
        if os.path.exists(self.test_db_file):
            os.remove(self.test_db_file)
        if os.path.exists(os.path.join(self.csv_output_dir, self.csv_file)):
            os.remove(os.path.join(self.csv_output_dir, self.csv_file))
        if os.path.exists(self.csv_output_dir):
            os.rmdir(self.csv_output_dir)
        
        # Restore the original database file path
        sys.modules['utils.comparison_db_utils'].DB_FILE = self.original_db_file

    def test_01_initialize_comparison_db(self):
        """Test if the database and table are created successfully."""
        initialize_comparison_db()
        self.assertTrue(os.path.exists(self.test_db_file))

        conn = sqlite3.connect(self.test_db_file)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='session_comparisons'")
        self.assertIsNotNone(cursor.fetchone())
        conn.close()

    def test_02_add_comparison(self):
        """Test adding a valid comparison."""
        initialize_comparison_db()
        add_comparison(('sessionA', 'sessionB', 1))

        conn = sqlite3.connect(self.test_db_file)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM session_comparisons WHERE session_id_1='sessionA'")
        result = cursor.fetchone()
        self.assertIsNotNone(result)
        self.assertEqual(result[1], 'sessionA')
        self.assertEqual(result[2], 'sessionB')
        self.assertEqual(result[3], 1)
        conn.close()

    def test_03_add_invalid_comparison(self):
        """Test that adding a comparison with an invalid 'preferred' value raises an error."""
        initialize_comparison_db()
        with self.assertRaises(ValueError):
            add_comparison(('sessionC', 'sessionD', 3))

    def test_04_export_to_csv(self):
        """Test exporting the database content to a CSV file."""
        initialize_comparison_db()
        add_comparison(('abc123', 'def456', 1))
        add_comparison(('ghi789', 'jkl012', 2))

        export_to_csv(output_folder=self.csv_output_dir, output_filename=self.csv_file)
        
        csv_path = os.path.join(self.csv_output_dir, self.csv_file)
        self.assertTrue(os.path.exists(csv_path))

        df = pd.read_csv(csv_path)
        self.assertEqual(len(df), 2)
        self.assertEqual(list(df.columns), ['session_id_1', 'session_id_2', 'preferred'])
        self.assertEqual(df.iloc[0]['session_id_1'], 'abc123')
        self.assertEqual(df.iloc[1]['preferred'], 2)

if __name__ == '__main__':
    unittest.main(verbosity=2)
