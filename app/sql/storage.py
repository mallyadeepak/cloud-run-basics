"""In-memory table storage for the SQL engine."""

from dataclasses import dataclass, field
from typing import Any

from .ast_nodes import DataType, ColumnDef
from .exceptions import TableNotFoundError, TableExistsError, ColumnNotFoundError
from .types import validate_and_convert


@dataclass
class TableSchema:
    """Schema definition for a table."""

    columns: list[ColumnDef]

    def get_column_names(self) -> list[str]:
        """Get list of column names."""
        return [col.name for col in self.columns]

    def get_column_type(self, name: str) -> DataType | None:
        """Get the data type for a column by name."""
        for col in self.columns:
            if col.name == name:
                return col.data_type
        return None

    def has_column(self, name: str) -> bool:
        """Check if a column exists."""
        return any(col.name == name for col in self.columns)


@dataclass
class Table:
    """A table with schema and row data."""

    name: str
    schema: TableSchema
    rows: list[dict[str, Any]] = field(default_factory=list)

    def insert_row(self, row: dict[str, Any]) -> None:
        """Insert a new row into the table."""
        self.rows.append(row)

    def get_all_rows(self) -> list[dict[str, Any]]:
        """Get all rows in the table."""
        return self.rows.copy()

    def update_rows(
        self,
        predicate: callable,
        assignments: dict[str, Any]
    ) -> int:
        """
        Update rows matching the predicate.

        Returns the number of rows updated.
        """
        count = 0
        for row in self.rows:
            if predicate(row):
                row.update(assignments)
                count += 1
        return count

    def delete_rows(self, predicate: callable) -> int:
        """
        Delete rows matching the predicate.

        Returns the number of rows deleted.
        """
        original_count = len(self.rows)
        self.rows = [row for row in self.rows if not predicate(row)]
        return original_count - len(self.rows)


class Storage:
    """In-memory storage manager for all tables."""

    def __init__(self):
        self._tables: dict[str, Table] = {}

    def create_table(self, name: str, columns: list[ColumnDef]) -> None:
        """
        Create a new table.

        Raises:
            TableExistsError: If table already exists
        """
        if name in self._tables:
            raise TableExistsError(name)

        schema = TableSchema(columns=columns)
        self._tables[name] = Table(name=name, schema=schema)

    def get_table(self, name: str) -> Table:
        """
        Get a table by name.

        Raises:
            TableNotFoundError: If table doesn't exist
        """
        if name not in self._tables:
            raise TableNotFoundError(name)
        return self._tables[name]

    def table_exists(self, name: str) -> bool:
        """Check if a table exists."""
        return name in self._tables

    def drop_table(self, name: str) -> None:
        """
        Drop a table.

        Raises:
            TableNotFoundError: If table doesn't exist
        """
        if name not in self._tables:
            raise TableNotFoundError(name)
        del self._tables[name]

    def insert(
        self,
        table_name: str,
        columns: list[str] | None,
        values: list[Any]
    ) -> None:
        """
        Insert a row into a table.

        Args:
            table_name: Name of the table
            columns: Column names (None means all columns in order)
            values: Values to insert

        Raises:
            TableNotFoundError: If table doesn't exist
            ColumnNotFoundError: If a column doesn't exist
            TypeError/ValueError: If value type doesn't match
        """
        table = self.get_table(table_name)
        schema = table.schema

        # Determine column order
        if columns is None:
            columns = schema.get_column_names()

        # Validate column count
        if len(columns) != len(values):
            raise ValueError(
                f"Column count ({len(columns)}) doesn't match value count ({len(values)})"
            )

        # Validate columns exist and build row
        row: dict[str, Any] = {}
        for col_name, value in zip(columns, values):
            if not schema.has_column(col_name):
                raise ColumnNotFoundError(col_name, table_name)

            data_type = schema.get_column_type(col_name)
            validated_value = validate_and_convert(value, data_type, col_name)
            row[col_name] = validated_value

        # Fill missing columns with NULL
        for col_name in schema.get_column_names():
            if col_name not in row:
                row[col_name] = None

        table.insert_row(row)

    def select(
        self,
        table_name: str,
        columns: list[str],
        predicate: callable | None = None
    ) -> list[dict[str, Any]]:
        """
        Select rows from a table.

        Args:
            table_name: Name of the table
            columns: Column names to select (["*"] for all)
            predicate: Optional filter function

        Returns:
            List of row dictionaries
        """
        table = self.get_table(table_name)
        schema = table.schema

        # Determine columns to return
        if columns == ["*"]:
            select_columns = schema.get_column_names()
        else:
            # Validate columns exist
            for col in columns:
                if not schema.has_column(col):
                    raise ColumnNotFoundError(col, table_name)
            select_columns = columns

        # Filter and project rows
        result = []
        for row in table.rows:
            if predicate is None or predicate(row):
                projected = {col: row.get(col) for col in select_columns}
                result.append(projected)

        return result

    def update(
        self,
        table_name: str,
        assignments: dict[str, Any],
        predicate: callable | None = None
    ) -> int:
        """
        Update rows in a table.

        Args:
            table_name: Name of the table
            assignments: Column assignments {col_name: value}
            predicate: Optional filter function

        Returns:
            Number of rows updated
        """
        table = self.get_table(table_name)
        schema = table.schema

        # Validate and convert assignment values
        validated_assignments: dict[str, Any] = {}
        for col_name, value in assignments.items():
            if not schema.has_column(col_name):
                raise ColumnNotFoundError(col_name, table_name)

            data_type = schema.get_column_type(col_name)
            validated_value = validate_and_convert(value, data_type, col_name)
            validated_assignments[col_name] = validated_value

        # Use always-true predicate if none provided
        if predicate is None:
            predicate = lambda row: True

        return table.update_rows(predicate, validated_assignments)

    def delete(
        self,
        table_name: str,
        predicate: callable | None = None
    ) -> int:
        """
        Delete rows from a table.

        Args:
            table_name: Name of the table
            predicate: Optional filter function

        Returns:
            Number of rows deleted
        """
        table = self.get_table(table_name)

        # Use always-true predicate if none provided
        if predicate is None:
            predicate = lambda row: True

        return table.delete_rows(predicate)

    def clear(self) -> None:
        """Clear all tables (for testing)."""
        self._tables.clear()
