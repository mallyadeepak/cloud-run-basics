import time
import os
import uuid
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from sql import SQLEngine

app = FastAPI()

# ---------------------------------------------------------------------------
# SQL Engine instance (shared across requests)
# ---------------------------------------------------------------------------

sql_engine = SQLEngine()

# ---------------------------------------------------------------------------
# Pydantic Models for request/response validation
# ---------------------------------------------------------------------------

class ItemCreate(BaseModel):
    """Schema for creating a new item."""
    name: str
    description: str | None = None

class ItemUpdate(BaseModel):
    """Schema for updating an item (all fields optional)."""
    name: str | None = None
    description: str | None = None

class Item(BaseModel):
    """Schema for item responses."""
    id: str
    name: str
    description: str | None = None


class SQLRequest(BaseModel):
    """Schema for SQL execution request."""
    sql: str


class SQLResponse(BaseModel):
    """Schema for SQL execution response."""
    success: bool
    message: str
    rows: list[dict[str, Any]] | None = None
    affected_count: int = 0

# ---------------------------------------------------------------------------
# In-memory storage (demo only - data lost on container restart)
# ---------------------------------------------------------------------------

items_db: dict[str, Item] = {}

# ---------------------------------------------------------------------------
# CRUD Endpoints
# ---------------------------------------------------------------------------

@app.post("/items", response_model=Item, status_code=201)
def create_item(item: ItemCreate):
    """Create a new item."""
    item_id = str(uuid.uuid4())
    new_item = Item(id=item_id, name=item.name, description=item.description)
    items_db[item_id] = new_item
    return new_item

@app.get("/items", response_model=list[Item])
def read_items():
    """Get all items."""
    return list(items_db.values())

@app.get("/items/{item_id}", response_model=Item)
def read_item(item_id: str):
    """Get a single item by ID."""
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item not found")
    return items_db[item_id]

@app.put("/items/{item_id}", response_model=Item)
def update_item(item_id: str, item: ItemUpdate):
    """Update an existing item."""
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item not found")

    existing = items_db[item_id]
    updated_data = existing.model_dump()

    if item.name is not None:
        updated_data["name"] = item.name
    if item.description is not None:
        updated_data["description"] = item.description

    items_db[item_id] = Item(**updated_data)
    return items_db[item_id]

@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: str):
    """Delete an item."""
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item not found")
    del items_db[item_id]
    return None

# ---------------------------------------------------------------------------
# SQL Engine Endpoint
# ---------------------------------------------------------------------------

@app.post("/sql/execute", response_model=SQLResponse)
def execute_sql(request: SQLRequest):
    """
    Execute a SQL statement against the in-memory database.

    Supported operations:
    - CREATE TABLE: CREATE TABLE name (col1 TYPE, col2 TYPE, ...)
    - INSERT: INSERT INTO table VALUES (val1, val2, ...)
    - SELECT: SELECT col1, col2 FROM table WHERE condition
    - UPDATE: UPDATE table SET col1 = val1 WHERE condition
    - DELETE: DELETE FROM table WHERE condition

    Data types: INTEGER, TEXT, FLOAT, BOOLEAN

    WHERE clause operators: =, !=, <, >, <=, >= with AND/OR support
    """
    result = sql_engine.execute_safe(request.sql)
    return SQLResponse(
        success=result.success,
        message=result.message,
        rows=result.rows,
        affected_count=result.affected_count
    )

# ---------------------------------------------------------------------------
# Original endpoints
# ---------------------------------------------------------------------------

@app.get("/")
def root():
    """
    Entry endpoint.
    Shows Cloud Run injected metadata.
    """
    return {
        "message": "Hello from Cloud Run",
        "service": os.getenv("K_SERVICE"),
        "revision": os.getenv("K_REVISION"),
        "instance": os.getenv("HOSTNAME")
    }

@app.get("/work")
def do_work(seconds: int = 2):
    """
    Simulates stateless work.
    Each request is independent.
    """
    time.sleep(seconds)
    return {
        "status": "completed",
        "worked_for_seconds": seconds
    }
