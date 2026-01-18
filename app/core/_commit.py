import time

from ._storage import GitObjectStorage


class AuthorEntry:
    """Represents a Git blob object (pure data model)."""

    def __init__(
        self,
        name: str,
        email: str,
    ):
        self.name = name
        self.email = email

    @classmethod
    def from_string(cls, data: str) -> "AuthorEntry":
        """Create an AuthorEntry from a string like 'Name <email>'."""
        name_part, email_part, _rest = data.split(" ", 2)
        name = name_part.strip()
        email = email_part[1:-1].strip()  # Remove < and >
        return cls(name, email)

    def serialize(self) -> str:
        """Serialize the blob object with header."""
        return f"{self.name} <{self.email}>"


class CommmitterEntry(AuthorEntry):
    """Represents a Git blob object (pure data model)."""

    pass


class CommitObject:
    """Represents a Git blob object (pure data model)."""

    def __init__(
        self,
        tree: str,
        parent: str | None = None,
        author: AuthorEntry = AuthorEntry("John Doe", "john.doe@example.com"),
        committer: CommmitterEntry = CommmitterEntry(
            "John Doe", "john.doe@example.com"
        ),
        message: str = "",
        storage: GitObjectStorage = None,
    ):
        self._tree_sha = tree
        self._parent_sha = parent
        self._author = author
        self._committer = committer
        self._message = message
        self._storage = storage or GitObjectStorage()

        # validate tree and parent sha exists
        assert self._storage.exists(self._tree_sha), "Tree object does not exist"
        if self._parent_sha:
            (
                self._storage.exists(self._parent_sha),
                "Parent commit object does not exist",
            )

    def serialize(self) -> bytes:
        """Serialize the blob object with header."""
        timestamp = int(time.time())
        timezone = time.strftime("%z")
        content = f"tree {self._tree_sha}\n"
        if self._parent_sha:
            content += f"parent {self._parent_sha}\n"
        content += f"author {self._author.serialize()} {timestamp} {timezone}\n"
        content += f"committer {self._committer.serialize()} {timestamp} {timezone}\n"
        content += f"\n{self._message}\n"
        header = f"commit {len(content)}".encode() + b"\x00"
        return header + content.encode()

    @classmethod
    def read(cls, sha: str, storage: GitObjectStorage = None) -> "CommitObject":
        """Read a blob object from storage by its SHA."""
        storage = storage or GitObjectStorage()
        content = storage.read_raw(sha)
        header, data = content.split(b"\x00", 1)

        if not header.startswith(b"commit "):
            raise ValueError(f"Object {sha} is not a commit")
        # Parse commit data more efficiently
        lines = data.decode().split("\n")
        tree_sha = None
        parent_sha = None
        author_entry = None
        committer_entry = None

        # Parse header lines until we hit the empty line before message
        i = 0
        for i, line in enumerate(lines):
            if not line:  # Empty line marks start of message
                break

            key, _, value = line.partition(" ")
            if key == "tree":
                tree_sha = value
            elif key == "parent":
                parent_sha = value
            elif key == "author":
                author_entry = AuthorEntry.from_string(value)
            elif key == "committer":
                committer_entry = CommmitterEntry.from_string(value)

        # Message starts after the empty line (at index i+1)
        message = "\n".join(lines[i + 1 :])
        commit = cls(
            tree_sha,
            parent_sha,
            author=author_entry,
            committer=committer_entry,
            message=message,
            storage=storage,
        )
        return commit

    def show(self) -> str:
        """Return a readable representation of the commit."""
        parent_line = f"Parent: {self._parent_sha}\n" if self._parent_sha else ""
        return (
            f"Tree: {self._tree_sha}\n"
            f"{parent_line}"
            f"Author: {self._author.serialize()}\n"
            f"Committer: {self._committer.serialize()}\n\n"
            f"{self._message}\n"
        )

    def write(self) -> str:
        """Write the blob to storage and return its SHA."""
        return self._storage.write_raw(self.serialize())
