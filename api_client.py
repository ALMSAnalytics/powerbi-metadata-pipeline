"""
PowerBI REST API CLIENT.
Handles all the calls to the PowerBI API.
"""

import requests
import config

class PowerBIClient:
    """
    This is the Client for the PowerBI API.
    """

    def __init__(self, access_token):
        self.base_url = config.BASE_URL
        self.headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }

    def _get(self, endpoint):
        """
        Makes GET Request to the API
        """
        # Builds the Endpoint URL starting from the Base URL.
        url = f"{self.base_url}/{endpoint}"
        print(f"Calling: {url}")

        # Get the Response from the Endpoint.
        response = requests.get(url, headers=self.headers, timeout=30)
        response.raise_for_status()

        # Returns the JSON response.
        return response.json()
    
    def get_workspaces(self):
        """
        Fetches all the Workspaces the App has access
        """
        print("Fetching the Workspaces...")

        # Get the Data.
        data = self._get(f"/groups")
        # Get the Workspaces.
        workspaces = data["value"]

        return workspaces
    
    def get_reports(self, workspace_id):
        """
        Fetches all the Reports the App has access
        """
        print("Fetching the Reports...")

        # Get the Data.
        data = self._get(f"/groups/{workspace_id}/reports")
        # Get the Reports.
        reports = data["value"]

        print(f"Reports Found: {len(reports)}")

        return reports
    
    def get_dashboards(self, workspace_id):
        """
        Fetches all the Dashboards the App has access
        """
        print("Fetching the Dashboards...")

        # Get the Data.
        data = self._get(f"/groups/{workspace_id}/dashboards")
        # Get the Dashboards.
        dashboards = data["value"]

        print(f"Dashboards Found: {len(dashboards)}")

        return dashboards
    
    def get_datasets(self, workspace_id):
        """
        Fetches all the Datasets the App has access
        """
        print("Fetching the Datasets...")

        # Get the Data.
        data = self._get(f"/groups/{workspace_id}/datasets")
        # Get the Datasets.
        datasets = data["value"]

        print(f"Datasets Found: {len(datasets)}")

        return datasets
    
    def get_refresh_history(self, workspace_id, dataset_id):
        """
        Fetches the Refresh History of a Dataset
        """
        print(f"Fetching the Refresh History for Dataset ID: {dataset_id}")

        try:
            # Get the Data.
            data = self._get(f"/groups/{workspace_id}/datasets/{dataset_id}/refreshes")
            refreshes = data["value"]

            print(f"Refreshes Found: {len(refreshes)}")

            return refreshes
        except requests.HTTPError as e:
            if e.response.status_code == 400:
                print("Refresh History not Available for this Dataset!")
                return []
            raise

            
        


