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
class OrgApp():
    """Simple library to use the api and obtain organizational apps from it.
    """

    def __init__(self, token):
        """Create a simplePBI object to request fabric orgApps item API
        Args:
            token: String
                Bearer Token to use the Rest API
        """
        self.token = token

    def get_orgApp(self, workspace_id, orgApp_id):
        """Returns properties of the specified orgApp.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        orgApp_id: str uuid
            The orgApp id. You can take it from PBI Service URL
        ### Returns
        ----
        Dict:
            A dictionary containing a orgApp in the workspace.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/orgApps/{}".format(workspace_id, orgApp_id)
            res = requests.get(url, headers={'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)})
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    def list_orgApps(self, workspace_id):
        """Returns a list of orgApps in the specified workspace.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        ### Returns
        ----
        Dict:
            A dictionary containing all the orgApps in the workspace.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/orgApps".format(workspace_id)
            res = requests.get(url, headers={'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)})
            res.raise_for_status()
            data = res.json()
            while 'continuationToken' in data and data['continuationToken'] != None:
                url = "https://api.fabric.microsoft.com/v1/workspaces/{}/orgApps?continuationToken={}".format(workspace_id, data['continuationToken'])
                res = requests.get(url, headers={'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)})
                res.raise_for_status()
                data.update(res.json())
                data.pop('continuationToken')
            return data
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    def delete_orgApp(self, workspace_id, orgApp_id):
        """Deletes the specified orgApp from the specified workspace.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        orgApp_id: str uuid
            The orgApp id. You can take it from PBI Service URL
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/orgApps/{}".format(workspace_id, orgApp_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.delete(url, headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)    

    def get_orgApp_definition(self, workspace_id, orgApp_id):
        """Returns the definition of the specified orgApp.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        orgApp_id: str uuid
            The orgApp id. You can take it from PBI Service URL
        ### Returns
        ----
        Dict:
            A dictionary containing the definition of the orgApp.
        """
        try:
            op = LongRunningOperations(self.token)
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/orgApps/{}/getDefinition".format(workspace_id, orgApp_id)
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

    def create_orgApp(self, workspace_id, displayName, description=None):
        """Creates a orgApp in the specified workspace.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        displayName: str
            The orgApp display name. The display name must follow naming rules according to item type.
        description: str
            The orgApp description. Max length is 256 characters.
        ### Returns
        ----
        Response object from requests library. 201 or 202 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/orgApps".format(workspace_id)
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

    def update_orgApp(self, workspace_id, orgApp_id, displayName=None, description=None):
        """Updates the specified orgApp in the specified workspace.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        orgApp_id: str uuid
            The orgApp id. You can take it from PBI Service URL
        displayName: str
            The orgApp display name. The display name must follow naming rules according to item type.
        description: str
            The orgApp description. Max length is 256 characters.
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/orgApps/{}".format(workspace_id, orgApp_id)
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

    def get_orgAppAudiences(self, workspace_id, orgAppAudiences_id):
        """Returns properties of the specified orgAppAudiences.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        orgAppAudiences_id: str uuid
            The orgAppAudiences id. You can take it from PBI Service URL
        ### Returns
        ----
        Dict:
            A dictionary containing a orgAppAudiences in the workspace.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/orgAppAudiencess/{}".format(workspace_id, orgAppAudiences_id)
            res = requests.get(url, headers={'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)})
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    def list_orgAppAudiencess(self, workspace_id):
        """Returns a list of orgAppAudiencess in the specified workspace.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        ### Returns
        ----
        Dict:
            A dictionary containing all the orgAppAudiencess in the workspace.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/orgAppAudiencess".format(workspace_id)
            res = requests.get(url, headers={'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)})
            res.raise_for_status()
            data = res.json()
            while 'continuationToken' in data and data['continuationToken'] != None:
                url = "https://api.fabric.microsoft.com/v1/workspaces/{}/orgAppAudiencess?continuationToken={}".format(workspace_id, data['continuationToken'])
                res = requests.get(url, headers={'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)})
                res.raise_for_status()
                data.update(res.json())
                data.pop('continuationToken')
            return data
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    def delete_orgAppAudiences(self, workspace_id, orgAppAudiences_id):
        """Deletes the specified orgAppAudiences from the specified workspace.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        orgAppAudiences_id: str uuid
            The orgAppAudiences id. You can take it from PBI Service URL
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/orgAppAudiencess/{}".format(workspace_id, orgAppAudiences_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.delete(url, headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)    

    def get_orgAppAudiences_definition(self, workspace_id, orgAppAudiences_id):
        """Returns the definition of the specified orgAppAudiences.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        orgAppAudiences_id: str uuid
            The orgAppAudiences id. You can take it from PBI Service URL
        ### Returns
        ----
        Dict:
            A dictionary containing the definition of the orgAppAudiences.
        """
        try:
            op = LongRunningOperations(self.token)
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/orgAppAudiencess/{}/getDefinition".format(workspace_id, orgAppAudiences_id)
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

    def create_orgAppAudiences(self, workspace_id, displayName, description=None):
        """Creates a orgAppAudiences in the specified workspace.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        displayName: str
            The orgAppAudiences display name. The display name must follow naming rules according to item type.
        description: str
            The orgAppAudiences description. Max length is 256 characters.
        ### Returns
        ----
        Response object from requests library. 201 or 202 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/orgAppAudiencess".format(workspace_id)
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

    def update_orgAppAudiences(self, workspace_id, orgAppAudiences_id, displayName=None, description=None):
        """Updates the specified orgAppAudiences in the specified workspace.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        orgAppAudiences_id: str uuid
            The orgAppAudiences id. You can take it from PBI Service URL
        displayName: str
            The orgAppAudiences display name. The display name must follow naming rules according to item type.
        description: str
            The orgAppAudiences description. Max length is 256 characters.
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/orgAppAudiencess/{}".format(workspace_id, orgAppAudiences_id)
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

    def save_orgApp_definition_local(self, workspace_id, orgApp_id, path):
        """Saves the semantic_model files consistency to the local filesystem. Specify if pbir should read live connection or import
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        orgApp_id: str uuid
            The orgApp id. You can take it from PBI Service URL
        path: str
            The local filesystem path where the semantic model files will be saved. Like C:/Users/user/Repository/Workspace
        ### Returns
        ----
            A print with the stored files in the local filesystem path.
        """ 
        orgapp = self.get_orgApp(workspace_id, orgApp_id)
        orgApp_name = orgapp["displayName"]
        parts = self.get_orgApp_definition(workspace_id, orgApp_id)
        utils.save_files_from_api_response(parts, path, orgApp_name, "OrgApp")