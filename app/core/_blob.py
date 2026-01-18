from pathlib import Path

from ._storage import GitObjectStorage


class BlobObject:
    """Represents a Git blob object (pure data model)."""

    def __init__(self, data: bytes, storage: GitObjectStorage = None):
        self._data = data
        self._storage = storage or GitObjectStorage()

    @classmethod
    def from_file(
        cls, file_path: Path, storage: GitObjectStorage = None
    ) -> "BlobObject":
        """Create a BlobObject from a file path."""
        data = file_path.read_bytes()
        return cls(data, storage)

    @classmethod
    def read(cls, sha: str, storage: GitObjectStorage = None) -> "BlobObject":
        """Read a blob object from storage by its SHA."""
        storage = storage or GitObjectStorage()
        content = storage.read_raw(sha)
        header, data = content.split(b"\x00", 1)

        if not header.startswith(b"blob "):
            raise ValueError(f"Object {sha} is not a blob")

        blob = cls(data, storage)
        return blob

    def serialize(self) -> bytes:
        """Serialize the blob object with header."""
        header = f"blob {len(self._data)}".encode() + b"\x00"
        return header + self._data

    def write(self) -> str:
        """Write the blob to storage and return its SHA."""
        return self._storage.write_raw(self.serialize())

    def __str__(self) -> str:
        """Return the blob content as a string."""
        return self._data.decode()

    def __repr__(self) -> str:
        """Return a readable representation."""
        return f"BlobObject(size={len(self._data)})"
