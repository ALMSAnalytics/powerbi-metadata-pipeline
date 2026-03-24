# PowerBI Metadata Pipeline

## How to Run
- pip install -r requirements.txt
- Copy the .env.example to .env
- Edit the .env with your credentials
- Execute the "python main.py"

## Part 1 - Architecture

### Pipeline Overview
- **Scheduling**: This pipeline is designed to be executed as a cron job or with some orchestrator like Apache Airflow. A simple execution would refresh the metadata every morning before the whole team starts working.
- **Credentials Management**: Secrets (tenant_id, client_id, client_secret) are stored in a .env file excluded from the version control with the gitignore file. In a production environment, these would be stored in Azure and inserted as environment variables at runtime.
- **Retry and failure handling**: This pipeline processes each workspace independently. If one workspace fails, the rest should continue. The HTTP calls use a 30 seconds timeout.
- **Storage Design**: The storage is done with SQLite. It was chosen because of its simplicity and independent deployment. The schema has a single table called "bi_assets" with the PRIMARY KEY being on "asset_id". In production, this would be managed by dbt.
- **Data Transformation**: The API responses from the three endpoints (reports, datasets, refreshes) are cross-referenced using the "datasetId" as the join key and transformed into a consistent schema with the derived fields "status" or "days_since_update". In a production warehouse, this would be in dbt layers: staging and mart.
- **Avoid Duplicates (Idempotency)**: The pipeline uses "INSERT OR REPLACE" to store the data in the SQLite database with the "asset_id" as the PRIMARY KEY. In a re-run it makes sure to produce the same result without any duplicates. Also we have a "last_synced_at" to verify the last time that it was synced.

### Monitoring and Alerting
- **Stale Dashboards**: A daily query would check if the dashboards are stale. There is a threshold variable (STALE_THRESHOLD_DAYS=30) for the days since last update. With this trigger an e-mail or notification could be sent to the team for further checking.
- **Failed Data Refreshes**: We have a refresh_status="failed" where we can check if the refresh failed or not. And like with the stale dashboards, we could trigger the send of an e-mail or notification to the data team for further checking. In the example, there are a couple of datasets where there is a failed refresh.
- **Drops or Anomalies in the Usage**: We have the variable "days_since_update" where we can track the frequency of updates in the datasets. A sudden change in the update frequency (for example a report that has been updated daily, has not been updated in a week) should trigger a further check for the data team.

### Design Decision
- **Storage Choice: SQLite over Excel/CSV**: I chose SQLite because of its simplicity and independent deployment. It provides schema enforcement through column types and constraints, upserts via "INSERT OR REPLACE" to avoid duplicates and fast indexing. With CSV or JSON this is not possible. But in a production environment SQLite does not handle well concurrent writes well. This would be a problem with multiples pipelines writing at the same time. For a production environment, we would need a cloud warehouse like Snowflake, where dbt makes the transformations.

## Part 2 - Data Governance
- **How would you ensure that business metrics are consistently defined across dashboards?**: First, I would define a data dictionary, where we could establish the business metrics definitions, in this way all the engineers would stick to this master definitions. Also we could use shared datasets, as a single source of truth. Not all the users would have their own dataset, they would share this master dataset. At the end, we could do periodic comparisons between the master data dictionary and what we are using.

- **How would you detect if a dashboard is using incorrect or outdated data sources?**: We must monitor the "refresh_status" variable where we can check if a dashboard is stale or if the refresh failed. Also the variable "days_since_update" where we can check how many days since last update, and in this way we should know if we have outdated data sources. As an extra effort, PowerBI offers lineage tracking where we can trace the full path from source to dataset to report. If some source tables are not more up to date, this tracking report should show us the affected reports.

- **If two teams define the same metric differently (e.g. "Active Users"), how would you resolve this?**: I would go with the master data dictionary mentioned before. The business metrics should be the same for all the different teams, establishing the standard definitions that all the teams should stick to. But if both metrics could be valid, only that for different contexts, then they would need to define a new metric, so there is no ambiguity between both teams, and document it in the master data dictionary.

