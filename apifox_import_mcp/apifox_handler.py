"""Apifox API handler for importing OpenAPI documents."""

import os
import json
import yaml
import aiohttp
from pathlib import Path
from typing import Dict, Any, Optional


# Valid overwrite behavior values for Apifox Open API
VALID_OVERWRITE_BEHAVIORS = {
    "OVERWRITE_EXISTING",
    "AUTO_MERGE",
    "KEEP_EXISTING",
    "CREATE_NEW",
}


class ApifoxConfig:
    """Configuration management for Apifox API."""

    def __init__(self):
        """Initialize configuration from environment variables."""
        self.project_id = os.environ.get("APIFOX_PROJECT_ID")
        self.access_token = os.environ.get("APIFOX_ACCESS_TOKEN")
        self.api_base = os.environ.get(
            "APIFOX_API_BASE", "https://api.apifox.com"
        )

        if not self.project_id:
            raise ValueError(
                "APIFOX_PROJECT_ID not set. Required in environment for API calls"
            )
        if not self.access_token:
            raise ValueError(
                "APIFOX_ACCESS_TOKEN not set. Required in environment for authentication"
            )


class ApifoxHandler:
    """Handler for Apifox API operations."""

    def __init__(self):
        """Initialize handler with configuration."""
        self.config = ApifoxConfig()

    async def import_file(
        self,
        file_path: str,
        delete_unmatched: bool = True,
        endpoint_overwrite_behavior: str = "OVERWRITE_EXISTING",
        schema_overwrite_behavior: str = "OVERWRITE_EXISTING",
        update_folder_of_changed_endpoint: bool = True,
        prepend_base_path: bool = False,
        target_endpoint_folder_id: Optional[int] = None,
        target_schema_folder_id: Optional[int] = None,
        target_branch_id: Optional[int] = None,
        module_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Import OpenAPI file to Apifox project.

        Args:
            file_path: Absolute path to OpenAPI YAML/JSON file
            delete_unmatched: Whether to delete unmatched resources
            endpoint_overwrite_behavior: How to handle matching endpoints
            schema_overwrite_behavior: How to handle matching schemas
            update_folder_of_changed_endpoint: Whether to update folder of existing endpoints
            prepend_base_path: Whether to prepend base path to endpoint paths
            target_endpoint_folder_id: Target folder ID for endpoints
            target_schema_folder_id: Target folder ID for schemas
            target_branch_id: Target branch ID
            module_id: Target module ID

        Returns:
            Dictionary with import statistics
        """
        # Read file content as raw string (Apifox accepts YAML or JSON directly)
        content = self._read_file(file_path)

        # Validate the content is parseable
        self._parse_content(content, file_path)

        # Construct API request
        url = (
            f"{self.config.api_base}/v1/projects/"
            f"{self.config.project_id}/import-openapi"
        )
        headers = {
            "X-Apifox-Api-Version": "2024-03-28",
            "Authorization": f"Bearer {self.config.access_token}",
            "Content-Type": "application/json",
        }

        options: Dict[str, Any] = {
            "endpointOverwriteBehavior": endpoint_overwrite_behavior,
            "schemaOverwriteBehavior": schema_overwrite_behavior,
            "updateFolderOfChangedEndpoint": update_folder_of_changed_endpoint,
            "prependBasePath": prepend_base_path,
        }
        if delete_unmatched:
            options["deleteUnmatchedResources"] = True
        if target_endpoint_folder_id is not None:
            options["targetEndpointFolderId"] = target_endpoint_folder_id
        if target_schema_folder_id is not None:
            options["targetSchemaFolderId"] = target_schema_folder_id
        if target_branch_id is not None:
            options["targetBranchId"] = target_branch_id
        if module_id is not None:
            options["moduleId"] = module_id

        payload = {
            "input": content,
            "options": options,
        }

        # Call Apifox API
        async with aiohttp.ClientSession() as session:
            async with session.post(
                url,
                headers=headers,
                json=payload,
                timeout=aiohttp.ClientTimeout(total=120),
            ) as response:
                text = await response.text()
                if response.status != 200:
                    raise Exception(
                        f"Import failed: HTTP {response.status}: {text}"
                    )

                result = json.loads(text)
                return self._format_import_result(result.get("data", {}))

    async def validate_file(self, file_path: str) -> Dict[str, Any]:
        """
        Validate OpenAPI file and extract statistics.

        Args:
            file_path: Absolute path to OpenAPI YAML/JSON file

        Returns:
            Dictionary with file info and statistics
        """
        content = self._read_file(file_path)
        data = self._parse_content(content, file_path)

        file_size = len(content.encode("utf-8")) / 1024
        file_format = (
            "YAML" if file_path.endswith((".yaml", ".yml")) else "JSON"
        )
        openapi_version = data.get("openapi", "unknown")
        endpoints = len(data.get("paths", {}))
        schemas = len(data.get("components", {}).get("schemas", {}))
        tags = [tag.get("name") for tag in data.get("tags", [])]

        return {
            "file": file_path,
            "size": f"{file_size:.1f} KB",
            "format": file_format,
            "version": openapi_version,
            "endpoints": endpoints,
            "schemas": schemas,
            "tags": tags,
        }

    def _read_file(self, file_path: str) -> str:
        """Read file content as string."""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        return path.read_text(encoding="utf-8")

    def _parse_content(self, content: str, file_path: str) -> dict:
        """Parse YAML/JSON content for validation."""
        try:
            if file_path.endswith((".yaml", ".yml")):
                return yaml.safe_load(content)
            else:
                return json.loads(content)
        except Exception as e:
            raise ValueError(f"Invalid OpenAPI format: {e}")

    def _format_import_result(self, data: dict) -> dict:
        """Format import result from Apifox Open API response."""
        counters = data.get("counters", {})
        return {
            "endpoint": {
                "created": counters.get("endpointCreated", 0),
                "updated": counters.get("endpointUpdated", 0),
                "ignored": counters.get("endpointIgnored", 0),
                "failed": counters.get("endpointFailed", 0),
            },
            "schema": {
                "created": counters.get("schemaCreated", 0),
                "updated": counters.get("schemaUpdated", 0),
                "ignored": counters.get("schemaIgnored", 0),
                "failed": counters.get("schemaFailed", 0),
            },
            "folder": {
                "endpoint_created": counters.get("endpointFolderCreated", 0),
                "schema_created": counters.get("schemaFolderCreated", 0),
            },
            "security_scheme": {
                "created": counters.get("securitySchemeCreated", 0),
                "updated": counters.get("securitySchemeUpdated", 0),
            },
        }
