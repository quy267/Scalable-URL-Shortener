"""Domain-specific exceptions."""


class DomainError(Exception):
    """Base domain exception."""


class URLNotFoundError(DomainError):
    """Raised when a URL with given short_code does not exist."""


class URLExpiredError(DomainError):
    """Raised when a URL has expired."""


class DuplicateShortCodeError(DomainError):
    """Raised when short_code or custom_alias already exists."""


class UserNotFoundError(DomainError):
    """Raised when user does not exist."""


class DuplicateEmailError(DomainError):
    """Raised when email is already registered."""


class InvalidCredentialsError(DomainError):
    """Raised when login credentials are invalid."""


class UnauthorizedError(DomainError):
    """Raised when user lacks permission for the action."""
