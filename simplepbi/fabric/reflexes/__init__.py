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

class Reflex():
    """Simple library to use the api and obtain reflexes item from it.
    """

    def __init__(self, token):
        """Create a simplePBI object to request fabric reflexes item API
        Args:
            token: String
                Bearer Token to use the Rest API
        """
        self.token = token

    # Create Reflex
    def create_reflex(self, workspace_id, displayName, description=None, definition=None, folder_id=None, sensitivity_label_settings=None):
        """Creates a reflex in the specified workspace.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        displayName: str
            The reflex display name.
        description: str
            The reflex description. Max length is 256 characters.
        definition: dict
            The reflex definition with format and parts. Use build_reflex_parts to build the parts.
        folder_id: str uuid
            The destination folder id. If not specified, the reflex is created in the workspace root.
        sensitivity_label_settings: dict
            Sensitivity label settings of the item.
        ### Returns
        ----
        Response object from requests library. 201 Created or 202 Accepted
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/reflexes".format(workspace_id)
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
                print("Request accepted, reflex provisioning in progress. Operation id: ", res.headers.get('x-ms-operation-id'))
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Delete Reflex
    def delete_reflex(self, workspace_id, reflex_id, hard_delete=None):
        """Deletes the specified reflex from the specified workspace.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        reflex_id: str uuid
            The reflex id. You can take it from Fabric URL
        hard_delete: bool
            If True, the reflex is permanently deleted. If None, Fabric default behavior is used.
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/reflexes/{}".format(workspace_id, reflex_id)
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

    # Get Reflex
    def get_reflex(self, workspace_id, reflex_id):
        """Returns properties of the specified reflex.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        reflex_id: str uuid
            The reflex id. You can take it from Fabric URL
        ### Returns
        ----
        Dict:
            A dictionary containing the reflex properties.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/reflexes/{}".format(workspace_id, reflex_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Get Reflex Definition
    def get_reflex_definition(self, workspace_id, reflex_id, format=None):
        """Returns the public definition of the specified reflex. Waits for the long running operation when needed.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        reflex_id: str uuid
            The reflex id. You can take it from Fabric URL
        format: str
            The definition format. Options: json
        ### Returns
        ----
        Dict:
            A dictionary containing the reflex definition.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/reflexes/{}/getDefinition".format(workspace_id, reflex_id)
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

    # List Reflexes
    def list_reflexes(self, workspace_id, recursive=None, root_folder_id=None, return_pandas=False):
        """Returns a list of reflexes in the specified workspace getting all the paginated results.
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
            A dictionary containing all the reflexes in the workspace.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/reflexes".format(workspace_id)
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

    # Update Reflex
    def update_reflex(self, workspace_id, reflex_id, displayName=None, description=None):
        """Updates the properties of the specified reflex.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        reflex_id: str uuid
            The reflex id. You can take it from Fabric URL
        displayName: str
            The reflex new display name.
        description: str
            The reflex new description. Max length is 256 characters.
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/reflexes/{}".format(workspace_id, reflex_id)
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

    # Update Reflex Definition
    def update_reflex_definition(self, workspace_id, reflex_id, parts, format=None, update_metadata=None):
        """Overrides the definition of the specified reflex.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        reflex_id: str uuid
            The reflex id. You can take it from Fabric URL
        parts: list
            The reflex definition parts. Use build_reflex_parts to build them from local files.
        format: str
            The definition format. Options: json
        update_metadata: bool
            If True, the item metadata is updated with the .platform part.
        ### Returns
        ----
        Response object from requests library. 200 OK or 202 Accepted
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/reflexes/{}/updateDefinition".format(workspace_id, reflex_id)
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

    # Query Activations
    def query_activations(self, workspace_id, reflex_id, query):
        """Executes a KQL query against the activation records of the specified Reflex.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        reflex_id: str uuid
            The reflex id. You can take it from Fabric URL
        query: str
            The KQL query. Maximum length is 1,048,576 characters. Wildcard union is not supported.
        ### Returns
        ----
        Dict:
            A dictionary containing the operation result.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/reflexes/{}/queryActivations".format(workspace_id, reflex_id)
            body = {"query": query}
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, data=json.dumps(body), headers=headers)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Build Reflex Definition Parts
    def build_reflex_parts(self, item_path, format="json"):
        """Builds the reflex definition parts from the files in a local folder.
        ### Parameters
        ----
        item_path: str
            Path to the local reflex folder.
        format: str
            The definition format. Only json is supported; includes root ReflexEntities.json.
            Also includes root .platform when present. Git, editor and build folders are skipped.
        ### Returns
        ----
        List:
            Sorted parts with path, Base64 payload and payloadType to use in update_reflex_definition.
        """
        if format not in ("json",):
            raise ValueError("format must be 'json'")
        if not os.path.isdir(item_path):
            raise NotADirectoryError("Reflex definition folder not found: {}".format(item_path))
        parts = []
        for root, dirs, files in os.walk(item_path):
            dirs[:] = sorted(d for d in dirs if d.lower() not in (".git", ".github", ".vs", ".vscode", ".pbi", "bin", "obj"))
            for name in sorted(files):
                full_path = os.path.join(root, name)
                relative_path = os.path.relpath(full_path, item_path).replace("\\", "/")
                segments = relative_path.split("/")
                matches = len(segments) == 1 and name in (".platform", "ReflexEntities.json")
                if not matches:
                    continue
                with open(full_path, "rb") as file:
                    payload = base64.b64encode(file.read()).decode("ascii")
                parts.append({"path": relative_path, "payload": payload, "payloadType": "InlineBase64"})
        if not parts:
            raise ValueError("Reflex definition folder contains no matching files: {}".format(item_path))
        return sorted(parts, key=lambda part: part["path"])
