import zlib
from pathlib import Path


class GitObjectStorage:
    """Handles reading and writing Git objects to .git/objects."""

    def __init__(self, git_dir: Path = Path(".git")):
        self.objects_dir = git_dir / "objects"

    def _get_object_path(self, sha: str) -> Path:
        """Get the file path for an object by its SHA."""
        return self.objects_dir / sha[:2] / sha[2:]

    def exists(self, sha: str) -> bool:
        """Check if an object exists in storage."""
        return self._get_object_path(sha).exists()

    def read_raw(self, sha: str) -> bytes:
        """Read raw compressed object data from disk."""
        object_path = self._get_object_path(sha)
        if not object_path.exists():
            raise FileNotFoundError(f"Object {sha} not found")

        with open(object_path, "rb") as f:
            return zlib.decompress(f.read())

    def write_raw(self, sha: str, content: bytes) -> str:
        """Write raw content to disk and return the SHA."""
        object_path = self._get_object_path(sha)

        # Don't write if already exists
        if object_path.exists():
            return sha

        object_path.parent.mkdir(parents=True, exist_ok=True)
        object_path.write_bytes(zlib.compress(content))
        return sha
