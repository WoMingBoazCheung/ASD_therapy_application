import sqlite3
import os

DB_FILE = 'comparisons.db'

def initialize_comparison_db():
    """
    Initializes the SQLite database and creates the session_comparisons table
    if it doesn't already exist.
    """
    if os.path.exists(DB_FILE):
        print(f"Database '{DB_FILE}' already exists.")
        return

    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE session_comparisons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id_1 TEXT NOT NULL,
                session_id_2 TEXT NOT NULL,
                preferred INTEGER NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        conn.commit()
        print(f"Database '{DB_FILE}' created successfully with 'session_comparisons' table.")

    except sqlite3.Error as e:
        print(f"Error creating database: {e}")
    finally:
        if conn:
            conn.close()

def add_comparison(comparison_data: tuple):
    """
    Adds a new session comparison to the database.

    Args:
        comparison_data (tuple): A tuple containing (session_id_1, session_id_2, preferred_session).
                                 preferred_session should be 1 or 2.
    """
    session_id_1, session_id_2, preferred = comparison_data

    if preferred not in [1, 2]:
        raise ValueError("The 'preferred' value must be either 1 or 2.")

    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO session_comparisons (session_id_1, session_id_2, preferred)
            VALUES (?, ?, ?)
        ''', (session_id_1, session_id_2, preferred))

        conn.commit()
        print(f"Successfully added comparison: {session_id_1} vs {session_id_2} -> Preferred: {preferred}")

    except sqlite3.Error as e:
        print(f"Error adding comparison: {e}")
    finally:
        if conn:
            conn.close()

def export_to_csv(output_folder: str = 'csv_output', output_filename: str = 'comparison.csv'):
    """
    Exports the session_comparisons table to a CSV file.

    Args:
        output_folder (str): The folder to save the CSV file in.
        output_filename (str): The name of the CSV file.
    """
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
        print(f"Created directory: {output_folder}")

    output_path = os.path.join(output_folder, output_filename)

    try:
        conn = sqlite3.connect(DB_FILE)
        
        # Use pandas to easily read the SQL table and write to CSV
        import pandas as pd
        df = pd.read_sql_query("SELECT session_id_1, session_id_2, preferred FROM session_comparisons", conn)
        
        df.to_csv(output_path, index=False)
        
        print(f"Successfully exported data to {output_path}")

    except sqlite3.Error as e:
        print(f"Error exporting to CSV: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
    finally:
        if conn:
            conn.close()