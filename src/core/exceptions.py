"""Custom exceptions for GFS Miner application."""


class GFSMinerError(Exception):
    """Base exception for GFS Miner application."""
    pass


class ConfigurationError(GFSMinerError):
    """Raised when configuration is invalid or cannot be loaded."""
    pass


class DownloadError(GFSMinerError):
    """Raised when file download fails."""
    pass


class DataProcessingError(GFSMinerError):
    """Raised when data processing fails."""
    pass


class DatabaseError(GFSMinerError):
    """Raised when database operation fails."""
    pass


class FileParsingError(GFSMinerError):
    """Raised when file parsing fails."""
    pass
