#!/usr/bin/env python3
"""Manual test for apifox-import-mcp tools."""

import os
import asyncio
import json

# Set environment variables
os.environ["APIFOX_PROJECT_ID"] = "7825072"
os.environ["APIFOX_ACCESS_TOKEN"] = "afxp_2e89d62fFWVF76pydCnTc5zWEqWslYxlT5nC"

from apifox_import_mcp import handler


async def test_validate():
    """Test validate_openapi."""
    print("Testing validate_openapi...")
    result = await handler.validate_file("/Users/flink/gongsi/newapi-openapi-openai.yaml")
    print(json.dumps(result, indent=2, ensure_ascii=False))


async def test_import():
    """Test import_openapi."""
    print("\nTesting import_openapi...")
    result = await handler.import_file(
        "/Users/flink/gongsi/newapi-openapi-openai.yaml",
        delete_unmatched=True,
        api_overwrite_mode="methodAndPath",
        schema_overwrite_mode="title"
    )
    print(json.dumps(result, indent=2, ensure_ascii=False))


async def main():
    try:
        await test_validate()
        await test_import()
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
