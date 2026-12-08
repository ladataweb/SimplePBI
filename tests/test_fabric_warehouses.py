import base64
import json
import os
import tempfile
import unittest
from unittest.mock import Mock, patch

import requests

from simplepbi.fabric.warehouses import Warehouse


BASE = "https://api.fabric.microsoft.com/v1/workspaces/workspace/warehouses"
HEADERS = {"Content-Type": "application/json", "Authorization": "Bearer token"}


def response(status=200, body=None, headers=None):
    res = Mock(status_code=status, headers=headers or {})
    res.json.return_value = body
    return res


class WarehouseTests(unittest.TestCase):
    def setUp(self):
        self.client = Warehouse("token")

    @patch("simplepbi.fabric.warehouses.requests.post")
    def test_create_warehouse_body(self, post):
        post.return_value = response(201)
        self.client.create_warehouse("workspace", "name", description="", folder_id="folder")
        post.assert_called_once_with(BASE, headers=HEADERS,
                                     data=json.dumps({"displayName": "name", "description": "", "folderId": "folder"}))

    @patch("simplepbi.fabric.warehouses.requests.delete")
    def test_delete_warehouse_hard_delete(self, delete):
        delete.return_value = response()
        self.client.delete_warehouse("workspace", "id", hard_delete=False)
        delete.assert_called_once_with(BASE + "/id", headers=HEADERS, params={"hardDelete": "false"})

    @patch("simplepbi.fabric.warehouses.LongRunningOperations")
    @patch("simplepbi.fabric.warehouses.time.sleep")
    @patch("simplepbi.fabric.warehouses.requests.post")
    def test_get_definition_waits_for_lro(self, post, sleep, lro):
        post.return_value = response(202, headers={"x-ms-operation-id": "op", "Retry-After": "1"})
        lro.return_value.get_operation_state.side_effect = ['{"status": "Running"}', '{"status": "Succeeded"}']
        lro.return_value.get_operation_result.return_value = '{"definition": {"parts": []}}'
        self.assertEqual(self.client.get_warehouse_definition("workspace", "id", format="dacpac"),
                         {"definition": {"parts": []}})
        post.assert_called_once_with(BASE + "/id/getDefinition", headers=HEADERS, params={"format": "dacpac"})
        self.assertEqual(lro.return_value.get_operation_state.call_count, 2)

    @patch("simplepbi.fabric.warehouses.requests.get")
    def test_list_warehouses_merges_pages(self, get):
        get.side_effect = [response(body={"value": [1], "continuationToken": "t"}),
                           response(body={"value": [2]})]
        self.assertEqual(self.client.list_warehouses("workspace", recursive=False), {"value": [1, 2]})
        self.assertEqual(get.call_args[1]["params"], {"recursive": "false", "continuationToken": "t"})

    @patch("simplepbi.fabric.warehouses.requests.post")
    def test_update_definition_builds_body(self, post):
        post.return_value = response(200)
        parts = [{"path": "sqldw.dacpac", "payload": "AP+A", "payloadType": "InlineBase64"}]
        self.client.update_warehouse_definition("workspace", "id", parts, format="dacpac", update_metadata=True)
        post.assert_called_once_with(BASE + "/id/updateDefinition", headers=HEADERS,
                                     params={"updateMetadata": "true"},
                                     data=json.dumps({"definition": {"format": "dacpac", "parts": parts}}))

    @patch("builtins.print")
    @patch("simplepbi.fabric.warehouses.requests.get")
    def test_http_errors_are_printed(self, get, printed):
        res = response()
        res.raise_for_status.side_effect = requests.exceptions.HTTPError("bad", response=Mock(text="detail"))
        get.return_value = res
        self.assertIsNone(self.client.get_warehouse("workspace", "id"))
        printed.assert_called_once()

    def test_build_parts_sqlproj_skips_unrelated_files(self):
        files = {
            "sqldw.sqlproj": b"<Project />",
            ".platform": b'{"metadata":{}}',
            os.path.join("dbo", "Tables", "Table.sql"): b"CREATE TABLE t (id int);",
            os.path.join(".sharedqueries", "query.sql"): b"SELECT 1",
        }
        unrelated = {
            ".gitattributes": b"*.sql -text",
            ".gitignore": b"bin/",
            os.path.join(".git", "hidden.sql"): b"x",
            os.path.join("obj", "Debug", "model.sql"): b"x",
            "notes.txt": b"x",
            "sqldw.dacpac": b"x",
        }
        with tempfile.TemporaryDirectory() as folder:
            for path, content in list(files.items()) + list(unrelated.items()):
                full_path = os.path.join(folder, path)
                os.makedirs(os.path.dirname(full_path), exist_ok=True)
                with open(full_path, "wb") as file:
                    file.write(content)
            parts = self.client.build_warehouse_parts(folder)
        actual = {p["path"]: base64.b64decode(p["payload"]) for p in parts}
        self.assertEqual(actual, {k.replace("\\", "/"): v for k, v in files.items()})

    def test_build_parts_dacpac_and_invalid_input(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                self.client.build_warehouse_parts(folder)
            for name, content in (("sqldw.dacpac", b"\x00\xff\x80"), ("sqldw.sqlproj", b"<Project />")):
                with open(os.path.join(folder, name), "wb") as file:
                    file.write(content)
            self.assertEqual(self.client.build_warehouse_parts(folder, format="dacpac"),
                             [{"path": "sqldw.dacpac", "payload": "AP+A", "payloadType": "InlineBase64"}])
            with self.assertRaises(ValueError):
                self.client.build_warehouse_parts(folder, format="unknown")
            with self.assertRaises(NotADirectoryError):
                self.client.build_warehouse_parts(os.path.join(folder, "missing"))


if __name__ == "__main__":
    unittest.main()
