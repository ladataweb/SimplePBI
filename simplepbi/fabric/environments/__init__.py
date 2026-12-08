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

class Environment():
    """Simple library to use the api and obtain environments item from it.
    """

    def __init__(self, token):
        """Create a simplePBI object to request fabric environments item API
        Args:
            token: String
                Bearer Token to use the Rest API
        """
        self.token = token


    # Create Custom Live Pool Schedule
    def create_custom_live_pool_schedule(self, workspace_id, environment_id, configuration, enabled):
        """Create Custom Live Pool Schedule.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        configuration: dict
            The schedule configuration. Supports Cron, Daily, Weekly and Monthly schedules.
        enabled: bool
            Whether the schedule is enabled.
        ### Returns
        ----
        Response object from requests library. See the documented success status codes.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}/jobs/runCustomLivePool/schedules".format(workspace_id, environment_id)
            body = {
                "configuration": configuration,
                "enabled": enabled
            }
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, data=json.dumps(body), headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Delete Custom Live Pool Schedule
    def delete_custom_live_pool_schedule(self, workspace_id, environment_id, schedule_id):
        """Delete Custom Live Pool Schedule.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        schedule_id: str uuid
            The custom live pool schedule id.
        ### Returns
        ----
        Response object from requests library. See the documented success status codes.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}/jobs/runCustomLivePool/schedules/{}".format(workspace_id, environment_id, schedule_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.delete(url, headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Get Custom Live Pool Schedule
    def get_custom_live_pool_schedule(self, workspace_id, environment_id, schedule_id):
        """Get Custom Live Pool Schedule.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        schedule_id: str uuid
            The custom live pool schedule id.
        ### Returns
        ----
        Dict:
            A dictionary containing the operation result.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}/jobs/runCustomLivePool/schedules/{}".format(workspace_id, environment_id, schedule_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # List Custom Live Pool Schedules
    def list_custom_live_pool_schedules(self, workspace_id, environment_id, return_pandas=False):
        """Lists all custom live pool schedules, getting all the paginated results.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        return_pandas: bool
            If True, returns a pandas DataFrame. Default is False, returns a dictionary.
        ### Returns
        ----
        Dict or pandas.DataFrame:
            All paginated results, as a dictionary or a DataFrame when return_pandas is True.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}/jobs/runCustomLivePool/schedules".format(workspace_id, environment_id)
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


    # Run On Demand Custom Live Pool
    def run_on_demand_custom_live_pool(self, workspace_id, environment_id):
        """Run On Demand Custom Live Pool.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        ### Returns
        ----
        Response object from requests library. 202 Accepted; Location identifies the job instance.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}/jobs/runCustomLivePool/instances".format(workspace_id, environment_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, headers=headers)
            res.raise_for_status()
            if res.status_code == 202:
                print("Request accepted, job execution in progress. Job instance: ", res.headers.get('Location'))
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Update Custom Live Pool Schedule
    def update_custom_live_pool_schedule(self, workspace_id, environment_id, schedule_id, configuration, enabled):
        """Update Custom Live Pool Schedule.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        schedule_id: str uuid
            The custom live pool schedule id.
        configuration: dict
            The schedule configuration. Supports Cron, Daily, Weekly and Monthly schedules.
        enabled: bool
            Whether the schedule is enabled.
        ### Returns
        ----
        Response object from requests library. See the documented success status codes.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}/jobs/runCustomLivePool/schedules/{}".format(workspace_id, environment_id, schedule_id)
            body = {
                "configuration": configuration,
                "enabled": enabled
            }
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.patch(url, data=json.dumps(body), headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Cancel Publish Environment
    def cancel_publish_environment(self, workspace_id, environment_id):
        """Cancel Publish Environment.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        ### Returns
        ----
        Dict:
            A dictionary containing the operation result.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}/staging/cancelPublish".format(workspace_id, environment_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, headers=headers)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Create Environment
    def create_environment(self, workspace_id, displayName, description=None, definition=None, folder_id=None, sensitivity_label_settings=None):
        """Create Environment.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        displayName: str
            The environment display name.
        description: str
            The environment description. Maximum length is 256 characters.
        definition: dict
            The environment public definition with parts and optional format. Use build_environment_parts to build the parts.
        folder_id: str uuid
            The destination folder id. If omitted, the environment is created in the workspace root.
        sensitivity_label_settings: dict
            Sensitivity label settings with labelId and sensitivityLabelApplyStrategy.
        ### Returns
        ----
        Response object from requests library. See the documented success status codes.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments".format(workspace_id)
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
                print("Request accepted, operation in progress. Operation id: ", res.headers.get('x-ms-operation-id'))
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Delete Environment
    def delete_environment(self, workspace_id, environment_id, hard_delete=None):
        """Delete Environment.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        hard_delete: bool
            If True, permanently deletes the environment. If omitted, Fabric default behavior is used.
        ### Returns
        ----
        Response object from requests library. See the documented success status codes.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}".format(workspace_id, environment_id)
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


    # Get Environment
    def get_environment(self, workspace_id, environment_id):
        """Get Environment.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        ### Returns
        ----
        Dict:
            A dictionary containing the operation result.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}".format(workspace_id, environment_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Get Environment Definition
    def get_environment_definition(self, workspace_id, environment_id, format=None):
        """Get Environment Definition.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        format: str
            The environment definition format. No named format is documented; omit to use the service default.
        ### Returns
        ----
        Dict:
            A dictionary containing the environment definition, waiting for a long running operation when needed.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}/getDefinition".format(workspace_id, environment_id)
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


    # List Environments
    def list_environments(self, workspace_id, recursive=None, root_folder_id=None, return_pandas=False):
        """List Environments.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        recursive: bool
            Lists items in folders and nested folders when True. Fabric default is True.
        root_folder_id: str uuid
            Lists items in the specified root folder. Default is the workspace root.
        return_pandas: bool
            If True, returns a pandas DataFrame. Default is False, returns a dictionary.
        ### Returns
        ----
        Dict or pandas.DataFrame:
            All paginated results, as a dictionary or a DataFrame when return_pandas is True.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments".format(workspace_id)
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


    # Publish Environment
    def publish_environment(self, workspace_id, environment_id):
        """Publish Environment.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        ### Returns
        ----
        Dict for 200 OK, or a requests Response for 202 Accepted.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}/staging/publish".format(workspace_id, environment_id)
            params = {}
            params["beta"] = "false"
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, headers=headers, params=params)
            res.raise_for_status()
            if res.status_code == 202:
                print("Request accepted, operation in progress. Operation id: ", res.headers.get('x-ms-operation-id'))
                return res
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Publish Environment (beta)
    def publish_environment_preview(self, workspace_id, environment_id):
        """(Preview/beta API) Publish Environment.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        ### Returns
        ----
        Dict:
            A dictionary containing the operation result.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}/staging/publish".format(workspace_id, environment_id)
            params = {}
            params["beta"] = "true"
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, headers=headers, params=params)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Update Environment
    def update_environment(self, workspace_id, environment_id, displayName=None, description=None):
        """Update Environment.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        displayName: str
            The environment display name.
        description: str
            The environment description. Maximum length is 256 characters.
        ### Returns
        ----
        Response object from requests library. See the documented success status codes.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}".format(workspace_id, environment_id)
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


    # Update Environment Definition
    def update_environment_definition(self, workspace_id, environment_id, parts, format=None, update_metadata=None):
        """Update Environment Definition.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        parts: list
            The environment definition parts. Use build_environment_parts to build them from local files.
        format: str
            The environment definition format. No named format is documented; omit to use the service default.
        update_metadata: bool
            If True and .platform is supplied, updates the item metadata from that part.
        ### Returns
        ----
        Response object from requests library. See the documented success status codes.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}/updateDefinition".format(workspace_id, environment_id)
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


    # Get Pool Activation
    def get_pool_activation(self, workspace_id, environment_id, activation_id):
        """Get Pool Activation.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        activation_id: str uuid
            The pool activation id.
        ### Returns
        ----
        Dict:
            A dictionary containing the operation result.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}/poolActivations/{}".format(workspace_id, environment_id, activation_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # List Pool Activations
    def list_pool_activations(self, workspace_id, environment_id, page_size=None, filter=None, return_pandas=False):
        """List Pool Activations.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        page_size: int
            The requested number of activations per page. The server may return fewer items.
        filter: str
            An activation state expression, such as state eq 'Failed'. States: NotStarted, InProgress, Succeeded, Failed, Cancelled, Unknown.
        return_pandas: bool
            If True, returns a pandas DataFrame. Default is False, returns a dictionary.
        ### Returns
        ----
        Dict or pandas.DataFrame:
            All paginated results, as a dictionary or a DataFrame when return_pandas is True.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}/poolActivations".format(workspace_id, environment_id)
            params = {}
            if page_size != None:
                params["pageSize"] = page_size
            if filter != None:
                params["filter"] = filter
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


    # Export External Libraries
    def export_published_external_libraries(self, workspace_id, environment_id):
        """Downloads the published external libraries as an environment.yml file.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        ### Returns
        ----
        Bytes:
            The downloaded file content.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}/libraries/exportExternalLibraries".format(workspace_id, environment_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers)
            res.raise_for_status()
            return res.content
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Get Spark Compute
    def get_published_spark_compute(self, workspace_id, environment_id):
        """Returns the published Spark compute settings.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        ### Returns
        ----
        Dict:
            A dictionary containing the operation result.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}/sparkcompute".format(workspace_id, environment_id)
            params = {}
            params["beta"] = "false"
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers, params=params)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Get Spark Compute (beta)
    def get_published_spark_compute_preview(self, workspace_id, environment_id):
        """(Preview/beta API) Returns the published Spark compute settings using the beta API.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        ### Returns
        ----
        Dict:
            A dictionary containing the operation result.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}/sparkcompute".format(workspace_id, environment_id)
            params = {}
            params["beta"] = "true"
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers, params=params)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # List Libraries
    def list_published_libraries(self, workspace_id, environment_id, return_pandas=False):
        """Returns all published libraries, getting all the paginated results.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        return_pandas: bool
            If True, returns a pandas DataFrame. Default is False, returns a dictionary.
        ### Returns
        ----
        Dict or pandas.DataFrame:
            All paginated results, as a dictionary or a DataFrame when return_pandas is True.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}/libraries".format(workspace_id, environment_id)
            params = {}
            params["beta"] = "false"
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers, params=params)
            res.raise_for_status()
            data = res.json()
            while data.get('continuationToken') not in (None, 'null'):
                params["continuationToken"] = data.pop('continuationToken')
                res = requests.get(url, headers=headers, params=params)
                res.raise_for_status()
                page = res.json()
                data['libraries'].extend(page.get('libraries', []))
                data['continuationToken'] = page.get('continuationToken')
            data.pop('continuationToken', None)
            data.pop('continuationUri', None)
            if return_pandas:
                return pd.DataFrame(pd.read_json(io.StringIO(json.dumps(data['libraries']))))
            return data
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # List Libraries (beta)
    def list_published_libraries_preview(self, workspace_id, environment_id):
        """(Preview/beta API) Returns the published customLibraries and environmentYml. The beta schema has no continuation token.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        ### Returns
        ----
        Dict:
            A dictionary containing the operation result.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}/libraries".format(workspace_id, environment_id)
            params = {}
            params["beta"] = "true"
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers, params=params)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Export External Libraries
    def export_staging_external_libraries(self, workspace_id, environment_id):
        """Downloads the staging external libraries as an environment.yml file.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        ### Returns
        ----
        Bytes:
            The downloaded file content.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}/staging/libraries/exportExternalLibraries".format(workspace_id, environment_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers)
            res.raise_for_status()
            return res.content
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Get Spark Compute
    def get_staging_spark_compute(self, workspace_id, environment_id):
        """Returns the staging Spark compute settings.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        ### Returns
        ----
        Dict:
            A dictionary containing the operation result.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}/staging/sparkcompute".format(workspace_id, environment_id)
            params = {}
            params["beta"] = "false"
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers, params=params)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Get Spark Compute (beta)
    def get_staging_spark_compute_preview(self, workspace_id, environment_id):
        """(Preview/beta API) Returns the staging Spark compute settings using the beta API.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        ### Returns
        ----
        Dict:
            A dictionary containing the operation result.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}/staging/sparkcompute".format(workspace_id, environment_id)
            params = {}
            params["beta"] = "true"
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers, params=params)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # List Libraries
    def list_staging_libraries(self, workspace_id, environment_id, return_pandas=False):
        """Returns all staging libraries, getting all the paginated results.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        return_pandas: bool
            If True, returns a pandas DataFrame. Default is False, returns a dictionary.
        ### Returns
        ----
        Dict or pandas.DataFrame:
            All paginated results, as a dictionary or a DataFrame when return_pandas is True.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}/staging/libraries".format(workspace_id, environment_id)
            params = {}
            params["beta"] = "false"
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers, params=params)
            res.raise_for_status()
            data = res.json()
            while data.get('continuationToken') not in (None, 'null'):
                params["continuationToken"] = data.pop('continuationToken')
                res = requests.get(url, headers=headers, params=params)
                res.raise_for_status()
                page = res.json()
                data['libraries'].extend(page.get('libraries', []))
                data['continuationToken'] = page.get('continuationToken')
            data.pop('continuationToken', None)
            data.pop('continuationUri', None)
            if return_pandas:
                return pd.DataFrame(pd.read_json(io.StringIO(json.dumps(data['libraries']))))
            return data
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # List Libraries (beta)
    def list_staging_libraries_preview(self, workspace_id, environment_id):
        """(Preview/beta API) Returns the staging customLibraries and environmentYml. The beta schema has no continuation token.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        ### Returns
        ----
        Dict:
            A dictionary containing the operation result.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}/staging/libraries".format(workspace_id, environment_id)
            params = {}
            params["beta"] = "true"
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers, params=params)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Delete Custom Library
    def delete_custom_library(self, workspace_id, environment_id, library_name):
        """Delete Custom Library.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        library_name: str
            The custom library name including its extension (.jar, .py, .whl or .tar.gz).
        ### Returns
        ----
        Response object from requests library. See the documented success status codes.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}/staging/libraries/{}".format(workspace_id, environment_id, library_name)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.delete(url, headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Delete Custom Library (beta)
    def delete_custom_library_preview(self, workspace_id, environment_id, library_to_delete):
        """(Preview/beta API) Delete Custom Library.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        library_to_delete: str
            The library file name including its extension, or environment.yml.
        ### Returns
        ----
        Response object from requests library. See the documented success status codes.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}/staging/libraries".format(workspace_id, environment_id)
            params = {}
            params["beta"] = "true"
            params["libraryToDelete"] = library_to_delete
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.delete(url, headers=headers, params=params)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Get Publish Log
    def get_publish_log(self, workspace_id, environment_id):
        """Downloads the latest publish driver log. Logs larger than 50 MB are truncated by the service.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        ### Returns
        ----
        Bytes:
            The downloaded file content.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}/staging/publish/log".format(workspace_id, environment_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers)
            res.raise_for_status()
            return res.content
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Import External Libraries
    def import_external_libraries(self, workspace_id, environment_id, file_path):
        """Uploads environment.yml, replacing all staged external libraries.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        file_path: str
            Path to the local file to upload. The file is opened in binary mode.
        ### Returns
        ----
        Response object from requests library. See the documented success status codes.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}/staging/libraries/importExternalLibraries".format(workspace_id, environment_id)
            headers = {"Authorization": "Bearer {}".format(self.token)}
            with open(file_path, "rb") as file:
                res = requests.post(url, headers=headers, files={"file": (os.path.basename(file_path), file, "application/octet-stream")})
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Remove External Library
    def remove_external_library(self, workspace_id, environment_id, name, version):
        """Remove External Library.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        name: str
            The external library name.
        version: str
            The external library version.
        ### Returns
        ----
        Response object from requests library. See the documented success status codes.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}/staging/libraries/removeExternalLibrary".format(workspace_id, environment_id)
            body = {
                "name": name,
                "version": version
            }
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, data=json.dumps(body), headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Update Spark Compute
    def update_spark_compute(self, workspace_id, environment_id, instance_pool=None, driver_cores=None, driver_memory=None, executor_cores=None, executor_memory=None, dynamic_executor_allocation=None, spark_properties=None, runtime_version=None, custom_live_pool_settings=None, custom_live_pool_support=None):
        """Updates staged Spark compute. Null Spark property values remove individual properties.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        instance_pool: dict
            The instance pool, specified by id or name and type. Starter Pool selects the default workspace pool.
        driver_cores: int
            Spark driver cores. Allowed values: 4, 8, 16, 32, 64.
        driver_memory: str
            Spark driver memory, such as 28g, 56g, 112g, 224g or 400g.
        executor_cores: int
            Spark executor cores. Allowed values: 4, 8, 16, 32, 64.
        executor_memory: str
            Spark executor memory, such as 28g, 56g, 112g, 224g or 400g.
        dynamic_executor_allocation: dict
            Dynamic executor allocation settings: enabled, minExecutors and maxExecutors.
        spark_properties: list
            Spark properties as key/value dictionaries. A null value removes the corresponding property.
        runtime_version: str
            The supported Fabric runtime version, for example 1.3.
        custom_live_pool_settings: dict
            Live pool maxClustersToHydrate, clusterIdleTimeout and customLivePoolLifespan. None omits the field.
        custom_live_pool_support: str
            Enabled or Disabled. Disabling retains the hydration settings.
        ### Returns
        ----
        Response object from requests library. See the documented success status codes.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}/staging/sparkcompute".format(workspace_id, environment_id)
            params = {}
            params["beta"] = "false"
            body = {}
            if instance_pool != None:
                body["instancePool"] = instance_pool
            if driver_cores != None:
                body["driverCores"] = driver_cores
            if driver_memory != None:
                body["driverMemory"] = driver_memory
            if executor_cores != None:
                body["executorCores"] = executor_cores
            if executor_memory != None:
                body["executorMemory"] = executor_memory
            if dynamic_executor_allocation != None:
                body["dynamicExecutorAllocation"] = dynamic_executor_allocation
            if spark_properties != None:
                body["sparkProperties"] = spark_properties
            if runtime_version != None:
                body["runtimeVersion"] = runtime_version
            if custom_live_pool_settings != None:
                body["customLivePoolSettings"] = custom_live_pool_settings
            if custom_live_pool_support != None:
                body["customLivePoolSupport"] = custom_live_pool_support
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.patch(url, data=json.dumps(body), headers=headers, params=params)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Update Spark Compute (beta)
    def update_spark_compute_preview(self, workspace_id, environment_id, instance_pool=None, driver_cores=None, driver_memory=None, executor_cores=None, executor_memory=None, dynamic_executor_allocation=None, spark_properties=None, runtime_version=None):
        """(Preview/beta API) Update Spark Compute.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        instance_pool: dict
            The instance pool, specified by id or name and type. Starter Pool selects the default workspace pool.
        driver_cores: int
            Spark driver cores. Allowed values: 4, 8, 16, 32, 64.
        driver_memory: str
            Spark driver memory, such as 28g, 56g, 112g, 224g or 400g.
        executor_cores: int
            Spark executor cores. Allowed values: 4, 8, 16, 32, 64.
        executor_memory: str
            Spark executor memory, such as 28g, 56g, 112g, 224g or 400g.
        dynamic_executor_allocation: dict
            Dynamic executor allocation settings: enabled, minExecutors and maxExecutors.
        spark_properties: dict
            Spark properties as a dictionary. A null value removes the corresponding property.
        runtime_version: str
            The supported Fabric runtime version, for example 1.3.
        ### Returns
        ----
        Response object from requests library. See the documented success status codes.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}/staging/sparkcompute".format(workspace_id, environment_id)
            params = {}
            params["beta"] = "true"
            body = {}
            if instance_pool != None:
                body["instancePool"] = instance_pool
            if driver_cores != None:
                body["driverCores"] = driver_cores
            if driver_memory != None:
                body["driverMemory"] = driver_memory
            if executor_cores != None:
                body["executorCores"] = executor_cores
            if executor_memory != None:
                body["executorMemory"] = executor_memory
            if dynamic_executor_allocation != None:
                body["dynamicExecutorAllocation"] = dynamic_executor_allocation
            if spark_properties != None:
                body["sparkProperties"] = spark_properties
            if runtime_version != None:
                body["runtimeVersion"] = runtime_version
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.patch(url, data=json.dumps(body), headers=headers, params=params)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Upload Custom Library
    def upload_custom_library(self, workspace_id, environment_id, library_name, file_path):
        """Uploads one custom library (.jar, .py, .whl or .tar.gz). Maximum request size is 100 MB.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        library_name: str
            The custom library name including its extension (.jar, .py, .whl or .tar.gz).
        file_path: str
            Path to the local file to upload. The file is opened in binary mode.
        ### Returns
        ----
        Response object from requests library. See the documented success status codes.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}/staging/libraries/{}".format(workspace_id, environment_id, library_name)
            headers = {"Authorization": "Bearer {}".format(self.token)}
            with open(file_path, "rb") as file:
                res = requests.post(url, headers=headers, files={"file": (os.path.basename(file_path), file, "application/octet-stream")})
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Upload Custom Library (beta)
    def upload_custom_library_preview(self, workspace_id, environment_id, file_path):
        """(Preview/beta API) Uploads one custom library or environment.yml using multipart/form-data. Maximum request size is 100 MB.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        environment_id: str uuid
            The environment id. You can take it from Fabric URL
        file_path: str
            Path to the local file to upload. The file is opened in binary mode.
        ### Returns
        ----
        Response object from requests library. See the documented success status codes.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/environments/{}/staging/libraries".format(workspace_id, environment_id)
            params = {}
            params["beta"] = "true"
            headers = {"Authorization": "Bearer {}".format(self.token)}
            with open(file_path, "rb") as file:
                res = requests.post(url, headers=headers, params=params, files={"file": (os.path.basename(file_path), file, "application/octet-stream")})
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Build Environment Definition Parts
    def build_environment_parts(self, item_path, format=None):
        """Builds environment definition parts from the documented files in a local folder.
        ### Parameters
        ----
        item_path: str
            Path to the local environment folder.
        format: str
            No named format is documented. Accepts None (default) or "null", as shown in the definition article.
            Includes root .platform, Setting/Sparkcompute.yml, Libraries/PublicLibraries/environment.yml,
            and .jar, .py, .whl or .tar.gz files directly inside Libraries/CustomLibraries.
            Git, editor and build folders are skipped. Parts are sorted by path.
        ### Returns
        ----
        List:
            Parts with path, Base64 payload and payloadType for update_environment_definition.
        """
        if format not in (None, "null"):
            raise ValueError("format must be None or 'null'")
        if not os.path.isdir(item_path):
            raise NotADirectoryError("Environment definition folder not found: {}".format(item_path))
        parts = []
        for root, dirs, files in os.walk(item_path):
            dirs[:] = sorted(d for d in dirs if d.lower() not in (".git", ".github", ".vs", ".vscode", ".pbi", "bin", "obj"))
            for name in sorted(files):
                full_path = os.path.join(root, name)
                relative_path = os.path.relpath(full_path, item_path).replace("\\", "/")
                is_custom = relative_path.rsplit("/", 1)[0] == "Libraries/CustomLibraries"
                if not (relative_path in (".platform", "Setting/Sparkcompute.yml", "Libraries/PublicLibraries/environment.yml") or
                        is_custom and name.endswith((".jar", ".py", ".whl", ".tar.gz"))):
                    continue
                with open(full_path, "rb") as file:
                    payload = base64.b64encode(file.read()).decode("ascii")
                parts.append({"path": relative_path, "payload": payload, "payloadType": "InlineBase64"})
        if not parts:
            raise ValueError("Environment definition folder contains no matching files: {}".format(item_path))
        return sorted(parts, key=lambda part: part["path"])
