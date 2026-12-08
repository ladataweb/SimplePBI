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

import json
import requests
from simplepbi import utils
import pandas as pd
from simplepbi.fabric.core import LongRunningOperations
class Report():
    """Simple library to use the api and obtain reports item from it.
    """

    def __init__(self, token):
        """Create a simplePBI object to request fabric reports item API
        Args:
            token: String
                Bearer Token to use the Rest API
        """
        self.token = token

    def get_report(self, workspace_id, report_id):
        """Returns properties of the specified report.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        report_id: str uuid
            The report id. You can take it from PBI Service URL
        ### Returns
        ----
        Dict:
            A dictionary containing a report in the workspace.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/reports/{}".format(workspace_id, report_id)
            res = requests.get(url, headers={'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)})
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    def list_reports(self, workspace_id):
        """Returns a list of reports in the specified workspace.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        ### Returns
        ----
        Dict:
            A dictionary containing all the reports in the workspace.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/reports".format(workspace_id)
            res = requests.get(url, headers={'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)})
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    def delete_report(self, workspace_id, report_id):
        """Deletes the specified report from the specified workspace.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        report_id: str uuid
            The report id. You can take it from PBI Service URL
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/reports/{}".format(workspace_id, report_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.delete(url, headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)    
    def get_report_definition(self, workspace_id, report_id):
        """Returns the definition of the specified report.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        report_id: str uuid
            The report id. You can take it from PBI Service URL
        ### Returns
        ----
        Dict:
            A dictionary containing the definition of the report.
        """
        try:
            op = LongRunningOperations(self.token)
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/reports/{}/getDefinition".format(workspace_id, report_id)
            res = requests.post(url, headers={'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)})
            res.raise_for_status()
            opid = res.headers["x-ms-operation-id"]
            status="Running"
            while status == "Running":
                try:                    
                    ope = op.get_operation_state(opid)
                    status = json.loads(ope)["status"]                    
                except Exception as e:
                    print("Error while checking operation status: ", e)
                    break
            model = op.get_operation_result(opid)
            print("Operation completed with status: ", status)
            return json.loads(model)
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Create Report in Workspace
    def create_report(self, workspace_id, displayName, description=None, definition=None, creation_payload=None, folder_id=None, sensitivity_label_settings=None):
        """Creates a report in the specified workspace. Either definition or creation_payload is required, you can't use both at the same time.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        displayName: str
            The report display name. The display name must follow naming rules according to item type.
        description: str
            The report description. Max length is 256 characters.
        definition: dict
            The report public definition like {"parts": [...]}. You can build the parts with simplepbi.fabric.core.Items(token).build_report_parts
        creation_payload: dict
            Creates an empty report connected to an existing semantic model.
            E.g: {"semanticModelReference": {"referenceType": "ById", "itemId": "semantic_model_id", "workspaceId": "workspace_id"}}
        folder_id: str uuid
            The folder id. If not specified, the report is created in the workspace root.
        sensitivity_label_settings: dict
            The sensitivity label settings for the report.
        ### Returns
        ----
        Response object from requests library. 201 Created or 202 Accepted
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/reports".format(workspace_id)
            body = {
                "displayName": displayName
            }
            if description != None:
                body["description"] = description
            if definition != None:
                body["definition"] = definition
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
                print("Request accepted, report provisioning in progress. Operation id: ", res.headers.get('x-ms-operation-id'))
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Update Report in Workspace
    def update_report(self, workspace_id, report_id, displayName=None, description=None):
        """Updates the properties of the specified report.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        report_id: str uuid
            The report id. You can take it from Fabric URL
        displayName: str
            The report new display name.
        description: str
            The report new description. Max length is 256 characters.
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/reports/{}".format(workspace_id, report_id)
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

    # Update Report Definition
    def update_report_definition(self, workspace_id, report_id, parts, update_metadata=None):
        """Overrides the definition of the specified report. It doesn't affect its sensitivity label.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        report_id: str uuid
            The report id. You can take it from Fabric URL
        parts: list
            The report definition parts. You can build them with simplepbi.fabric.core.Items(token).build_report_parts
        update_metadata: bool
            If True, the item metadata is updated with the .platform part.
        ### Returns
        ----
        Response object from requests library. 200 OK or 202 Accepted
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/reports/{}/updateDefinition".format(workspace_id, report_id)
            params = {}
            if update_metadata != None:
                params["updateMetadata"] = str(update_metadata).lower()
            body = {
                "definition": {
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

    def save_report_definition_local(self, workspace_id, report_id, path, report_connection=None):
        """Saves the report files consistency to the local filesystem. Specify if pbir should read live connection or import
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        report_id: str uuid
            The report id. You can take it from PBI Service URL
        path: str
            The local filesystem path where the semantic model files will be saved. Like C:/Users/user/Repository/Workspace
        report_connection: str
            The connection type of the report. E.g., 'LiveConnection' or 'Import' by default it's LiveConnection    
        ### Returns
        ----
            A print with the stored files in the local filesystem path.
        """ 
        rpt = self.get_report(workspace_id, report_id)
        report_name = rpt["displayName"]
        parts = self.get_report_definition(workspace_id, report_id)
        utils.save_files_from_api_response(parts, path, report_name, "report", report_connection)