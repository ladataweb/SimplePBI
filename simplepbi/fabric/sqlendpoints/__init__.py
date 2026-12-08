r'''.
           @@@@@@@@@@
       @@@@..........@@@@
    @@@         .        @@@
  @@.           .         . @@
 @  .     _     .         .   @
@........| |...................@    *********************************************
@      . | |   _____  .        @
@      . | |  |  __ \ .        @    La Data Web
@      . | |__| |  | |.   ***  @
@........|____| |  | |...*   *.@    Copyright © 2025 Ignacio Barrau
@   .       . | |__| |. *     *@
@   .       . |_____/ . *     *@    *********************************************
@   .       .         . *     *@
@   .       .         . *******@
@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
'''

import io
import json
import time
import requests
from simplepbi import utils
import pandas as pd
from simplepbi.fabric.core import LongRunningOperations

class SQLEndpoint():
    """Simple library to use the api and obtain sqlendpoints item from it.
    """

    def __init__(self, token):
        """Create a simplePBI object to request fabric sqlendpoints item API
        Args:
            token: String
                Bearer Token to use the Rest API
        """
        self.token = token

    # Get Connection String
    def get_connection_string(self, workspace_id, sql_endpoint_id, guest_tenant_id=None, private_link_type=None):
        """Returns the SQL connection string of the specified SQL endpoint.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        sql_endpoint_id: str uuid
            The SQL endpoint id. You can take it from Fabric URL
        guest_tenant_id: str uuid
            The guest tenant id when the user tenant differs from the endpoint tenant.
        private_link_type: str
            The private link type. Options: None, Workspace.
        ### Returns
        ----
        Dict:
            A dictionary containing the operation result.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/sqlEndpoints/{}/connectionString".format(workspace_id, sql_endpoint_id)
            params = {}
            if guest_tenant_id != None:
                params["guestTenantId"] = guest_tenant_id
            if private_link_type != None:
                params["privateLinkType"] = private_link_type
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers, params=params)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Get Sql Endpoint Metadata Sync Migration Status
    def get_sql_endpoint_metadata_sync_migration_status(self, workspace_id, sql_endpoint_id):
        """Returns metadata sync architecture and migration status (Preview API).
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        sql_endpoint_id: str uuid
            The SQL endpoint id. You can take it from Fabric URL
        ### Returns
        ----
        Dict:
            A dictionary containing the operation result.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/sqlEndpoints/{}/metadataSyncMigrationStatus".format(workspace_id, sql_endpoint_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # List SQL Endpoints
    def list_sql_endpoints(self, workspace_id, recursive=None, root_folder_id=None, return_pandas=False):
        """Returns all SQL endpoints in the specified workspace, following all result pages.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        recursive: bool
            Lists nested folders when True. The service default is True.
        root_folder_id: str uuid
            The root folder id to filter by. Defaults to the workspace root.
        return_pandas: bool
            If True, returns a pandas DataFrame. Default is False, returns a dictionary.
        ### Returns
        ----
        Dict or pandas.DataFrame:
            All paginated results, optionally as a pandas DataFrame.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/sqlEndpoints".format(workspace_id)
            params = {}
            if recursive != None:
                params["recursive"] = str(recursive).lower()
            if root_folder_id != None:
                params["rootFolderId"] = root_folder_id
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers, params=params)
            res.raise_for_status()
            data = res.json()
            while data.get('continuationToken') != None:
                params["continuationToken"] = data.pop('continuationToken')
                res = requests.get(url, headers=headers, params=params)
                res.raise_for_status()
                page = res.json()
                data['value'].extend(page.get('value', []))
                data['continuationToken'] = page.get('continuationToken')
            data.pop('continuationToken', None)
            data.pop('continuationUri', None)
            if return_pandas:
                return pd.DataFrame(pd.read_json(io.StringIO(json.dumps(data['value']))))
            return data
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Preflight Sql Endpoint Metadata Sync Upgrade
    def preflight_sql_endpoint_metadata_sync_upgrade(self, workspace_id, sql_endpoint_id):
        """Assesses metadata sync upgrade readiness without converting tables (Preview API). Waits for the LRO result.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        sql_endpoint_id: str uuid
            The SQL endpoint id. You can take it from Fabric URL
        ### Returns
        ----
        Dict:
            A dictionary containing the operation result.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/sqlEndpoints/{}/preflightMetadataSyncUpgrade".format(workspace_id, sql_endpoint_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, headers=headers)
            res.raise_for_status()
            if res.status_code == 202:
                op = LongRunningOperations(self.token)
                opid = res.headers["x-ms-operation-id"]
                status = "Running"
                while status in ("NotStarted", "Running"):
                    time.sleep(int(res.headers.get("Retry-After", 2)))
                    status = json.loads(op.get_operation_state(opid))["status"]
                print("Operation completed with status: ", status)
                return json.loads(op.get_operation_result(opid))
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Refresh Sql Endpoint Metadata
    def refresh_sql_endpoint_metadata(self, workspace_id, sql_endpoint_id, recreate_tables=None, tables=None, timeout=None):
        """Refreshes SQL endpoint tables and waits for the long running operation result when needed.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        sql_endpoint_id: str uuid
            The SQL endpoint id. You can take it from Fabric URL
        recreate_tables: bool
            Drops and recreates tables during refresh. Service default is False; scoped to tables if provided.
        tables: list
            Schema/tableNames dictionaries selecting at most 25 tables. Omitted or empty refreshes all tables.
        timeout: dict
            Duration with timeUnit and value. Defaults to 15 minutes; maximum is 24 hours.
        ### Returns
        ----
        Dict:
            A dictionary containing the operation result.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/sqlEndpoints/{}/refreshMetadata".format(workspace_id, sql_endpoint_id)
            body = {}
            if recreate_tables != None:
                body["recreateTables"] = recreate_tables
            if tables != None:
                body["tables"] = tables
            if timeout != None:
                body["timeout"] = timeout
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, data=json.dumps(body), headers=headers)
            res.raise_for_status()
            if res.status_code == 202:
                op = LongRunningOperations(self.token)
                opid = res.headers["x-ms-operation-id"]
                status = "Running"
                while status in ("NotStarted", "Running"):
                    time.sleep(int(res.headers.get("Retry-After", 2)))
                    status = json.loads(op.get_operation_state(opid))["status"]
                print("Operation completed with status: ", status)
                return json.loads(op.get_operation_result(opid))
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Upgrade Sql Endpoint Metadata Sync
    def upgrade_sql_endpoint_metadata_sync(self, workspace_id, sql_endpoint_id):
        """Migrates SQL endpoint tables to metadata sync v2 (Preview API). Waits for the LRO result.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        sql_endpoint_id: str uuid
            The SQL endpoint id. You can take it from Fabric URL
        ### Returns
        ----
        Dict:
            A dictionary containing the operation result.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/sqlEndpoints/{}/upgradeMetadataSync".format(workspace_id, sql_endpoint_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, headers=headers)
            res.raise_for_status()
            if res.status_code == 202:
                op = LongRunningOperations(self.token)
                opid = res.headers["x-ms-operation-id"]
                status = "Running"
                while status in ("NotStarted", "Running"):
                    time.sleep(int(res.headers.get("Retry-After", 2)))
                    status = json.loads(op.get_operation_state(opid))["status"]
                print("Operation completed with status: ", status)
                return json.loads(op.get_operation_result(opid))
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Get SQL Audit Settings
    def get_sql_audit_settings(self, workspace_id, sql_endpoint_id):
        """Returns the SQL audit settings of the specified SQL endpoint.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        sql_endpoint_id: str uuid
            The SQL endpoint id. You can take it from Fabric URL
        ### Returns
        ----
        Dict:
            A dictionary containing the operation result.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/sqlEndpoints/{}/settings/sqlAudit".format(workspace_id, sql_endpoint_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Set Audit Actions And Groups
    def set_audit_actions_and_groups(self, workspace_id, sql_endpoint_id, set_audit_actions_and_groups_request):
        """Replaces SQL endpoint audit actions and groups with the supplied JSON array.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        sql_endpoint_id: str uuid
            The SQL endpoint id. You can take it from Fabric URL
        set_audit_actions_and_groups_request: list
            The audit action and group names. Sent as a top-level JSON array, not an object.
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/sqlEndpoints/{}/settings/sqlAudit/setAuditActionsAndGroups".format(workspace_id, sql_endpoint_id)
            body = set_audit_actions_and_groups_request
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, data=json.dumps(body), headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Update SQL Audit Settings
    def update_sql_audit_settings(self, workspace_id, sql_endpoint_id, state=None, retention_days=None, predicate_expression=None):
        """Updates the SQL audit settings of the specified SQL endpoint.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        sql_endpoint_id: str uuid
            The SQL endpoint id. You can take it from Fabric URL
        state: str
            The SQL audit state. Options: Enabled, Disabled.
        retention_days: int
            Retention days. Zero indicates indefinite retention.
        predicate_expression: str
            Audit predicate without WHERE (maximum 3,000 characters). Omit to keep the current predicate; empty string removes it.
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/sqlEndpoints/{}/settings/sqlAudit".format(workspace_id, sql_endpoint_id)
            body = {}
            if state != None:
                body["state"] = state
            if retention_days != None:
                body["retentionDays"] = retention_days
            if predicate_expression != None:
                body["predicateExpression"] = predicate_expression
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.patch(url, data=json.dumps(body), headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)
