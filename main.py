# Proxy entrypoint for FastMCP Cloud / Horizon Deployment
from expense_tracker_server.main import mcp

if __name__ == "__main__":
    mcp.run()
