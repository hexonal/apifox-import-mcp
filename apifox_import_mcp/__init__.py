"""Apifox Import MCP Server - Import OpenAPI to Apifox"""

from fastmcp import FastMCP
import json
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

    Returns:
        JSON string with import statistics
    """
    try:
        result = await handler.import_file(
            file_path,
            delete_unmatched,
            endpoint_overwrite_behavior,
            schema_overwrite_behavior,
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
