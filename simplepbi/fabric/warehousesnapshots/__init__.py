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

class WarehouseSnapshot():
    """Simple library to use the api and obtain warehousesnapshots item from it.
    """

    def __init__(self, token):
        """Create a simplePBI object to request fabric warehousesnapshots item API
        Args:
            token: String
                Bearer Token to use the Rest API
        """
        self.token = token

    # Create Warehouse Snapshot
    def create_warehouse_snapshot(self, workspace_id, displayName, description=None, creation_payload=None, folder_id=None, sensitivity_label_settings=None):
        """Creates a warehouse snapshot in the specified workspace.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        displayName: str
            The warehouse snapshot display name.
        description: str
            The warehouse snapshot description. Max length is 256 characters.
        creation_payload: dict
            Creation settings: parentWarehouseId and optional snapshotDateTime in UTC (YYYY-MM-DDTHH:mm:ssZ).
        folder_id: str uuid
            The destination folder id. If not specified, the warehouse snapshot is created in the workspace root.
        sensitivity_label_settings: dict
            Sensitivity label settings of the item.
        ### Returns
        ----
        Response object from requests library. 201 Created or 202 Accepted
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/warehouseSnapshots".format(workspace_id)
            body = {
                "displayName": displayName
            }
            if description != None:
                body["description"] = description
            if creation_payload != None:
                body["creationPayload"] = creation_payload
            if folder_id != None:
                body["folderId"] = folder_id
            if sensitivity_label_settings != None:
                body["sensitivityLabelSettings"] = sensitivity_label_settings
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, data=json.dumps(body), headers=headers)
            res.raise_for_status()
            if res.status_code == 202:
                print("Request accepted, warehouse snapshot provisioning in progress. Operation id: ", res.headers.get('x-ms-operation-id'))
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Delete Warehouse Snapshot
    def delete_warehouse_snapshot(self, workspace_id, warehouse_snapshot_id, hard_delete=None):
        """Deletes the specified warehouse snapshot from the specified workspace.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        warehouse_snapshot_id: str uuid
            The warehouse snapshot id. You can take it from Fabric URL
        hard_delete: bool
            If True, the warehouse snapshot is permanently deleted. If None, Fabric default behavior is used.
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/warehouseSnapshots/{}".format(workspace_id, warehouse_snapshot_id)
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

    # Get Warehouse Snapshot
    def get_warehouse_snapshot(self, workspace_id, warehouse_snapshot_id):
        """Returns properties of the specified warehouse snapshot.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        warehouse_snapshot_id: str uuid
            The warehouse snapshot id. You can take it from Fabric URL
        ### Returns
        ----
        Dict:
            A dictionary containing the warehouse snapshot properties.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/warehouseSnapshots/{}".format(workspace_id, warehouse_snapshot_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # List Warehouse Snapshots
    def list_warehouse_snapshots(self, workspace_id, recursive=None, root_folder_id=None, return_pandas=False):
        """Returns a list of warehouse snapshots in the specified workspace getting all the paginated results.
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
            A dictionary containing all the warehouse snapshots in the workspace.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/warehouseSnapshots".format(workspace_id)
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

    # Update Warehouse Snapshot
    def update_warehouse_snapshot(self, workspace_id, warehouse_snapshot_id, displayName=None, description=None, properties=None):
        """Updates the properties of the specified warehouse snapshot.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        warehouse_snapshot_id: str uuid
            The warehouse snapshot id. You can take it from Fabric URL
        displayName: str
            The warehouse snapshot new display name.
        description: str
            The warehouse snapshot new description. Max length is 256 characters.
        properties: dict
            Snapshot settings, using snapshotDateTime in UTC (YYYY-MM-DDTHH:mm:ssZ).
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/warehouseSnapshots/{}".format(workspace_id, warehouse_snapshot_id)
            body = {}
            if displayName != None:
                body["displayName"] = displayName
            if description != None:
                body["description"] = description
            if properties != None:
                body["properties"] = properties
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.patch(url, data=json.dumps(body), headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

