"""Token types and Token dataclass for the SQL lexer."""

from dataclasses import dataclass
from enum import Enum, auto


class TokenType(Enum):
    """Types of tokens recognized by the SQL lexer."""

    # Keywords
    SELECT = auto()
    FROM = auto()
    WHERE = auto()
    INSERT = auto()
    INTO = auto()
    VALUES = auto()
    UPDATE = auto()
    SET = auto()
    DELETE = auto()
    CREATE = auto()
    TABLE = auto()
    DROP = auto()
    AND = auto()
    OR = auto()
    NOT = auto()
    NULL = auto()
    TRUE = auto()
    FALSE = auto()

    # Data types
    INTEGER = auto()
    TEXT = auto()
    FLOAT = auto()
    BOOLEAN = auto()

    # Operators
    EQ = auto()       # =
    NE = auto()       # != or <>
    LT = auto()       # <
    GT = auto()       # >
    LE = auto()       # <=
    GE = auto()       # >=

    # Punctuation
    COMMA = auto()    # ,
    LPAREN = auto()   # (
    RPAREN = auto()   # )
    STAR = auto()     # *
    SEMICOLON = auto()  # ;

    # Literals
    NUMBER = auto()
    STRING = auto()
    IDENTIFIER = auto()

    # Special
    EOF = auto()


# Keywords mapping (case-insensitive)
KEYWORDS: dict[str, TokenType] = {
    "SELECT": TokenType.SELECT,
    "FROM": TokenType.FROM,
    "WHERE": TokenType.WHERE,
    "INSERT": TokenType.INSERT,
    "INTO": TokenType.INTO,
    "VALUES": TokenType.VALUES,
    "UPDATE": TokenType.UPDATE,
    "SET": TokenType.SET,
    "DELETE": TokenType.DELETE,
    "CREATE": TokenType.CREATE,
    "TABLE": TokenType.TABLE,
    "DROP": TokenType.DROP,
    "AND": TokenType.AND,
    "OR": TokenType.OR,
    "NOT": TokenType.NOT,
    "NULL": TokenType.NULL,
    "TRUE": TokenType.TRUE,
    "FALSE": TokenType.FALSE,
    "INTEGER": TokenType.INTEGER,
    "TEXT": TokenType.TEXT,
    "FLOAT": TokenType.FLOAT,
    "BOOLEAN": TokenType.BOOLEAN,
}


@dataclass
class Token:
    """A single token from the SQL lexer."""

    type: TokenType
    value: str | int | float | bool | None
    position: int

    def __repr__(self) -> str:
        return f"Token({self.type.name}, {self.value!r}, pos={self.position})"
