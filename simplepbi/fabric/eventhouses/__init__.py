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

class Eventhouse():
    """Simple library to use the api and obtain eventhouses item from it.
    """

    def __init__(self, token):
        """Create a simplePBI object to request fabric eventhouses item API
        Args:
            token: String
                Bearer Token to use the Rest API
        """
        self.token = token

    # Create Eventhouse
    def create_eventhouse(self, workspace_id, displayName, description=None, creation_payload=None, definition=None, folder_id=None, sensitivity_label_settings=None):
        """Creates a eventhouse in the specified workspace.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        displayName: str
            The eventhouse display name.
        description: str
            The eventhouse description. Max length is 256 characters.
        creation_payload: dict
            Creation settings such as minimumConsumptionUnits. Cannot be used with definition.
        definition: dict
            The eventhouse definition with format and parts. Use build_eventhouse_parts to build the parts.
        folder_id: str uuid
            The destination folder id. If not specified, the eventhouse is created in the workspace root.
        sensitivity_label_settings: dict
            Sensitivity label settings of the item.
        ### Returns
        ----
        Response object from requests library. 201 Created or 202 Accepted
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/eventhouses".format(workspace_id)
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
                print("Request accepted, eventhouse provisioning in progress. Operation id: ", res.headers.get('x-ms-operation-id'))
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Delete Eventhouse
    def delete_eventhouse(self, workspace_id, eventhouse_id, hard_delete=None):
        """Deletes the specified eventhouse from the specified workspace.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        eventhouse_id: str uuid
            The eventhouse id. You can take it from Fabric URL
        hard_delete: bool
            If True, the eventhouse is permanently deleted. If None, Fabric default behavior is used.
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/eventhouses/{}".format(workspace_id, eventhouse_id)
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

    # Get Eventhouse
    def get_eventhouse(self, workspace_id, eventhouse_id):
        """Returns properties of the specified eventhouse.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        eventhouse_id: str uuid
            The eventhouse id. You can take it from Fabric URL
        ### Returns
        ----
        Dict:
            A dictionary containing the eventhouse properties.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/eventhouses/{}".format(workspace_id, eventhouse_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Get Eventhouse Definition
    def get_eventhouse_definition(self, workspace_id, eventhouse_id, format=None):
        """Returns the public definition of the specified eventhouse. Waits for the long running operation when needed.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        eventhouse_id: str uuid
            The eventhouse id. You can take it from Fabric URL
        format: str
            The definition format. Supported format: JSON.
        ### Returns
        ----
        Dict:
            A dictionary containing the eventhouse definition.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/eventhouses/{}/getDefinition".format(workspace_id, eventhouse_id)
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

    # List Eventhouses
    def list_eventhouses(self, workspace_id, recursive=None, root_folder_id=None, return_pandas=False):
        """Returns a list of eventhouses in the specified workspace getting all the paginated results.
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
            A dictionary containing all the eventhouses in the workspace.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/eventhouses".format(workspace_id)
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

    # Update Eventhouse
    def update_eventhouse(self, workspace_id, eventhouse_id, displayName=None, description=None):
        """Updates the properties of the specified eventhouse.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        eventhouse_id: str uuid
            The eventhouse id. You can take it from Fabric URL
        displayName: str
            The eventhouse new display name.
        description: str
            The eventhouse new description. Max length is 256 characters.
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/eventhouses/{}".format(workspace_id, eventhouse_id)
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

    # Update Eventhouse Definition
    def update_eventhouse_definition(self, workspace_id, eventhouse_id, parts, format=None, update_metadata=None):
        """Overrides the definition of the specified eventhouse.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        eventhouse_id: str uuid
            The eventhouse id. You can take it from Fabric URL
        parts: list
            The eventhouse definition parts. Use build_eventhouse_parts to build them from local files.
        format: str
            The definition format. Supported format: JSON.
        update_metadata: bool
            If True, the item metadata is updated with the .platform part.
        ### Returns
        ----
        Response object from requests library. 200 OK or 202 Accepted
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/eventhouses/{}/updateDefinition".format(workspace_id, eventhouse_id)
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

    # Build Eventhouse Definition Parts
    def build_eventhouse_parts(self, item_path, format="JSON"):
        """Builds the eventhouse definition parts from the files in a local folder.
        ### Parameters
        ----
        item_path: str
            Path to the local eventhouse folder.
        format: str
            JSON takes the root EventhouseProperties.json and .platform files.
            Git, editor and build folders are skipped.
        ### Returns
        ----
        List:
            A list of parts with path, Base64 payload and payloadType to use in update_eventhouse_definition.
        """
        if format not in ("JSON",):
            raise ValueError("Unsupported definition format: {}".format(format))
        if not os.path.isdir(item_path):
            raise NotADirectoryError("Eventhouse definition folder not found: {}".format(item_path))
        parts = []
        for root, dirs, files in os.walk(item_path):
            dirs[:] = sorted(d for d in dirs if d.lower() not in (".git", ".github", ".vs", ".vscode", ".pbi", "bin", "obj"))
            for name in sorted(files):
                full_path = os.path.join(root, name)
                relative_path = os.path.relpath(full_path, item_path).replace("\\", "/")
                is_root = "/" not in relative_path
                extension = os.path.splitext(name)[1].lower()
                if not (is_root and name in (".platform", "EventhouseProperties.json")):
                    continue
                with open(full_path, "rb") as file:
                    payload = base64.b64encode(file.read()).decode("ascii")
                parts.append({"path": relative_path, "payload": payload, "payloadType": "InlineBase64"})
        if not parts:
            raise ValueError("Eventhouse definition folder contains no matching files: {}".format(item_path))
        return sorted(parts, key=lambda part: part["path"])
