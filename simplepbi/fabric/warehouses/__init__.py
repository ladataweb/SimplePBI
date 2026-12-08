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

class Warehouse():
    """Simple library to use the api and obtain warehouses item from it.
    """

    def __init__(self, token):
        """Create a simplePBI object to request fabric warehouses item API
        Args:
            token: String
                Bearer Token to use the Rest API
        """
        self.token = token

    # Create Warehouse in Workspace
    def create_warehouse(self, workspace_id, displayName, description=None, creation_payload=None, definition=None, folder_id=None, sensitivity_label_settings=None):
        """Creates a warehouse in the specified workspace.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        displayName: str
            The warehouse display name.
        description: str
            The warehouse description. Max length is 256 characters.
        creation_payload: dict
            Creation settings such as collationType. Cannot be used with definition.
        definition: dict
            The warehouse definition with format and parts. Use build_warehouse_parts to build the parts.
        folder_id: str uuid
            The destination folder id. If not specified, the warehouse is created in the workspace root.
        sensitivity_label_settings: dict
            Sensitivity label settings of the item.
        ### Returns
        ----
        Response object from requests library. 201 Created or 202 Accepted
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/warehouses".format(workspace_id)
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
                print("Request accepted, warehouse provisioning in progress. Operation id: ", res.headers.get('x-ms-operation-id'))
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Delete Warehouse in Workspace
    def delete_warehouse(self, workspace_id, warehouse_id, hard_delete=None):
        """Deletes the specified warehouse from the specified workspace.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        warehouse_id: str uuid
            The warehouse id. You can take it from Fabric URL
        hard_delete: bool
            If True, the warehouse is permanently deleted. If None, Fabric default behavior is used.
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/warehouses/{}".format(workspace_id, warehouse_id)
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

    # Get Warehouse Connection String
    def get_connection_string(self, workspace_id, warehouse_id, guest_tenant_id=None, private_link_type=None):
        """Returns the SQL connection string of the specified warehouse.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        warehouse_id: str uuid
            The warehouse id. You can take it from Fabric URL
        guest_tenant_id: str uuid
            The guest tenant id when the user tenant is different from the warehouse tenant.
        private_link_type: str
            The private link type. Options: None, Workspace
        ### Returns
        ----
        Dict:
            A dictionary containing the connectionString.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/warehouses/{}/connectionString".format(workspace_id, warehouse_id)
            params = {}
            if guest_tenant_id != None:
                params["guestTenantId"] = guest_tenant_id
            if private_link_type != None:
                params["privateLinkType"] = private_link_type
            res = requests.get(url, headers={'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}, params=params)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Get Warehouse in Workspace
    def get_warehouse(self, workspace_id, warehouse_id):
        """Returns properties of the specified warehouse.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        warehouse_id: str uuid
            The warehouse id. You can take it from Fabric URL
        ### Returns
        ----
        Dict:
            A dictionary containing the warehouse properties.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/warehouses/{}".format(workspace_id, warehouse_id)
            res = requests.get(url, headers={'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)})
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Get Warehouse Definition
    def get_warehouse_definition(self, workspace_id, warehouse_id, format=None):
        """Returns the public definition of the specified warehouse. Waits for the long running operation when needed.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        warehouse_id: str uuid
            The warehouse id. You can take it from Fabric URL
        format: str
            The definition format. Options: sqlproj (default), dacpac
        ### Returns
        ----
        Dict:
            A dictionary containing the warehouse definition.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/warehouses/{}/getDefinition".format(workspace_id, warehouse_id)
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

    # List Warehouses in Workspace
    def list_warehouses(self, workspace_id, recursive=None, root_folder_id=None, return_pandas=False):
        """Returns a list of warehouses in the specified workspace getting all the paginated results.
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
            A dictionary containing all the warehouses in the workspace.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/warehouses".format(workspace_id)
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

    # Update Warehouse in Workspace
    def update_warehouse(self, workspace_id, warehouse_id, displayName=None, description=None):
        """Updates the properties of the specified warehouse.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        warehouse_id: str uuid
            The warehouse id. You can take it from Fabric URL
        displayName: str
            The warehouse new display name.
        description: str
            The warehouse new description. Max length is 256 characters.
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/warehouses/{}".format(workspace_id, warehouse_id)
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

    # Update Warehouse Definition
    def update_warehouse_definition(self, workspace_id, warehouse_id, parts, format="sqlproj", update_metadata=None):
        """Overrides the definition of the specified warehouse.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        warehouse_id: str uuid
            The warehouse id. You can take it from Fabric URL
        parts: list
            The warehouse definition parts. Use build_warehouse_parts to build them from local files.
        format: str
            The definition format. Options: sqlproj (default), dacpac
        update_metadata: bool
            If True, the item metadata is updated with the .platform part.
        ### Returns
        ----
        Response object from requests library. 200 OK or 202 Accepted
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/warehouses/{}/updateDefinition".format(workspace_id, warehouse_id)
            params = {}
            if update_metadata != None:
                params["updateMetadata"] = str(update_metadata).lower()
            body = {
                "definition": {
                    "format": format,
                    "parts": parts
                }
            }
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

    # Build Warehouse Definition Parts
    def build_warehouse_parts(self, item_path, format="sqlproj"):
        """Builds the warehouse definition parts from the files in a local folder.
        ### Parameters
        ----
        item_path: str
            Path to the local warehouse folder.
        format: str
            The definition format. sqlproj (default) takes the root .sqlproj and all .sql files. dacpac takes the root .dacpac file.
            Both formats take the root .platform file. Git, editor and build folders are skipped.
        ### Returns
        ----
        List:
            A list of parts with path, Base64 payload and payloadType to use in update_warehouse_definition.
        """
        if format not in ("sqlproj", "dacpac"):
            raise ValueError("format must be 'sqlproj' or 'dacpac'")
        if not os.path.isdir(item_path):
            raise NotADirectoryError("Warehouse definition folder not found: {}".format(item_path))
        parts = []
        for root, dirs, files in os.walk(item_path):
            dirs[:] = sorted(d for d in dirs if d.lower() not in (".git", ".github", ".vs", ".vscode", ".pbi", "bin", "obj"))
            for name in sorted(files):
                full_path = os.path.join(root, name)
                relative_path = os.path.relpath(full_path, item_path).replace("\\", "/")
                is_root = "/" not in relative_path
                extension = os.path.splitext(name)[1].lower()
                if not (is_root and name == ".platform" or
                        format == "sqlproj" and (extension == ".sql" or is_root and extension == ".sqlproj") or
                        format == "dacpac" and is_root and extension == ".dacpac"):
                    continue
                with open(full_path, "rb") as file:
                    payload = base64.b64encode(file.read()).decode("ascii")
                parts.append({"path": relative_path, "payload": payload, "payloadType": "InlineBase64"})
        if not parts:
            raise ValueError("Warehouse definition folder contains no matching files: {}".format(item_path))
        return parts
