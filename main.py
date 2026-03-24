"""
PowerBI Metadata Pipeline
Extracts metadata with the PowerBI REST API
Transforms in an analytical-ready schema
Stores it in SQLite

Usage:
python main.py
"""

from datetime import datetime, timezone
from auth import get_access_token
from api_client import PowerBIClient
from transform import transform_reports
import storage

def run_pipeline():
    """
    Runs the Full Pipeline
    01. Authentication
    02. Fetch Data
    03. Transform Data
    04. Store Data
    """

    # Get the Start Time of the Execution.
    start_time = datetime.now(timezone.utc)

    print("-" * 60)
    print("Power BI Metadata Pipeline - Starting")
    print(f"Time: {start_time.isoformat()}")
    print("-" * 60)

    # Step 1 - Authenticate.
    print(f"Step 1 - Authenticating...")
    # Get the Token.
    token = get_access_token()
    # Create the Client.
    client = PowerBIClient(token)

    # Step 2 - Initalize DB.
    print(f"Step 2 - Initalizing DB...")
    # Initalize the DB.
    storage.init_database()

    # Step 3 - Fetch Workspaces.
    print(f"Step 3 - Fetching Workspaces...")
    # Initialize the List to save the Records.
    all_records = []

    # Get the Workspaces.
    workspaces = client.get_workspaces()
    if not workspaces:
        print("No Workspaces Found!. Please check permissions!")
        return
    
    # Step 4 - Loop through all Workspaces and fetches Metadata for Reports, Datasets.
    for ws in workspaces:
        # Get ID and Name.
        ws_id = ws["id"]
        ws_name = ws["name"]
        
        # Fetch Metadata from the Workspace.
        reports = client.get_reports(ws_id)
        datasets = client.get_datasets(ws_id)

        # Build the Refresh Map.
        refresh_map = {}
        for dataset in datasets:
            refresh_map[dataset["id"]] = client.get_refresh_history(ws_id, dataset["id"])

        # Step 5 - Transform the Metadata in an Analytics-Ready.
        records = transform_reports(reports, datasets, refresh_map, ws_id, ws_name)
        # Adds the records to the whole list.
        all_records.extend(records)

    # Step 6 - Upsert the Records.
    print(f"Step 6 - Upserting {len(all_records)}")
    storage.upsert_records(all_records)

    # Step 7 - Summary.
    time_elapsed = (datetime.now(timezone.utc) - start_time).total_seconds()
    print("-" * 60)
    print("Power BI Metadata Pipeline - Finished")
    print(f"Time: {datetime.now(timezone.utc).isoformat()}")
    print(f"Time Elapsed: {time_elapsed} seconds")
    print(f"Workspaces Processed: {len(workspaces)}")
    print(f"Records Upserted: {len(all_records)}")
    print("-" * 60)

    # Preview Status.
    status_counts = {}
    for r in all_records:
        status = r["status"]
        status_counts[status] = status_counts.get(status, 0) + 1
    for status_name, count in sorted(status_counts.items()):
        print(f"{status_name}: {count}")

    # Preview Stored Data.
    print("\n STORED ASSETS")
    assets = storage.get_all_records()
    for a in assets:
        days = a["days_since_update"]
        print(f"{a["asset_name"]:<25} {a["status"]:<18} {a["refresh_status"]:<12} {days}")



if __name__ == "__main__":
    run_pipeline()


          
