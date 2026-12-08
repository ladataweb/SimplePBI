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
import re
import base64
class SemanticModels():
    """Simple library to use the api and obtain semantic models item from it.
    """

    def __init__(self, token):
        """Create a simplePBI object to request fabric semantic models item API
        Args:
            token: String
                Bearer Token to use the Rest API
        """
        self.token = token

    # Get semantic model in Workspace
    def get_semantic_model(self, workspace_id, semantic_model_id):
        """Returns properties of the specified semantic model.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        semantic_model_id: str uuid
            The semantic model id. You can take it from PBI Service URL
        ### Returns
        ----
        Dict:
            A dictionary containing a semantic model in the workspace.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/semanticModels/{}".format(workspace_id, semantic_model_id)
            res = requests.get(url, headers={'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)})
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # List semantic models in Workspace
    def list_semantic_models(self, workspace_id):
        """Returns a list of semantic models in the specified workspace.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        ### Returns
        ----
        Dict:
            A dictionary containing all the semantic models in the workspace.
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/semanticModels".format(workspace_id)
            res = requests.get(url, headers={'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)})
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Delete semantic model in Workspace
    def delete_semantic_model(self, workspace_id, semantic_model_id):
        """Deletes the specified semantic model from the specified workspace.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        semantic_model_id: str uuid
            The semantic model id. You can take it from PBI Service URL
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/semanticModels/{}".format(workspace_id, semantic_model_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.delete(url, headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)
    # Create semantic model in Workspace
    
    def bind_semantic_model_connection(self, workspace_id, semantic_model_id, connection_body):
        """Creates an item in the specified workspace. Preview request, soon we'll add 'definition' parameter
        #### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        semantic_model_id: str
            The semantic model id. You can take it from Fabric URL
        connection_body: dict
            The connection body with the connection details to bind. It must follow the format specified in the documentation
            E.g:   "connectionBinding": {
                        "id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxx",
                        "connectivityType": "ShareableCloud",
                        "connectionDetails": {
                        "type": "SQL",
                        "path": "server_name;db_name"
                        }
                    }
        ### Returns
        ----
        Response object from requests library. 200 OK or 429 (rate limit)
        """
        
        try: 
            url= "https://api.fabric.microsoft.com/v1/workspaces/{}/semanticModels/{}/bindConnection".format(workspace_id, semantic_model_id)
            body = connection_body                        
            headers={'Content-Type': 'application/json; charset=utf-8', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, data = json.dumps(body), headers = headers)
            res.raise_for_status()            
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Create Semantic Model in Workspace
    def create_semantic_model(self, workspace_id, displayName, description=None, definition=None, creation_payload=None, folder_id=None, sensitivity_label_settings=None):
        """Creates a semantic model in the specified workspace. Either definition or creation_payload can be used, not both. If none of them is specified, an empty semantic model is created.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        displayName: str
            The semantic model display name. The display name must follow naming rules according to item type.
        description: str
            The semantic model description. Max length is 256 characters.
        definition: dict
            The semantic model public definition like {"format": "TMDL", "parts": [...]}. You can build the parts with simplepbi.fabric.core.Items(token).build_semantic_model_parts
        creation_payload: dict
            Creates a DirectLake semantic model from OneLake tables.
            E.g: {"oneLakeTables": ["https://onelake.dfs.fabric.microsoft.com/workspace_id/lakehouse_id/Tables/table_name"]}
        folder_id: str uuid
            The folder id. If not specified, the semantic model is created in the workspace root.
        sensitivity_label_settings: dict
            The sensitivity label settings for the semantic model.
        ### Returns
        ----
        Response object from requests library. 201 Created or 202 Accepted
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/semanticModels".format(workspace_id)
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
                print("Request accepted, semantic model provisioning in progress. Operation id: ", res.headers.get('x-ms-operation-id'))
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)

    # Update Semantic Model in Workspace
    def update_semantic_model(self, workspace_id, semantic_model_id, displayName=None, description=None):
        """Updates the properties of the specified semantic model.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        semantic_model_id: str uuid
            The semantic model id. You can take it from Fabric URL
        displayName: str
            The semantic model new display name.
        description: str
            The semantic model new description. Max length is 256 characters.
        ### Returns
        ----
        Response object from requests library. 200 OK
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/semanticModels/{}".format(workspace_id, semantic_model_id)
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

    # Update Semantic Model Definition
    def update_semantic_model_definition(self, workspace_id, semantic_model_id, parts, format=None, update_metadata=None, allow_purge_data=None):
        """Overrides the definition of the specified semantic model.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        semantic_model_id: str uuid
            The semantic model id. You can take it from Fabric URL
        parts: list
            The semantic model definition parts. You can build them with simplepbi.fabric.core.Items(token).build_semantic_model_parts
        format: str
            The format of the semantic model definition. Can be 'TMDL' or 'TMSL'.
        update_metadata: bool
            If True, the item metadata is updated with the .platform part.
        allow_purge_data: bool
            Whether to allow purging the semantic model existing data when applying the new definition.
        ### Returns
        ----
        Response object from requests library. 200 OK or 202 Accepted
        """
        try:
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/semanticModels/{}/updateDefinition".format(workspace_id, semantic_model_id)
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
            if allow_purge_data != None:
                body["options"] = {"allowPurgeData": allow_purge_data}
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

    def get_semantic_model_definition(self, workspace_id, semantic_model_id, format=None):
        """Returns the definition of the specified semantic model.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        semantic_model_id: str uuid
            The semantic model id. You can take it from PBI Service URL
        format: str
            The format of the semantic model definition. Can be 'TMDL' or 'TMSL'.
        ### Returns
        ----
        Dict:
            A dictionary containing the definition of the semantic model.
        """
        try:
            op = LongRunningOperations(self.token)
            url = "https://api.fabric.microsoft.com/v1/workspaces/{}/semanticModels/{}/getDefinition".format(workspace_id, semantic_model_id)
            if format != None:
                url += "?format={}".format(format)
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

    def list_roles_from_semantic_model(self, workspace_id, semantic_model_id, model=None):
        """Returns the roles of the specified semantic model.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        semantic_model_id: str uuid
            The semantic model id. You can take it from PBI Service URL
        model: object
            TMDL model definition, if you already have it, you don't need to specify workspace_id and semantic_model_id. Send empty instead.
        ### Returns
        ----
        DataFrame:
            A list containing the roles of the semantic model.
        """
        try:
            if model is None:
                model = self.get_semantic_model_definition(workspace_id, semantic_model_id,"TMDL")
            for i in model["definition"]["parts"]:
                if "model.tmdl" in i["path"]:
                    metad = i["payload"]
            decoded_contents = base64.b64decode(metad.encode("utf-8"))
            decoded_str = decoded_contents.decode("utf-8")
            roles = [role.strip().strip("'\"") for role in re.findall(r'^\s*ref role (.+)$', decoded_str, re.MULTILINE)]
            if roles == []:
                print("No roles found in the semantic model.")
            return roles
        except Exception as e:
            print("Error while getting roles: ", e)
    def list_tables_from_semantic_model(self, workspace_id, semantic_model_id, model=None):
        """Returns the tables of the specified semantic model.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        semantic_model_id: str uuid
            The semantic model id. You can take it from PBI Service URL
        model: object
            TMDL model definition, if you already have it, you don't need to specify workspace_id and semantic_model_id. Send empty instead.
        ### Returns
        ----
        DataFrame:
            A list containing the tables of the semantic model.
        """
        try:
            if model is None:
                model = self.get_semantic_model_definition(workspace_id, semantic_model_id,"TMDL")
            for i in model["definition"]["parts"]:
                if "model.tmdl" in i["path"]:
                    metad = i["payload"]
            decoded_contents = base64.b64decode(metad.encode("utf-8"))
            decoded_str = decoded_contents.decode("utf-8")
            tablas = [tabla.strip().strip("'\"") for tabla in re.findall(r'^\s*ref table (.+)$', decoded_str, re.MULTILINE)]
            if tablas == []:
                print("No tables found in the semantic model.")
            return tablas
        except Exception as e:
            print("Error while getting tables: ", e)
    
    def get_tables_schema_from_semantic_model(self, workspace_id, semantic_model_id, model=None):
        """Returns the tables schema of the specified semantic model.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        semantic_model_id: str uuid
            The semantic model id. You can take it from PBI Service URL
        model: object
            TMDL model definition, if you already have it, you don't need to specify workspace_id and semantic_model_id. Send empty instead.
        ### Returns
        ----
        DataFrame:
            A pandas DataFrame containing the tables of the semantic model.
        """
        try:
            if model is None:
                model = self.get_semantic_model_definition(workspace_id, semantic_model_id, "TMDL")
            tables = [base64.b64decode(i["payload"].encode("utf-8")).decode("utf-8") for i in model["definition"]["parts"] if "tables" in i["path"]]
            # Append all tables into a single string
            decoded_str = "\n".join(tables)
            return utils.parse_tmdl_structure(decoded_str)
        except Exception as e:
            print("Error while getting tables: ", e)

    def get_tables_partitions_from_semantic_model(self, workspace_id, semantic_model_id, model=None):
        """Returns the tables partitions of the specified semantic model.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        semantic_model_id: str uuid
            The semantic model id. You can take it from PBI Service URL
        model: object
            TMDL model definition, if you already have it, you don't need to specify workspace_id and semantic_model_id. Send empty instead.
        ### Returns
        ----
        DataFrame:
            A pandas DataFrame containing the tables of the semantic model.
        """
        try:
            if model is None:
                model = self.get_semantic_model_definition(workspace_id, semantic_model_id, "TMDL")
            tables = [base64.b64decode(i["payload"].encode("utf-8")).decode("utf-8") for i in model["definition"]["parts"] if "tables" in i["path"]]
            # Append all tables into a single string
            decoded_str = "\n".join(tables)             
            # Find all tables and their partitions with M code
            table_blocks = re.findall(
                r'table\s+([^\s]+)(.*?)partition\s+\1-[\w-]+.*?=\s*m\s+.*?source\s*=\s*(let\s+.*?in\s+.*?)(?=\n\t*annotation|\n\s*$)',
                decoded_str,
                flags=re.DOTALL,
            )

            # Build list of dicts
            records = []
            for table_name, _, m_code in table_blocks:
                records.append({
                    "table_name": table_name.strip(),
                    "m_code": m_code.strip()
                })
            df = pd.DataFrame(records)
            df.rename(columns={"table_name": "table", "m_code": "query_definition"}, inplace=True)
            return df
        except Exception as e:
            print("Error while getting tables: ", e)
    
    def get_relationships_from_semantic_model(self, workspace_id, semantic_model_id, model=None):
        """Returns the relationships of the specified semantic model.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        semantic_model_id: str uuid
            The semantic model id. You can take it from PBI Service URL
        model: object
            TMDL model definition, if you already have it, you don't need to specify workspace_id and semantic_model_id. Send empty instead.
        ### Returns
        ----
        DataFrame:
            A pandas DataFrame containing the relationships of the semantic model.
        """
        try:
            if model is None:
                model = self.get_semantic_model_definition(workspace_id, semantic_model_id, "TMDL")
            for i in model["definition"]["parts"]:
                if "relationships.tmdl" in i["path"]:
                    relations = i["payload"]
            relationships = base64.b64decode(relations.encode("utf-8")).decode("utf-8")
            return utils.extract_relationships(relationships)
        except Exception as e:
            print("Error while getting relationships: ", e)

    def get_semantic_model_bim(self, workspace_id, semantic_model_id):
        """Returns the model.bim of the specified semantic model.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        semantic_model_id: str uuid
            The semantic model id. You can take it from PBI Service URL
        ### Returns
        ----
        DataFrame:
            A pandas DataFrame containing the bim of the semantic model.
        """
        try:
            model = self.get_semantic_model_definition(workspace_id, semantic_model_id, "TMSL")
            for i in model["definition"]["parts"]:
                if "model.bim" in i["path"]:
                    datamodel = i["payload"]
            decoded_contents = base64.b64decode(datamodel.encode("utf-8"))            
            return json.loads(decoded_contents)
        except Exception as e:
            print("Error while getting bim file: ", e)

    def create_html_semantic_model_documentation(self, workspace_id, semantic_model_id, output_html_path):
        """Generates an HTML documentation for the specified semantic model.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        semantic_model_id: str uuid
            The semantic model id. You can take it from PBI Service URL
        output_html_path: str
            The path where the HTML documentation will be saved.
            E.g: C:\\Users\\user\\Desktop\\semantic_model_documentation.html
        ### Returns
        ----
        None
        """
        try:
            print("Getting semantic model info...")
            bim = self.get_semantic_model_bim(workspace_id, semantic_model_id)            
            print("Generating file...")
            utils.generate_bim_documentation(json.dumps(bim), output_html_path)            
            print("Documentation generated successfully at: ", output_html_path)
        except Exception as e:
            print("Error while generating HTML documentation: ", e)

    def save_semantic_model_definition_local(self, workspace_id, semantic_model_id, path):
        """Saves the semantic_model files consistency to the local filesystem. Specify if pbir should read live connection or import
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from PBI Service URL
        semantic_model_id: str uuid
            The semantic_model id. You can take it from PBI Service URL
        path: str
            The local filesystem path where the semantic model files will be saved. Like C:/Users/user/Repository/Workspace
        ### Returns
        ----
            A print with the stored files in the local filesystem path.
        """ 
        smodel = self.get_semantic_model(workspace_id, semantic_model_id)
        semantic_model_name = smodel["displayName"]
        parts = self.get_semantic_model_definition(workspace_id, semantic_model_id)
        utils.save_files_from_api_response(parts, path, semantic_model_name, "semanticmodel")