## Part 3 - Dashboard Design Thinking
- **What 5–8 metrics or charts would you include to monitor the health and usage of dashboards across the company?**:
    1. Total Dashboards per Status: KPI cards to summarize the Dashboards per Status (active/stale/failed). This would give us an immediate overview of overall BI health.
    2. List with the Refresh Failed: Table to list the Dashboards with Refresh Failed status in the filter. If there are some broken, you should immediate looking to fix them.
    3. List with the Stale Dashboards: Table to list the Dashboards with Stale Status in the filter. In this way we could identify the abandoned reports.
    4. Top Owners Count: Bar chart with the Counts of Dashboards per Owner. Identifies key person risk.
    5. List with the updated Dashboards of the last week: Table to list the Dashboards updated in the last week. Helps to verify that the dashboards are being actively used.
    6. Datasets per Workspace: With a bar chart we can show how many reports are in each workspace. Identify concentration risk.

## Output Example
```
------------------------------------------------------------
Power BI Metadata Pipeline - Starting
Time: 2026-03-24T09:09:18.641742+00:00
------------------------------------------------------------
Step 1 - Authenticating...
No suitable token exists in cache. Let's get a new one from Azure AD.
Step 2 - Initalizing DB...
Database Initialized!
Step 3 - Fetching Workspaces...
Fetching the Workspaces...
Calling: https://api.powerbi.com/v1.0/myorg//groups
Fetching the Reports...
Calling: https://api.powerbi.com/v1.0/myorg//groups/bb79475c-f72c-4863-875f-fc40cc48cadc/reports
Reports Found: 4
Fetching the Datasets...
Calling: https://api.powerbi.com/v1.0/myorg//groups/bb79475c-f72c-4863-875f-fc40cc48cadc/datasets
Datasets Found: 4
Fetching the Refresh History for Dataset ID: 6bc6adea-2cfc-4953-bd3c-efa505996dad
Calling: https://api.powerbi.com/v1.0/myorg//groups/bb79475c-f72c-4863-875f-fc40cc48cadc/datasets/6bc6adea-2cfc-4953-bd3c-efa505996dad/refreshes
Refreshes Found: 0
Fetching the Refresh History for Dataset ID: b81cfc9e-0ca5-4999-b391-d0f53adf9fad
Calling: https://api.powerbi.com/v1.0/myorg//groups/bb79475c-f72c-4863-875f-fc40cc48cadc/datasets/b81cfc9e-0ca5-4999-b391-d0f53adf9fad/refreshes
Refreshes Found: 1
Fetching the Refresh History for Dataset ID: 1fe486d8-17f3-465a-958b-5e72d9962646
Calling: https://api.powerbi.com/v1.0/myorg//groups/bb79475c-f72c-4863-875f-fc40cc48cadc/datasets/1fe486d8-17f3-465a-958b-5e72d9962646/refreshes
Refreshes Found: 0
Fetching the Refresh History for Dataset ID: 4d963e73-dba8-4a68-ab0e-3627c105c4f7
Calling: https://api.powerbi.com/v1.0/myorg//groups/bb79475c-f72c-4863-875f-fc40cc48cadc/datasets/4d963e73-dba8-4a68-ab0e-3627c105c4f7/refreshes
Refreshes Found: 1
Step 6 - Upserting 4
4 Records Upserted!
------------------------------------------------------------
Power BI Metadata Pipeline - Finished
Time: 2026-03-24T09:09:24.895331+00:00
Time Elapsed: 6.252967 seconds
Workspaces Processed: 1
Records Upserted: 4
------------------------------------------------------------
active: 2
failed: 2

 STORED ASSETS
PEP                       failed             failed       2
global_financials         active             none         2
immo                      active             none         2
sales_example1            failed             failed       2
```
