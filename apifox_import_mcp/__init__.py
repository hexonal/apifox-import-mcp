"""Apifox Import MCP Server - Import OpenAPI to Apifox"""

from fastmcp import FastMCP
import json
from typing import Optional
from .apifox_handler import ApifoxHandler

# Initialize FastMCP server
mcp = FastMCP("Apifox Import Server")

# Initialize handler
handler = ApifoxHandler()


@mcp.tool()
async def import_openapi(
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
) -> str:
    """
    Import OpenAPI document to Apifox project.

    Args:
        file_path: Absolute path to OpenAPI YAML/JSON file
        delete_unmatched: Whether to delete unmatched resources (default: True)
        endpoint_overwrite_behavior: How to handle matching endpoints (default: "OVERWRITE_EXISTING")
            Options: "OVERWRITE_EXISTING", "AUTO_MERGE", "KEEP_EXISTING", "CREATE_NEW"
        schema_overwrite_behavior: How to handle matching schemas (default: "OVERWRITE_EXISTING")
            Options: "OVERWRITE_EXISTING", "AUTO_MERGE", "KEEP_EXISTING", "CREATE_NEW"
        update_folder_of_changed_endpoint: Whether to update folder of existing endpoints on import (default: True)
        prepend_base_path: Whether to prepend base path to endpoint paths (default: False)
        target_endpoint_folder_id: Target folder ID for endpoints (default: Root)
        target_schema_folder_id: Target folder ID for schemas (default: Root)
        target_branch_id: Target branch ID (default: main branch)
        module_id: Target module ID (default: default module)

    Returns:
        JSON string with import statistics
    """
    try:
        result = await handler.import_file(
            file_path,
            delete_unmatched=delete_unmatched,
            endpoint_overwrite_behavior=endpoint_overwrite_behavior,
            schema_overwrite_behavior=schema_overwrite_behavior,
            update_folder_of_changed_endpoint=update_folder_of_changed_endpoint,
            prepend_base_path=prepend_base_path,
            target_endpoint_folder_id=target_endpoint_folder_id,
            target_schema_folder_id=target_schema_folder_id,
            target_branch_id=target_branch_id,
            module_id=module_id,
        )
        return json.dumps({"status": "success", "data": result}, ensure_ascii=False)
    except FileNotFoundError as e:
        return json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False)
    except ValueError as e:
        return json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False)


@mcp.tool()
async def validate_openapi(file_path: str) -> str:
    """
    Validate OpenAPI file and extract statistics.

    Args:
        file_path: Absolute path to OpenAPI YAML/JSON file

    Returns:
        JSON string with file info and statistics
    """
    try:
        result = await handler.validate_file(file_path)
        return json.dumps({"status": "success", "data": result}, ensure_ascii=False)
    except FileNotFoundError as e:
        return json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False)
    except ValueError as e:
        return json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False)
