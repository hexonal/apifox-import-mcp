# apifox-import-mcp

MCP server for importing OpenAPI documents to Apifox via the [Apifox Open API](https://apifox-openapi.apifox.cn/).

## Tools

### import_openapi

Import OpenAPI YAML/JSON file to an Apifox project.

**Parameters:**
- `file_path` (required): Absolute path to OpenAPI YAML/JSON file
- `delete_unmatched` (optional, default: `true`): Delete resources not in the import file
- `endpoint_overwrite_behavior` (optional, default: `"OVERWRITE_EXISTING"`):
  - `OVERWRITE_EXISTING` — Replace existing endpoints
  - `AUTO_MERGE` — Merge changes into existing endpoints
  - `KEEP_EXISTING` — Skip, keep existing
  - `CREATE_NEW` — Keep existing, create duplicates
- `schema_overwrite_behavior` (optional, default: `"OVERWRITE_EXISTING"`):
  - Same options as above

**Returns:**
```json
{
  "status": "success",
  "data": {
    "endpoint": {"created": 0, "updated": 11, "ignored": 0, "failed": 0},
    "schema": {"created": 0, "updated": 14, "ignored": 0, "failed": 0},
    "folder": {"endpoint_created": 0, "schema_created": 0},
    "security_scheme": {"created": 0, "updated": 1}
  }
}
```

### validate_openapi

Validate OpenAPI file and extract statistics (no API call).

**Parameters:**
- `file_path` (required): Absolute path to OpenAPI YAML/JSON file

**Returns:**
```json
{
  "status": "success",
  "data": {
    "file": "/path/to/file.yaml",
    "size": "27.6 KB",
    "format": "YAML",
    "version": "3.1.0",
    "endpoints": 11,
    "schemas": 14,
    "tags": ["Chat", "Images", "Video"]
  }
}
```

## Configuration

Environment variables:
- `APIFOX_PROJECT_ID` (required): Apifox project ID
- `APIFOX_ACCESS_TOKEN` (required): Apifox personal access token
- `APIFOX_API_BASE` (optional): API base URL, default `https://api.apifox.com`

## API Details

Uses the Apifox Open API endpoint:
- `POST /v1/projects/{projectId}/import-openapi`
- Header: `X-Apifox-Api-Version: 2024-03-28`
- Auth: `Authorization: Bearer {token}`
- Input: Raw YAML/JSON string (not pre-parsed)
