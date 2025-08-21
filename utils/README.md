# Utilities

This directory contains utility scripts for database management and data processing tasks.

## Files & Usage

### `run_create_csv.py`

This script exports data from a directory of sessions into a single CSV file.

**Command:**

```bash
python run_create_csv.py <path_to_data_directory> <path_to_output_file.csv>
```

-   `<path_to_data_directory>`: (Required) The path to the directory containing the session data.
-   `<path_to_output_file.csv>`: (Required) The path where the output CSV file will be saved.

**Result:**

A CSV file will be created at the specified output path, containing the aggregated data from all sessions in the input directory.

---

### `run_load_sessions.py`

This script loads therapy session data from a specified directory into the database.

**Command:**

```bash
python run_load_sessions.py --source <path_to_data_directory>
```

-   `--source`: (Optional) The directory containing the session data to be loaded. Defaults to `../sample_data`.

**Result:**

The session data from the source directory will be parsed and loaded into the application's database.

---

### `db_utils.py`

Provides core utilities for interacting with the application's database. This is not a runnable script but is used by other scripts.
