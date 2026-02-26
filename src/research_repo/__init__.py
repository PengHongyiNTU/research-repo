"""research-repo package."""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("research-repo")
except PackageNotFoundError:
    __version__ = "0.1.0"

