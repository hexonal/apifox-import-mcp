"""Apifox API handler for importing OpenAPI documents."""

import os
import json
import yaml
import aiohttp
from pathlib import Path
from typing import Dict, Any


class ApifoxConfig:
    """Configuration management for Apifox API."""

    def __init__(self):
        """Initialize configuration from environment variables."""
        self.project_id = os.environ.get("APIFOX_PROJECT_ID")
        self.access_token = os.environ.get("APIFOX_ACCESS_TOKEN")
        self.api_base = os.environ.get(
            "APIFOX_API_BASE", "https://api.apifox.com/api/v1"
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
        delete_unmatched: bool,
        api_overwrite_mode: str,
        schema_overwrite_mode: str,
    ) -> Dict[str, Any]:
        """
        Import OpenAPI file to Apifox project.

        Args:
            file_path: Absolute path to OpenAPI YAML/JSON file
            delete_unmatched: Whether to delete unmatched resources
            api_overwrite_mode: API overwrite mode ("methodAndPath", "ignore", etc.)
            schema_overwrite_mode: Schema overwrite mode ("title", "ignore", etc.)

        Returns:
            Dictionary with import statistics

        Raises:
            FileNotFoundError: If file does not exist
            ValueError: If file format is invalid
            Exception: If API request fails
        """
        # Read and normalize file content to JSON string
        raw = self._read_file(file_path)
        parsed = self._parse_content(raw, file_path)
        content = json.dumps(parsed, ensure_ascii=False)

        # Construct API request
        url = f"{self.config.api_base}/projects/{self.config.project_id}/import-data"
        headers = {
            "X-Apifox-Version": "2024-03-28",
            "Authorization": f"Bearer {self.config.access_token}",
            "Content-Type": "application/json",
        }
        payload: Dict[str, Any] = {
            "importFormat": "openapi",
            "data": content,
            "apiOverwriteMode": api_overwrite_mode,
            "schemaOverwriteMode": schema_overwrite_mode,
        }
        if delete_unmatched:
            payload["deleteUnmatchedResources"] = True

        # Call Apifox API
        async with aiohttp.ClientSession() as session:
            async with session.post(
                url, headers=headers, json=payload, timeout=aiohttp.ClientTimeout(total=60)
            ) as response:
                if response.status != 200:
                    text = await response.text()
                    raise Exception(f"Import failed: HTTP {response.status}: {text}")

                result = await response.json()
                if not result.get("success"):
                    raise Exception(f"Import failed: {result}")

                # Format and return result
                return self._format_import_result(result.get("data", {}))

    async def validate_file(self, file_path: str) -> Dict[str, Any]:
        """
        Validate OpenAPI file and extract statistics.

        Args:
            file_path: Absolute path to OpenAPI YAML/JSON file

        Returns:
            Dictionary with file info and statistics

        Raises:
            FileNotFoundError: If file does not exist
            ValueError: If file format is invalid
        """
        # Read file content
        content = self._read_file(file_path)

        # Parse YAML/JSON
        data = self._parse_content(content, file_path)

        # Extract statistics
        file_size = len(content.encode("utf-8")) / 1024  # KB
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
        """
        Read file content.

        Args:
            file_path: Path to file

        Returns:
            File content as string

        Raises:
            FileNotFoundError: If file does not exist
        """
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        return path.read_text(encoding="utf-8")

    def _parse_content(self, content: str, file_path: str) -> dict:
        """
        Parse YAML/JSON content.

        Args:
            content: File content
            file_path: File path (for format detection)

        Returns:
            Parsed dictionary

        Raises:
            ValueError: If content is invalid
        """
        try:
            if file_path.endswith((".yaml", ".yml")):
                return yaml.safe_load(content)
            else:
                return json.loads(content)
        except Exception as e:
            raise ValueError(f"Invalid OpenAPI format: {e}")

    def _format_import_result(self, data: dict) -> dict:
        """
        Format import result from Apifox API response.

        Args:
            data: Response data from Apifox API

        Returns:
            Formatted result dictionary
        """
        api_collection = data.get("apiCollection", {})
        item = api_collection.get("item", {})
        folder = api_collection.get("folder", {})

        return {
            "api": {
                "created": item.get("createCount", 0),
                "updated": item.get("updateCount", 0),
                "errors": item.get("errorCount", 0),
                "ignored": item.get("ignoreCount", 0),
            },
            "folder": {
                "created": folder.get("createCount", 0),
                "updated": folder.get("updateCount", 0),
            },
        }
