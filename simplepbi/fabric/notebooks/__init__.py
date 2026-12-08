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

class Notebook():
    """Simple library to use the api and obtain notebooks item from it.
    """

    def __init__(self, token):
        """Create a simplePBI object to request fabric notebooks item API
        Args:
            token: String
                Bearer Token to use the Rest API
        """
        self.token = token

    # Create Notebook
    def create_notebook(self, workspace_id, displayName, description=None, definition=None, folder_id=None, sensitivity_label_settings=None):
        """Creates a notebook in the specified workspace.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        displayName: str
            The notebook display name.
        description: str
            The notebook description. Max length is 256 characters.
        definition: dict
            The notebook definition with format and parts. Use build_notebook_parts to build the parts.
        folder_id: str uuid
            The destination folder id. If not specified, the notebook is created in the workspace root.
        sensitivity_label_settings: dict
            Sensitivity label settings of the item.
        ### Returns
        ----
        Response object from requests library. 201 Created or 202 Accepted
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/notebooks".format(workspace_id)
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
                print("Request accepted, notebook provisioning in progress. Operation id: ", res.headers.get('x-ms-operation-id'))
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Delete Notebook
    def delete_notebook(self, workspace_id, notebook_id, hard_delete=None):
        """Deletes the specified notebook from the specified workspace.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        notebook_id: str uuid
            The notebook id. You can take it from Fabric URL
        hard_delete: bool
            If True, the notebook is permanently deleted. If None, Fabric default behavior is used.
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/notebooks/{}".format(workspace_id, notebook_id)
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

    # Get Notebook
    def get_notebook(self, workspace_id, notebook_id):
        """Returns properties of the specified notebook.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        notebook_id: str uuid
            The notebook id. You can take it from Fabric URL
        ### Returns
        ----
        Dict:
            A dictionary containing the notebook properties.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/notebooks/{}".format(workspace_id, notebook_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Get Notebook Definition
    def get_notebook_definition(self, workspace_id, notebook_id, format=None):
        """Returns the public definition of the specified notebook. Waits for the long running operation when needed.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        notebook_id: str uuid
            The notebook id. You can take it from Fabric URL
        format: str
            The definition format. Options: fabricGitSource (default), ipynb
        ### Returns
        ----
        Dict:
            A dictionary containing the notebook definition.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/notebooks/{}/getDefinition".format(workspace_id, notebook_id)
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

    # List Notebooks
    def list_notebooks(self, workspace_id, recursive=None, root_folder_id=None, return_pandas=False):
        """Returns a list of notebooks in the specified workspace getting all the paginated results.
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
            A dictionary containing all the notebooks in the workspace.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/notebooks".format(workspace_id)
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

    # Update Notebook
    def update_notebook(self, workspace_id, notebook_id, displayName=None, description=None):
        """Updates the properties of the specified notebook.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        notebook_id: str uuid
            The notebook id. You can take it from Fabric URL
        displayName: str
            The notebook new display name.
        description: str
            The notebook new description. Max length is 256 characters.
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/notebooks/{}".format(workspace_id, notebook_id)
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

    # Update Notebook Definition
    def update_notebook_definition(self, workspace_id, notebook_id, parts, format="fabricGitSource", update_metadata=None):
        """Overrides the definition of the specified notebook.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        notebook_id: str uuid
            The notebook id. You can take it from Fabric URL
        parts: list
            The notebook definition parts. Use build_notebook_parts to build them from local files.
        format: str
            The definition format. Options: fabricGitSource (default), ipynb
        update_metadata: bool
            If True, the item metadata is updated with the .platform part.
        ### Returns
        ----
        Response object from requests library. 200 OK or 202 Accepted
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/notebooks/{}/updateDefinition".format(workspace_id, notebook_id)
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


    # Get Notebook Job Instance (beta)
    def get_notebook_job_instance(self, workspace_id, notebook_id, job_instance_id):
        """Gets the notebook job instance. (Preview/beta API)
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        notebook_id: str uuid
            The notebook id. You can take it from Fabric URL
        job_instance_id: str uuid
            The job instance id. You can take it from the job Location URL
        ### Returns
        ----
        A dictionary containing the operation result.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/notebooks/{}/jobs/execute/instances/{}".format(workspace_id, notebook_id, job_instance_id)
            params = {}
            params['beta'] = 'true'
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers, params=params)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Run On Demand Notebook
    def run_on_demand_notebook(self, workspace_id, notebook_id, execution_data=None, parameters=None):
        """Runs an on-demand notebook job using the release API (beta=false).
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        notebook_id: str uuid
            The notebook id. You can take it from Fabric URL
        execution_data: dict
            Notebook execution settings with compute and optional computeConfiguration.
        parameters: list
            Parameters with name, type and value; names must match the casing used in the code cell.
        ### Returns
        ----
        Response object from requests library. 202 Accepted; Location identifies the job instance.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/notebooks/{}/jobs/execute/instances".format(workspace_id, notebook_id)
            params = {}
            params['beta'] = 'false'
            body = {}
            if execution_data != None:
                body["executionData"] = execution_data
            if parameters != None:
                body["parameters"] = parameters
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, data=json.dumps(body), headers=headers, params=params)
            res.raise_for_status()
            if res.status_code == 202:
                print("Request accepted, job execution in progress. Location: ", res.headers.get('Location'))
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Get Livy Session
    def get_livy_session(self, workspace_id, notebook_id, livy_id):
        """Returns properties of the specified Livy session.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        notebook_id: str uuid
            The notebook id. You can take it from Fabric URL
        livy_id: str
            The Livy session id. You can take it from the list of Livy sessions
        ### Returns
        ----
        A dictionary containing the operation result.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/notebooks/{}/livySessions/{}".format(workspace_id, notebook_id, livy_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # List Livy Sessions
    def list_livy_sessions(self, workspace_id, notebook_id, return_pandas=False):
        """Lists all Livy sessions for the notebook.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        notebook_id: str uuid
            The notebook id. You can take it from Fabric URL
        return_pandas: bool
            If True, returns a pandas DataFrame. Default is False, returns a dictionary.
        ### Returns
        ----
        A dictionary containing all results, or a pandas DataFrame when return_pandas is True.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/notebooks/{}/livySessions".format(workspace_id, notebook_id)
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
    def list_livy_sessions_preview(self, workspace_id, notebook_id, submitted_date_time=None, end_date_time=None, submitter_id=None, state=None, return_pandas=False):
        """Lists all filtered Livy sessions for the notebook. (Preview/beta API)
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        notebook_id: str uuid
            The notebook id. You can take it from Fabric URL
        submitted_date_time: str
            Submitted date time filter in UTC YYYY-MM-DDTHH:mm:ssZ format.
        end_date_time: str
            Ended date time filter in UTC YYYY-MM-DDTHH:mm:ssZ format.
        submitter_id: str uuid
            The id of the user who submitted the session.
        state: str
            Session state: NotStarted, InProgress, Cancelled, Failed, Succeeded or Unknown.
        return_pandas: bool
            If True, returns a pandas DataFrame. Default is False, returns a dictionary.
        ### Returns
        ----
        A dictionary containing all results, or a pandas DataFrame when return_pandas is True.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/notebooks/{}/livySessions".format(workspace_id, notebook_id)
            params = {}
            params['beta'] = 'true'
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

    # Build Notebook Definition Parts
    def build_notebook_parts(self, item_path, format="fabricGitSource"):
        """Builds the notebook definition parts from the files in a local folder.
        ### Parameters
        ----
        item_path: str
            Path to the local notebook folder. Git, editor and build folders are skipped.
        format: str
            fabricGitSource (default) includes root notebook-content.py/.scala/.r/.sql; ipynb includes root *.ipynb. Both include root .platform.
        ### Returns
        ----
        List:
            A sorted list of parts with path, Base64 payload and payloadType to use in update_notebook_definition.
        """
        if format not in ("fabricGitSource", "FabricGitSource", "ipynb"):
            raise ValueError("format must be 'fabricGitSource' or 'ipynb'")
        if not os.path.isdir(item_path):
            raise NotADirectoryError("Notebook definition folder not found: {}".format(item_path))
        parts = []
        for root, dirs, files in os.walk(item_path):
            dirs[:] = sorted(d for d in dirs if d.lower() not in (".git", ".github", ".vs", ".vscode", ".pbi", "bin", "obj"))
            for name in sorted(files):
                full_path = os.path.join(root, name)
                relative_path = os.path.relpath(full_path, item_path).replace("\\", "/")
                is_root = "/" not in relative_path
                extension = os.path.splitext(name)[1].lower()
                if not (is_root and (name == ".platform" or format == "ipynb" and extension == ".ipynb" or format in ("fabricGitSource", "FabricGitSource") and name in ("notebook-content.py", "notebook-content.scala", "notebook-content.r", "notebook-content.sql"))):
                    continue
                with open(full_path, "rb") as file:
                    payload = base64.b64encode(file.read()).decode("ascii")
                parts.append({"path": relative_path, "payload": payload, "payloadType": "InlineBase64"})
        if not parts:
            raise ValueError("Notebook definition folder contains no matching files: {}".format(item_path))
        return sorted(parts, key=lambda part: part["path"])
