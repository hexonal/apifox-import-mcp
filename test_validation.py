"""Tests for validate_openapi functionality."""

import pytest
import json
from apifox_import_mcp.apifox_handler import ApifoxHandler


@pytest.fixture
def mock_env(monkeypatch):
    """Mock environment variables."""
    monkeypatch.setenv("APIFOX_PROJECT_ID", "test-project-id")
    monkeypatch.setenv("APIFOX_ACCESS_TOKEN", "test-token")


@pytest.fixture
def handler(mock_env):
    """Create handler instance."""
    return ApifoxHandler()


@pytest.mark.asyncio
async def test_validate_yaml(handler, tmp_path):
    """Test validating YAML file."""
    openapi_file = tmp_path / "test.yaml"
    openapi_file.write_text("""
openapi: 3.0.3
info:
  title: Test API
  version: 1.0.0
tags:
  - name: Users
  - name: Posts
paths:
  /users:
    get:
      summary: List users
      responses:
        '200':
          description: OK
  /posts:
    get:
      summary: List posts
      responses:
        '200':
          description: OK
components:
  schemas:
    User:
      type: object
      properties:
        id:
          type: integer
    Post:
      type: object
      properties:
        id:
          type: integer
""")

    result = await handler.validate_file(str(openapi_file))

    assert result["file"] == str(openapi_file)
    assert result["format"] == "YAML"
    assert result["version"] == "3.0.3"
    assert result["endpoints"] == 2
    assert result["schemas"] == 2
    assert result["tags"] == ["Users", "Posts"]
    assert "KB" in result["size"]


@pytest.mark.asyncio
async def test_validate_json(handler, tmp_path):
    """Test validating JSON file."""
    openapi_file = tmp_path / "test.json"
    openapi_content = {
        "openapi": "3.1.0",
        "info": {"title": "Test API", "version": "1.0.0"},
        "paths": {
            "/test": {
                "get": {
                    "summary": "Test",
                    "responses": {"200": {"description": "OK"}}
                }
            }
        }
    }
    openapi_file.write_text(json.dumps(openapi_content))

    result = await handler.validate_file(str(openapi_file))

    assert result["format"] == "JSON"
    assert result["version"] == "3.1.0"
    assert result["endpoints"] == 1


@pytest.mark.asyncio
async def test_validate_invalid_yaml(handler, tmp_path):
    """Test validating invalid YAML file."""
    openapi_file = tmp_path / "invalid.yaml"
    openapi_file.write_text("invalid: yaml: content: [")

    with pytest.raises(ValueError) as exc_info:
        await handler.validate_file(str(openapi_file))
    assert "Invalid OpenAPI format" in str(exc_info.value)


@pytest.mark.asyncio
async def test_validate_invalid_json(handler, tmp_path):
    """Test validating invalid JSON file."""
    openapi_file = tmp_path / "invalid.json"
    openapi_file.write_text('{"invalid": json content}')

    with pytest.raises(ValueError) as exc_info:
        await handler.validate_file(str(openapi_file))
    assert "Invalid OpenAPI format" in str(exc_info.value)


@pytest.mark.asyncio
async def test_validate_file_not_found(handler):
    """Test validating non-existent file."""
    with pytest.raises(FileNotFoundError) as exc_info:
        await handler.validate_file("/nonexistent/file.yaml")
    assert "File not found" in str(exc_info.value)


@pytest.mark.asyncio
async def test_validate_empty_openapi(handler, tmp_path):
    """Test validating minimal OpenAPI file."""
    openapi_file = tmp_path / "minimal.yaml"
    openapi_file.write_text("""
openapi: 3.0.0
info:
  title: Minimal API
  version: 1.0.0
paths: {}
""")

    result = await handler.validate_file(str(openapi_file))

    assert result["endpoints"] == 0
    assert result["schemas"] == 0
    assert result["tags"] == []
