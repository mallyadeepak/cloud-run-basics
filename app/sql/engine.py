"""SQLEngine facade class combining all SQL components."""

from .lexer import Lexer
from .parser import Parser
from .executor import Executor, QueryResult
from .storage import Storage
from .exceptions import SQLError


class SQLEngine:
    """
    Facade class for the in-memory SQL database engine.

    Provides a simple interface for executing SQL statements.
    """

    def __init__(self):
        self.storage = Storage()
        self.executor = Executor(self.storage)

    def execute(self, sql: str) -> QueryResult:
        """
        Execute a SQL statement and return the result.

        Args:
            sql: The SQL statement to execute

        Returns:
            QueryResult with success status, message, and optional rows/affected_count

        Raises:
            SQLError: If there's an error during lexing, parsing, or execution
        """
        # Tokenize
        lexer = Lexer(sql)
        tokens = lexer.tokenize()

        # Parse
        parser = Parser(tokens)
        stmt = parser.parse()

        # Execute
        return self.executor.execute(stmt)

    def execute_safe(self, sql: str) -> QueryResult:
        """
        Execute a SQL statement, catching all errors.

        Returns a QueryResult with success=False and error message on failure.
        """
        try:
            return self.execute(sql)
        except SQLError as e:
            return QueryResult(
                success=False,
                message=str(e)
            )
        except Exception as e:
            return QueryResult(
                success=False,
                message=f"Internal error: {str(e)}"
            )

    def clear(self) -> None:
        """Clear all tables (useful for testing)."""
        self.storage.clear()
