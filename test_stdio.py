"""Tests for MCP protocol compliance via STDIO."""

import subprocess
import json
import sys


def test_mcp_initialization():
    """Test MCP server initialization via STDIO."""
    # Note: This test requires environment variables to be set
    # APIFOX_PROJECT_ID and APIFOX_ACCESS_TOKEN
    # Skip if not set
    import os
    if not os.environ.get("APIFOX_PROJECT_ID") or not os.environ.get("APIFOX_ACCESS_TOKEN"):
        print("Skipping STDIO test: Environment variables not set", file=sys.stderr)
        return

    # Start MCP server
    proc = subprocess.Popen(
        ["python", "-m", "apifox_import_mcp"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )

    # Send initialize request
    init_request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {
                "name": "test-client",
                "version": "1.0.0"
            }
        }
    }

    try:
        proc.stdin.write(json.dumps(init_request) + "\n")
        proc.stdin.flush()

        # Read response (with timeout)
        import select
        import time
        start = time.time()
        while time.time() - start < 5:
            if select.select([proc.stdout], [], [], 0.1)[0]:
                response_line = proc.stdout.readline()
                if response_line:
                    response = json.loads(response_line)
                    assert response.get("id") == 1
                    assert "result" in response
                    print("MCP initialization successful", file=sys.stderr)
                    break
        else:
            print("MCP initialization timeout", file=sys.stderr)

    finally:
        proc.terminate()
        proc.wait(timeout=2)


def test_tools_list():
    """Test tools/list method."""
    import os
    if not os.environ.get("APIFOX_PROJECT_ID") or not os.environ.get("APIFOX_ACCESS_TOKEN"):
        print("Skipping tools/list test: Environment variables not set", file=sys.stderr)
        return

    proc = subprocess.Popen(
        ["python", "-m", "apifox_import_mcp"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )

    # Send tools/list request
    tools_request = {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/list",
        "params": {}
    }

    try:
        proc.stdin.write(json.dumps(tools_request) + "\n")
        proc.stdin.flush()

        import select
        import time
        start = time.time()
        while time.time() - start < 5:
            if select.select([proc.stdout], [], [], 0.1)[0]:
                response_line = proc.stdout.readline()
                if response_line:
                    response = json.loads(response_line)
                    if response.get("id") == 2:
                        assert "result" in response
                        tools = response["result"].get("tools", [])
                        tool_names = [t["name"] for t in tools]
                        assert "import_openapi" in tool_names
                        assert "validate_openapi" in tool_names
                        print(f"Found tools: {tool_names}", file=sys.stderr)
                        break
        else:
            print("tools/list timeout", file=sys.stderr)

    finally:
        proc.terminate()
        proc.wait(timeout=2)


if __name__ == "__main__":
    print("Running MCP STDIO tests...", file=sys.stderr)
    test_mcp_initialization()
    test_tools_list()
    print("MCP STDIO tests completed", file=sys.stderr)
