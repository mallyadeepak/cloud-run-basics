"""Recursive descent SQL parser."""

from typing import Any

from .tokens import Token, TokenType
from .lexer import Lexer
from .ast_nodes import (
    DataType,
    ComparisonOp,
    LogicalOp,
    ColumnRef,
    Literal,
    Comparison,
    LogicalExpr,
    WhereExpr,
    ColumnDef,
    CreateTableStmt,
    InsertStmt,
    SelectStmt,
    UpdateStmt,
    DeleteStmt,
    Statement,
)
from .exceptions import ParserError


class Parser:
    """Recursive descent parser for SQL statements."""

    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos = 0

    @classmethod
    def from_sql(cls, sql: str) -> "Parser":
        """Create a parser from a SQL string."""
        lexer = Lexer(sql)
        tokens = lexer.tokenize()
        return cls(tokens)

    def parse(self) -> Statement:
        """Parse the tokens into an AST statement."""
        stmt = self._parse_statement()

        # Allow optional semicolon at end
        if self._check(TokenType.SEMICOLON):
            self._advance()

        # Ensure we've consumed all tokens
        if not self._check(TokenType.EOF):
            raise ParserError(
                f"Unexpected token: {self._current().value}",
                self._current().position
            )

        return stmt

    def _current(self) -> Token:
        """Return the current token."""
        return self.tokens[self.pos]

    def _check(self, *types: TokenType) -> bool:
        """Check if current token is one of the given types."""
        return self._current().type in types

    def _advance(self) -> Token:
        """Advance and return the current token."""
        token = self.tokens[self.pos]
        if self.pos < len(self.tokens) - 1:
            self.pos += 1
        return token

    def _expect(self, token_type: TokenType, message: str | None = None) -> Token:
        """Expect and consume a specific token type."""
        if not self._check(token_type):
            msg = message or f"Expected {token_type.name}, got {self._current().type.name}"
            raise ParserError(msg, self._current().position)
        return self._advance()

    def _parse_statement(self) -> Statement:
        """Parse a SQL statement."""
        if self._check(TokenType.SELECT):
            return self._parse_select()
        elif self._check(TokenType.INSERT):
            return self._parse_insert()
        elif self._check(TokenType.UPDATE):
            return self._parse_update()
        elif self._check(TokenType.DELETE):
            return self._parse_delete()
        elif self._check(TokenType.CREATE):
            return self._parse_create()
        else:
            raise ParserError(
                f"Unexpected token: {self._current().value}",
                self._current().position
            )

    def _parse_select(self) -> SelectStmt:
        """Parse a SELECT statement."""
        self._expect(TokenType.SELECT)

        # Parse column list
        columns = self._parse_select_columns()

        self._expect(TokenType.FROM, "Expected FROM after column list")

        # Parse table name
        table_token = self._expect(TokenType.IDENTIFIER, "Expected table name")
        table_name = table_token.value

        # Parse optional WHERE clause
        where = self._parse_where_clause()

        return SelectStmt(columns=columns, table_name=table_name, where=where)

    def _parse_select_columns(self) -> list[str]:
        """Parse the column list in a SELECT statement."""
        columns: list[str] = []

        # Check for SELECT *
        if self._check(TokenType.STAR):
            self._advance()
            return ["*"]

        # Parse column names
        while True:
            token = self._expect(TokenType.IDENTIFIER, "Expected column name")
            columns.append(token.value)

            if self._check(TokenType.COMMA):
                self._advance()
            else:
                break

        return columns

    def _parse_insert(self) -> InsertStmt:
        """Parse an INSERT statement."""
        self._expect(TokenType.INSERT)
        self._expect(TokenType.INTO, "Expected INTO after INSERT")

        table_token = self._expect(TokenType.IDENTIFIER, "Expected table name")
        table_name = table_token.value

        # Check for optional column list
        columns: list[str] | None = None
        if self._check(TokenType.LPAREN):
            self._advance()
            columns = []
            while True:
                col_token = self._expect(TokenType.IDENTIFIER, "Expected column name")
                columns.append(col_token.value)
                if self._check(TokenType.COMMA):
                    self._advance()
                else:
                    break
            self._expect(TokenType.RPAREN, "Expected ) after column list")

        self._expect(TokenType.VALUES, "Expected VALUES")
        self._expect(TokenType.LPAREN, "Expected ( after VALUES")

        # Parse values
        values = self._parse_value_list()

        self._expect(TokenType.RPAREN, "Expected ) after values")

        return InsertStmt(table_name=table_name, columns=columns, values=values)

    def _parse_value_list(self) -> list[Any]:
        """Parse a comma-separated list of values."""
        values: list[Any] = []

        while True:
            value = self._parse_value()
            values.append(value)

            if self._check(TokenType.COMMA):
                self._advance()
            else:
                break

        return values

    def _parse_value(self) -> Any:
        """Parse a single value (literal)."""
        token = self._current()

        if token.type == TokenType.NUMBER:
            self._advance()
            return token.value
        elif token.type == TokenType.STRING:
            self._advance()
            return token.value
        elif token.type == TokenType.TRUE:
            self._advance()
            return True
        elif token.type == TokenType.FALSE:
            self._advance()
            return False
        elif token.type == TokenType.NULL:
            self._advance()
            return None
        else:
            raise ParserError(f"Expected value, got {token.type.name}", token.position)

    def _parse_update(self) -> UpdateStmt:
        """Parse an UPDATE statement."""
        self._expect(TokenType.UPDATE)

        table_token = self._expect(TokenType.IDENTIFIER, "Expected table name")
        table_name = table_token.value

        self._expect(TokenType.SET, "Expected SET after table name")

        # Parse assignments
        assignments: dict[str, Any] = {}
        while True:
            col_token = self._expect(TokenType.IDENTIFIER, "Expected column name")
            self._expect(TokenType.EQ, "Expected = after column name")
            value = self._parse_value()
            assignments[col_token.value] = value

            if self._check(TokenType.COMMA):
                self._advance()
            else:
                break

        # Parse optional WHERE clause
        where = self._parse_where_clause()

        return UpdateStmt(table_name=table_name, assignments=assignments, where=where)

    def _parse_delete(self) -> DeleteStmt:
        """Parse a DELETE statement."""
        self._expect(TokenType.DELETE)
        self._expect(TokenType.FROM, "Expected FROM after DELETE")

        table_token = self._expect(TokenType.IDENTIFIER, "Expected table name")
        table_name = table_token.value

        # Parse optional WHERE clause
        where = self._parse_where_clause()

        return DeleteStmt(table_name=table_name, where=where)

    def _parse_create(self) -> CreateTableStmt:
        """Parse a CREATE TABLE statement."""
        self._expect(TokenType.CREATE)
        self._expect(TokenType.TABLE, "Expected TABLE after CREATE")

        table_token = self._expect(TokenType.IDENTIFIER, "Expected table name")
        table_name = table_token.value

        self._expect(TokenType.LPAREN, "Expected ( after table name")

        # Parse column definitions
        columns: list[ColumnDef] = []
        while True:
            col_def = self._parse_column_def()
            columns.append(col_def)

            if self._check(TokenType.COMMA):
                self._advance()
            else:
                break

        self._expect(TokenType.RPAREN, "Expected ) after column definitions")

        return CreateTableStmt(table_name=table_name, columns=columns)

    def _parse_column_def(self) -> ColumnDef:
        """Parse a column definition."""
        name_token = self._expect(TokenType.IDENTIFIER, "Expected column name")

        # Parse data type
        type_token = self._current()
        if type_token.type == TokenType.INTEGER:
            self._advance()
            data_type = DataType.INTEGER
        elif type_token.type == TokenType.TEXT:
            self._advance()
            data_type = DataType.TEXT
        elif type_token.type == TokenType.FLOAT:
            self._advance()
            data_type = DataType.FLOAT
        elif type_token.type == TokenType.BOOLEAN:
            self._advance()
            data_type = DataType.BOOLEAN
        else:
            raise ParserError(
                f"Expected data type, got {type_token.type.name}",
                type_token.position
            )

        return ColumnDef(name=name_token.value, data_type=data_type)

    def _parse_where_clause(self) -> WhereExpr:
        """Parse an optional WHERE clause."""
        if not self._check(TokenType.WHERE):
            return None

        self._advance()  # consume WHERE
        return self._parse_or_expr()

    def _parse_or_expr(self) -> Comparison | LogicalExpr:
        """Parse OR expressions (lowest precedence)."""
        left = self._parse_and_expr()

        while self._check(TokenType.OR):
            self._advance()
            right = self._parse_and_expr()
            left = LogicalExpr(left=left, op=LogicalOp.OR, right=right)

        return left

    def _parse_and_expr(self) -> Comparison | LogicalExpr:
        """Parse AND expressions (higher precedence than OR)."""
        left = self._parse_comparison()

        while self._check(TokenType.AND):
            self._advance()
            right = self._parse_comparison()
            left = LogicalExpr(left=left, op=LogicalOp.AND, right=right)

        return left

    def _parse_comparison(self) -> Comparison:
        """Parse a comparison expression."""
        # Parse left operand (column reference or literal)
        left = self._parse_operand()

        # Parse comparison operator
        op = self._parse_comparison_op()

        # Parse right operand
        right = self._parse_operand()

        return Comparison(left=left, op=op, right=right)

    def _parse_operand(self) -> ColumnRef | Literal:
        """Parse an operand (column reference or literal value)."""
        token = self._current()

        if token.type == TokenType.IDENTIFIER:
            self._advance()
            return ColumnRef(name=token.value)
        elif token.type == TokenType.NUMBER:
            self._advance()
            return Literal(value=token.value)
        elif token.type == TokenType.STRING:
            self._advance()
            return Literal(value=token.value)
        elif token.type == TokenType.TRUE:
            self._advance()
            return Literal(value=True)
        elif token.type == TokenType.FALSE:
            self._advance()
            return Literal(value=False)
        elif token.type == TokenType.NULL:
            self._advance()
            return Literal(value=None)
        else:
            raise ParserError(f"Expected operand, got {token.type.name}", token.position)

    def _parse_comparison_op(self) -> ComparisonOp:
        """Parse a comparison operator."""
        token = self._current()
        op_map = {
            TokenType.EQ: ComparisonOp.EQ,
            TokenType.NE: ComparisonOp.NE,
            TokenType.LT: ComparisonOp.LT,
            TokenType.GT: ComparisonOp.GT,
            TokenType.LE: ComparisonOp.LE,
            TokenType.GE: ComparisonOp.GE,
        }

        if token.type in op_map:
            self._advance()
            return op_map[token.type]

        raise ParserError(
            f"Expected comparison operator, got {token.type.name}",
            token.position
        )
