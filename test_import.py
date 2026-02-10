"""Tests for import_openapi functionality."""

import pytest
import json
from unittest.mock import AsyncMock, patch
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
async def test_import_success(handler, tmp_path):
    """Test successful import."""
    # Create test OpenAPI file
    openapi_file = tmp_path / "test.yaml"
    openapi_file.write_text("""
openapi: 3.0.3
info:
  title: Test API
  version: 1.0.0
paths:
  /test:
    get:
      summary: Test endpoint
      responses:
        '200':
          description: OK
""")

    # Mock aiohttp response
    mock_response = AsyncMock()
    mock_response.status = 200
    mock_response.json = AsyncMock(return_value={
        "success": True,
        "data": {
            "apiCollection": {
                "item": {
                    "createCount": 1,
                    "updateCount": 0,
                    "errorCount": 0,
                    "ignoreCount": 0
                },
                "folder": {
                    "createCount": 0,
                    "updateCount": 0
                }
            }
        }
    })

    with patch("aiohttp.ClientSession.post", return_value=mock_response):
        result = await handler.import_file(
            str(openapi_file),
            delete_unmatched=True,
            api_overwrite_mode="methodAndPath",
            schema_overwrite_mode="title"
        )

    assert result["api"]["created"] == 1
    assert result["api"]["errors"] == 0


@pytest.mark.asyncio
async def test_import_file_not_found(handler):
    """Test import with non-existent file."""
    with pytest.raises(FileNotFoundError) as exc_info:
        await handler.import_file(
            "/nonexistent/file.yaml",
            delete_unmatched=True,
            api_overwrite_mode="methodAndPath",
            schema_overwrite_mode="title"
        )
    assert "File not found" in str(exc_info.value)


@pytest.mark.asyncio
async def test_import_api_error(handler, tmp_path):
    """Test import with API error."""
    openapi_file = tmp_path / "test.yaml"
    openapi_file.write_text("openapi: 3.0.3\ninfo:\n  title: Test\n  version: 1.0.0\npaths: {}")

    # Mock 401 error
    mock_response = AsyncMock()
    mock_response.status = 401
    mock_response.text = AsyncMock(return_value="Unauthorized")

    with patch("aiohttp.ClientSession.post", return_value=mock_response):
        with pytest.raises(Exception) as exc_info:
            await handler.import_file(
                str(openapi_file),
                delete_unmatched=True,
                api_overwrite_mode="methodAndPath",
                schema_overwrite_mode="title"
            )
        assert "HTTP 401" in str(exc_info.value)


def test_config_missing_project_id(monkeypatch):
    """Test configuration with missing project ID."""
    monkeypatch.delenv("APIFOX_PROJECT_ID", raising=False)
    monkeypatch.setenv("APIFOX_ACCESS_TOKEN", "test-token")

    with pytest.raises(ValueError) as exc_info:
        ApifoxHandler()
    assert "APIFOX_PROJECT_ID not set" in str(exc_info.value)


def test_config_missing_access_token(monkeypatch):
    """Test configuration with missing access token."""
    monkeypatch.setenv("APIFOX_PROJECT_ID", "test-project-id")
    monkeypatch.delenv("APIFOX_ACCESS_TOKEN", raising=False)

    with pytest.raises(ValueError) as exc_info:
        ApifoxHandler()
    assert "APIFOX_ACCESS_TOKEN not set" in str(exc_info.value)
