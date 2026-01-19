"""SQL tokenizer/lexer."""

from .tokens import Token, TokenType, KEYWORDS
from .exceptions import LexerError


class Lexer:
    """Tokenizes SQL strings into a list of tokens."""

    def __init__(self, sql: str):
        self.sql = sql
        self.pos = 0
        self.length = len(sql)

    def tokenize(self) -> list[Token]:
        """Convert the SQL string into a list of tokens."""
        tokens: list[Token] = []

        while self.pos < self.length:
            self._skip_whitespace()
            if self.pos >= self.length:
                break

            token = self._next_token()
            if token:
                tokens.append(token)

        tokens.append(Token(TokenType.EOF, None, self.pos))
        return tokens

    def _skip_whitespace(self) -> None:
        """Skip whitespace characters."""
        while self.pos < self.length and self.sql[self.pos].isspace():
            self.pos += 1

    def _current_char(self) -> str | None:
        """Return the current character or None if at end."""
        if self.pos >= self.length:
            return None
        return self.sql[self.pos]

    def _peek_char(self) -> str | None:
        """Return the next character without advancing."""
        if self.pos + 1 >= self.length:
            return None
        return self.sql[self.pos + 1]

    def _advance(self) -> str:
        """Advance position and return the current character."""
        char = self.sql[self.pos]
        self.pos += 1
        return char

    def _next_token(self) -> Token | None:
        """Extract the next token from the SQL string."""
        start_pos = self.pos
        char = self._current_char()

        if char is None:
            return None

        # Single-character tokens
        if char == ",":
            self._advance()
            return Token(TokenType.COMMA, ",", start_pos)
        if char == "(":
            self._advance()
            return Token(TokenType.LPAREN, "(", start_pos)
        if char == ")":
            self._advance()
            return Token(TokenType.RPAREN, ")", start_pos)
        if char == "*":
            self._advance()
            return Token(TokenType.STAR, "*", start_pos)
        if char == ";":
            self._advance()
            return Token(TokenType.SEMICOLON, ";", start_pos)

        # Operators
        if char == "=":
            self._advance()
            return Token(TokenType.EQ, "=", start_pos)

        if char == "!":
            self._advance()
            if self._current_char() == "=":
                self._advance()
                return Token(TokenType.NE, "!=", start_pos)
            raise LexerError(f"Unexpected character '!'", start_pos)

        if char == "<":
            self._advance()
            if self._current_char() == "=":
                self._advance()
                return Token(TokenType.LE, "<=", start_pos)
            if self._current_char() == ">":
                self._advance()
                return Token(TokenType.NE, "<>", start_pos)
            return Token(TokenType.LT, "<", start_pos)

        if char == ">":
            self._advance()
            if self._current_char() == "=":
                self._advance()
                return Token(TokenType.GE, ">=", start_pos)
            return Token(TokenType.GT, ">", start_pos)

        # String literals (single or double quotes)
        if char in ("'", '"'):
            return self._read_string(char)

        # Numbers
        if char.isdigit() or (char == "-" and self._peek_char() and self._peek_char().isdigit()):
            return self._read_number()

        # Identifiers and keywords
        if char.isalpha() or char == "_":
            return self._read_identifier()

        raise LexerError(f"Unexpected character '{char}'", start_pos)

    def _read_string(self, quote_char: str) -> Token:
        """Read a string literal."""
        start_pos = self.pos
        self._advance()  # Skip opening quote

        value_chars: list[str] = []
        while self.pos < self.length:
            char = self._current_char()

            if char == quote_char:
                # Check for escaped quote (doubled)
                if self._peek_char() == quote_char:
                    value_chars.append(quote_char)
                    self._advance()
                    self._advance()
                else:
                    self._advance()  # Skip closing quote
                    return Token(TokenType.STRING, "".join(value_chars), start_pos)
            else:
                value_chars.append(char)
                self._advance()

        raise LexerError("Unterminated string literal", start_pos)

    def _read_number(self) -> Token:
        """Read a numeric literal (integer or float)."""
        start_pos = self.pos
        chars: list[str] = []

        # Handle negative sign
        if self._current_char() == "-":
            chars.append(self._advance())

        # Read integer part
        while self.pos < self.length and self.sql[self.pos].isdigit():
            chars.append(self._advance())

        # Check for decimal point
        is_float = False
        if self._current_char() == ".":
            chars.append(self._advance())
            is_float = True

            # Read fractional part
            while self.pos < self.length and self.sql[self.pos].isdigit():
                chars.append(self._advance())

        value_str = "".join(chars)
        if is_float:
            return Token(TokenType.NUMBER, float(value_str), start_pos)
        else:
            return Token(TokenType.NUMBER, int(value_str), start_pos)

    def _read_identifier(self) -> Token:
        """Read an identifier or keyword."""
        start_pos = self.pos
        chars: list[str] = []

        while self.pos < self.length:
            char = self.sql[self.pos]
            if char.isalnum() or char == "_":
                chars.append(self._advance())
            else:
                break

        value = "".join(chars)
        upper_value = value.upper()

        # Check if it's a keyword
        if upper_value in KEYWORDS:
            token_type = KEYWORDS[upper_value]

            # Handle boolean literals
            if token_type == TokenType.TRUE:
                return Token(TokenType.TRUE, True, start_pos)
            if token_type == TokenType.FALSE:
                return Token(TokenType.FALSE, False, start_pos)
            if token_type == TokenType.NULL:
                return Token(TokenType.NULL, None, start_pos)

            return Token(token_type, upper_value, start_pos)

        # It's an identifier
        return Token(TokenType.IDENTIFIER, value, start_pos)
