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
    api_overwrite_mode: str = "methodAndPath",
    schema_overwrite_mode: str = "title",
) -> str:
    """
    Import OpenAPI document to Apifox project.

    Args:
        file_path: Absolute path to OpenAPI YAML/JSON file
        delete_unmatched: Whether to delete unmatched resources (default: True)
        api_overwrite_mode: API overwrite mode (default: "methodAndPath")
            Options: "methodAndPath", "ignore", "all"
        schema_overwrite_mode: Schema overwrite mode (default: "title")
            Options: "title", "ignore", "all"

    Returns:
        JSON string with import statistics:
        {
            "status": "success",
            "data": {
                "api": {"created": N, "updated": N, "errors": N, "ignored": N},
                "folder": {"created": N, "updated": N}
            }
        }
    """
    try:
        result = await handler.import_file(
            file_path, delete_unmatched, api_overwrite_mode, schema_overwrite_mode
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
        JSON string with file info and statistics:
        {
            "status": "success",
            "data": {
                "file": "/path/to/file.yaml",
                "size": "25.3 KB",
                "format": "YAML",
                "version": "3.0.3",
                "endpoints": 5,
                "schemas": 12,
                "tags": ["Tag1", "Tag2"]
            }
        }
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
