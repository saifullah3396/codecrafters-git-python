import hashlib
from pathlib import Path

from ._storage import GitObjectStorage


class BlobObject:
    """Represents a Git blob object (pure data model)."""

    def __init__(self, data: bytes, storage: GitObjectStorage = None):
        self.data = data
        self._sha: str | None = None
        self.storage = storage or GitObjectStorage()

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
        blob._sha = sha  # Cache the SHA we already know
        return blob

    def serialize(self) -> bytes:
        """Serialize the blob object with header."""
        header = f"blob {len(self.data)}".encode() + b"\x00"
        return header + self.data

    @property
    def sha(self) -> str:
        """Get the SHA-1 hash of this blob (cached)."""
        if self._sha is None:
            self._sha = hashlib.sha1(self.serialize()).hexdigest()
        return self._sha

    def write(self) -> str:
        """Write the blob to storage and return its SHA."""
        return self.storage.write_raw(self.sha, self.serialize())

    def __str__(self) -> str:
        """Return the blob content as a string."""
        return self.data.decode()

    def __repr__(self) -> str:
        """Return a readable representation."""
        return f"BlobObject(sha={self.sha[:8]}..., size={len(self.data)})"
