"""
Authentication Module
Handles OAuth2 token acquisition via MSAL
"""

import msal
import config

def get_access_token():
    """
    Requests a bearer token using the client_credentials flow
    Returns bearer token, or an error if auth fails.
    """
    # Creates the Client App.
    app = msal.ConfidentialClientApplication(
        client_id=config.CLIENT_ID,
        client_credential=config.CLIENT_SECRET,
        authority=config.AUTHORITY_URL,)
    
    # Get a cached token first, to avoid unnecesary calls. We look for any token cached by the app, not by user.
    result = app.acquire_token_silent(config.SCOPE, account=None)

    # If we do not get a cached token, then we need a new one.
    if not result:
        print("No suitable token exists in cache. Let's get a new one from Azure AD.")
        result = app.acquire_token_for_client(scopes=config.SCOPE)

    # Finally we check if we really have a token or an error.
    if "access_token" in result:
        return result["access_token"]
    else:
        # If there is an error, we get the error description and do a runtime error.
        error = result.get("error_description")
        raise RuntimeError("Authentication Failed!")



