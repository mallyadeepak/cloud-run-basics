"""AST node definitions for parsed SQL statements."""

from dataclasses import dataclass
from enum import Enum, auto
from typing import Any


class DataType(Enum):
    """SQL data types supported by the engine."""

    INTEGER = auto()
    TEXT = auto()
    FLOAT = auto()
    BOOLEAN = auto()


class ComparisonOp(Enum):
    """Comparison operators for WHERE clauses."""

    EQ = "="
    NE = "!="
    LT = "<"
    GT = ">"
    LE = "<="
    GE = ">="


class LogicalOp(Enum):
    """Logical operators for combining conditions."""

    AND = "AND"
    OR = "OR"


# ---------------------------------------------------------------------------
# Expression nodes (for WHERE clauses)
# ---------------------------------------------------------------------------


@dataclass
class ColumnRef:
    """Reference to a column in a WHERE clause."""

    name: str


@dataclass
class Literal:
    """A literal value (number, string, boolean, null)."""

    value: Any


@dataclass
class Comparison:
    """A comparison expression: column op value."""

    left: ColumnRef | Literal
    op: ComparisonOp
    right: ColumnRef | Literal


@dataclass
class LogicalExpr:
    """A logical expression combining two conditions with AND/OR."""

    left: "Comparison | LogicalExpr"
    op: LogicalOp
    right: "Comparison | LogicalExpr"


# Type alias for WHERE expressions
WhereExpr = Comparison | LogicalExpr | None


# ---------------------------------------------------------------------------
# Column definition (for CREATE TABLE)
# ---------------------------------------------------------------------------


@dataclass
class ColumnDef:
    """Column definition in a CREATE TABLE statement."""

    name: str
    data_type: DataType


# ---------------------------------------------------------------------------
# Statement nodes
# ---------------------------------------------------------------------------


@dataclass
class CreateTableStmt:
    """CREATE TABLE statement."""

    table_name: str
    columns: list[ColumnDef]


@dataclass
class InsertStmt:
    """INSERT INTO statement."""

    table_name: str
    columns: list[str] | None  # None means all columns
    values: list[Any]


@dataclass
class SelectStmt:
    """SELECT statement."""

    columns: list[str]  # ["*"] for select all
    table_name: str
    where: WhereExpr


@dataclass
class UpdateStmt:
    """UPDATE statement."""

    table_name: str
    assignments: dict[str, Any]  # column_name -> new_value
    where: WhereExpr


@dataclass
class DeleteStmt:
    """DELETE FROM statement."""

    table_name: str
    where: WhereExpr


# Type alias for all statement types
Statement = CreateTableStmt | InsertStmt | SelectStmt | UpdateStmt | DeleteStmt
