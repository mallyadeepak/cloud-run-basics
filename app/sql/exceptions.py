"""Custom exceptions for the SQL engine."""


class SQLError(Exception):
    """Base exception for all SQL errors."""
    pass


class LexerError(SQLError):
    """Error during tokenization."""

    def __init__(self, message: str, position: int | None = None):
        self.position = position
        if position is not None:
            message = f"{message} at position {position}"
        super().__init__(message)


class ParserError(SQLError):
    """Error during parsing."""

    def __init__(self, message: str, position: int | None = None):
        self.position = position
        if position is not None:
            message = f"{message} at position {position}"
        super().__init__(message)


class ExecutionError(SQLError):
    """Error during query execution."""
    pass


class TableNotFoundError(ExecutionError):
    """Referenced table does not exist."""

    def __init__(self, table_name: str):
        self.table_name = table_name
        super().__init__(f"Table '{table_name}' does not exist")


class TableExistsError(ExecutionError):
    """Table already exists."""

    def __init__(self, table_name: str):
        self.table_name = table_name
        super().__init__(f"Table '{table_name}' already exists")


class ColumnNotFoundError(ExecutionError):
    """Referenced column does not exist."""

    def __init__(self, column_name: str, table_name: str | None = None):
        self.column_name = column_name
        self.table_name = table_name
        if table_name:
            message = f"Column '{column_name}' does not exist in table '{table_name}'"
        else:
            message = f"Column '{column_name}' does not exist"
        super().__init__(message)


class TypeError(ExecutionError):
    """Type mismatch or invalid type."""

    def __init__(self, message: str):
        super().__init__(message)


class ValueError(ExecutionError):
    """Invalid value for column."""

    def __init__(self, message: str):
        super().__init__(message)
