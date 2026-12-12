"""Errors raised for invalid input or configuration."""


class ShiftWatchError(Exception):
    """Base class for user-facing ShiftWatch errors."""


class DataValidationError(ShiftWatchError):
    """Raised when an input dataset cannot be compared safely."""


class ConfigurationError(ShiftWatchError):
    """Raised when a comparison option is outside its allowed range."""
