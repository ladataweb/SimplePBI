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

class Eventstream():
    """Simple library to use the api and obtain eventstreams item from it.
    """

    def __init__(self, token):
        """Create a simplePBI object to request fabric eventstreams item API
        Args:
            token: String
                Bearer Token to use the Rest API
        """
        self.token = token

    # Create Eventstream
    def create_eventstream(self, workspace_id, displayName, description=None, definition=None, folder_id=None, sensitivity_label_settings=None):
        """Creates an eventstream in the specified workspace.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        displayName: str
            The eventstream display name.
        description: str
            The eventstream description. Max length is 256 characters.
        definition: dict
            The eventstream definition with parts and an optional format. Use build_eventstream_parts to build the parts.
        folder_id: str uuid
            The destination folder id. If not specified, the eventstream is created in the workspace root.
        sensitivity_label_settings: dict
            Sensitivity label settings of the item.
        ### Returns
        ----
        Response object from requests library. 201 Created or 202 Accepted
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/eventstreams".format(workspace_id)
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
                print("Request accepted, eventstream provisioning in progress. Operation id: ", res.headers.get('x-ms-operation-id'))
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Delete Eventstream
    def delete_eventstream(self, workspace_id, eventstream_id, hard_delete=None):
        """Deletes the specified eventstream from the specified workspace.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        eventstream_id: str uuid
            The eventstream id. You can take it from Fabric URL
        hard_delete: bool
            If True, the eventstream is permanently deleted. If None, Fabric default behavior is used.
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/eventstreams/{}".format(workspace_id, eventstream_id)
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

    # Get Eventstream
    def get_eventstream(self, workspace_id, eventstream_id):
        """Returns properties of the specified eventstream.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        eventstream_id: str uuid
            The eventstream id. You can take it from Fabric URL
        ### Returns
        ----
        Dict:
            A dictionary containing the eventstream properties.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/eventstreams/{}".format(workspace_id, eventstream_id)
            res = requests.get(url, headers={'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)})
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Get Eventstream Definition
    def get_eventstream_definition(self, workspace_id, eventstream_id, format=None):
        """Returns the public definition of the specified eventstream. Waits for the long running operation when needed.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        eventstream_id: str uuid
            The eventstream id. You can take it from Fabric URL
        format: str
            The eventstream definition format.
        ### Returns
        ----
        Dict:
            A dictionary containing the eventstream definition.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/eventstreams/{}/getDefinition".format(workspace_id, eventstream_id)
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

    # List Eventstreams
    def list_eventstreams(self, workspace_id, recursive=None, root_folder_id=None, return_pandas=False):
        """Returns a list of eventstreams in the specified workspace getting all the paginated results.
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
            A dictionary containing all the eventstreams in the workspace.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/eventstreams".format(workspace_id)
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

    # Update Eventstream
    def update_eventstream(self, workspace_id, eventstream_id, displayName=None, description=None):
        """Updates the properties of the specified eventstream.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        eventstream_id: str uuid
            The eventstream id. You can take it from Fabric URL
        displayName: str
            The eventstream new display name.
        description: str
            The eventstream new description. Max length is 256 characters.
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/eventstreams/{}".format(workspace_id, eventstream_id)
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

    # Update Eventstream Definition
    def update_eventstream_definition(self, workspace_id, eventstream_id, parts, format=None, update_metadata=None):
        """Overrides the definition of the specified eventstream.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        eventstream_id: str uuid
            The eventstream id. You can take it from Fabric URL
        parts: list
            The eventstream definition parts. Use build_eventstream_parts to build them from local files.
        format: str
            The eventstream definition format.
        update_metadata: bool
            If True, the item metadata is updated with the .platform part.
        ### Returns
        ----
        Response object from requests library. 200 OK or 202 Accepted
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/eventstreams/{}/updateDefinition".format(workspace_id, eventstream_id)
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

    # Build Eventstream Definition Parts
    def build_eventstream_parts(self, item_path, format="eventstream"):
        """Builds the eventstream definition parts from the files in a local folder.
        ### Parameters
        ----
        item_path: str
            Path to the local eventstream folder.
        format: str
            The definition format, eventstream. Includes root eventstream.json,
            eventstreamProperties.json and .platform files.
        ### Returns
        ----
        List:
            A list of parts with path, Base64 payload and payloadType to use in update_eventstream_definition.
        """
        if format != "eventstream":
            raise ValueError("format must be 'eventstream'")
        if not os.path.isdir(item_path):
            raise NotADirectoryError("Eventstream definition folder not found: {}".format(item_path))
        parts = []
        for root, dirs, files in os.walk(item_path):
            dirs[:] = sorted(d for d in dirs if d.lower() not in (".git", ".github", ".vs", ".vscode", ".pbi", "bin", "obj"))
            for name in sorted(files):
                full_path = os.path.join(root, name)
                relative_path = os.path.relpath(full_path, item_path).replace("\\", "/")
                if relative_path not in (".platform", "eventstream.json", "eventstreamProperties.json"):
                    continue
                with open(full_path, "rb") as file:
                    payload = base64.b64encode(file.read()).decode("ascii")
                parts.append({"path": relative_path, "payload": payload, "payloadType": "InlineBase64"})
        if not parts:
            raise ValueError("Eventstream definition folder contains no matching files: {}".format(item_path))
        return parts

    # Get Eventstream Destination
    def get_eventstream_destination(self, workspace_id, eventstream_id, destination_id):
        """Returns the eventstream destination.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        eventstream_id: str uuid
            The eventstream id. You can take it from Fabric URL
        destination_id: str uuid
            The destination id. You can take it from Fabric URL
        ### Returns
        ----
        Dict: The requested eventstream information.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/eventstreams/{}/destinations/{}".format(workspace_id, eventstream_id, destination_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Get Eventstream Destination Connection
    def get_eventstream_destination_connection(self, workspace_id, eventstream_id, destination_id):
        """Returns the eventstream destination connection.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        eventstream_id: str uuid
            The eventstream id. You can take it from Fabric URL
        destination_id: str uuid
            The destination id. You can take it from Fabric URL
        ### Returns
        ----
        Dict: The requested eventstream information.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/eventstreams/{}/destinations/{}/connection".format(workspace_id, eventstream_id, destination_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Get Eventstream Source
    def get_eventstream_source(self, workspace_id, eventstream_id, source_id):
        """Returns the eventstream source.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        eventstream_id: str uuid
            The eventstream id. You can take it from Fabric URL
        source_id: str uuid
            The source id. You can take it from Fabric URL
        ### Returns
        ----
        Dict: The requested eventstream information.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/eventstreams/{}/sources/{}".format(workspace_id, eventstream_id, source_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Get Eventstream Source Connection
    def get_eventstream_source_connection(self, workspace_id, eventstream_id, source_id):
        """Returns the eventstream source connection.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        eventstream_id: str uuid
            The eventstream id. You can take it from Fabric URL
        source_id: str uuid
            The source id. You can take it from Fabric URL
        ### Returns
        ----
        Dict: The requested eventstream information.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/eventstreams/{}/sources/{}/connection".format(workspace_id, eventstream_id, source_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Get Eventstream Topology
    def get_eventstream_topology(self, workspace_id, eventstream_id):
        """Returns the eventstream topology.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        eventstream_id: str uuid
            The eventstream id. You can take it from Fabric URL
        ### Returns
        ----
        Dict: The requested eventstream information.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/eventstreams/{}/topology".format(workspace_id, eventstream_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Pause Eventstream
    def pause_eventstream(self, workspace_id, eventstream_id):
        """Pauses all supported eventstream sources and destinations.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        eventstream_id: str uuid
            The eventstream id. You can take it from Fabric URL
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/eventstreams/{}/pause".format(workspace_id, eventstream_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Pause Eventstream Destination
    def pause_eventstream_destination(self, workspace_id, eventstream_id, destination_id):
        """Pauses the eventstream destination.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        eventstream_id: str uuid
            The eventstream id. You can take it from Fabric URL
        destination_id: str uuid
            The destination id. You can take it from Fabric URL
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/eventstreams/{}/destinations/{}/pause".format(workspace_id, eventstream_id, destination_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Pause Eventstream Source
    def pause_eventstream_source(self, workspace_id, eventstream_id, source_id):
        """Pauses the eventstream source.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        eventstream_id: str uuid
            The eventstream id. You can take it from Fabric URL
        source_id: str uuid
            The source id. You can take it from Fabric URL
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/eventstreams/{}/sources/{}/pause".format(workspace_id, eventstream_id, source_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Resume Eventstream
    def resume_eventstream(self, workspace_id, eventstream_id, start_type, custom_start_date_time=None):
        """Resumes all supported eventstream sources and destinations.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        eventstream_id: str uuid
            The eventstream id. You can take it from Fabric URL
        start_type: str
            The start type: Now, WhenLastStopped, or CustomTime.
        custom_start_date_time: str
            The custom start time in UTC, in YYYY-MM-DDTHH:mm:ssZ format.
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/eventstreams/{}/resume".format(workspace_id, eventstream_id)
            body = {"startType": start_type}
            if custom_start_date_time != None:
                body["customStartDateTime"] = custom_start_date_time
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, data=json.dumps(body), headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Resume Eventstream Destination
    def resume_eventstream_destination(self, workspace_id, eventstream_id, destination_id, start_type, custom_start_date_time=None):
        """Resumes the eventstream destination.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        eventstream_id: str uuid
            The eventstream id. You can take it from Fabric URL
        destination_id: str uuid
            The destination id. You can take it from Fabric URL
        start_type: str
            The start type: Now, WhenLastStopped, or CustomTime.
        custom_start_date_time: str
            The custom start time in UTC, in YYYY-MM-DDTHH:mm:ssZ format.
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/eventstreams/{}/destinations/{}/resume".format(workspace_id, eventstream_id, destination_id)
            body = {"startType": start_type}
            if custom_start_date_time != None:
                body["customStartDateTime"] = custom_start_date_time
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, data=json.dumps(body), headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Resume Eventstream Source
    def resume_eventstream_source(self, workspace_id, eventstream_id, source_id, start_type, custom_start_date_time=None):
        """Resumes the eventstream source.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        eventstream_id: str uuid
            The eventstream id. You can take it from Fabric URL
        source_id: str uuid
            The source id. You can take it from Fabric URL
        start_type: str
            The start type: Now, WhenLastStopped, or CustomTime.
        custom_start_date_time: str
            The custom start time in UTC, in YYYY-MM-DDTHH:mm:ssZ format.
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/eventstreams/{}/sources/{}/resume".format(workspace_id, eventstream_id, source_id)
            body = {"startType": start_type}
            if custom_start_date_time != None:
                body["customStartDateTime"] = custom_start_date_time
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, data=json.dumps(body), headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

