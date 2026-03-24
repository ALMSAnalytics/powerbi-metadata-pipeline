"""
Transform Module: Converts the Power BI API responeses into an analytics-ready schema
"""

from datetime import datetime, timezone

def _parse_datetime(value):
    """
    Parses the Datetime Strings ISO8601 from the API.
    """
    if not value:
        return None
    try:
        clean_value = value.replace("Z", "+00:00")
        return datetime.fromisoformat(clean_value)
    except (ValueError, TypeError):
        return None
    
def transform_reports(reports, datasets, refresh_map, workspace_id, workspace_name):
    """
    Combines data from reports, datasets and refresh_history in a single record per asset
    """

    # Get the Current Time.
    now = datetime.now(timezone.utc)

    # Put the THRESHOLD DAYS for a STALE.
    STALE_THRESHOLD_DAYS = 30

    # Build a lookup dict for the Datasets.
    dataset_lookup = {ds["id"]: ds for ds in datasets}

    records = []

    for report in reports:
        # Get the Dataset ID.
        dataset_id = report.get("datasetId")
        dataset = dataset_lookup.get(dataset_id, {})

        # Get refresh info for this dataset.
        refreshes = refresh_map.get(dataset_id, [])

        # Extract the Last Refresh, the most recent in the refreshes list.
        if refreshes:
            # Get the Last Refresh.
            last_refresh_object = refreshes[0]
            # Get the Last Refresh Time.
            # If endTime does not exist or None, it takes the startTime.
            # This could be useful if the refresh is happening at the moment, and not yet finished.
            last_refresh = last_refresh_object.get("endTime") or last_refresh_object.get("startTime")
            # Get the Refresh Status.
            refresh_status = last_refresh_object.get("status", "unknown").lower()
        else:
            # There is no refresh at all.
            last_refresh = None
            refresh_status = "none"

        # Parse Dates.
        created_at = _parse_datetime(dataset.get("createdDate"))
        last_updated = created_at

        # Calculate Days since Last Update.
        days_since_update = None
        if last_updated:
            days_since_update = (now - last_updated).days

        # Derive the Refresh Status.
        if refresh_status == "failed":
            status = "failed"
        elif days_since_update is not None and days_since_update > STALE_THRESHOLD_DAYS:
            status = "stale"
        else:
            status = "active"

        # Finally, build the Record.
        record = {
            "asset_id": report["id"],
            "asset_name": report.get("name", "Unnamed"),
            "asset_type": "report",
            "workspace_id": workspace_id,
            "workspace_name": workspace_name,
            "dataset_id": dataset_id,
            "dataset_name": dataset.get("name", "Unnamed"),
            "owner": dataset.get("configuredBy", "unknown"),
            "created_at": created_at.isoformat() if created_at else None,
            "last_updated": last_updated.isoformat() if last_updated else None,
            "last_refresh": last_refresh,
            "refresh_status": refresh_status,
            "days_since_update": days_since_update,
            "status": status,
            "last_synced_at": now.isoformat(),
        }

        # Adds to the list of records.
        records.append(record)

    return records