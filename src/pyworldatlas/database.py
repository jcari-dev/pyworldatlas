"""Read-only access to the bundled SQLite database.

The database ships inside the package, so the atlas works offline. It is
opened read-only with ``mode=ro`` so nothing can change it by accident. The
atlas then checks the schema version, so the code and the data always match.
"""

from __future__ import annotations

from pathlib import Path
import sqlite3
from typing import Any

from .exceptions import DatasetNotFoundError


_BUNDLED = Path(__file__).resolve().parent / "data" / "atlas.sqlite3"

THREAD_MESSAGE = (
    "This Atlas was created in a different thread. An Atlas can only be used "
    "in the thread that created it: create one Atlas in each thread that needs one."
)


class Connection(sqlite3.Connection):
    """A SQLite connection that explains the one-thread rule in plain words.

    SQLite refuses a connection used outside the thread that opened it. The
    error type stays ``sqlite3.ProgrammingError``; only the message changes.
    """

    def execute(self, sql: str, parameters: Any = (), /) -> sqlite3.Cursor:
        try:
            return super().execute(sql, parameters)
        except sqlite3.ProgrammingError as error:
            if "thread" in str(error):
                raise sqlite3.ProgrammingError(THREAD_MESSAGE) from error
            raise


class Database:
    """A small read-only SQLite connection wrapper."""

    def __init__(self, path: str | Path | None = None) -> None:
        selected = Path(path) if path else _BUNDLED
        if not selected.is_file():
            raise DatasetNotFoundError(f"Atlas dataset not found: {selected}")
        uri = f"file:{selected.resolve().as_posix()}?mode=ro&immutable=1"
        self.connection = sqlite3.connect(uri, uri=True, factory=Connection)
        self.connection.row_factory = sqlite3.Row

    def close(self) -> None:
        """Close the database connection."""
        self.connection.close()

