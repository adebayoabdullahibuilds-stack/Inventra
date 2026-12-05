class DomainError(Exception):
    """Base class for expected domain and application failures."""


class DuplicateSkuError(DomainError):
    """Raised when a product SKU is already in use."""


class InvalidCategoryError(DomainError):
    """Raised when category input violates domain rules."""


class InvalidProductError(DomainError):
    """Raised when product input violates domain rules."""


class PersistenceError(Exception):
    """Raised when persistence fails for a reason other than domain conflict."""
