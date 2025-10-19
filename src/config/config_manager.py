"""Configuration manager for centralized configuration handling."""
import os
from pathlib import Path
from typing import Dict, Any, Optional

import yaml


class ConfigurationError(Exception):
    """Raised when configuration is invalid or cannot be loaded."""
    pass


class ConfigManager:
    """
    Singleton configuration manager for the GFS Miner application.
    
    This class provides centralized access to configuration settings
    and implements the Singleton pattern to ensure only one instance exists.
    """
    
    _instance: Optional['ConfigManager'] = None
    _config: Optional[Dict[str, Any]] = None
    
    def __new__(cls, config_path: Optional[str] = None):
        """Create or return the singleton instance."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize the configuration manager.
        
        Args:
            config_path: Path to the YAML configuration file
        """
        if self._config is None:
            if config_path is None:
                config_path = self._get_default_config_path()
            self._load_config(config_path)
    
    @staticmethod
    def _get_default_config_path() -> str:
        """Get the default configuration file path."""
        base_path = Path(__file__).parent.parent.parent
        return str(base_path / "config.yaml")
    
    def _load_config(self, config_path: str) -> None:
        """
        Load configuration from YAML file.
        
        Args:
            config_path: Path to the YAML configuration file
            
        Raises:
            ConfigurationError: If file cannot be read or parsed
        """
        try:
            with open(config_path, 'r') as file:
                self._config = yaml.safe_load(file)
                if self._config is None:
                    raise ConfigurationError(f"Configuration file {config_path} is empty")
        except FileNotFoundError:
            raise ConfigurationError(f"Configuration file not found: {config_path}")
        except yaml.YAMLError as exc:
            raise ConfigurationError(f"Failed to parse YAML configuration: {exc}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value by key using dot notation.
        
        Args:
            key: Configuration key (supports dot notation, e.g., 'gfs-miner.start_date')
            default: Default value if key not found
            
        Returns:
            Configuration value or default
        """
        keys = key.split('.')
        value = self._config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    @property
    def gfs_config(self) -> Dict[str, Any]:
        """Get GFS-specific configuration."""
        return self.get('gfs-miner', {})
    
    @property
    def start_date(self) -> str:
        """Get start date from configuration."""
        return self.gfs_config.get('start_date')
    
    @property
    def end_date(self) -> str:
        """Get end date from configuration."""
        return self.gfs_config.get('end_date')
    
    @property
    def release_hours(self) -> list:
        """Get release hours from configuration."""
        return self.gfs_config.get('release_hours', [])
    
    @property
    def output_dir(self) -> str:
        """Get output directory from configuration."""
        return self.gfs_config.get('output_dir')
    
    @property
    def latitude(self) -> float:
        """Get latitude from configuration."""
        return self.gfs_config.get('latitude')
    
    @property
    def longitude(self) -> float:
        """Get longitude from configuration."""
        return self.gfs_config.get('longitude')
    
    @property
    def celery_broker_url(self) -> str:
        """Get Celery broker URL from configuration."""
        return self.gfs_config.get('celery_broker_url')
    
    @property
    def db_uri(self) -> str:
        """Get database URI from configuration."""
        return self.gfs_config.get('db', {}).get('uri_connection')
    
    def reload(self, config_path: Optional[str] = None) -> None:
        """
        Reload configuration from file.
        
        Args:
            config_path: Path to the YAML configuration file
        """
        if config_path is None:
            config_path = self._get_default_config_path()
        self._load_config(config_path)
