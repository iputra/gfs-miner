"""Download service for GFS data files."""
import os
from pathlib import Path
from typing import Optional

import requests

from ..core.exceptions import DownloadError


class DownloadService:
    """
    Service for downloading files from remote URLs.
    
    This class provides methods to download GFS GRIB2 files
    with proper error handling and progress tracking.
    """
    
    DEFAULT_CHUNK_SIZE = 8192
    DEFAULT_TIMEOUT = 300  # seconds
    
    def __init__(
        self,
        chunk_size: int = DEFAULT_CHUNK_SIZE,
        timeout: int = DEFAULT_TIMEOUT
    ):
        """
        Initialize the download service.
        
        Args:
            chunk_size: Size of chunks to download (default: 8192 bytes)
            timeout: Request timeout in seconds (default: 300)
        """
        self.chunk_size = chunk_size
        self.timeout = timeout
    
    def download(self, url: str, destination_path: str) -> None:
        """
        Download file from URL to destination path.
        
        Args:
            url: URL to download from
            destination_path: Local path to save the file
            
        Raises:
            DownloadError: If download fails
        """
        try:
            # Create directory if it doesn't exist
            self._ensure_directory_exists(destination_path)
            
            # Download file
            response = requests.get(url, stream=True, timeout=self.timeout)
            response.raise_for_status()
            
            # Write to file
            self._write_to_file(response, destination_path)
            
        except requests.RequestException as exc:
            raise DownloadError(f"Failed to download {url}: {exc}")
        except IOError as exc:
            raise DownloadError(f"Failed to write file {destination_path}: {exc}")
    
    @staticmethod
    def _ensure_directory_exists(file_path: str) -> None:
        """
        Ensure the directory for the file exists.
        
        Args:
            file_path: Path to the file
        """
        directory = os.path.dirname(file_path)
        if directory:
            Path(directory).mkdir(parents=True, exist_ok=True)
    
    def _write_to_file(self, response: requests.Response, destination_path: str) -> None:
        """
        Write response content to file.
        
        Args:
            response: HTTP response object
            destination_path: Path to write the file to
        """
        with open(destination_path, 'wb') as file:
            for chunk in response.iter_content(self.chunk_size):
                if chunk:
                    file.write(chunk)
    
    @staticmethod
    def remove_file(file_path: str) -> None:
        """
        Remove file if it exists.
        
        Args:
            file_path: Path to the file to remove
        """
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
                print(f"File removed successfully: {file_path}")
            except OSError as exc:
                print(f"Error removing file {file_path}: {exc}")
        else:
            print(f"File does not exist: {file_path}")
