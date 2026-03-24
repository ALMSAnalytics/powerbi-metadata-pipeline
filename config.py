"""
Configuration Module
Loads the credentials from the .env file
"""

import os
from dotenv import load_dotenv

# Load the environment variables from the .env file
load_dotenv()

# Get the Client ID, Tenant ID and Client Secret.
CLIENT_ID = os.getenv("CLIENT_ID")
TENANT_ID = os.getenv("TENANT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")

# Now the Settings for the PowerBI API.
# Authentication Service for Microsoft.
AUTHORITY_URL = f"https://login.microsoftonline.com/{TENANT_ID}"
# Permissions in the App - Default permissions already set in Azure.
SCOPE = ["https://analysis.windows.net/powerbi/api/.default"]
# Root for API Endpoints.
BASE_URL = "https://api.powerbi.com/v1.0/myorg"