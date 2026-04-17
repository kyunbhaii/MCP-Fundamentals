# Model Context Protocol (MCP) Learning Workspace

Welcome to my MCP learning monorepo! This workspace is dedicated to building, testing, and exploring the [Model Context Protocol](https://modelcontextprotocol.io).

## Project Structure

This repository uses a **Monorepo** design so that all servers, clients, and experiments can share the same dependencies (`pyproject.toml` and `uv.lock`), virtual environment (`.venv`), and Git history.

* **`/expense_tracker_server/`**
  * An asynchronous SQLite-backed backend server built with `FastMCP`.
  * Demonstrates tool creation (`add_expense`, `list_expenses`, `delete_expense`, `update_expense`, `summarize`) and custom file resources.
* ***(Future Clients/Servers)***
  * New tools like LangChain UI clients or additional MCP servers can be added as adjacent folders.

## Quick Commands

This repo includes a root `Makefile` to quickly spin up instances:

* **`make run-main`**: Runs the backend server locally on port 8000 using HTTP transport.
* **`make dev-remote` / `dev-main`**: Runs the local FastMCP Inspector proxy to quickly test tools over `stdio`.
* **`make inspector`**: Launches the official global MCP Inspector web application.

## Environment Setup

This project uses `uv` for blistering fast Python dependency management.

```bash
# To install all dependencies and set up the shared virtual environment:
uv sync

# To add a new dependency to the whole workspace:
uv add <package-name>
```

## Security
All database sets (`*.db`) and `.env` files are fully excluded from version control via `.gitignore`.

## Acknowledgements
I have learned MCP through the CampusX MCP course. Special thanks to Nitish Sir! The code in this repository is heavily referenced from [this Youtube course playlist](https://youtube.com/playlist?list=PLKnIA16_Rmva_oZ9F4ayUu9qcWgF7Fyc0&si=PpFLpNH_CZxEY25a).
