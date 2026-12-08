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

class Dataflow():
    """Simple library to use the api and obtain dataflows item from it.
    """

    def __init__(self, token):
        """Create a simplePBI object to request fabric dataflows item API
        Args:
            token: String
                Bearer Token to use the Rest API
        """
        self.token = token

    # Create Dataflow
    def create_dataflow(self, workspace_id, displayName, description=None, definition=None, folder_id=None, sensitivity_label_settings=None):
        """Creates a dataflow in the specified workspace.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        displayName: str
            The dataflow display name.
        description: str
            The dataflow description. Max length is 256 characters.
        definition: dict
            The dataflow definition with format and parts. Use build_dataflow_parts to build the parts.
        folder_id: str uuid
            The destination folder id. If not specified, the dataflow is created in the workspace root.
        sensitivity_label_settings: dict
            Sensitivity label settings of the item.
        ### Returns
        ----
        Response object from requests library. 201 Created or 202 Accepted
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/dataflows".format(workspace_id)
            body = {
                "displayName": displayName
            }
            if description != None:
                body["description"] = description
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
                print("Request accepted, dataflow provisioning in progress. Operation id: ", res.headers.get('x-ms-operation-id'))
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Delete Dataflow
    def delete_dataflow(self, workspace_id, dataflow_id, hard_delete=None):
        """Deletes the specified dataflow from the specified workspace.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        dataflow_id: str uuid
            The dataflow id. You can take it from Fabric URL
        hard_delete: bool
            If True, the dataflow is permanently deleted. If None, Fabric default behavior is used.
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/dataflows/{}".format(workspace_id, dataflow_id)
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

    # Get Dataflow
    def get_dataflow(self, workspace_id, dataflow_id):
        """Returns properties of the specified dataflow.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        dataflow_id: str uuid
            The dataflow id. You can take it from Fabric URL
        ### Returns
        ----
        Dict:
            A dictionary containing the dataflow properties.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/dataflows/{}".format(workspace_id, dataflow_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Get Dataflow Definition
    def get_dataflow_definition(self, workspace_id, dataflow_id, format=None):
        """Returns the public definition of the specified dataflow. Waits for the long running operation when needed.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        dataflow_id: str uuid
            The dataflow id. You can take it from Fabric URL
        format: str
            The definition format. No named formats or default are documented.
        ### Returns
        ----
        Dict:
            A dictionary containing the dataflow definition.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/dataflows/{}/getDefinition".format(workspace_id, dataflow_id)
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

    # List Dataflows
    def list_dataflows(self, workspace_id, recursive=None, root_folder_id=None, return_pandas=False):
        """Returns a list of dataflows in the specified workspace getting all the paginated results.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        recursive: bool
            Lists items in folders and nested folders when True. Fabric default is True.
        root_folder_id: str uuid
            Lists items in the root folder specified. Default is the workspace root.
        return_pandas: bool
            If True, returns a pandas DataFrame. Default is False, returns a dictionary.
        ### Returns
        ----
        Dict:
            A dictionary containing all the dataflows in the workspace.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/dataflows".format(workspace_id)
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

    # Update Dataflow
    def update_dataflow(self, workspace_id, dataflow_id, displayName=None, description=None):
        """Updates the properties of the specified dataflow.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        dataflow_id: str uuid
            The dataflow id. You can take it from Fabric URL
        displayName: str
            The dataflow new display name.
        description: str
            The dataflow new description. Max length is 256 characters.
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/dataflows/{}".format(workspace_id, dataflow_id)
            body = {}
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

    # Update Dataflow Definition
    def update_dataflow_definition(self, workspace_id, dataflow_id, parts, format=None, update_metadata=None):
        """Overrides the definition of the specified dataflow.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        dataflow_id: str uuid
            The dataflow id. You can take it from Fabric URL
        parts: list
            The dataflow definition parts. Use build_dataflow_parts to build them from local files.
        format: str
            The definition format. No named formats or default are documented.
        update_metadata: bool
            If True, the item metadata is updated with the .platform part.
        ### Returns
        ----
        Response object from requests library. 200 OK or 202 Accepted
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/dataflows/{}/updateDefinition".format(workspace_id, dataflow_id)
            params = {}
            if update_metadata != None:
                params["updateMetadata"] = str(update_metadata).lower()
            body = {
                "definition": {
                    "parts": parts
                }
            }
            if format != None:
                body["definition"]["format"] = format
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, data=json.dumps(body), headers=headers, params=params)
            res.raise_for_status()
            if res.status_code == 202:
                print("Request accepted, definition update in progress. Operation id: ", res.headers.get('x-ms-operation-id'))
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Discover Dataflow Parameters
    def discover_dataflow_parameters(self, workspace_id, dataflow_id, return_pandas=False):
        """Retrieves all parameters defined in the specified dataflow, getting all the paginated results.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        dataflow_id: str uuid
            The dataflow id. You can take it from Fabric URL
        return_pandas: bool
            If True, returns a pandas DataFrame. Default is False, returns a dictionary.
        ### Returns
        ----
        A dictionary containing all results, or a pandas DataFrame when return_pandas is True.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/dataflows/{}/parameters".format(workspace_id, dataflow_id)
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

    # Run On Demand Apply Changes
    def run_on_demand_apply_changes(self, workspace_id, dataflow_id):
        """Runs an on-demand apply changes job for the dataflow.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        dataflow_id: str uuid
            The dataflow id. You can take it from Fabric URL
        ### Returns
        ----
        Response object from requests library. 202 Accepted; Location identifies the job instance.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/dataflows/{}/jobs/applyChanges/instances".format(workspace_id, dataflow_id)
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

    # Schedule Apply Changes
    def schedule_apply_changes(self, workspace_id, dataflow_id, configuration, enabled, execution_data=None):
        """Creates an apply changes schedule for the dataflow. At most 20 schedules are supported.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        dataflow_id: str uuid
            The dataflow id. You can take it from Fabric URL
        configuration: dict
            Schedule configuration: Cron, Daily, Weekly or Monthly, with local time zone and start/end date times.
        enabled: bool
            Whether the schedule is enabled.
        execution_data: dict
            Static execution data for the scheduled job.
        ### Returns
        ----
        Response object from requests library.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/dataflows/{}/jobs/applyChanges/schedules".format(workspace_id, dataflow_id)
            body = {"configuration": configuration, "enabled": enabled}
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

    # Run On Demand Execute
    def run_on_demand_execute(self, workspace_id, dataflow_id, execution_data=None):
        """Runs an on-demand execute job for the dataflow.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        dataflow_id: str uuid
            The dataflow id. You can take it from Fabric URL
        execution_data: dict
            Execution payload with executeOption and parameters (parameterName, type and value); needed for parameterized dataflows.
        ### Returns
        ----
        Response object from requests library. 202 Accepted; Location identifies the job instance.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/dataflows/{}/jobs/execute/instances".format(workspace_id, dataflow_id)
            body = {}
            if execution_data != None:
                body["executionData"] = execution_data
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

    # Schedule Execute
    def schedule_execute(self, workspace_id, dataflow_id, configuration, enabled, execution_data=None):
        """Creates an execute schedule for the dataflow. At most 20 schedules are supported.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        dataflow_id: str uuid
            The dataflow id. You can take it from Fabric URL
        configuration: dict
            Schedule configuration: Cron, Daily, Weekly or Monthly, with local time zone and start/end date times.
        enabled: bool
            Whether the schedule is enabled.
        execution_data: dict
            Static execution data for the scheduled job.
        ### Returns
        ----
        Response object from requests library.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/dataflows/{}/jobs/execute/schedules".format(workspace_id, dataflow_id)
            body = {"configuration": configuration, "enabled": enabled}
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

    # Execute Query
    def execute_query(self, workspace_id, dataflow_id, query_name, custom_mashup_document=None, accept=None):
        """Executes a dataflow query and returns its stream. Queries may run for at most 230 seconds.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        dataflow_id: str uuid
            The dataflow id. You can take it from Fabric URL
        query_name: str
            The name of the query to execute.
        custom_mashup_document: str
            Custom mashup document overriding the default mashup.
        accept: str
            Response media type, such as application/vnd.apache.arrow.stream;pq-arrow-version=2. Omitted defaults to Arrow version 1.
        ### Returns
        ----
        Bytes containing the Apache Arrow stream, a dictionary for JSON, or a 202 Accepted response.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/dataflows/{}/executeQuery".format(workspace_id, dataflow_id)
            body = {"queryName": query_name}
            if custom_mashup_document != None:
                body["customMashupDocument"] = custom_mashup_document
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            if accept != None:
                headers["Accept"] = accept
            res = requests.post(url, data=json.dumps(body), headers=headers)
            res.raise_for_status()
            if res.status_code == 202:
                print("Request accepted, query execution in progress. Operation id: ", res.headers.get('x-ms-operation-id'))
                return res
            media_type = res.headers.get("Content-Type", "").split(";", 1)[0].strip().lower()
            if media_type == "application/json" or media_type.endswith("+json"):
                return res.json()
            return res.content
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # List Readiness
    def list_readiness(self, workspace_id, page_size=None, return_pandas=False):
        """Lists all Gen1 dataflow upgrade readiness results in the workspace.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        page_size: int
            Maximum results per page, between 1 and 30.
        return_pandas: bool
            If True, returns a pandas DataFrame. Default is False, returns a dictionary.
        ### Returns
        ----
        A dictionary containing all results, or a pandas DataFrame when return_pandas is True.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/dataflows/gen1UpgradeReadinessResults".format(workspace_id)
            params = {}
            if page_size != None:
                params["pageSize"] = page_size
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

    # Upgrade Dataflows
    def upgrade_dataflows(self, workspace_id, dataflows):
        """Upgrades a batch of Gen1 dataflows to Gen2 in place, preserving their identifiers. Partial success is supported.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        dataflows: list
            Between 1 and 50 objects with an id field. The request must not exceed 13,312 bytes.
        ### Returns
        ----
        A dictionary containing the operation result, waiting for long running operations when needed.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/dataflows/gen1Upgrade".format(workspace_id)
            body = {"dataflows": dataflows}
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

    # Build Dataflow Definition Parts
    def build_dataflow_parts(self, item_path, format=None):
        """Builds the dataflow definition parts from the files in a local folder.
        ### Parameters
        ----
        item_path: str
            Path to the local dataflow folder. Git, editor and build folders are skipped.
        format: str
            No named formats are documented; leave as None. Includes root queryMetadata.json, mashup.pq, *.mdf and .platform.
        ### Returns
        ----
        List:
            A sorted list of parts with path, Base64 payload and payloadType to use in update_dataflow_definition.
        """
        if format != None:
            raise ValueError("No named dataflow definition formats are documented; format must be None")
        if not os.path.isdir(item_path):
            raise NotADirectoryError("Dataflow definition folder not found: {}".format(item_path))
        parts = []
        for root, dirs, files in os.walk(item_path):
            dirs[:] = sorted(d for d in dirs if d.lower() not in (".git", ".github", ".vs", ".vscode", ".pbi", "bin", "obj"))
            for name in sorted(files):
                full_path = os.path.join(root, name)
                relative_path = os.path.relpath(full_path, item_path).replace("\\", "/")
                is_root = "/" not in relative_path
                extension = os.path.splitext(name)[1].lower()
                if not (is_root and (name in (".platform", "queryMetadata.json", "mashup.pq") or extension == ".mdf")):
                    continue
                with open(full_path, "rb") as file:
                    payload = base64.b64encode(file.read()).decode("ascii")
                parts.append({"path": relative_path, "payload": payload, "payloadType": "InlineBase64"})
        if not parts:
            raise ValueError("Dataflow definition folder contains no matching files: {}".format(item_path))
        return sorted(parts, key=lambda part: part["path"])
