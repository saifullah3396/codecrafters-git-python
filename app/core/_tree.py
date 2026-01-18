import enum
import hashlib
import os
from pathlib import Path

from ._blob import BlobObject
from ._storage import GitObjectStorage


class FileModes(str, enum.Enum):
    """File modes used in Git tree entries."""

    REGULAR_FILE = "100644"
    EXECUTABLE_FILE = "100755"
    DIR = "40000"


class TreeEntry:
    """Represents a single entry in a Git tree object."""

    def __init__(self, mode: str, name: str, sha: str):
        self.mode = mode
        self.name = name
        self.sha = sha

    def serialize(self) -> bytes:
        """Serialize this tree entry."""
        return f"{self.mode} {self.name}".encode() + b"\x00" + bytes.fromhex(self.sha)

    @classmethod
    def from_bytes(cls, data: bytes) -> tuple["TreeEntry", bytes]:
        """Parse a tree entry from bytes and return the entry plus remaining bytes."""
        # Split on null byte to separate mode+name from sha
        mode_name, rest = data.split(b"\x00", 1)
        mode, name = mode_name.decode().split(" ", 1)

        # SHA is 20 bytes
        sha_bytes = rest[:20]
        sha = sha_bytes.hex()
        remaining = rest[20:]

        return cls(mode, name, sha), remaining

    def __repr__(self) -> str:
        return f"TreeEntry(mode={self.mode}, name={self.name}, sha={self.sha[:8]}...)"


class TreeObject:
    """Represents a Git tree object (pure data model)."""

    def __init__(
        self, entries: list[TreeEntry] = None, storage: GitObjectStorage = None
    ):
        self.entries = entries or []
        self._sha: str | None = None
        self.storage = storage or GitObjectStorage()

    @classmethod
    def from_dir(
        cls, working_dir: Path, storage: GitObjectStorage = None
    ) -> "TreeObject":
        """Create a TreeObject from a directory, computing blob hashes."""
        storage = storage or GitObjectStorage()
        tree = cls(storage=storage)

        for item in sorted(working_dir.iterdir()):
            if ".git" in item.parts:
                continue

            if item.is_file():
                # Create blob and get its SHA
                blob = BlobObject.from_file(item, storage)
                blob.write()
                tree.add_entry(
                    TreeEntry(
                        FileModes.EXECUTABLE_FILE.value
                        if os.access(item, os.X_OK)
                        else FileModes.REGULAR_FILE.value,
                        item.name,
                        blob.sha,
                    )
                )
            elif item.is_dir():
                # Recursively create tree for subdirectory
                subtree = cls.from_dir(item, storage)
                subtree.write()
                tree.add_entry(TreeEntry(FileModes.DIR.value, item.name, subtree.sha))

        return tree

    @classmethod
    def read(cls, sha: str, storage: GitObjectStorage = None) -> "TreeObject":
        """Read a tree object from storage by its SHA."""
        storage = storage or GitObjectStorage()
        content = storage.read_raw(sha)
        header, data = content.split(b"\x00", 1)

        if not header.startswith(b"tree "):
            raise ValueError(f"Object {sha} is not a tree")

        # Parse all entries
        entries = []
        remaining = data
        while remaining:
            entry, remaining = TreeEntry.from_bytes(remaining)
            entries.append(entry)

        tree = cls(entries, storage)
        tree._sha = sha  # Cache the SHA we already know
        return tree

    def add_entry(self, entry: TreeEntry):
        """Add an entry to this tree."""
        self.entries.append(entry)

    def serialize(self) -> bytes:
        """Serialize the tree object with header."""
        # Sort entries by name (Git requirement)
        sorted_entries = sorted(self.entries, key=lambda e: e.name)

        content = b"".join(entry.serialize() for entry in sorted_entries)
        header = f"tree {len(content)}".encode() + b"\x00"
        return header + content

    def list(self, name_only: bool = False) -> list[TreeEntry]:
        """List all entries in this tree."""
        for entry in self.entries:
            mode = entry.mode.encode()
            name = entry.name.encode()
            sha = bytes.fromhex(entry.sha)
            if name_only:
                print(name.decode())
            else:
                print(f"{mode.decode()} {name.decode()} {sha.hex()}")

    @property
    def sha(self) -> str:
        """Get the SHA-1 hash of this tree (cached)."""
        if self._sha is None:
            self._sha = hashlib.sha1(self.serialize()).hexdigest()
        return self._sha

    def write(self) -> str:
        """Write the tree to storage and return its SHA."""
        return self.storage.write_raw(self.sha, self.serialize())

    def __repr__(self) -> str:
        """Return a readable representation."""
        return f"TreeObject(sha={self.sha[:8]}..., entries={len(self.entries)})"
