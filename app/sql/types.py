"""Type validation and conversion for SQL values."""

from typing import Any

from .ast_nodes import DataType
from .exceptions import TypeError, ValueError


def validate_and_convert(value: Any, data_type: DataType, column_name: str) -> Any:
    """
    Validate and convert a value to the specified data type.

    Args:
        value: The value to validate/convert
        data_type: The target data type
        column_name: Name of the column (for error messages)

    Returns:
        The validated/converted value

    Raises:
        TypeError: If the value cannot be converted to the target type
        ValueError: If the value is invalid
    """
    # NULL is valid for any type
    if value is None:
        return None

    if data_type == DataType.INTEGER:
        return _to_integer(value, column_name)
    elif data_type == DataType.FLOAT:
        return _to_float(value, column_name)
    elif data_type == DataType.TEXT:
        return _to_text(value, column_name)
    elif data_type == DataType.BOOLEAN:
        return _to_boolean(value, column_name)
    else:
        raise TypeError(f"Unknown data type: {data_type}")


def _to_integer(value: Any, column_name: str) -> int:
    """Convert value to integer."""
    if isinstance(value, bool):
        # In Python, bool is a subclass of int, so check bool first
        raise TypeError(
            f"Cannot convert boolean to INTEGER for column '{column_name}'"
        )
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        if value.is_integer():
            return int(value)
        raise TypeError(
            f"Cannot convert float {value} to INTEGER for column '{column_name}'"
        )
    if isinstance(value, str):
        try:
            return int(value)
        except (ValueError, OverflowError):
            raise TypeError(
                f"Cannot convert '{value}' to INTEGER for column '{column_name}'"
            )
    raise TypeError(
        f"Cannot convert {type(value).__name__} to INTEGER for column '{column_name}'"
    )


def _to_float(value: Any, column_name: str) -> float:
    """Convert value to float."""
    if isinstance(value, bool):
        raise TypeError(
            f"Cannot convert boolean to FLOAT for column '{column_name}'"
        )
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value)
        except (ValueError, OverflowError):
            raise TypeError(
                f"Cannot convert '{value}' to FLOAT for column '{column_name}'"
            )
    raise TypeError(
        f"Cannot convert {type(value).__name__} to FLOAT for column '{column_name}'"
    )


def _to_text(value: Any, column_name: str) -> str:
    """Convert value to text."""
    if isinstance(value, str):
        return value
    if isinstance(value, (int, float, bool)):
        return str(value)
    raise TypeError(
        f"Cannot convert {type(value).__name__} to TEXT for column '{column_name}'"
    )


def _to_boolean(value: Any, column_name: str) -> bool:
    """Convert value to boolean."""
    if isinstance(value, bool):
        return value
    if isinstance(value, int):
        if value in (0, 1):
            return bool(value)
        raise ValueError(
            f"Integer {value} cannot be converted to BOOLEAN for column '{column_name}'"
        )
    if isinstance(value, str):
        lower = value.lower()
        if lower in ("true", "1", "yes", "on"):
            return True
        if lower in ("false", "0", "no", "off"):
            return False
        raise ValueError(
            f"String '{value}' cannot be converted to BOOLEAN for column '{column_name}'"
        )
    raise TypeError(
        f"Cannot convert {type(value).__name__} to BOOLEAN for column '{column_name}'"
    )


def get_python_type(data_type: DataType) -> type:
    """Get the Python type corresponding to a SQL data type."""
    type_map = {
        DataType.INTEGER: int,
        DataType.FLOAT: float,
        DataType.TEXT: str,
        DataType.BOOLEAN: bool,
    }
    return type_map[data_type]
