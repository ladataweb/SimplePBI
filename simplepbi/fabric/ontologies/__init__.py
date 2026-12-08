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

class Ontology():
    """Simple library to use the api and obtain ontologies item from it.
    """

    def __init__(self, token):
        """Create a simplePBI object to request fabric ontologies item API
        Args:
            token: String
                Bearer Token to use the Rest API
        """
        self.token = token

    # Create Ontology
    def create_ontology(self, workspace_id, displayName, description=None, definition=None, sensitivity_label_settings=None):
        """Creates an ontology in the specified workspace.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        displayName: str
            The ontology display name.
        description: str
            The ontology description. Max length is 256 characters.
        definition: dict
            The ontology definition with format and parts. Use build_ontology_parts to build the parts.
        sensitivity_label_settings: dict
            Sensitivity label settings of the item.
        ### Returns
        ----
        Response object from requests library. 201 Created or 202 Accepted
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/ontologies".format(workspace_id)
            body = {
                "displayName": displayName
            }
            if description != None:
                body["description"] = description
            if definition != None:
                body["definition"] = definition
            if sensitivity_label_settings != None:
                body["sensitivityLabelSettings"] = sensitivity_label_settings
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, data=json.dumps(body), headers=headers)
            res.raise_for_status()
            if res.status_code == 202:
                print("Request accepted, ontology provisioning in progress. Operation id: ", res.headers.get('x-ms-operation-id'))
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Delete Ontology
    def delete_ontology(self, workspace_id, ontology_id, hard_delete=None):
        """Deletes the specified ontology from the specified workspace.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        ontology_id: str uuid
            The ontology id. You can take it from Fabric URL
        hard_delete: bool
            If True, the ontology is permanently deleted. If None, Fabric default behavior is used.
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/ontologies/{}".format(workspace_id, ontology_id)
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

    # Get Ontology
    def get_ontology(self, workspace_id, ontology_id):
        """Returns properties of the specified ontology.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        ontology_id: str uuid
            The ontology id. You can take it from Fabric URL
        ### Returns
        ----
        Dict:
            A dictionary containing the ontology properties.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/ontologies/{}".format(workspace_id, ontology_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Get Ontology Definition
    def get_ontology_definition(self, workspace_id, ontology_id, format=None):
        """Returns the public definition of the specified ontology. Waits for the long running operation when needed.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        ontology_id: str uuid
            The ontology id. You can take it from Fabric URL
        format: str
            The definition format. TMDL for the new experience or JSON for the old experience; no API default is documented.
        ### Returns
        ----
        Dict:
            A dictionary containing the ontology definition.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/ontologies/{}/getDefinition".format(workspace_id, ontology_id)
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

    # List Ontologies
    def list_ontologies(self, workspace_id, recursive=None, root_folder_id=None, return_pandas=False):
        """Returns a list of ontologies in the specified workspace getting all the paginated results.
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
            A dictionary containing all the ontologies in the workspace.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/ontologies".format(workspace_id)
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

    # Update Ontology
    def update_ontology(self, workspace_id, ontology_id, displayName=None, description=None):
        """Updates the properties of the specified ontology.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        ontology_id: str uuid
            The ontology id. You can take it from Fabric URL
        displayName: str
            The ontology new display name.
        description: str
            The ontology new description. Max length is 256 characters.
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/ontologies/{}".format(workspace_id, ontology_id)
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

    # Update Ontology Definition
    def update_ontology_definition(self, workspace_id, ontology_id, parts, format=None, update_metadata=None):
        """Overrides the definition of the specified ontology.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        ontology_id: str uuid
            The ontology id. You can take it from Fabric URL
        parts: list
            The ontology definition parts. Use build_ontology_parts to build them from local files.
        format: str
            The definition format. TMDL for the new experience or JSON for the old experience; no API default is documented.
        update_metadata: bool
            If True, the item metadata is updated with the .platform part.
        ### Returns
        ----
        Response object from requests library. 200 OK or 202 Accepted
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/ontologies/{}/updateDefinition".format(workspace_id, ontology_id)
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

    # Create Ontology Version (beta)
    def create_ontology_version(self, workspace_id, ontology_id, displayName, description=None, creation_source=None):
        """Creates a snapshot of the current ontology definition. (Preview/beta API)
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        ontology_id: str uuid
            The ontology id. You can take it from Fabric URL
        displayName: str
            The version display name. Maximum length is 100 characters; it need not be unique.
        description: str
            The version description. Maximum length is 500 characters.
        creation_source: str
            The source creating the version. Options: Manual (service default), Automatic.
        ### Returns
        ----
        Response object from requests library. 201 Created or 202 Accepted
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/ontologies/{}/versions".format(workspace_id, ontology_id)
            params = {}
            params["beta"] = "true"
            body = {"displayName": displayName}
            if description != None:
                body["description"] = description
            if creation_source != None:
                body["creationSource"] = creation_source
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, data=json.dumps(body), headers=headers, params=params)
            res.raise_for_status()
            if res.status_code == 202:
                print("Request accepted, ontology version creation in progress. Operation id: ", res.headers.get('x-ms-operation-id'))
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Delete Ontology Version (beta)
    def delete_ontology_version(self, workspace_id, ontology_id, version_id):
        """Permanently deletes the specified ontology version. (Preview/beta API)
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        ontology_id: str uuid
            The ontology id. You can take it from Fabric URL
        version_id: str uuid
            The version id. You can take it from the list ontology versions response.
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/ontologies/{}/versions/{}".format(workspace_id, ontology_id, version_id)
            params = {}
            params["beta"] = "true"
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.delete(url, headers=headers, params=params)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Get Ontology Version (beta)
    def get_ontology_version(self, workspace_id, ontology_id, version_id):
        """Returns version metadata without snapshot content. (Preview/beta API)
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        ontology_id: str uuid
            The ontology id. You can take it from Fabric URL
        version_id: str uuid
            The version id. You can take it from the list ontology versions response.
        ### Returns
        ----
        Dict:
            A dictionary containing the operation result.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/ontologies/{}/versions/{}".format(workspace_id, ontology_id, version_id)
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

    # List Ontology Versions (beta)
    def list_ontology_versions(self, workspace_id, ontology_id, return_pandas=False):
        """Lists all ontology versions, newest first, without snapshot content. (Preview/beta API)
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        ontology_id: str uuid
            The ontology id. You can take it from Fabric URL
        return_pandas: bool
            If True, returns a pandas DataFrame. Default is False, returns a dictionary.
        ### Returns
        ----
        Dict or pandas.DataFrame:
            All paginated results, optionally as a pandas DataFrame.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/ontologies/{}/versions".format(workspace_id, ontology_id)
            params = {}
            params["beta"] = "true"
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

    # Restore Ontology Version (beta)
    def restore_ontology_version(self, workspace_id, ontology_id, version_id, options=None):
        """Restores the selected snapshot over the current ontology definition. (Preview/beta API)
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        ontology_id: str uuid
            The ontology id. You can take it from Fabric URL
        version_id: str uuid
            The version id. You can take it from the list ontology versions response.
        options: dict
            Item-type-defined import options controlling how the stored definition is applied.
        ### Returns
        ----
        Response object from requests library. 200 OK or 202 Accepted
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/ontologies/{}/versions/{}/restore".format(workspace_id, ontology_id, version_id)
            params = {}
            params["beta"] = "true"
            body = {}
            if options != None:
                body["options"] = options
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, data=json.dumps(body), headers=headers, params=params)
            res.raise_for_status()
            if res.status_code == 202:
                print("Request accepted, ontology version restoration in progress. Operation id: ", res.headers.get('x-ms-operation-id'))
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Update Ontology Version (beta)
    def update_ontology_version(self, workspace_id, ontology_id, version_id, displayName=None, description=None):
        """Updates version metadata without changing snapshot content. (Preview/beta API)
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        ontology_id: str uuid
            The ontology id. You can take it from Fabric URL
        version_id: str uuid
            The version id. You can take it from the list ontology versions response.
        displayName: str
            The new version display name. Maximum length is 100 characters.
        description: str
            The version description. Maximum length is 500 characters.
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/ontologies/{}/versions/{}".format(workspace_id, ontology_id, version_id)
            params = {}
            params["beta"] = "true"
            body = {}
            if displayName != None:
                body["displayName"] = displayName
            if description != None:
                body["description"] = description
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.patch(url, data=json.dumps(body), headers=headers, params=params)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Build Ontology Definition Parts
    def build_ontology_parts(self, item_path, format="tmdl"):
        """Builds the ontology definition parts from the files in a local folder.
        ### Parameters
        ----
        item_path: str
            Path to the local ontology folder.
        format: str
            The local file format: tmdl (default) for the new experience or json for the old experience.
            TMDL includes documented root .tmdl files and tables/metrics/entities/namespaces/rules .tmdl parts.
            JSON includes definition.json and documented EntityTypes/RelationshipTypes definition and configuration parts.
            Both formats include root .platform when present. Git, editor and build folders are skipped.
        ### Returns
        ----
        List:
            Sorted parts with path, Base64 payload and payloadType to use in update_ontology_definition.
        """
        if format not in ("tmdl", "json"):
            raise ValueError("format must be 'tmdl' or 'json'")
        if not os.path.isdir(item_path):
            raise NotADirectoryError("Ontology definition folder not found: {}".format(item_path))
        parts = []
        for root, dirs, files in os.walk(item_path):
            dirs[:] = sorted(d for d in dirs if d.lower() not in (".git", ".github", ".vs", ".vscode", ".pbi", "bin", "obj"))
            for name in sorted(files):
                full_path = os.path.join(root, name)
                relative_path = os.path.relpath(full_path, item_path).replace("\\", "/")
                segments = relative_path.split("/")
                matches = relative_path == ".platform"
                if format == "tmdl":
                    matches = matches or relative_path in ("database.tmdl", "model.tmdl", "relationships.tmdl", "expressions.tmdl", "entityRelationships.tmdl") or (
                        len(segments) == 2 and segments[0] in ("tables", "metrics", "entities", "namespaces", "rules") and name.endswith(".tmdl"))
                else:
                    matches = matches or relative_path == "definition.json" or (
                        len(segments) == 3 and segments[0] in ("EntityTypes", "RelationshipTypes") and name == "definition.json") or (
                        len(segments) == 4 and segments[0] == "EntityTypes" and (
                            segments[2] == "DataBindings" and name.endswith(".json") or
                            segments[2] == "Documents" and name.startswith("document") and name.endswith(".json") and name[8:-5].isdigit() or
                            segments[2] in ("Overviews", "ResourceLinks") and name == "definition.json")) or (
                        len(segments) == 4 and segments[0] == "RelationshipTypes" and segments[2] == "Contextualizations" and name.endswith(".json"))
                if not matches:
                    continue
                with open(full_path, "rb") as file:
                    payload = base64.b64encode(file.read()).decode("ascii")
                parts.append({"path": relative_path, "payload": payload, "payloadType": "InlineBase64"})
        if not parts:
            raise ValueError("Ontology definition folder contains no matching files: {}".format(item_path))
        return sorted(parts, key=lambda part: part["path"])
