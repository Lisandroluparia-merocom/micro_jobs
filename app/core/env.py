import os
from typing import Any, Callable, Optional


def require_env(key: str, default: Optional[Any] = None, *, cast: Optional[Callable[[str], Any]] = None) -> Any:
    """
    Retrieve a required environment variable.

    Args:
        key: Name of the environment variable.
        default: Optional fallback value.
        cast: Optional callable to transform the string value.

    Raises:
        RuntimeError: If the variable is missing and no default is provided,
            or if casting fails.
    """
    value = os.getenv(key)
    if value is None:
        if default is not None:
            value = default
        else:
            raise RuntimeError(f"Environment variable {key} is required")

    if cast:
        try:
            return cast(value)
        except Exception as exc:  # noqa: BLE001
            raise RuntimeError(f"Failed to cast env var {key!r}: {exc}") from exc
    return value
