import sqlite3
from fastmcp import FastMCP
import os
from typing import Any

DB_Path = os.path.join(os.path.dirname(__file__), "expense_remote.db")
CATEGORIES_PATH = os.path.join(os.path.dirname(__file__), "categories.json")

mcp = FastMCP("ExpenseTracker")

def init_db():
    with sqlite3.connect(DB_Path) as c:
        c.execute("""
            CREATE TABLE IF NOT EXISTS expenses(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            subcategory TEXT DEFAULT '',
            note TEXT DEFAULT ''
            )
        """)

init_db()

@mcp.tool()
def add_expense(date: str, amount: float, category: str, subcategory: str = "", note: str = "") -> dict[str, Any]:
    """Add a new expense to the tracker."""
    with sqlite3.connect(DB_Path) as c:
        cur = c.execute(
            "INSERT INTO expenses (date, amount, category, subcategory, note) VALUES (?,?,?,?,?)",
            (date, amount, category, subcategory, note)
        )
        return {"status": "ok", "id": cur.lastrowid}

@mcp.tool()
def list_expenses(start_date: str, end_date: str) -> list[dict[str, Any]]:
    """List expense entries within an inclusive date range."""
    with sqlite3.connect(DB_Path) as c:
        cur = c.execute(
            """
            SELECT id, date, amount, category, subcategory, note
            FROM expenses 
            WHERE date BETWEEN ? AND ?
            ORDER BY id ASC
            """,
            (start_date, end_date)
        )
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, r)) for r in cur.fetchall()]

@mcp.tool()
def delete_expense(expense_id: int) -> dict[str, Any]:
    """Delete an expense by its ID."""
    with sqlite3.connect(DB_Path) as c:
        cur = c.execute(
            "DELETE FROM expenses WHERE id = ?",
            (expense_id,)
        )
        if cur.rowcount == 0:
            return {"status": "error", "message": "Expense not found"}
        
        return {"status": "ok", "deleted_id": expense_id}

@mcp.tool()
def update_expense(
    expense_id: int,
    date: str | None = None,
    amount: float | None = None,
    category: str | None = None,
    subcategory: str | None = None,
    note: str | None = None
) -> dict[str, Any]:
    """Update an existing expense. Only provided fields will be updated."""
    
    fields = []
    values = []

    if date is not None:
        fields.append("date = ?")
        values.append(date)
    if amount is not None:
        fields.append("amount = ?")
        values.append(amount)
    if category is not None:
        fields.append("category = ?")
        values.append(category)
    if subcategory is not None:
        fields.append("subcategory = ?")
        values.append(subcategory)
    if note is not None:
        fields.append("note = ?")
        values.append(note)

    if not fields:
        return {"status": "error", "message": "No fields provided to update"}

    values.append(expense_id)

    query = f"""
        UPDATE expenses
        SET {", ".join(fields)}
        WHERE id = ?
    """

    with sqlite3.connect(DB_Path) as c:
        cur = c.execute(query, values)
        if cur.rowcount == 0:
            return {"status": "error", "message": "Expense not found"}

    return {"status": "ok", "updated_id": expense_id}

@mcp.tool()
def summarize(start_date: str, end_date: str, category: str | None = None) -> list[dict[str, Any]]:
    """Summarize expenses by category within an inclusive date range."""
    with sqlite3.connect(DB_Path) as c:
        query = (
            """
            SELECT category, SUM(amount) AS total_amount
            FROM expenses
            WHERE date BETWEEN ? AND ?
            """
        )
        params = [start_date, end_date]

        if category:
            query += " AND category = ?"
            params.append(category)
        
        query += " GROUP BY category ORDER BY category ASC"

        cur = c.execute(query, params)
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, r)) for r in cur.fetchall()]

mcp.resource("expense://category", mime_type="application/json")
def categories() -> str:
    # Read fresh each time so you can edit the file without restarting
    try:
        with open(CATEGORIES_PATH, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return '["food", "transport", "utilities", "entertainment", "other"]'

if __name__ == "__main__":
    mcp.run(transport="http", host="0.0.0.0", port=8000)