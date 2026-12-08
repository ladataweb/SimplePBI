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

class DataAgent():
    """Simple library to use the api and obtain dataagents item from it.
    """

    def __init__(self, token):
        """Create a simplePBI object to request fabric dataagents item API
        Args:
            token: String
                Bearer Token to use the Rest API
        """
        self.token = token

    # Download Attachments (beta)
    def download_attachments(self, workspace_id, data_agent_id, feedback_id, allow_download_without_sensitivity_label, language=None):
        """Download Attachments (beta). (Preview/beta API)
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        feedback_id: str
            The feedback id.
        allow_download_without_sensitivity_label: bool
            Acknowledge that sensitivity labels are not preserved; must be True.
        language: str
            The language.
        ### Returns
        ----
        Bytes: The response content.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/feedback/{}/attachments'.format(workspace_id, data_agent_id, feedback_id)
            params = {}
            params["beta"] = "true"
            params['allowDownloadWithoutSensitivityLabel'] = str(allow_download_without_sensitivity_label).lower()
            if language != None:
                params['language'] = language
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers, params=params)
            res.raise_for_status()
            return res.content
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Get Feedback (beta)
    def get_feedback(self, workspace_id, data_agent_id, feedback_id):
        """Get Feedback (beta). (Preview/beta API)
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        feedback_id: str
            The feedback id.
        ### Returns
        ----
        Dict: The JSON response.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/feedback/{}'.format(workspace_id, data_agent_id, feedback_id)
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


    # Search Feedback (beta)
    def search_feedback(self, workspace_id, data_agent_id, page_size=None, continuation_token=None, end_submitted_date_time=None, filter=None, search=None, sort_by=None, sort_order=None, start_submitted_date_time=None, return_pandas=False):
        """Searches and paginates feedback; continuation requests omit the body and page size. (Preview/beta API)
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        page_size: int
            The page size.
        continuation_token: str
            The continuation token.
        end_submitted_date_time: str
            The end submitted date time.
        filter: dict
            The filter.
        search: str
            The search.
        sort_by: str
            The sort by.
        sort_order: str
            The sort order.
        start_submitted_date_time: str
            The start submitted date time.
        return_pandas: bool
            If True, return a pandas DataFrame. Default is False.
        ### Returns
        ----
        Dict: All pages, or a pandas DataFrame when requested.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/feedback/search'.format(workspace_id, data_agent_id)
            params = {}
            params["beta"] = "true"
            if page_size != None:
                params['pageSize'] = page_size
            if continuation_token != None:
                params['continuationToken'] = continuation_token
            body = {}
            if end_submitted_date_time != None:
                body['endSubmittedDateTime'] = end_submitted_date_time
            if filter != None:
                body['filter'] = filter
            if search != None:
                body['search'] = search
            if sort_by != None:
                body['sortBy'] = sort_by
            if sort_order != None:
                body['sortOrder'] = sort_order
            if start_submitted_date_time != None:
                body['startSubmittedDateTime'] = start_submitted_date_time
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            if continuation_token != None:
                params.pop("pageSize", None)
                res = requests.post(url, headers=headers, params=params)
            else:
                res = requests.post(url, data=json.dumps(body), headers=headers, params=params)
            res.raise_for_status()
            data = res.json()
            while data.get('continuationToken') != None:
                params["continuationToken"] = data.pop('continuationToken')
                params.pop("pageSize", None)
                res = requests.post(url, headers=headers, params=params)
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


    # Search Feedback Next (beta)
    def search_feedback_next(self, workspace_id, data_agent_id, continuation_token, return_pandas=False):
        """Retrieves feedback starting with the specified continuation token. (Preview/beta API)
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        continuation_token: str
            The continuation token.
        return_pandas: bool
            If True, return a pandas DataFrame. Default is False.
        ### Returns
        ----
        Dict: All pages, or a pandas DataFrame when requested.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/feedback/search'.format(workspace_id, data_agent_id)
            params = {}
            params["beta"] = "true"
            params['continuationToken'] = continuation_token
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, headers=headers, params=params)
            res.raise_for_status()
            data = res.json()
            while data.get('continuationToken') != None:
                params["continuationToken"] = data.pop('continuationToken')
                res = requests.post(url, headers=headers, params=params)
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


    # Create Data Agent
    def create_data_agent(self, workspace_id, displayName, description=None, definition=None, folder_id=None, sensitivity_label_settings=None):
        """Create Data Agent.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        displayName: str
            The displayName.
        description: str
            The description.
        definition: dict
            The definition.
        folder_id: str
            The folder id.
        sensitivity_label_settings: dict
            The sensitivity label settings.
        ### Returns
        ----
        Response object from requests library.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents'.format(workspace_id)
            body = {}
            body['displayName'] = displayName
            if description != None:
                body['description'] = description
            if definition != None:
                body['definition'] = definition
            if folder_id != None:
                body['folderId'] = folder_id
            if sensitivity_label_settings != None:
                body['sensitivityLabelSettings'] = sensitivity_label_settings
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, data=json.dumps(body), headers=headers)
            res.raise_for_status()
            if res.status_code == 202:
                print("Request accepted, operation in progress. Operation id: ", res.headers.get('x-ms-operation-id'))
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Delete Data Agent
    def delete_data_agent(self, workspace_id, data_agent_id, hard_delete=None):
        """Delete Data Agent.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        hard_delete: bool
            The hard delete.
        ### Returns
        ----
        Response object from requests library.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}'.format(workspace_id, data_agent_id)
            params = {}
            if hard_delete != None:
                params['hardDelete'] = str(hard_delete).lower()
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.delete(url, headers=headers, params=params)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Get Data Agent
    def get_data_agent(self, workspace_id, data_agent_id):
        """Get Data Agent.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        ### Returns
        ----
        Dict: The JSON response.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}'.format(workspace_id, data_agent_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Get Data Agent Definition
    def get_data_agent_definition(self, workspace_id, data_agent_id, format=None):
        """Get Data Agent Definition.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        format: str
            The format.
        ### Returns
        ----
        Dict: The data agent definition.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/getDefinition'.format(workspace_id, data_agent_id)
            params = {}
            if format != None:
                params['format'] = format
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


    # List Data Agents
    def list_data_agents(self, workspace_id, recursive=None, root_folder_id=None, return_pandas=False):
        """List Data Agents.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        recursive: bool
            The recursive.
        root_folder_id: str
            The root folder id.
        return_pandas: bool
            If True, return a pandas DataFrame. Default is False.
        ### Returns
        ----
        Dict: All pages, or a pandas DataFrame when requested.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents'.format(workspace_id)
            params = {}
            if recursive != None:
                params['recursive'] = str(recursive).lower()
            if root_folder_id != None:
                params['rootFolderId'] = root_folder_id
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


    # Publish Data Agent
    def publish_data_agent(self, workspace_id, data_agent_id, published_description=None):
        """Publish Data Agent.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        published_description: str
            The published description.
        ### Returns
        ----
        Dict: The JSON response.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/staging/publish'.format(workspace_id, data_agent_id)
            body = {}
            if published_description != None:
                body['publishedDescription'] = published_description
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, data=json.dumps(body), headers=headers)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Update Data Agent
    def update_data_agent(self, workspace_id, data_agent_id, displayName=None, description=None):
        """Update Data Agent.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        displayName: str
            The displayName.
        description: str
            The description.
        ### Returns
        ----
        Response object from requests library.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}'.format(workspace_id, data_agent_id)
            body = {}
            if displayName != None:
                body['displayName'] = displayName
            if description != None:
                body['description'] = description
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.patch(url, data=json.dumps(body), headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Update Data Agent Definition
    def update_data_agent_definition(self, workspace_id, data_agent_id, parts, format=None, update_metadata=None):
        """Update Data Agent Definition.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        parts: list
            The parts.
        update_metadata: bool
            The update metadata.
        format: str
            The format.
        ### Returns
        ----
        Response object from requests library.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/updateDefinition'.format(workspace_id, data_agent_id)
            params = {}
            if update_metadata != None:
                params['updateMetadata'] = str(update_metadata).lower()
            body = {'definition': {'parts': parts}}
            if format != None:
                body['definition']['format'] = format
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, data=json.dumps(body), headers=headers, params=params)
            res.raise_for_status()
            if res.status_code == 202:
                print("Request accepted, operation in progress. Operation id: ", res.headers.get('x-ms-operation-id'))
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Download Datasource Topic
    def published_download_datasource_topic(self, workspace_id, data_agent_id, datasource_id, file_name):
        """Download Datasource Topic.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        datasource_id: str uuid
            The datasource id.
        file_name: str
            The topic markdown file name.
        ### Returns
        ----
        Bytes: The response content.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/datasources/{}/topics/content'.format(workspace_id, data_agent_id, datasource_id)
            params = {}
            params['fileName'] = file_name
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers, params=params)
            res.raise_for_status()
            return res.content
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Get Datasource
    def published_get_datasource(self, workspace_id, data_agent_id, datasource_id):
        """Get Datasource.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        datasource_id: str uuid
            The datasource id.
        ### Returns
        ----
        Dict: The JSON response.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/datasources/{}'.format(workspace_id, data_agent_id, datasource_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Get Datasource Fewshot
    def published_get_datasource_fewshot(self, workspace_id, data_agent_id, datasource_id, few_shot_id):
        """Get Datasource Fewshot.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        datasource_id: str uuid
            The datasource id.
        few_shot_id: str uuid
            The fewshot id.
        ### Returns
        ----
        Dict: The JSON response.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/datasources/{}/fewshots/{}'.format(workspace_id, data_agent_id, datasource_id, few_shot_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Get Settings
    def published_get_settings(self, workspace_id, data_agent_id):
        """Get Settings.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        ### Returns
        ----
        Dict: The JSON response.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/settings'.format(workspace_id, data_agent_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # List Datasource Elements
    def published_list_datasource_elements(self, workspace_id, data_agent_id, datasource_id, root_id=None, return_pandas=False):
        """List Datasource Elements.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        datasource_id: str uuid
            The datasource id.
        root_id: str
            The root id.
        return_pandas: bool
            If True, return a pandas DataFrame. Default is False.
        ### Returns
        ----
        Dict: All pages, or a pandas DataFrame when requested.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/datasources/{}/elements'.format(workspace_id, data_agent_id, datasource_id)
            params = {}
            if root_id != None:
                params['rootId'] = root_id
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


    # List Datasource Fewshots
    def published_list_datasource_fewshots(self, workspace_id, data_agent_id, datasource_id, return_pandas=False):
        """List Datasource Fewshots.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        datasource_id: str uuid
            The datasource id.
        return_pandas: bool
            If True, return a pandas DataFrame. Default is False.
        ### Returns
        ----
        Dict: All pages, or a pandas DataFrame when requested.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/datasources/{}/fewshots'.format(workspace_id, data_agent_id, datasource_id)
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


    # List Datasource Topics
    def published_list_datasource_topics(self, workspace_id, data_agent_id, datasource_id, return_pandas=False):
        """List Datasource Topics.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        datasource_id: str uuid
            The datasource id.
        return_pandas: bool
            If True, return a pandas DataFrame. Default is False.
        ### Returns
        ----
        Dict: All pages, or a pandas DataFrame when requested.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/datasources/{}/topics'.format(workspace_id, data_agent_id, datasource_id)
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


    # List Datasources
    def published_list_datasources(self, workspace_id, data_agent_id, return_pandas=False):
        """List Datasources.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        return_pandas: bool
            If True, return a pandas DataFrame. Default is False.
        ### Returns
        ----
        Dict: All pages, or a pandas DataFrame when requested.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/datasources'.format(workspace_id, data_agent_id)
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


    # Download Datasource Topic
    def staging_download_datasource_topic(self, workspace_id, data_agent_id, datasource_id, file_name):
        """Download Datasource Topic.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        datasource_id: str uuid
            The datasource id.
        file_name: str
            The topic markdown file name.
        ### Returns
        ----
        Bytes: The response content.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/staging/datasources/{}/topics/content'.format(workspace_id, data_agent_id, datasource_id)
            params = {}
            params['fileName'] = file_name
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers, params=params)
            res.raise_for_status()
            return res.content
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Get Datasource
    def staging_get_datasource(self, workspace_id, data_agent_id, datasource_id):
        """Get Datasource.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        datasource_id: str uuid
            The datasource id.
        ### Returns
        ----
        Dict: The JSON response.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/staging/datasources/{}'.format(workspace_id, data_agent_id, datasource_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Get Datasource Fewshot
    def staging_get_datasource_fewshot(self, workspace_id, data_agent_id, datasource_id, few_shot_id):
        """Get Datasource Fewshot.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        datasource_id: str uuid
            The datasource id.
        few_shot_id: str uuid
            The fewshot id.
        ### Returns
        ----
        Dict: The JSON response.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/staging/datasources/{}/fewshots/{}'.format(workspace_id, data_agent_id, datasource_id, few_shot_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Get Settings
    def staging_get_settings(self, workspace_id, data_agent_id):
        """Get Settings.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        ### Returns
        ----
        Dict: The JSON response.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/staging/settings'.format(workspace_id, data_agent_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.get(url, headers=headers)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # List Datasource Elements
    def staging_list_datasource_elements(self, workspace_id, data_agent_id, datasource_id, root_id=None, return_pandas=False):
        """List Datasource Elements.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        datasource_id: str uuid
            The datasource id.
        root_id: str
            The root id.
        return_pandas: bool
            If True, return a pandas DataFrame. Default is False.
        ### Returns
        ----
        Dict: All pages, or a pandas DataFrame when requested.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/staging/datasources/{}/elements'.format(workspace_id, data_agent_id, datasource_id)
            params = {}
            if root_id != None:
                params['rootId'] = root_id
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


    # List Datasource Fewshots
    def staging_list_datasource_fewshots(self, workspace_id, data_agent_id, datasource_id, return_pandas=False):
        """List Datasource Fewshots.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        datasource_id: str uuid
            The datasource id.
        return_pandas: bool
            If True, return a pandas DataFrame. Default is False.
        ### Returns
        ----
        Dict: All pages, or a pandas DataFrame when requested.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/staging/datasources/{}/fewshots'.format(workspace_id, data_agent_id, datasource_id)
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


    # List Datasource Topics
    def staging_list_datasource_topics(self, workspace_id, data_agent_id, datasource_id, return_pandas=False):
        """List Datasource Topics.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        datasource_id: str uuid
            The datasource id.
        return_pandas: bool
            If True, return a pandas DataFrame. Default is False.
        ### Returns
        ----
        Dict: All pages, or a pandas DataFrame when requested.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/staging/datasources/{}/topics'.format(workspace_id, data_agent_id, datasource_id)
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


    # List Datasources
    def staging_list_datasources(self, workspace_id, data_agent_id, return_pandas=False):
        """List Datasources.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        return_pandas: bool
            If True, return a pandas DataFrame. Default is False.
        ### Returns
        ----
        Dict: All pages, or a pandas DataFrame when requested.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/staging/datasources'.format(workspace_id, data_agent_id)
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


    # Create Datasource
    def staging_create_datasource(self, workspace_id, data_agent_id, datasource_type, item_reference=None, lakehouse_reference=None):
        """Create Datasource.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        datasource_type: str
            The datasource type.
        item_reference: dict
            The item reference.
        lakehouse_reference: dict
            The lakehouse reference.
        ### Returns
        ----
        Response object from requests library.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/staging/datasources'.format(workspace_id, data_agent_id)
            body = {}
            body['type'] = datasource_type
            if item_reference != None:
                body['itemReference'] = item_reference
            if lakehouse_reference != None:
                body['lakehouseReference'] = lakehouse_reference
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, data=json.dumps(body), headers=headers)
            res.raise_for_status()
            if res.status_code == 202:
                print("Request accepted, operation in progress. Operation id: ", res.headers.get('x-ms-operation-id'))
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Create Datasource Fewshot
    def staging_create_datasource_fewshot(self, workspace_id, data_agent_id, datasource_id, question, query=None):
        """Create Datasource Fewshot.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        datasource_id: str uuid
            The datasource id.
        question: str
            The question.
        query: str
            The query.
        ### Returns
        ----
        Response object from requests library.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/staging/datasources/{}/fewshots'.format(workspace_id, data_agent_id, datasource_id)
            body = {}
            body['question'] = question
            if query != None:
                body['query'] = query
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, data=json.dumps(body), headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Delete All Datasource Fewshots
    def staging_delete_all_datasource_fewshots(self, workspace_id, data_agent_id, datasource_id):
        """Delete All Datasource Fewshots.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        datasource_id: str uuid
            The datasource id.
        ### Returns
        ----
        Response object from requests library.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/staging/datasources/{}/fewshots/deleteAll'.format(workspace_id, data_agent_id, datasource_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Delete Datasource
    def staging_delete_datasource(self, workspace_id, data_agent_id, datasource_id):
        """Delete Datasource.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        datasource_id: str uuid
            The datasource id.
        ### Returns
        ----
        Response object from requests library.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/staging/datasources/{}'.format(workspace_id, data_agent_id, datasource_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.delete(url, headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Delete Datasource Element
    def staging_delete_datasource_element(self, workspace_id, data_agent_id, datasource_id, element_id):
        """Delete Datasource Element.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        datasource_id: str uuid
            The datasource id.
        element_id: str
            The schema element identifier.
        ### Returns
        ----
        Response object from requests library.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/staging/datasources/{}/elements'.format(workspace_id, data_agent_id, datasource_id)
            params = {}
            params['id'] = element_id
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.delete(url, headers=headers, params=params)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Delete Datasource Fewshot
    def staging_delete_datasource_fewshot(self, workspace_id, data_agent_id, datasource_id, few_shot_id):
        """Delete Datasource Fewshot.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        datasource_id: str uuid
            The datasource id.
        few_shot_id: str uuid
            The fewshot id.
        ### Returns
        ----
        Response object from requests library.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/staging/datasources/{}/fewshots/{}'.format(workspace_id, data_agent_id, datasource_id, few_shot_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.delete(url, headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Delete Datasource Topic
    def staging_delete_datasource_topic(self, workspace_id, data_agent_id, datasource_id, file_name, if_match=None):
        """Delete Datasource Topic.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        datasource_id: str uuid
            The datasource id.
        file_name: str
            The topic markdown file name.
        if_match: str
            The quoted ETag required for a conditional update.
        ### Returns
        ----
        Response object from requests library.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/staging/datasources/{}/topics'.format(workspace_id, data_agent_id, datasource_id)
            params = {}
            params['fileName'] = file_name
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            if if_match != None:
                headers['If-Match'] = if_match
            res = requests.delete(url, headers=headers, params=params)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Format Datasource Topic
    def staging_format_datasource_topic(self, workspace_id, data_agent_id, datasource_id, file_name):
        """Format Datasource Topic.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        datasource_id: str uuid
            The datasource id.
        file_name: str
            The topic markdown file name.
        ### Returns
        ----
        Bytes: The formatted markdown, or a response object when accepted.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/staging/datasources/{}/topics/format'.format(workspace_id, data_agent_id, datasource_id)
            params = {}
            params['fileName'] = file_name
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, headers=headers, params=params)
            res.raise_for_status()
            if res.status_code == 202:
                print("Request accepted, topic formatting in progress. Operation id: ", res.headers.get('x-ms-operation-id'))
                return res
            return res.content
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Reset
    def staging_reset(self, workspace_id, data_agent_id):
        """Reset.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        ### Returns
        ----
        Response object from requests library.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/staging/reset'.format(workspace_id, data_agent_id)
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.post(url, headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Update Datasource
    def staging_update_datasource(self, workspace_id, data_agent_id, datasource_id, description=None, instructions=None):
        """Update Datasource.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        datasource_id: str uuid
            The datasource id.
        description: str
            The description.
        instructions: str
            The instructions.
        ### Returns
        ----
        Response object from requests library.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/staging/datasources/{}'.format(workspace_id, data_agent_id, datasource_id)
            body = {}
            if description != None:
                body['description'] = description
            if instructions != None:
                body['instructions'] = instructions
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.patch(url, data=json.dumps(body), headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Update Datasource Element
    def staging_update_datasource_element(self, workspace_id, data_agent_id, datasource_id, element_id, description=None, is_selected=None):
        """Update Datasource Element.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        datasource_id: str uuid
            The datasource id.
        element_id: str
            The schema element identifier.
        description: str
            The description.
        is_selected: bool
            The is selected.
        ### Returns
        ----
        Response object from requests library.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/staging/datasources/{}/elements'.format(workspace_id, data_agent_id, datasource_id)
            params = {}
            params['id'] = element_id
            body = {}
            if description != None:
                body['description'] = description
            if is_selected != None:
                body['isSelected'] = is_selected
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.patch(url, data=json.dumps(body), headers=headers, params=params)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Update Datasource Fewshot
    def staging_update_datasource_fewshot(self, workspace_id, data_agent_id, datasource_id, few_shot_id, query=None, question=None):
        """Update Datasource Fewshot.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        datasource_id: str uuid
            The datasource id.
        few_shot_id: str uuid
            The fewshot id.
        query: str
            The query.
        question: str
            The question.
        ### Returns
        ----
        Response object from requests library.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/staging/datasources/{}/fewshots/{}'.format(workspace_id, data_agent_id, datasource_id, few_shot_id)
            body = {}
            if query != None:
                body['query'] = query
            if question != None:
                body['question'] = question
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.patch(url, data=json.dumps(body), headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Update Settings
    def staging_update_settings(self, workspace_id, data_agent_id, ai_instructions=None):
        """Update Settings.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        ai_instructions: str
            The ai instructions.
        ### Returns
        ----
        Response object from requests library.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/staging/settings'.format(workspace_id, data_agent_id)
            body = {}
            if ai_instructions != None:
                body['aiInstructions'] = ai_instructions
            headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
            res = requests.patch(url, data=json.dumps(body), headers=headers)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Upload Datasource Topic
    def staging_upload_datasource_topic(self, workspace_id, data_agent_id, datasource_id, file_name, content, if_match=None):
        """Upload Datasource Topic.
        ### Parameters
        ----
        workspace_id: str uuid
            The workspace id. You can take it from Fabric URL
        data_agent_id: str uuid
            The data agent id. You can take it from Fabric URL
        datasource_id: str uuid
            The datasource id.
        file_name: str
            The topic markdown file name.
        content: str
            Raw markdown content to upload.
        if_match: str
            The quoted ETag required for a conditional update.
        ### Returns
        ----
        Response object from requests library.
        """
        try:
            url = 'https://api.fabric.microsoft.com/v1/workspaces/{}/dataAgents/{}/staging/datasources/{}/topics'.format(workspace_id, data_agent_id, datasource_id)
            params = {}
            params['fileName'] = file_name
            headers = {'Content-Type': 'text/markdown', "Authorization": "Bearer {}".format(self.token)}
            if if_match != None:
                headers['If-Match'] = if_match
            res = requests.put(url, data=content, headers=headers, params=params)
            res.raise_for_status()
            return res
        except requests.exceptions.HTTPError as ex:
            print("HTTP Error: ", ex, "\nText: ", ex.response.text)
        except requests.exceptions.RequestException as e:
            print("Request exception: ", e)


    # Build Data Agent Definition Parts
    def build_data_agent_parts(self, item_path, format="json"):
        """Builds data agent definition parts from documented JSON files in a local folder.
        ### Parameters
        ----
        item_path: str
            Path to the local data agent definition folder.
        format: str
            The definition format, json (default).
        ### Returns
        ----
        List: Definition parts with InlineBase64 payloads.
        """
        if format != "json":
            raise ValueError("format must be 'json'")
        if not os.path.isdir(item_path):
            raise NotADirectoryError("Data agent definition folder not found: {}".format(item_path))
        parts = []
        for root, dirs, files in os.walk(item_path):
            dirs[:] = sorted(d for d in dirs if d.lower() not in (".git", ".github", ".vs", ".vscode", ".pbi", "bin", "obj"))
            for name in sorted(files):
                full_path = os.path.join(root, name)
                relative_path = os.path.relpath(full_path, item_path).replace("\\", "/")
                components = relative_path.split("/")
                fixed = relative_path in (".platform", "Files/Config/data_agent.json", "Files/Config/publish_info.json", "Files/Config/draft/stage_config.json", "Files/Config/published/stage_config.json")
                datasource = (len(components) == 5 and components[:2] == ["Files", "Config"] and components[2] in ("draft", "published") and "-" in components[3] and components[3].split("-", 1)[0] and components[3].split("-", 1)[1] and components[4] in ("datasource.json", "fewshots.json"))
                if not (fixed or datasource):
                    continue
                with open(full_path, "rb") as file:
                    payload = base64.b64encode(file.read()).decode("ascii")
                parts.append({"path": relative_path, "payload": payload, "payloadType": "InlineBase64"})
        if not parts:
            raise ValueError("Data agent definition folder contains no matching files: {}".format(item_path))
        return parts
