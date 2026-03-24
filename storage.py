"""
Storage Module: Manages the SQLite database for the BI metadata.
"""

import sqlite3

DB_PATH = "bi_metadata.db"

def init_database():
    """
    Creates the Tables if they do not exist.
    """
    
    # Creates the Connection with the DB.
    conn = sqlite3.connect(DB_PATH)

    # Table Creation SQL command.
    # Dates Columns: ISO8601 as SQLite does not have native dates types, so we can order alphabetically.
    sql_command = """
    CREATE TABLE IF NOT EXISTS bi_assets (
        asset_id TEXT PRIMARY KEY,
        asset_name TEXT NOT NULL,
        asset_type TEXT NOT NULL,
        workspace_id TEXT NOT NULL,
        workspace_name TEXT NOT NULL,
        owner TEXT,
        dataset_id TEXT,
        dataset_name TEXT,
        created_at TEXT,
        last_updated TEXT,
        last_refresh TEXT,
        refresh_status TEXT,
        days_since_update INTEGER,
        status TEXT NOT NULL,
        last_synced_at TEXT NOT NULL
    );
    """
    # Execute the SQL Command to create the tables.
    conn.execute(sql_command)
    # Commit the Changes.
    conn.commit()
    # Close the Connection.
    conn.close()
    print("Database Initialized!")

def upsert_records(records):
    """
    Inserts or Replaces Records in the bi_assets Table.
    With INSERT or REPLACE we are sure that we do not get any duplicates and always is up to date.
    """

    # Check we have records passed.
    if not records:
        print("No Records to Upsert!")
        return
    
    # Connects with the DB.
    conn = sqlite3.connect(DB_PATH)

    # Creates the SQL command to INSERT or REPLACE the Records.
    sql_command = """
    INSERT OR REPLACE INTO bi_assets (
        asset_id,
        asset_name,
        asset_type,
        workspace_id,
        workspace_name,
        owner,
        dataset_id,
        dataset_name,
        created_at,
        last_updated,
        last_refresh,
        refresh_status,
        days_since_update,
        status,
        last_synced_at
    ) VALUES (
        :asset_id,
        :asset_name,
        :asset_type,
        :workspace_id,
        :workspace_name,
        :owner,
        :dataset_id,
        :dataset_name,
        :created_at,
        :last_updated,
        :last_refresh,
        :refresh_status,
        :days_since_update,
        :status,
        :last_synced_at
    );
    """

    # Executes the SQL Command.
    conn.executemany(sql_command, records)
    # Commits the Changes.
    conn.commit()
    # Closes the Connection.
    conn.close()
    print(f"{len(records)} Records Upserted!")

    return len(records)

def get_all_records():
    """
    Reads from DB and get all the Records
    """

    # Connection with DB.
    conn = sqlite3.connect(DB_PATH)
    # Every row turns into a dict, better readability.
    conn.row_factory = sqlite3.Row

    # Get the Data.
    cursor = conn.execute("SELECT * FROM bi_assets ORDER BY asset_name ASC")
    # Reads the Data in a list of dictionaries for better accesibility.
    rows = [dict(row) for row in cursor.fetchall()]

    # Close the connection.
    conn.close()

    return rows



    

    



