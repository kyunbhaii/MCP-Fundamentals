dev-main:
	uv run fastmcp dev inspector expense_tracker_server/main.py:mcp

dev-remote:
	uv run fastmcp dev inspector expense_tracker_server/expense_remote.py:mcp

dev-local:
	uv run fastmcp dev inspector expense_tracker_server/expense_local.py:mcp

run-main:
	uv run python expense_tracker_server/main.py

run-remote:
	uv run python expense_tracker_server/expense_remote.py

run-local:
	uv run python expense_tracker_server/expense_local.py


