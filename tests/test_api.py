from auth import get_access_token
from api_client import PowerBIClient
from transform import transform_reports
import json

# 01. Get Access Token and Power BI Client Instance.
token = get_access_token()
client = PowerBIClient(token)

# 02. Get the Workspaces.
workspaces = client.get_workspaces()

# Visualize WS.
for ws in workspaces:
    print(f"Workspace: {ws["name"]} - ID: {ws["id"]}")

    # Get the Reports in the Workspace.
    reports = client.get_reports(ws["id"])
    # Get the Structure of the Reports.
    print("REPORT STRUCTURE:")
    print(json.dumps(reports, indent=2))
    # Get the Dashboards in the Workspace.
    dashboards = client.get_dashboards(ws["id"])
    # Get the Datasets in the Workspace.
    datasets = client.get_datasets(ws["id"])
    # Get the Structure of the Datasets.
    print("DATASETS STRUCTURE:")
    print(json.dumps(datasets, indent=2))

    # Visualize Reports

    for report in reports:
        print(f"Report: {report["name"]}")

    for dashboard in dashboards:
        print(f"Dashboard: {dashboard["name"]}")

    for dataset in datasets:
        print(f"Dataset: {dataset["name"]}")

        # Test the Refresh History.
        refresh_history = client.get_refresh_history(ws["id"], dataset["id"])
        print("REFRESH HISTORY:")
        #print(json.dumps(refresh_history, indent=2))

    # Build the Refresh Map.
    refresh_map = {}
    for dataset in datasets:
        refresh_map[dataset["id"]] = client.get_refresh_history(ws["id"], dataset["id"])

    # Transform the Data.
    records = transform_reports(reports, datasets, refresh_map, ws["id"], ws["name"])

    # Print the Results.
    print(f"TRANSFORMED RECORDS for {ws["name"]}")
    for r in records:
        print(f"\n {r["asset_name"]}")
        print(f"Status: {r["status"]}")
        print(f"Owner: {r["owner"]}")
        print(f"Refresh Status: {r["refresh_status"]}")
        print(f"Days Since Last Update: {r["days_since_update"]}")
        print(f"Last Refresh: {r["last_refresh"]}")