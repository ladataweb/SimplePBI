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
import os
import json
import time
import base64
import requests
from simplepbi import utils
import pandas as pd
from simplepbi.fabric.core import LongRunningOperations

class Lakehouse():
    """Simple library to use the api and obtain lakehouses item from it.
    """

    def __init__(self, token):
        """Create a simplePBI object to request fabric lakehouses item API
        Args:
            token: String
                Bearer Token to use the Rest API
        """
        self.token = token

    # Create Refresh Materialized Lake Views Schedule
    def create_refresh_materialized_lake_views_schedule(self, workspace_id, lakehouse_id, configuration, enabled, execution_data=None):
        """Creates a refresh materialized lake views schedule.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        lakehouse_id: str uuid
            The lakehouse id. You can take it from Fabric URL
        configuration: dict
            The Cron, Daily, Weekly or Monthly schedule configuration, including its time zone and start and end times.
        enabled: bool
            Whether the schedule is enabled.
        execution_data: dict
            Refresh settings containing the mlvExecutionDefinitionId.
        ### Returns
        ----
        Response object from requests library. 201 Created.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/lakehouses/{}/jobs/refreshMaterializedLakeViews/schedules".format(workspace_id, lakehouse_id)
            body = {
                "configuration": configuration,
                "enabled": enabled
            }
            if execution_data != None:
                body["executionData"] = execution_data
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, data=json.dumps(body), headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Update Refresh Materialized Lake Views Schedule
    def update_refresh_materialized_lake_views_schedule(self, workspace_id, lakehouse_id, schedule_id, configuration, enabled, execution_data=None):
        """Updates a refresh materialized lake views schedule.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        lakehouse_id: str uuid
            The lakehouse id. You can take it from Fabric URL
        schedule_id: str uuid
            The schedule id returned when creating the schedule.
        configuration: dict
            The Cron, Daily, Weekly or Monthly schedule configuration, including its time zone and start and end times.
        enabled: bool
            Whether the schedule is enabled.
        execution_data: dict
            Refresh settings containing the mlvExecutionDefinitionId.
        ### Returns
        ----
        Response object from requests library. 200 OK.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/lakehouses/{}/jobs/refreshMaterializedLakeViews/schedules/{}".format(workspace_id, lakehouse_id, schedule_id)
            body = {
                "configuration": configuration,
                "enabled": enabled
            }
            if execution_data != None:
                body["executionData"] = execution_data
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.patch(url, data=json.dumps(body), headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Delete Refresh Materialized Lake Views Schedule
    def delete_refresh_materialized_lake_views_schedule(self, workspace_id, lakehouse_id, schedule_id):
        """Deletes a refresh materialized lake views schedule.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        lakehouse_id: str uuid
            The lakehouse id. You can take it from Fabric URL
        schedule_id: str uuid
            The schedule id returned when creating the schedule.
        ### Returns
        ----
        Response object from requests library. 200 OK.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/lakehouses/{}/jobs/refreshMaterializedLakeViews/schedules/{}".format(workspace_id, lakehouse_id, schedule_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.delete(url, headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Run On Demand Refresh Materialized Lake Views
    def run_on_demand_refresh_materialized_lake_views(self, workspace_id, lakehouse_id):
        """Runs an on-demand refresh materialized lake views job.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        lakehouse_id: str uuid
            The lakehouse id. You can take it from Fabric URL
        ### Returns
        ----
        Response object from requests library. 202 Accepted; Location identifies the job instance.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/lakehouses/{}/jobs/refreshMaterializedLakeViews/instances".format(workspace_id, lakehouse_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, headers=headers)
            res.raise_for_status()
            if res.status_code == 202:
                print("Request accepted, job execution in progress. Location: ", res.headers.get('Location'))
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Run On Demand Table Maintenance
    def run_on_demand_table_maintenance(self, workspace_id, lakehouse_id, execution_data):
        """Runs on-demand table maintenance (Preview/beta API).
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        lakehouse_id: str uuid
            The lakehouse id. You can take it from Fabric URL
        execution_data: dict
            Table maintenance settings with tableName and optional schemaName, optimizeSettings,
            vacuumSettings and purgeDeletionVectors.
        ### Returns
        ----
        Response object from requests library. 202 Accepted; Location identifies the job instance.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/lakehouses/{}/jobs/tableMaintenance/instances".format(workspace_id, lakehouse_id)
            body = {
                "executionData": execution_data
            }
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, data=json.dumps(body), headers=headers)
            res.raise_for_status()
            if res.status_code == 202:
                print("Request accepted, job execution in progress. Location: ", res.headers.get('Location'))
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Create Lakehouse
    def create_lakehouse(self, workspace_id, displayName, description=None, creation_payload=None, definition=None, folder_id=None, sensitivity_label_settings=None):
        """Creates a lakehouse in the specified workspace.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        displayName: str
            The display name. It must follow the item naming rules.
        description: str
            The description. Lakehouse item descriptions have a maximum length of 256 characters.
        creation_payload: dict
            Creation settings. Set enableSchemas to True to create a schema enabled lakehouse.
        definition: dict
            The lakehouse definition with format and parts. Use build_lakehouse_parts to build its parts.
        folder_id: str uuid
            The destination folder id. If omitted, the lakehouse is created in the workspace root.
        sensitivity_label_settings: dict
            Sensitivity label settings, including labelId and sensitivityLabelApplyStrategy.
        ### Returns
        ----
        Response object from requests library. 201 Created or 202 Accepted.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/lakehouses".format(workspace_id)
            body = {
                "displayName": displayName
            }
            if description != None:
                body["description"] = description
            if creation_payload != None:
                body["creationPayload"] = creation_payload
            if definition != None:
                body["definition"] = definition
            if folder_id != None:
                body["folderId"] = folder_id
            if sensitivity_label_settings != None:
                body["sensitivityLabelSettings"] = sensitivity_label_settings
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, data=json.dumps(body), headers=headers)
            res.raise_for_status()
            if res.status_code == 202:
                print("Request accepted, operation in progress. Operation id: ", res.headers.get('x-ms-operation-id'))
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Delete Lakehouse
    def delete_lakehouse(self, workspace_id, lakehouse_id, hard_delete=None):
        """Deletes the specified lakehouse.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        lakehouse_id: str uuid
            The lakehouse id. You can take it from Fabric URL
        hard_delete: bool
            If True, permanently deletes the lakehouse. If omitted or False, uses supported soft deletion.
        ### Returns
        ----
        Response object from requests library. 200 OK.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/lakehouses/{}".format(workspace_id, lakehouse_id)
            params = {}
            if hard_delete != None:
                params["hardDelete"] = str(hard_delete).lower()
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.delete(url, headers=headers, params=params)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Get Lakehouse
    def get_lakehouse(self, workspace_id, lakehouse_id):
        """Returns properties of the specified lakehouse.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        lakehouse_id: str uuid
            The lakehouse id. You can take it from Fabric URL
        ### Returns
        ----
        Dict:
            A dictionary containing the operation result.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/lakehouses/{}".format(workspace_id, lakehouse_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Get Lakehouse Definition
    def get_lakehouse_definition(self, workspace_id, lakehouse_id, format=None):
        """Returns the public lakehouse definition, waiting for long running completion when needed.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        lakehouse_id: str uuid
            The lakehouse id. You can take it from Fabric URL
        format: str
            The definition format. LakehouseDefinitionV1 is the default and only supported format.
        ### Returns
        ----
        Dict:
            The operation result, waiting for long running completion when needed.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/lakehouses/{}/getDefinition".format(workspace_id, lakehouse_id)
            params = {}
            if format != None:
                params["format"] = format
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, headers=headers, params=params)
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

    # List Lakehouses
    def list_lakehouses(self, workspace_id, recursive=None, root_folder_id=None, return_pandas=False):
        """Lists all lakehouses in the workspace, getting all paginated results.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        recursive: bool
            If True, includes nested folders. Fabric defaults to True.
        root_folder_id: str uuid
            The root folder used to filter items. Defaults to the workspace root.
        return_pandas: bool
            If True, returns a pandas DataFrame. Default is False, returns a dictionary.
        ### Returns
        ----
        Dict or pandas DataFrame:
            All paginated results, as a dictionary or DataFrame.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/lakehouses".format(workspace_id)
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

    # Update Lakehouse
    def update_lakehouse(self, workspace_id, lakehouse_id, displayName=None, description=None):
        """Updates the properties of the specified lakehouse.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        lakehouse_id: str uuid
            The lakehouse id. You can take it from Fabric URL
        displayName: str
            The display name. It must follow the item naming rules.
        description: str
            The description. Lakehouse item descriptions have a maximum length of 256 characters.
        ### Returns
        ----
        Response object from requests library. 200 OK.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/lakehouses/{}".format(workspace_id, lakehouse_id)
            body = {
            }
            if displayName != None:
                body["displayName"] = displayName
            if description != None:
                body["description"] = description
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.patch(url, data=json.dumps(body), headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Update Lakehouse Definition
    def update_lakehouse_definition(self, workspace_id, lakehouse_id, parts, format="LakehouseDefinitionV1", update_metadata=None):
        """Overrides the definition of the specified lakehouse.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        lakehouse_id: str uuid
            The lakehouse id. You can take it from Fabric URL
        parts: list
            The lakehouse definition parts. Use build_lakehouse_parts to build them from local files.
        format: str
            The definition format. LakehouseDefinitionV1 is the default and only supported format.
        update_metadata: bool
            If True and .platform is supplied, updates the item metadata from that part.
        ### Returns
        ----
        Response object from requests library. 200 OK or 202 Accepted.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/lakehouses/{}/updateDefinition".format(workspace_id, lakehouse_id)
            params = {}
            if update_metadata != None:
                params["updateMetadata"] = str(update_metadata).lower()
            body = {"definition": {"parts": parts}}
            if format != None:
                body["definition"]["format"] = format
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, data=json.dumps(body), headers=headers, params=params)
            res.raise_for_status()
            if res.status_code == 202:
                print("Request accepted, operation in progress. Operation id: ", res.headers.get('x-ms-operation-id'))
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Get Livy Session
    def get_livy_session(self, workspace_id, lakehouse_id, livy_id):
        """Returns properties of the specified Livy session.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        lakehouse_id: str uuid
            The lakehouse id. You can take it from Fabric URL
        livy_id: str
            The Livy session identifier.
        ### Returns
        ----
        Dict:
            A dictionary containing the operation result.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/lakehouses/{}/livySessions/{}".format(workspace_id, lakehouse_id, livy_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # List Livy Sessions
    def list_livy_sessions(self, workspace_id, lakehouse_id, return_pandas=False):
        """Lists all Livy sessions, getting all paginated results.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        lakehouse_id: str uuid
            The lakehouse id. You can take it from Fabric URL
        return_pandas: bool
            If True, returns a pandas DataFrame. Default is False, returns a dictionary.
        ### Returns
        ----
        Dict or pandas DataFrame:
            All paginated results, as a dictionary or DataFrame.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/lakehouses/{}/livySessions".format(workspace_id, lakehouse_id)
            params = {}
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

    # List Livy Sessions (beta)
    def list_livy_sessions_preview(self, workspace_id, lakehouse_id, submitted_date_time=None, end_date_time=None, submitter_id=None, state=None, return_pandas=False):
        """Lists all filtered Livy sessions (Preview/beta API), getting all paginated results.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        lakehouse_id: str uuid
            The lakehouse id. You can take it from Fabric URL
        submitted_date_time: str
            Filter by submission date and time in UTC, using YYYY-MM-DDTHH:mm:ssZ.
        end_date_time: str
            Filter by end date and time in UTC, using YYYY-MM-DDTHH:mm:ssZ.
        submitter_id: str uuid
            Filter by the id of the user who submitted the session.
        state: str
            Session state filter: NotStarted, InProgress, Cancelled, Failed, Succeeded or Unknown.
        return_pandas: bool
            If True, returns a pandas DataFrame. Default is False, returns a dictionary.
        ### Returns
        ----
        Dict or pandas DataFrame:
            All paginated results, as a dictionary or DataFrame.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/lakehouses/{}/livySessions".format(workspace_id, lakehouse_id)
            params = {}
            params["beta"] = "true"
            if submitted_date_time != None:
                params["submittedDateTime"] = submitted_date_time
            if end_date_time != None:
                params["endDateTime"] = end_date_time
            if submitter_id != None:
                params["submitter.Id"] = submitter_id
            if state != None:
                params["state"] = state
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

    # Create Mlv Execution Definition
    def create_mlv_execution_definition(self, workspace_id, lakehouse_id, displayName, current_lakehouse_execution_context, description=None, extended_lineage_execution_context=None, settings=None):
        """Creates a materialized lake views execution definition.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        lakehouse_id: str uuid
            The lakehouse id. You can take it from Fabric URL
        displayName: str
            The display name. It must follow the item naming rules.
        current_lakehouse_execution_context: dict
            The current lakehouse context with mode All or Selected and selectedMlvs when Selected.
        description: str
            The description. Lakehouse item descriptions have a maximum length of 256 characters.
        extended_lineage_execution_context: dict
            The extended lineage context with mode All or Selected and selectedLakehouses when Selected.
        settings: dict
            Execution settings with a Spark environment reference and refreshMode Optimal (default) or Full.
        ### Returns
        ----
        Response object from requests library. 201 Created.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/lakehouses/{}/mlvexecutiondefinitions".format(workspace_id, lakehouse_id)
            body = {
                "displayName": displayName,
                "currentLakehouseExecutionContext": current_lakehouse_execution_context
            }
            if description != None:
                body["description"] = description
            if extended_lineage_execution_context != None:
                body["extendedLineageExecutionContext"] = extended_lineage_execution_context
            if settings != None:
                body["settings"] = settings
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, data=json.dumps(body), headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Delete Mlv Execution Definition
    def delete_mlv_execution_definition(self, workspace_id, lakehouse_id, mlv_execution_definition_id):
        """Deletes the specified materialized lake views execution definition.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        lakehouse_id: str uuid
            The lakehouse id. You can take it from Fabric URL
        mlv_execution_definition_id: str uuid
            The materialized lake views execution definition id.
        ### Returns
        ----
        Response object from requests library. 200 OK.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/lakehouses/{}/mlvexecutiondefinitions/{}".format(workspace_id, lakehouse_id, mlv_execution_definition_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.delete(url, headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Get Mlv Execution Definition
    def get_mlv_execution_definition(self, workspace_id, lakehouse_id, mlv_execution_definition_id):
        """Gets the specified materialized lake views execution definition.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        lakehouse_id: str uuid
            The lakehouse id. You can take it from Fabric URL
        mlv_execution_definition_id: str uuid
            The materialized lake views execution definition id.
        ### Returns
        ----
        Dict:
            A dictionary containing the operation result.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/lakehouses/{}/mlvexecutiondefinitions/{}".format(workspace_id, lakehouse_id, mlv_execution_definition_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Update Mlv Execution Definition
    def update_mlv_execution_definition(self, workspace_id, lakehouse_id, mlv_execution_definition_id, displayName=None, description=None, current_lakehouse_execution_context=None, extended_lineage_execution_context=None, settings=None):
        """Updates the specified materialized lake views execution definition.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        lakehouse_id: str uuid
            The lakehouse id. You can take it from Fabric URL
        mlv_execution_definition_id: str uuid
            The materialized lake views execution definition id.
        displayName: str
            The display name. It must follow the item naming rules.
        description: str
            The description. Lakehouse item descriptions have a maximum length of 256 characters.
        current_lakehouse_execution_context: dict
            The current lakehouse context with mode All or Selected and selectedMlvs when Selected.
        extended_lineage_execution_context: dict
            The extended lineage context with mode All or Selected and selectedLakehouses when Selected.
        settings: dict
            Execution settings with a Spark environment reference and refreshMode Optimal (default) or Full.
        ### Returns
        ----
        Response object from requests library. 200 OK.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/lakehouses/{}/mlvexecutiondefinitions/{}".format(workspace_id, lakehouse_id, mlv_execution_definition_id)
            body = {
            }
            if displayName != None:
                body["displayName"] = displayName
            if description != None:
                body["description"] = description
            if current_lakehouse_execution_context != None:
                body["currentLakehouseExecutionContext"] = current_lakehouse_execution_context
            if extended_lineage_execution_context != None:
                body["extendedLineageExecutionContext"] = extended_lineage_execution_context
            if settings != None:
                body["settings"] = settings
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.patch(url, data=json.dumps(body), headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # List Mlv Execution Definitions
    def list_mlv_execution_definitions(self, workspace_id, lakehouse_id, return_pandas=False):
        """Lists all materialized lake views execution definitions, getting all paginated results.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        lakehouse_id: str uuid
            The lakehouse id. You can take it from Fabric URL
        return_pandas: bool
            If True, returns a pandas DataFrame. Default is False, returns a dictionary.
        ### Returns
        ----
        Dict or pandas DataFrame:
            All paginated results, as a dictionary or DataFrame.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/lakehouses/{}/mlvexecutiondefinitions".format(workspace_id, lakehouse_id)
            params = {}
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

    # List (beta)
    def list_semantic_views(self, workspace_id, lakehouse_id, max_results=None, return_pandas=False):
        """Lists all authored semantic views (Preview/beta API), getting all paginated results.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        lakehouse_id: str uuid
            The lakehouse id. You can take it from Fabric URL
        max_results: int
            The maximum number of results per page, from 1 to 100.
        return_pandas: bool
            If True, returns a pandas DataFrame. Default is False, returns a dictionary.
        ### Returns
        ----
        Dict or pandas DataFrame:
            All paginated results, as a dictionary or DataFrame.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/lakehouses/{}/semanticViews".format(workspace_id, lakehouse_id)
            params = {}
            params["beta"] = "true"
            if max_results != None:
                params["maxResults"] = max_results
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

    # Publish (beta)
    def publish_semantic_view(self, workspace_id, lakehouse_id, semantic_view_name):
        """Publishes an authored semantic view (Preview/beta API), waiting for long running completion when needed.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        lakehouse_id: str uuid
            The lakehouse id. You can take it from Fabric URL
        semantic_view_name: str
            The name of the authored semantic view to publish.
        ### Returns
        ----
        Dict:
            The operation result, waiting for long running completion when needed.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/lakehouses/{}/semanticViews/{}/publish".format(workspace_id, lakehouse_id, semantic_view_name)
            params = {}
            params["beta"] = "true"
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, headers=headers, params=params)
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

    # List Tables
    def list_lakehouse_tables(self, workspace_id, lakehouse_id, max_results=None, return_pandas=False):
        """Lists all lakehouse tables (Preview/beta API), getting all paginated results.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        lakehouse_id: str uuid
            The lakehouse id. You can take it from Fabric URL
        max_results: int
            The maximum number of results per page, from 1 to 100.
        return_pandas: bool
            If True, returns a pandas DataFrame. Default is False, returns a dictionary.
        ### Returns
        ----
        Dict or pandas DataFrame:
            All paginated results, as a dictionary or DataFrame.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/lakehouses/{}/tables".format(workspace_id, lakehouse_id)
            params = {}
            if max_results != None:
                params["maxResults"] = max_results
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers, params=params)
            res.raise_for_status()
            data = res.json()
            while data.get('continuationToken') != None:
                params["continuationToken"] = data.pop('continuationToken')
                res = requests.get(url, headers=headers, params=params)
                res.raise_for_status()
                page = res.json()
                data['data'].extend(page.get('data', []))
                data['continuationToken'] = page.get('continuationToken')
            data.pop('continuationToken', None)
            data.pop('continuationUri', None)
            if return_pandas:
                return pd.DataFrame(pd.read_json(io.StringIO(json.dumps(data['data']))))
            return data
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Load Schema Table (beta)
    def load_schema_table(self, workspace_id, lakehouse_id, schema_name, table_name, relative_path, path_type, file_extension=None, format_options=None, mode=None, recursive=None):
        """Starts a table load operation (Preview/beta API).
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        lakehouse_id: str uuid
            The lakehouse id. You can take it from Fabric URL
        schema_name: str
            The schema name in a schema enabled lakehouse, up to 128 alphanumeric or underscore characters.
        table_name: str
            The table name, up to 256 alphanumeric or underscore characters, not entirely numeric.
        relative_path: str
            The data file or folder path relative to the lakehouse root, beginning with Files.
        path_type: str
            The source path type: File or Folder.
        file_extension: str
            The data file extension, up to 16 alphanumeric, underscore or hyphen characters.
        format_options: dict
            File format options: format Csv with header and delimiter, or format Parquet.
        mode: str
            The load mode: Overwrite or Append.
        recursive: bool
            Whether to search data files recursively when loading from a folder.
        ### Returns
        ----
        Response object from requests library. 202 Accepted; operation is in progress.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/lakehouses/{}/schemas/{}/tables/{}/load".format(workspace_id, lakehouse_id, schema_name, table_name)
            params = {}
            params["beta"] = "true"
            body = {
                "relativePath": relative_path,
                "pathType": path_type
            }
            if file_extension != None:
                body["fileExtension"] = file_extension
            if format_options != None:
                body["formatOptions"] = format_options
            if mode != None:
                body["mode"] = mode
            if recursive != None:
                body["recursive"] = recursive
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, data=json.dumps(body), headers=headers, params=params)
            res.raise_for_status()
            if res.status_code == 202:
                print("Request accepted, operation in progress. Operation id: ", res.headers.get('x-ms-operation-id'))
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Load Table
    def load_table(self, workspace_id, lakehouse_id, table_name, relative_path, path_type, file_extension=None, format_options=None, mode=None, recursive=None):
        """Starts a table load operation (Preview/beta API).
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        lakehouse_id: str uuid
            The lakehouse id. You can take it from Fabric URL
        table_name: str
            The table name, up to 256 alphanumeric or underscore characters, not entirely numeric.
        relative_path: str
            The data file or folder path relative to the lakehouse root, beginning with Files.
        path_type: str
            The source path type: File or Folder.
        file_extension: str
            The data file extension, up to 16 alphanumeric, underscore or hyphen characters.
        format_options: dict
            File format options: format Csv with header and delimiter, or format Parquet.
        mode: str
            The load mode: Overwrite or Append.
        recursive: bool
            Whether to search data files recursively when loading from a folder.
        ### Returns
        ----
        Response object from requests library. 202 Accepted; operation is in progress.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/lakehouses/{}/tables/{}/load".format(workspace_id, lakehouse_id, table_name)
            body = {
                "relativePath": relative_path,
                "pathType": path_type
            }
            if file_extension != None:
                body["fileExtension"] = file_extension
            if format_options != None:
                body["formatOptions"] = format_options
            if mode != None:
                body["mode"] = mode
            if recursive != None:
                body["recursive"] = recursive
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, data=json.dumps(body), headers=headers)
            res.raise_for_status()
            if res.status_code == 202:
                print("Request accepted, operation in progress. Operation id: ", res.headers.get('x-ms-operation-id'))
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Build Lakehouse Definition Parts
    def build_lakehouse_parts(self, item_path, format="LakehouseDefinitionV1"):
        """Builds the lakehouse definition parts from a local folder.
        ### Parameters
        ----
        item_path: str
            Path to the local lakehouse folder.
        format: str
            The definition format. Only LakehouseDefinitionV1 is supported (default).
            Includes root lakehouse.metadata.json, shortcuts.metadata.json, data-access-roles.json,
            alm.settings.json and .platform. Git, editor and build folders are skipped.
        ### Returns
        ----
        List:
            Parts with path, Base64 payload and payloadType for update_lakehouse_definition.
        """
        if format != "LakehouseDefinitionV1":
            raise ValueError("format must be 'LakehouseDefinitionV1'")
        if not os.path.isdir(item_path):
            raise NotADirectoryError("Lakehouse definition folder not found: {}".format(item_path))
        parts = []
        for root, dirs, files in os.walk(item_path):
            dirs[:] = sorted(d for d in dirs if d.lower() not in (".git", ".github", ".vs", ".vscode", ".pbi", "bin", "obj"))
            for name in sorted(files):
                full_path = os.path.join(root, name)
                relative_path = os.path.relpath(full_path, item_path).replace("\\", "/")
                if relative_path not in ("lakehouse.metadata.json", "shortcuts.metadata.json", "data-access-roles.json", "alm.settings.json", ".platform"):
                    continue
                with open(full_path, "rb") as file:
                    payload = base64.b64encode(file.read()).decode("ascii")
                parts.append({"path": relative_path, "payload": payload, "payloadType": "InlineBase64"})
        if not parts:
            raise ValueError("Lakehouse definition folder contains no matching files: {}".format(item_path))
        return parts
