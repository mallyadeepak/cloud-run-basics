"""Query executor for the SQL engine."""

from dataclasses import dataclass
from typing import Any, Callable

from .ast_nodes import (
    ComparisonOp,
    LogicalOp,
    ColumnRef,
    Literal,
    Comparison,
    LogicalExpr,
    WhereExpr,
    CreateTableStmt,
    InsertStmt,
    SelectStmt,
    UpdateStmt,
    DeleteStmt,
    Statement,
)
from .storage import Storage
from .exceptions import ExecutionError


@dataclass
class QueryResult:
    """Result of executing a SQL query."""

    success: bool
    message: str
    rows: list[dict[str, Any]] | None = None
    affected_count: int = 0


class WhereEvaluator:
    """Evaluates WHERE clause expressions against rows."""

    def __init__(self, where_expr: WhereExpr):
        self.where_expr = where_expr

    def build_predicate(self) -> Callable[[dict[str, Any]], bool]:
        """Build a predicate function from the WHERE expression."""
        if self.where_expr is None:
            return lambda row: True
        return lambda row: self._evaluate(self.where_expr, row)

    def _evaluate(
        self,
        expr: Comparison | LogicalExpr,
        row: dict[str, Any]
    ) -> bool:
        """Recursively evaluate an expression against a row."""
        if isinstance(expr, Comparison):
            return self._evaluate_comparison(expr, row)
        elif isinstance(expr, LogicalExpr):
            return self._evaluate_logical(expr, row)
        else:
            raise ExecutionError(f"Unknown expression type: {type(expr)}")

    def _evaluate_comparison(
        self,
        comp: Comparison,
        row: dict[str, Any]
    ) -> bool:
        """Evaluate a comparison expression."""
        left_value = self._get_operand_value(comp.left, row)
        right_value = self._get_operand_value(comp.right, row)

        # Handle NULL comparisons (NULL compared to anything is False)
        if left_value is None or right_value is None:
            return False

        return self._compare(left_value, comp.op, right_value)

    def _evaluate_logical(
        self,
        expr: LogicalExpr,
        row: dict[str, Any]
    ) -> bool:
        """Evaluate a logical expression with short-circuit evaluation."""
        left_result = self._evaluate(expr.left, row)

        if expr.op == LogicalOp.AND:
            # Short-circuit: if left is False, no need to evaluate right
            if not left_result:
                return False
            return self._evaluate(expr.right, row)
        elif expr.op == LogicalOp.OR:
            # Short-circuit: if left is True, no need to evaluate right
            if left_result:
                return True
            return self._evaluate(expr.right, row)
        else:
            raise ExecutionError(f"Unknown logical operator: {expr.op}")

    def _get_operand_value(
        self,
        operand: ColumnRef | Literal,
        row: dict[str, Any]
    ) -> Any:
        """Get the value of an operand."""
        if isinstance(operand, ColumnRef):
            return row.get(operand.name)
        elif isinstance(operand, Literal):
            return operand.value
        else:
            raise ExecutionError(f"Unknown operand type: {type(operand)}")

    def _compare(self, left: Any, op: ComparisonOp, right: Any) -> bool:
        """Perform a comparison between two values."""
        try:
            if op == ComparisonOp.EQ:
                return left == right
            elif op == ComparisonOp.NE:
                return left != right
            elif op == ComparisonOp.LT:
                return left < right
            elif op == ComparisonOp.GT:
                return left > right
            elif op == ComparisonOp.LE:
                return left <= right
            elif op == ComparisonOp.GE:
                return left >= right
            else:
                raise ExecutionError(f"Unknown comparison operator: {op}")
        except TypeError:
            # Type comparison error (e.g., comparing str to int)
            return False


class Executor:
    """Executes SQL statements against storage."""

    def __init__(self, storage: Storage):
        self.storage = storage

    def execute(self, stmt: Statement) -> QueryResult:
        """Execute a SQL statement and return the result."""
        if isinstance(stmt, CreateTableStmt):
            return self._execute_create_table(stmt)
        elif isinstance(stmt, InsertStmt):
            return self._execute_insert(stmt)
        elif isinstance(stmt, SelectStmt):
            return self._execute_select(stmt)
        elif isinstance(stmt, UpdateStmt):
            return self._execute_update(stmt)
        elif isinstance(stmt, DeleteStmt):
            return self._execute_delete(stmt)
        else:
            raise ExecutionError(f"Unknown statement type: {type(stmt)}")

    def _execute_create_table(self, stmt: CreateTableStmt) -> QueryResult:
        """Execute a CREATE TABLE statement."""
        self.storage.create_table(stmt.table_name, stmt.columns)
        return QueryResult(
            success=True,
            message=f"Table '{stmt.table_name}' created"
        )

    def _execute_insert(self, stmt: InsertStmt) -> QueryResult:
        """Execute an INSERT statement."""
        self.storage.insert(stmt.table_name, stmt.columns, stmt.values)
        return QueryResult(
            success=True,
            message="1 row inserted",
            affected_count=1
        )

    def _execute_select(self, stmt: SelectStmt) -> QueryResult:
        """Execute a SELECT statement."""
        evaluator = WhereEvaluator(stmt.where)
        predicate = evaluator.build_predicate()

        rows = self.storage.select(
            stmt.table_name,
            stmt.columns,
            predicate
        )

        row_count = len(rows)
        if row_count == 1:
            message = "1 row returned"
        else:
            message = f"{row_count} rows returned"

        return QueryResult(
            success=True,
            message=message,
            rows=rows
        )

    def _execute_update(self, stmt: UpdateStmt) -> QueryResult:
        """Execute an UPDATE statement."""
        evaluator = WhereEvaluator(stmt.where)
        predicate = evaluator.build_predicate()

        affected = self.storage.update(
            stmt.table_name,
            stmt.assignments,
            predicate
        )

        if affected == 1:
            message = "1 row updated"
        else:
            message = f"{affected} rows updated"

        return QueryResult(
            success=True,
            message=message,
            affected_count=affected
        )

    def _execute_delete(self, stmt: DeleteStmt) -> QueryResult:
        """Execute a DELETE statement."""
        evaluator = WhereEvaluator(stmt.where)
        predicate = evaluator.build_predicate()

        affected = self.storage.delete(stmt.table_name, predicate)

        if affected == 1:
            message = "1 row deleted"
        else:
            message = f"{affected} rows deleted"

        return QueryResult(
            success=True,
            message=message,
            affected_count=affected
        )
