'''.
           @@@@@@@@@@
       @@@@..........@@@@
    @@@         .        @@@
  @@.           .         . @@
 @  .     _     .         .   @
@........| |...................@    *********************************************
@      . | |   _____  .        @
@      . | |  |  __ \ .        @    La Data Web
@      . | |__| |  | |.   ***  @
@........|____| |  | |...*   *.@    Copyright © 2024 Ignacio Barrau
@   .       . | |__| |. *     *@
@   .       . |_____/ . *     *@    *********************************************
@   .       .         . *     *@
@   .       .         . *******@
@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
'''

import json
import requests
from simplepbi import utils
import pandas as pd
import io
import os
import time
import base64
from simplepbi.fabric.core import LongRunningOperations

class DataPipelines():
    """Simple library to use the  api and obtain data pipelines item from it.
    """

    def __init__(self, token):
        """Create a simplePBI object to request fabric data pipelines item API
        Args:
            token: String
                Bearer Token to use the Rest API
        """
        self.token = token

    # Get Data Pipeline in Workspace
    def get_data_pipeline(self, workspace_id, data_pipeline_id):
        """Returns properties of the specified data pipeline.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        data_pipeline_id: str uuid
            The data pipeline id. You can take it from PBI Service URL
        ### Returns
        ----
        Dict:
            A dictionary containing a data pipeline in the workspace.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/dataPipelines/{}".format(workspace_id, data_pipeline_id)
            res = requests.get(url, headers={'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)})
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # List Data Pipelines in Workspace
    def list_data_pipelines(self, workspace_id):
        """Returns a list of data pipelines in the specified workspace.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        ### Returns
        ----
        Dict:
            A dictionary containing all the data pipelines in the workspace.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/dataPipelines".format(workspace_id)
            res = requests.get(url, headers={'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)})
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Create Data Pipeline in Workspace
    def create_data_pipeline(self, workspace_id, displayName, description=None):
        """Creates a data pipeline in the specified workspace.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        displayName: str
            The data pipeline display name. The display name must follow naming rules according to item type.
        description: str
            The data pipeline description. Max length is 256 characters.
        ### Returns
        ----
        Response object from requests library. 201 or 202 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/dataPipelines".format(workspace_id)
            body = {
                "displayName": displayName
            }
            if description != None:
                body["description"] = description
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, data=json.dumps(body), headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Delete Data Pipeline in Workspace
    def delete_data_pipeline(self, workspace_id, data_pipeline_id):
        """Deletes the specified data pipeline from the specified workspace.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        data_pipeline_id: str uuid
            The data pipeline id. You can take it from PBI Service URL
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/dataPipelines/{}".format(workspace_id, data_pipeline_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.delete(url, headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)
        
    # Update Data Pipeline in Workspace
    def update_data_pipeline(self, workspace_id, data_pipeline_id, displayName=None, description=None):
        """Updates the specified data pipeline in the specified workspace.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        data_pipeline_id: str uuid
            The data pipeline id. You can take it from PBI Service URL
        displayName: str
            The data pipeline display name. The display name must follow naming rules according to item type.
        description: str
            The data pipeline description. Max length is 256 characters.
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/dataPipelines/{}".format(workspace_id, data_pipeline_id)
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

    # Get Data Pipeline Definition
    def get_data_pipeline_definition(self, workspace_id, data_pipeline_id, format=None):
        """Returns the public definition of the specified data pipeline. Waits for the long running operation when needed.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_pipeline_id: str uuid
            The data pipeline id. You can take it from Fabric URL
        format: str
            The format of the data pipeline public definition.
        ### Returns
        ----
        Dict:
            A dictionary containing the data pipeline definition.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/dataPipelines/{}/getDefinition".format(workspace_id, data_pipeline_id)
            params = {}
            if format != None:
                params["format"] = format
            res = requests.post(url, headers={'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}, params=params)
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

    # Update Data Pipeline Definition
    def update_data_pipeline_definition(self, workspace_id, data_pipeline_id, parts, format=None, update_metadata=None):
        """Overrides the definition of the specified data pipeline.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_pipeline_id: str uuid
            The data pipeline id. You can take it from Fabric URL
        parts: list
            The data pipeline definition parts. You can build them with build_data_pipeline_parts
        format: str
            The format of the data pipeline public definition.
        update_metadata: bool
            If True, the item metadata is updated with the .platform part.
        ### Returns
        ----
        Response object from requests library. 200 OK or 202 Accepted
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/dataPipelines/{}/updateDefinition".format(workspace_id, data_pipeline_id)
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

    # Run On Demand Data Pipeline Execute
    def run_on_demand_execute(self, workspace_id, data_pipeline_id):
        """Runs an on-demand execute job instance of the specified data pipeline.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_pipeline_id: str uuid
            The data pipeline id. You can take it from Fabric URL
        ### Returns
        ----
        Response object from requests library. 202 Accepted. The Location header contains the job instance url.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/dataPipelines/{}/jobs/execute/instances".format(workspace_id, data_pipeline_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, headers=headers)
            res.raise_for_status()
            print("Request accepted, job instance location: ", res.headers.get('Location'))
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Create Data Pipeline Execute Schedule
    def schedule_execute(self, workspace_id, data_pipeline_id, configuration, enabled=True):
        """Creates an execute schedule for the specified data pipeline.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_pipeline_id: str uuid
            The data pipeline id. You can take it from Fabric URL
        configuration: dict
            The schedule configuration. Type can be Cron, Daily, Weekly or Monthly.
            E.g: {"startDateTime": "2026-03-28T00:00:00", "endDateTime": "2026-03-30T23:59:00", "localTimeZoneId": "Central Standard Time", "type": "Cron", "interval": 10}
        enabled: bool
            Whether the schedule is enabled. Default True.
        ### Returns
        ----
        Dict:
            A dictionary containing the created schedule.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/dataPipelines/{}/jobs/execute/schedules".format(workspace_id, data_pipeline_id)
            body = {
                "enabled": enabled,
                "configuration": configuration
            }
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, data=json.dumps(body), headers=headers)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # List Data Pipeline Execute Job Instances
    def list_execute_job_instances(self, workspace_id, data_pipeline_id, return_pandas=False):
        """Returns a list of execute job instances of the specified data pipeline getting all the paginated results.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_pipeline_id: str uuid
            The data pipeline id. You can take it from Fabric URL
        return_pandas: bool
            If True, returns a pandas DataFrame. Default is False, returns a dictionary.
        ### Returns
        ----
        Dict:
            A dictionary containing all the execute job instances of the data pipeline.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/dataPipelines/{}/jobs/execute/instances".format(workspace_id, data_pipeline_id)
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

    # List Data Pipeline Execute Schedules
    def list_execute_schedules(self, workspace_id, data_pipeline_id, return_pandas=False):
        """Returns a list of execute schedules of the specified data pipeline getting all the paginated results.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_pipeline_id: str uuid
            The data pipeline id. You can take it from Fabric URL
        return_pandas: bool
            If True, returns a pandas DataFrame. Default is False, returns a dictionary.
        ### Returns
        ----
        Dict:
            A dictionary containing all the execute schedules of the data pipeline.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/dataPipelines/{}/jobs/execute/schedules".format(workspace_id, data_pipeline_id)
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

    # Get Data Pipeline Execute Job Instance
    def get_execute_job_instance(self, workspace_id, data_pipeline_id, job_instance_id):
        """Returns the specified execute job instance of the data pipeline.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_pipeline_id: str uuid
            The data pipeline id. You can take it from Fabric URL
        job_instance_id: str uuid
            The job instance id. You can take it from run_on_demand_execute Location header or list_execute_job_instances
        ### Returns
        ----
        Dict:
            A dictionary containing the job instance with its status.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/dataPipelines/{}/jobs/execute/instances/{}".format(workspace_id, data_pipeline_id, job_instance_id)
            res = requests.get(url, headers={'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)})
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Get Data Pipeline Execute Schedule
    def get_execute_schedule(self, workspace_id, data_pipeline_id, schedule_id):
        """Returns the specified execute schedule of the data pipeline.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_pipeline_id: str uuid
            The data pipeline id. You can take it from Fabric URL
        schedule_id: str uuid
            The schedule id. You can take it from list_execute_schedules
        ### Returns
        ----
        Dict:
            A dictionary containing the schedule.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/dataPipelines/{}/jobs/execute/schedules/{}".format(workspace_id, data_pipeline_id, schedule_id)
            res = requests.get(url, headers={'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)})
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Update Data Pipeline Execute Schedule
    def update_execute_schedule(self, workspace_id, data_pipeline_id, schedule_id, configuration, enabled):
        """Updates the specified execute schedule of the data pipeline.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_pipeline_id: str uuid
            The data pipeline id. You can take it from Fabric URL
        schedule_id: str uuid
            The schedule id. You can take it from list_execute_schedules
        configuration: dict
            The schedule configuration. Type can be Cron, Daily, Weekly or Monthly.
            E.g: {"startDateTime": "2026-03-28T00:00:00", "endDateTime": "2026-03-30T23:59:00", "localTimeZoneId": "Central Standard Time", "type": "Cron", "interval": 10}
        enabled: bool
            Whether the schedule is enabled.
        ### Returns
        ----
        Dict:
            A dictionary containing the updated schedule.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/dataPipelines/{}/jobs/execute/schedules/{}".format(workspace_id, data_pipeline_id, schedule_id)
            body = {
                "enabled": enabled,
                "configuration": configuration
            }
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.patch(url, data=json.dumps(body), headers=headers)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Delete Data Pipeline Execute Schedule
    def delete_execute_schedule(self, workspace_id, data_pipeline_id, schedule_id):
        """Deletes the specified execute schedule of the data pipeline.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_pipeline_id: str uuid
            The data pipeline id. You can take it from Fabric URL
        schedule_id: str uuid
            The schedule id. You can take it from list_execute_schedules
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/dataPipelines/{}/jobs/execute/schedules/{}".format(workspace_id, data_pipeline_id, schedule_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.delete(url, headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Build Data Pipeline Definition Parts
    def build_data_pipeline_parts(self, item_path):
        """Builds the data pipeline definition parts from the files in a local folder.
        ### Parameters
        ----
        item_path: str
            Path to the local data pipeline folder. It takes the root pipeline-content.json (required) and .platform files.
        ### Returns
        ----
        List:
            A list of parts with path, Base64 payload and payloadType to use in update_data_pipeline_definition.
        """
        if not os.path.isdir(item_path):
            raise NotADirectoryError("Data pipeline definition folder not found: {}".format(item_path))
        if not os.path.isfile(os.path.join(item_path, "pipeline-content.json")):
            raise FileNotFoundError("pipeline-content.json not found in: {}".format(item_path))
        parts = []
        for name in ("pipeline-content.json", ".platform"):
            full_path = os.path.join(item_path, name)
            if os.path.isfile(full_path):
                with open(full_path, "rb") as file:
                    payload = base64.b64encode(file.read()).decode("ascii")
                parts.append({"path": name, "payload": payload, "payloadType": "InlineBase64"})
        return parts