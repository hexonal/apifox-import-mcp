#!/usr/bin/env python3
"""Entry point for Apifox Import MCP Server"""

import sys
import traceback


def main():
    """Main entry point"""
    try:
        from apifox_import_mcp import mcp

        print("Starting Apifox Import MCP Server...", file=sys.stderr)
        mcp.run()
    except KeyboardInterrupt:
        print("\nShutting down Apifox Import MCP Server...", file=sys.stderr)
        sys.exit(0)
    except Exception as e:
        print(f"Fatal error: {e}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
