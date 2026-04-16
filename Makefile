dev-main:
	uv run fastmcp dev inspector main.py:mcp

dev-remote:
	uv run fastmcp dev inspector expense_remote.py:mcp

dev-local:
	uv run fastmcp dev inspector expense_local.py:mcp

run-main:
	uv run python main.py

run-remote:
	uv run python expense_remote.py

run-local:
	uv run python expense_local.py


