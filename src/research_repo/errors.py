"""Domain-specific exceptions for research-repo."""


class ResearchRepoError(Exception):
    """Base exception for user-facing failures."""


class InvalidTemplateError(ResearchRepoError):
    """Raised when a template identifier is unknown."""


class TargetPathError(ResearchRepoError):
    """Raised when target path validation fails."""


class TemplateSourceError(ResearchRepoError):
    """Raised when a custom template source is invalid."""


class CopierExecutionError(ResearchRepoError):
    """Raised when Copier fails to generate the project."""

